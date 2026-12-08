"""Common, dependency-light records shared by data adapters and the pipeline."""

from dataclasses import asdict, dataclass
from datetime import datetime
from typing import Any, Literal

DataOrigin = Literal["real", "synthetic"]


@dataclass(frozen=True)
class AISRecord:
    vessel_id: str
    timestamp_utc: datetime
    lat: float
    lon: float
    sog_kn: float | None
    cog_deg: float | None
    heading_deg: float | None
    nav_status: str | None
    ship_type: str | None
    source: str
    data_origin: DataOrigin

    def to_dict(self) -> dict[str, Any]:
        value = asdict(self)
        value["timestamp_utc"] = self.timestamp_utc.isoformat()
        return value


@dataclass(frozen=True)
class MatchResult:
    detection_id: str
    status: Literal["matched", "unmatched", "ambiguous"]
    distance_nm: float | None
    time_difference_minutes: float | None
    candidate_vessel_ids: tuple[str, ...]
    projection_method: str | None
    data_origin: DataOrigin

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
