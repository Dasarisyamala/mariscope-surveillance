"""Deterministic distance/time matching with explicit ambiguity handling."""

from datetime import datetime
from math import asin, cos, radians, sin, sqrt
from typing import Iterable

from src.datasets.schema import AISRecord, DataOrigin, MatchResult


def haversine_nm(lat_a: float, lon_a: float, lat_b: float, lon_b: float) -> float:
    radius_nm = 3440.065
    d_lat, d_lon = radians(lat_b - lat_a), radians(lon_b - lon_a)
    value = sin(d_lat / 2) ** 2 + cos(radians(lat_a)) * cos(radians(lat_b)) * sin(d_lon / 2) ** 2
    return 2 * radius_nm * asin(sqrt(value))


def match_detection(
    detection_id: str,
    lat: float,
    lon: float,
    acquisition_time: datetime,
    ais_records: Iterable[AISRecord],
    distance_tolerance_nm: float = 5.0,
    time_tolerance_minutes: float = 60.0,
    data_origin: DataOrigin | None = None,
) -> MatchResult:
    records = list(ais_records)
    origins = {record.data_origin for record in records}
    if len(origins) > 1:
        raise ValueError("AIS records with mixed data_origin values cannot be matched together")
    resolved_origin = data_origin or next(iter(origins), "real")
    if origins and resolved_origin not in origins:
        raise ValueError("detection and AIS data_origin values must agree")
    candidates: list[tuple[float, float, AISRecord]] = []
    for record in records:
        time_difference = abs((record.timestamp_utc - acquisition_time).total_seconds()) / 60
        distance = haversine_nm(lat, lon, record.lat, record.lon)
        if distance <= distance_tolerance_nm and time_difference <= time_tolerance_minutes:
            candidates.append((distance, time_difference, record))
    candidates.sort(key=lambda item: (item[0], item[1], item[2].vessel_id))
    if not candidates:
        return MatchResult(detection_id, "unmatched", None, None, (), None, resolved_origin)
    status = "ambiguous" if len({item[2].vessel_id for item in candidates}) > 1 else "matched"
    best = candidates[0]
    return MatchResult(
        detection_id=detection_id,
        status=status,
        distance_nm=round(best[0], 4),
        time_difference_minutes=round(best[1], 4),
        candidate_vessel_ids=tuple(item[2].vessel_id for item in candidates),
        projection_method="nearest_record",
        data_origin=resolved_origin,
    )
