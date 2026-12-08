# Mariscope

Mariscope is a React + TypeScript prototype for SAR and AIS maritime surveillance. It uses synthetic demo data and is designed as decision support: an analyst always makes the final decision.

## Run locally

```bash
npm install
npm run dev
```

To point the application at a real service, copy `.env.example` to `.env.local` and set `VITE_API_BASE_URL`. The map style configuration is reserved in `VITE_MAP_STYLE_URL`; no tile provider is hard-coded into the prototype.

## Current prototype surface

- Overview KPIs and data-freshness indicator
- Synthetic demo-data labeling
- Human-review notice and AIS-mismatch disclaimer
- Surveillance overview map with matched and review markers
- Alerts trend visualization
- Searchable recent-detections table
- Detection detail drawer with SAR/AIS timestamps, distance, confidence, and risk score
- Collapsible navigation and light/dark theme

The evaluation surface intentionally does not claim model performance until a real metrics file is connected.

## Live AIS

The backend includes a live AIS layer. With no `AISSTREAM_API_KEY`, it uses
clearly labelled simulated live positions so the map/API can be developed
offline. With a locally configured key, it can connect to AISStream for the
configured bounding box. Keep the key only in `backend/.env`; it is never
returned by the API or written to logs.

AIS positions are live only where feed coverage exists and include a last-seen
time. SAR detections remain periodic snapshots labelled with their pass time;
the product does not treat SAR as live surveillance. Free AIS coverage can be
incomplete and source terms should be verified before any non-demo use.

Useful endpoints:

- `GET /api/v1/live/vessels`
- `GET /api/v1/live/vessels/{mmsi}/track`
- `GET /api/v1/live/status`
- `GET /api/v1/live/stream`
