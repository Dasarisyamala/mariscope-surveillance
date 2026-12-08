from datetime import datetime, timezone

from fastapi.testclient import TestClient

from app.live import LiveStore, parse_aisstream_message
from app.main import app


def test_aisstream_parser_rejects_bad_position():
    payload = {
        "MetaData": {"MMSI": 636000001, "time": datetime.now(timezone.utc).timestamp()},
        "Message": {"PositionReport": {"Latitude": 91, "Longitude": 80, "Sog": 4, "Cog": 20}},
    }
    assert parse_aisstream_message(payload) is None


def test_aisstream_parser_normalises_position_report():
    moment = datetime.now(timezone.utc)
    payload = {
        "MetaData": {"MMSI": 636000001, "ShipName": "TEST", "time": moment.timestamp()},
        "Message": {"PositionReport": {"Latitude": 13.8, "Longitude": 80.3, "Sog": 8, "Cog": 90}},
    }
    message = parse_aisstream_message(payload, now=moment)
    assert message is not None
    assert message.mmsi == "636000001"
    assert message.is_simulated is False


def test_live_store_keeps_latest_position_and_notifies():
    store = LiveStore()
    queue = store.subscribe()
    moment = datetime.now(timezone.utc)
    payload = {
        "MetaData": {"MMSI": 636000001, "time": moment.timestamp()},
        "Message": {"PositionReport": {"Latitude": 13.8, "Longitude": 80.3, "Sog": 8, "Cog": 90}},
    }
    message = parse_aisstream_message(payload, now=moment)
    assert message is not None
    store.add(message)
    assert store.latest["636000001"] == message
    assert queue.get_nowait() == message


def test_live_endpoints_return_geojson():
    with TestClient(app) as client:
        response = client.get("/api/v1/live/vessels")
        assert response.status_code == 200
        assert response.json()["type"] == "FeatureCollection"
        assert response.json()["source"] in {"simulated", "aisstream"}
        track = client.get("/api/v1/live/vessels/636000000/track")
        assert track.status_code == 200
