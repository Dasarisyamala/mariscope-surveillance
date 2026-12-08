from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health_and_ready():
    assert client.get("/health").json() == {"status": "ok"}
    assert client.get("/ready").json()["data_mode"] == "synthetic"


def test_demo_lists_are_explicitly_synthetic():
    response = client.get("/api/v1/detections")
    assert response.status_code == 200
    payload = response.json()
    assert payload["total"] == 5
    assert all(item["is_synthetic"] for item in payload["items"])


def test_demo_dataset_contains_expected_detection_keys():
    response = client.get("/api/v1/detections")
    assert {item["risk_score"] for item in response.json()["items"]} == {12, 24, 46, 67, 82}


def test_confirm_requires_note():
    alert_id = client.get("/api/v1/alerts").json()["items"][0]["id"]
    response = client.post(f"/api/v1/alerts/{alert_id}/review", json={"decision": "confirm"})
    assert response.status_code == 422


def test_confirm_rejects_whitespace_only_note():
    alert_id = client.get("/api/v1/alerts").json()["items"][0]["id"]
    response = client.post(
        f"/api/v1/alerts/{alert_id}/review",
        json={"decision": "confirm", "note": "   "},
    )
    assert response.status_code == 422
