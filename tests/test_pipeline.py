from datetime import datetime, timezone

from src.datasets.ais import normalise_rows
from src.datasets.schema import AISRecord
from src.pipeline.matching import haversine_nm, match_detection


def test_ais_normalisation_reports_invalid_and_duplicates():
    rows = [
        {"vessel_id": "123456789", "timestamp_utc": "2026-01-01T00:00:00Z", "lat": "13.8", "lon": "80.3"},
        {"vessel_id": "123456789", "timestamp_utc": "2026-01-01T00:00:00Z", "lat": "13.8", "lon": "80.3"},
        {"vessel_id": "bad", "timestamp_utc": "not-a-date", "lat": "91", "lon": "80.3"},
    ]
    records, report = normalise_rows(rows, source="fixture", data_origin="synthetic")
    assert len(records) == 1
    assert report["rows_removed"] == {"duplicate": 1, "invalid": 1}
    assert records[0].data_origin == "synthetic"


def test_haversine_zero_distance():
    assert haversine_nm(13.8, 80.3, 13.8, 80.3) == 0


def test_matching_is_ambiguous_for_two_vessels():
    moment = datetime(2026, 1, 1, tzinfo=timezone.utc)
    records = [
        AISRecord("111111111", moment, 13.8, 80.3, None, None, None, None, None, "fixture", "synthetic"),
        AISRecord("222222222", moment, 13.801, 80.301, None, None, None, None, None, "fixture", "synthetic"),
    ]
    result = match_detection("SAR-1", 13.8, 80.3, moment, records)
    assert result.status == "ambiguous"
    assert result.data_origin == "synthetic"
