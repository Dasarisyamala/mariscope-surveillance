import csv
import asyncio
import json
import os
from datetime import datetime, timezone
from enum import Enum
from typing import Any, AsyncIterator
from pathlib import Path
from uuid import UUID, uuid4

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from .live import AisStreamWebsocketAdapter, AISMessage, LiveStore, SimulatedAdapter

REVIEW_NOTE = "An AIS mismatch is an alert for review, not proof of wrongdoing."


class Role(str, Enum):
    admin = "admin"
    analyst = "analyst"
    viewer = "viewer"


class MatchStatus(str, Enum):
    matched = "matched"
    unmatched = "unmatched"
    ambiguous = "ambiguous"


class ReviewRequest(BaseModel):
    decision: str = Field(pattern="^(confirm|dismiss|needs_more_info)$")
    note: str | None = Field(default=None, max_length=2000)


class DataSource(BaseModel):
    id: UUID
    name: str
    type: str
    provider: str
    licence: str
    url: str
    status: str
    is_synthetic: bool


class Scene(BaseModel):
    id: UUID
    name: str
    acquired_at: datetime
    status: str
    is_synthetic: bool
    source_id: UUID


class Detection(BaseModel):
    id: UUID
    scene_id: UUID
    latitude: float
    longitude: float
    confidence: float = Field(ge=0, le=1)
    match_status: MatchStatus
    risk_score: int = Field(ge=0, le=100)
    is_synthetic: bool


class Alert(BaseModel):
    id: UUID
    detection_id: UUID
    risk_score: int = Field(ge=0, le=100)
    risk_level: str
    status: str
    explanation: list[str]
    review_note: str
    is_synthetic: bool
    assigned_to: UUID | None = None


class Store:
    def __init__(self) -> None:
        now = datetime.now(timezone.utc)
        source_id = uuid4()
        scene_id = uuid4()
        self.sources = [
            DataSource(
                id=source_id,
                name="Mariscope synthetic workspace",
                type="sar_ais",
                provider="Local demo",
                licence="Synthetic demo data",
                url="",
                status="ready",
                is_synthetic=True,
            )
        ]
        self.scenes = [
            Scene(
                id=scene_id,
                name="Demo coastal pass · 27 Oct 2026",
                acquired_at=now,
                status="ready",
                is_synthetic=True,
                source_id=source_id,
            )
        ]
        self.detections: list[Detection] = []
        self.alerts: list[Alert] = []
        self._seed(scene_id)

    def _seed(self, scene_id: UUID) -> None:
        dataset_path = Path(__file__).resolve().parents[2] / "data" / "demo" / "sar_detections.csv"
        with dataset_path.open(newline="", encoding="utf-8") as handle:
            points = csv.DictReader(handle)
            for point in points:
                try:
                    latitude = float(point["latitude"])
                    longitude = float(point["longitude"])
                    confidence = float(point["confidence"])
                    status = MatchStatus(point["match_status"])
                    risk_score = int(point["risk_score"])
                except (KeyError, TypeError, ValueError) as error:
                    raise RuntimeError(f"Invalid synthetic SAR dataset row in {dataset_path}") from error
                detection_id = uuid4()
                self.detections.append(
                    Detection(
                        id=detection_id,
                        scene_id=scene_id,
                        latitude=latitude,
                        longitude=longitude,
                        confidence=confidence,
                        match_status=status,
                        risk_score=risk_score,
                        is_synthetic=True,
                    )
                )
                if status != MatchStatus.matched:
                    level = "high" if risk_score >= 70 else "medium"
                    self.alerts.append(
                        Alert(
                            id=uuid4(),
                            detection_id=detection_id,
                            risk_score=risk_score,
                            risk_level=level,
                            status="open",
                            explanation=[
                                "No sufficiently close AIS candidate was found within the configured tolerance."
                                if status == MatchStatus.unmatched
                                else "Several AIS candidates remain plausible within the configured tolerance.",
                                "The score prioritises this observation for human review.",
                            ],
                            review_note=REVIEW_NOTE,
                            is_synthetic=True,
                        )
                    )


store = Store()
app = FastAPI(title="Mariscope API", version="0.1.0", description="Decision-support API for SAR and AIS analysis.")
live_store = LiveStore(int(os.getenv("AIS_RETENTION_DAYS", "7")))
live_bbox = tuple(float(value) for value in os.getenv("AIS_BBOX", "5,75,25,95").split(","))
live_source = os.getenv("AIS_SOURCE", "auto")
live_adapter = (
    AisStreamWebsocketAdapter(os.environ["AISSTREAM_API_KEY"], live_bbox)
    if live_source == "aisstream" or (live_source == "auto" and os.getenv("AISSTREAM_API_KEY"))
    else SimulatedAdapter(live_bbox)
)
live_task: asyncio.Task[None] | None = None
live_started_at: datetime | None = None
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


async def ingest_live_ais() -> None:
    global live_started_at
    live_started_at = datetime.now(timezone.utc)
    try:
        async for message in live_adapter.messages():
            live_store.add(message)
    except asyncio.CancelledError:
        raise


@app.on_event("startup")
async def start_live_ais() -> None:
    global live_task
    live_task = asyncio.create_task(ingest_live_ais())


@app.on_event("shutdown")
async def stop_live_ais() -> None:
    if live_task is not None:
        live_task.cancel()
        await asyncio.gather(live_task, return_exceptions=True)
    await live_adapter.close()


def envelope(items: list[Any], page: int = 1, page_size: int = 50) -> dict[str, Any]:
    start = max(page - 1, 0) * page_size
    return {"items": items[start : start + page_size], "total": len(items), "page": page, "page_size": page_size}


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/ready")
def ready() -> dict[str, str]:
    return {"status": "ready", "data_mode": "synthetic", "ais_source": live_adapter.source}


def _in_bbox(message: AISMessage, bbox: tuple[float, float, float, float] | None) -> bool:
    return bbox is None or bbox[0] <= message.latitude <= bbox[2] and bbox[1] <= message.longitude <= bbox[3]


def _parse_bbox(value: str | None) -> tuple[float, float, float, float] | None:
    if not value:
        return None
    try:
        min_lat, min_lon, max_lat, max_lon = (float(item) for item in value.split(","))
    except ValueError as error:
        raise HTTPException(422, "bbox must be min_lat,min_lon,max_lat,max_lon") from error
    if not (-90 <= min_lat <= max_lat <= 90 and -180 <= min_lon <= max_lon <= 180):
        raise HTTPException(422, "bbox coordinates are invalid")
    return min_lat, min_lon, max_lat, max_lon


def _feature(message: AISMessage) -> dict[str, Any]:
    age = max(0, (datetime.now(timezone.utc) - message.timestamp).total_seconds())
    return {
        "type": "Feature",
        "id": message.mmsi,
        "geometry": {"type": "Point", "coordinates": [message.longitude, message.latitude]},
        "properties": {**message.to_dict(), "last_seen": message.timestamp.isoformat(), "age_s": round(age, 1)},
    }


@app.get("/api/v1/live/vessels")
def live_vessels(
    bbox: str | None = None,
    min_lat: float | None = Query(None, ge=-90, le=90),
    type: str | None = None,
    since: datetime | None = None,
) -> dict[str, Any]:
    requested_bbox = _parse_bbox(bbox)
    if min_lat is not None:
        requested_bbox = (min_lat, -180, 90, 180)
    messages = [
        message for message in live_store.latest.values()
        if _in_bbox(message, requested_bbox)
        and (type is None or message.vessel_type.lower() == type.lower())
        and (since is None or message.timestamp >= since)
    ]
    return {"type": "FeatureCollection", "features": [_feature(message) for message in messages], "source": live_adapter.source}


@app.get("/api/v1/live/vessels/{mmsi}/track")
def live_vessel_track(mmsi: str, from_: datetime | None = Query(None, alias="from"), to: datetime | None = None) -> dict[str, Any]:
    if not mmsi.isdigit():
        raise HTTPException(422, "mmsi must contain digits")
    points = [
        message for message in live_store.messages
        if message.mmsi == mmsi and (from_ is None or message.timestamp >= from_) and (to is None or message.timestamp <= to)
    ]
    if len(points) > 500:
        step = max(1, len(points) // 500)
        points = points[::step]
    return {
        "type": "Feature",
        "geometry": {"type": "LineString", "coordinates": [[item.longitude, item.latitude] for item in points]},
        "properties": {"mmsi": mmsi, "timestamps": [item.timestamp.isoformat() for item in points], "is_simulated": bool(points and points[0].is_simulated)},
    }


@app.get("/api/v1/live/status")
def live_status() -> dict[str, Any]:
    now = datetime.now(timezone.utc)
    age = (now - live_store.last_message_at).total_seconds() if live_store.last_message_at else None
    elapsed = (now - live_started_at).total_seconds() if live_started_at else 0
    return {
        "connected": live_task is not None and not live_task.done(),
        "source": live_adapter.source,
        "messages_per_minute": round(live_store.message_count / max(elapsed / 60, 1 / 60), 2),
        "last_message_time": live_store.last_message_at.isoformat() if live_store.last_message_at else None,
        "last_message_age_s": round(age, 1) if age is not None else None,
        "coverage_notes": "AIS coverage depends on receiver availability; SAR detections are periodic snapshots.",
    }


@app.get("/api/v1/live/stream")
async def live_stream(request: Request, bbox: str | None = None) -> StreamingResponse:
    requested_bbox = _parse_bbox(bbox)
    queue = live_store.subscribe()

    async def events() -> AsyncIterator[str]:
        try:
            while not await request.is_disconnected():
                try:
                    message = await asyncio.wait_for(queue.get(), timeout=15)
                    if _in_bbox(message, requested_bbox):
                        yield f"event: position\ndata: {json.dumps(_feature(message))}\n\n"
                except asyncio.TimeoutError:
                    yield ": keep-alive\n\n"
        finally:
            live_store.unsubscribe(queue)

    return StreamingResponse(events(), media_type="text/event-stream")


@app.get("/version")
def version() -> dict[str, str]:
    return {"version": app.version}


@app.get("/api/v1/scenes")
def list_scenes(page: int = Query(1, ge=1), page_size: int = Query(50, ge=1, le=200)) -> dict[str, Any]:
    return envelope(store.scenes, page, page_size)


@app.get("/api/v1/scenes/{scene_id}")
def get_scene(scene_id: UUID) -> Scene:
    scene = next((item for item in store.scenes if item.id == scene_id), None)
    if scene is None:
        raise HTTPException(404, "Scene not found")
    return scene


@app.get("/api/v1/detections")
def list_detections(
    match_status: MatchStatus | None = None,
    scene_id: UUID | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
) -> dict[str, Any]:
    items = [
        item
        for item in store.detections
        if (match_status is None or item.match_status == match_status)
        and (scene_id is None or item.scene_id == scene_id)
    ]
    return envelope(items, page, page_size)


@app.get("/api/v1/detections/{detection_id}")
def get_detection(detection_id: UUID) -> Detection:
    detection = next((item for item in store.detections if item.id == detection_id), None)
    if detection is None:
        raise HTTPException(404, "Detection not found")
    return detection


@app.get("/api/v1/alerts")
def list_alerts(status: str | None = None, page: int = Query(1, ge=1), page_size: int = Query(50, ge=1, le=200)) -> dict[str, Any]:
    items = [item for item in store.alerts if status is None or item.status == status]
    return envelope(items, page, page_size)


@app.get("/api/v1/alerts/{alert_id}")
def get_alert(alert_id: UUID) -> Alert:
    alert = next((item for item in store.alerts if item.id == alert_id), None)
    if alert is None:
        raise HTTPException(404, "Alert not found")
    return alert


@app.post("/api/v1/alerts/{alert_id}/review")
def review_alert(alert_id: UUID, review: ReviewRequest) -> Alert:
    alert = next((item for item in store.alerts if item.id == alert_id), None)
    if alert is None:
        raise HTTPException(404, "Alert not found")
    if review.decision == "confirm" and (review.note is None or not review.note.strip()):
        raise HTTPException(422, "A note is required when confirming an alert")
    alert.status = "confirmed" if review.decision == "confirm" else "dismissed" if review.decision == "dismiss" else "in_review"
    return alert


@app.get("/api/v1/stats/overview")
def overview() -> dict[str, Any]:
    matched = sum(item.match_status == MatchStatus.matched for item in store.detections)
    return {
        "scenes_processed": len(store.scenes),
        "detections": len(store.detections),
        "matched_share": round(matched / len(store.detections), 4) if store.detections else 0,
        "open_alerts": sum(item.status == "open" for item in store.alerts),
        "data_origin": "synthetic",
    }


@app.get("/api/v1/datasources")
def list_data_sources() -> dict[str, Any]:
    return envelope(store.sources)
