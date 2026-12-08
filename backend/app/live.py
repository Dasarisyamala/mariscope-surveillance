"""Live AIS ingestion primitives for the prototype service."""

from __future__ import annotations

import asyncio
import json
import math
import os
import random
from abc import ABC, abstractmethod
from collections import deque
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any, AsyncIterator


@dataclass(frozen=True)
class AISMessage:
    mmsi: str
    timestamp: datetime
    latitude: float
    longitude: float
    sog: float
    cog: float
    heading: float | None
    nav_status: str | None
    vessel_name: str
    vessel_type: str
    length: float | None
    width: float | None
    is_simulated: bool

    def to_dict(self) -> dict[str, Any]:
        return {
            "mmsi": self.mmsi,
            "timestamp": self.timestamp.isoformat(),
            "latitude": self.latitude,
            "longitude": self.longitude,
            "sog": self.sog,
            "cog": self.cog,
            "heading": self.heading,
            "nav_status": self.nav_status,
            "vessel_name": self.vessel_name,
            "vessel_type": self.vessel_type,
            "length": self.length,
            "width": self.width,
            "is_simulated": self.is_simulated,
        }


def _number(value: Any, minimum: float, maximum: float) -> float | None:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) and minimum <= number <= maximum else None


def parse_aisstream_message(payload: str | bytes | dict[str, Any], now: datetime | None = None) -> AISMessage | None:
    """Parse an AISStream PositionReport without exposing source credentials."""
    try:
        data = json.loads(payload) if isinstance(payload, (str, bytes)) else payload
        meta = data.get("MetaData", {})
        report = data.get("Message", {}).get("PositionReport", {})
        mmsi = str(meta.get("MMSI", "")).strip()
        if not (mmsi.isdigit() and len(mmsi) in (9, 10)):
            return None
        timestamp = datetime.fromtimestamp(float(meta.get("time", 0)), timezone.utc)
        current = now or datetime.now(timezone.utc)
        if timestamp < current - timedelta(hours=24) or timestamp > current + timedelta(minutes=5):
            return None
        latitude = _number(report.get("Latitude"), -90, 90)
        longitude = _number(report.get("Longitude"), -180, 180)
        sog = _number(report.get("Sog"), 0, 60)
        cog = _number(report.get("Cog"), 0, 360)
        if latitude is None or longitude is None or sog is None or cog is None:
            return None
        heading = _number(report.get("TrueHeading"), 0, 360)
        return AISMessage(
            mmsi=mmsi,
            timestamp=timestamp,
            latitude=latitude,
            longitude=longitude,
            sog=sog,
            cog=cog,
            heading=heading,
            nav_status=str(report.get("NavigationalStatus", "")) or None,
            vessel_name=str(meta.get("ShipName", "")).strip() or "Unknown vessel",
            vessel_type=str(meta.get("ShipType", "unknown")),
            length=_number(meta.get("Length"), 0, 500),
            width=_number(meta.get("Width"), 0, 100),
            is_simulated=False,
        )
    except (AttributeError, TypeError, ValueError, OverflowError):
        return None


class AisStreamAdapter(ABC):
    source = "aisstream"

    @abstractmethod
    async def messages(self) -> AsyncIterator[AISMessage]:
        raise NotImplementedError

    async def close(self) -> None:
        return


class AisStreamWebsocketAdapter(AisStreamAdapter):
    """AISStream websocket client with bounded reconnect backoff."""

    def __init__(self, api_key: str, bbox: tuple[float, float, float, float]) -> None:
        self.api_key = api_key
        self.bbox = bbox
        self._closed = False

    async def messages(self) -> AsyncIterator[AISMessage]:
        import websockets

        delay = 1.0
        while not self._closed:
            try:
                async with websockets.connect("wss://stream.aisstream.io/v0/stream", ping_interval=20, ping_timeout=20) as socket:
                    await socket.send(json.dumps({
                        "APIKey": self.api_key,
                        "BoundingBoxes": [[[self.bbox[0], self.bbox[1]], [self.bbox[2], self.bbox[3]]]],
                    }))
                    delay = 1.0
                    async for payload in socket:
                        message = parse_aisstream_message(payload)
                        if message is not None:
                            yield message
            except (OSError, asyncio.CancelledError):
                if self._closed:
                    return
                await asyncio.sleep(delay)
                delay = min(delay * 2, 60)

    async def close(self) -> None:
        self._closed = True


class SimulatedAdapter(AisStreamAdapter):
    source = "simulated"

    def __init__(self, bbox: tuple[float, float, float, float] = (5, 75, 25, 95), vessel_count: int = 36) -> None:
        self.bbox = bbox
        self.vessel_count = max(30, min(vessel_count, 60))
        self._closed = False
        self._random = random.Random(20261027)
        min_lat, min_lon, max_lat, max_lon = bbox
        self._vessels = [
            {
                "mmsi": str(636000000 + index),
                "lat": self._random.uniform(min_lat + 2, max_lat - 2),
                "lon": self._random.uniform(min_lon + 2, max_lon - 2),
                "sog": self._random.uniform(4, 18),
                "cog": self._random.uniform(0, 360),
                "silent": index == 4,
                "loiter": index == 8,
            }
            for index in range(self.vessel_count)
        ]

    async def messages(self) -> AsyncIterator[AISMessage]:
        while not self._closed:
            now = datetime.now(timezone.utc)
            for vessel in self._vessels:
                if vessel["silent"] and int(now.timestamp()) % 90 < 25:
                    continue
                if vessel["loiter"]:
                    vessel["sog"] = 0.6
                    vessel["cog"] = (vessel["cog"] + 22) % 360
                else:
                    vessel["cog"] = (vessel["cog"] + self._random.uniform(-3, 3)) % 360
                    vessel["lat"] += math.cos(math.radians(vessel["cog"])) * vessel["sog"] / 3600
                    vessel["lon"] += math.sin(math.radians(vessel["cog"])) * vessel["sog"] / 3600
                yield AISMessage(
                    mmsi=vessel["mmsi"],
                    timestamp=now,
                    latitude=vessel["lat"],
                    longitude=vessel["lon"],
                    sog=vessel["sog"],
                    cog=vessel["cog"],
                    heading=vessel["cog"],
                    nav_status="under_way_using_engine",
                    vessel_name=f"Simulated vessel {vessel['mmsi'][-3:]}",
                    vessel_type="cargo" if int(vessel["mmsi"][-1]) % 2 else "tanker",
                    length=120,
                    width=20,
                    is_simulated=True,
                )
            await asyncio.sleep(1)

    async def close(self) -> None:
        self._closed = True


class LiveStore:
    def __init__(self, retention_days: int = 7) -> None:
        self.retention = timedelta(days=retention_days)
        self.messages: deque[AISMessage] = deque()
        self.latest: dict[str, AISMessage] = {}
        self.subscribers: set[asyncio.Queue[AISMessage]] = set()
        self.last_message_at: datetime | None = None
        self.message_count = 0

    def add(self, message: AISMessage) -> None:
        self.messages.append(message)
        self.latest[message.mmsi] = message
        self.last_message_at = message.timestamp
        self.message_count += 1
        cutoff = message.timestamp - self.retention
        while self.messages and self.messages[0].timestamp < cutoff:
            self.messages.popleft()
        for subscriber in list(self.subscribers):
            if not subscriber.full():
                subscriber.put_nowait(message)

    def subscribe(self) -> asyncio.Queue[AISMessage]:
        queue: asyncio.Queue[AISMessage] = asyncio.Queue(maxsize=100)
        self.subscribers.add(queue)
        return queue

    def unsubscribe(self, queue: asyncio.Queue[AISMessage]) -> None:
        self.subscribers.discard(queue)
