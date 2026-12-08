"""AIS CSV normalisation and quality checks for official source adapters."""

import csv
import json
import math
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

from .schema import AISRecord, DataOrigin

REQUIRED_FIELDS = ("vessel_id", "timestamp_utc", "lat", "lon")


def parse_timestamp(value: str) -> datetime:
    text = value.strip().replace("Z", "+00:00")
    parsed = datetime.fromisoformat(text)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def _float_or_none(value: str | None) -> float | None:
    if value is None or value.strip() == "":
        return None
    return float(value)


def normalise_rows(
    rows: Iterable[dict[str, str]],
    source: str,
    data_origin: DataOrigin = "real",
) -> tuple[list[AISRecord], dict[str, Any]]:
    records: list[AISRecord] = []
    seen: set[tuple[str, str, str, str]] = set()
    removed = Counter()
    for row in rows:
        try:
            vessel_id = row["vessel_id"].strip()
            timestamp = parse_timestamp(row["timestamp_utc"])
            lat, lon = float(row["lat"]), float(row["lon"])
            if not vessel_id or not (0 <= lat <= 90) or not (-180 <= lon <= 180):
                raise ValueError("invalid position or vessel id")
            key = (vessel_id, timestamp.isoformat(), str(lat), str(lon))
            if key in seen:
                removed["duplicate"] += 1
                continue
            seen.add(key)
            records.append(
                AISRecord(
                    vessel_id=vessel_id,
                    timestamp_utc=timestamp,
                    lat=lat,
                    lon=lon,
                    sog_kn=_float_or_none(row.get("sog_kn")),
                    cog_deg=_float_or_none(row.get("cog_deg")),
                    heading_deg=_float_or_none(row.get("heading_deg")),
                    nav_status=row.get("nav_status") or None,
                    ship_type=row.get("ship_type") or None,
                    source=source,
                    data_origin=data_origin,
                )
            )
        except (KeyError, TypeError, ValueError, OverflowError):
            removed["invalid"] += 1
    records.sort(key=lambda item: (item.vessel_id, item.timestamp_utc))
    report = quality_report(records, rows_in=len(records) + sum(removed.values()), removed=removed)
    return records, report


def quality_report(records: list[AISRecord], rows_in: int, removed: Counter[str] | None = None) -> dict[str, Any]:
    removed = removed or Counter()
    return {
        "rows_in": rows_in,
        "rows_out": len(records),
        "rows_removed": dict(removed),
        "share_removed": round((rows_in - len(records)) / rows_in, 6) if rows_in else 0,
        "time_coverage": {
            "from": records[0].timestamp_utc.isoformat() if records else None,
            "to": records[-1].timestamp_utc.isoformat() if records else None,
        },
        "bounding_box": {
            "min_lat": min((item.lat for item in records), default=None),
            "max_lat": max((item.lat for item in records), default=None),
            "min_lon": min((item.lon for item in records), default=None),
            "max_lon": max((item.lon for item in records), default=None),
        },
    }


def load_csv(path: Path, source: str, data_origin: DataOrigin = "real") -> tuple[list[AISRecord], dict[str, Any]]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return normalise_rows(csv.DictReader(handle), source=source, data_origin=data_origin)


def write_json(records: list[AISRecord], report: dict[str, Any], output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps({"records": [item.to_dict() for item in records], "quality": report}, indent=2), encoding="utf-8")
