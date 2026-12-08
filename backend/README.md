# Mariscope API

This is the first runnable backend phase for the Mariscope front end. It provides a deterministic synthetic workspace so the dashboard can be connected without claiming real observations or model metrics.

## Run locally

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```

Open the API documentation at `http://127.0.0.1:8000/docs`.

## Copernicus credentials

Copy `.env.example` to `.env` and enter your own CDSE credentials locally:

```powershell
Copy-Item .env.example .env
notepad .env
```

Set `CDSE_USERNAME` and `CDSE_PASSWORD` only in that local file. The file is ignored by git. Demo mode does not require these values; the Sentinel-1 fetch command refuses to download when they are missing.

## Available endpoints

- `GET /health`, `/ready`, `/version`
- `GET /api/v1/scenes`
- `GET /api/v1/detections`
- `GET /api/v1/alerts`
- `POST /api/v1/alerts/{id}/review`
- `GET /api/v1/stats/overview`
- `GET /api/v1/datasources`

All demo records carry `is_synthetic: true`. The current store is intentionally in memory. PostgreSQL/PostGIS, authentication, background workers, object storage, SAR inference, and real-data ingestion should be added in later phases behind the same API contracts.

The service does not claim model performance and does not create `metrics.json` until a real evaluation run exists.
