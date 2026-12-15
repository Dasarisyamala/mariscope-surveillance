# Data workflow

The repository includes small, clearly labelled synthetic fixtures under
`data/demo` so the dashboard and normalisation pipeline are reproducible.
The project contains no real data. Git no longer ignores files under
`data/raw`, `data/interim`, and `data/processed`, so approved files can be
shared with the team. Before committing any file, verify that its source terms
permit sharing and that it contains no credentials, personal or confidential
information, or other restricted data. Keep files that do not meet those
requirements out of version control.

The local `DATASETS` folder may contain research papers; PDF files are excluded
from version control. It does not contain HRSID images or annotations. Dataset
options, local folder layout, and the current project limitations are documented in
[`DATASETS/README.md`](./DATASETS/README.md).

## Access prerequisites

1. Create a Copernicus Data Space account before requesting Sentinel-1 data.
2. Read the current CDSE terms and Sentinel Data Legal Notice.
3. Ask the Danish Maritime Authority for the permitted use of historical AIS files.
4. Verify the current MarineCadastre and training-dataset terms.

The fetch command never bypasses access controls and refuses credentialed Sentinel-1 downloads unless `CDSE_USERNAME` and `CDSE_PASSWORD` are set in a local, ignored environment. The credentials are not stored or committed by this project.

## Normalised AIS contract

Adapters produce `vessel_id`, `timestamp_utc`, `lat`, `lon`, `sog_kn`, `cog_deg`, `heading_deg`, `nav_status`, `ship_type`, `source`, and `data_origin`. Invalid positions, malformed timestamps, and exact duplicates are removed with a JSON quality report.

## Fixture validation

The unit tests use only in-memory synthetic rows:

```powershell
python -m pytest -q
```

No precision, recall, F1, mAP, match rate, or other evaluation number is claimed until a real detector run writes `metrics.json`.

## Real-data requirements

- For SAR ship-detection training, acquire one labeled SAR dataset such as
	HRSID, LS-SSDD-v1.0, or xView3-SAR from its official source. Confirm the
	dataset terms before downloading or redistributing it.
- For SAR-to-AIS matching, use SAR detections and AIS reports from overlapping
	locations and acquisition times. A SAR-only training set is not a matched
	evaluation set.
- Keep downloaded originals under `data/raw/<dataset-name>/`. Commit them only
	when the source terms permit redistribution and the files meet the sharing
	safety requirements above. Do not replace the synthetic demo files with real
	observations; the application and tests currently use those fixtures.
- The implemented AIS loader accepts CSV columns `vessel_id`, `timestamp_utc`,
	`lat`, and `lon`; optional columns are `sog_kn`, `cog_deg`, `heading_deg`,
	`nav_status`, and `ship_type`. Source-specific column mapping is not yet
	implemented.

This repository currently has no SAR image/annotation loader or detector
training code. Adding image files alone will not make the dashboard use them;
the current dashboard reads the synthetic detection CSV. See
[`DATASETS/README.md`](./DATASETS/README.md) before planning an evaluation.

The demo files and their intended use are documented in
[`data/demo/README.md`](./data/demo/README.md).
