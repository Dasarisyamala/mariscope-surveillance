# Synthetic demo datasets

These files are small, hand-authored fixtures for local development and tests.
They are not observations from Sentinel-1 or AIS and must not be used to claim
model accuracy, maritime activity, or operational coverage.

## Files

- `sar_detections.csv` contains the five SAR-like detections displayed by the
  API and dashboard.
- `ais_tracks.csv` contains five synthetic AIS records in the normalised AIS
  contract.

The API reads `sar_detections.csv` at startup. The AIS file can be validated
with the existing normaliser:

```powershell
python -c "from pathlib import Path; from src.datasets.ais import load_csv; records, report = load_csv(Path('data/demo/ais_tracks.csv'), 'synthetic-demo', 'synthetic'); print(report)"
```

Replace these fixtures only with data whose licence and attribution have been
verified. Keep downloaded source files under `data/raw`; commit them only when
their terms permit sharing and they contain no credentials, personal or
confidential information, or other restricted data.
