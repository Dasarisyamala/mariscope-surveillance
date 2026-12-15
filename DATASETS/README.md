# Project datasets

## What is in this folder

Research papers may be kept locally in this folder, but PDF files are excluded
from version control. A paper is not the dataset: there are no SAR images,
labels, or AIS records attached here. Obtain dataset files from the dataset
maintainers and verify their terms before using or sharing them.

## Which data is needed

| Project goal | Dataset needed | Notes |
|---|---|---|
| Prototype and tests | Existing files in `data/demo/` | Synthetic fixtures only; not real observations or model evaluation data. |
| Train/evaluate SAR ship detection | One labeled SAR dataset, for example HRSID, LS-SSDD-v1.0, or xView3-SAR | These provide SAR imagery and detection labels. Choose a dataset whose terms fit your use. |
| Evaluate SAR-to-AIS matching | SAR detections plus AIS reports for the same area and acquisition period | A SAR-only benchmark cannot validate AIS matching. The project currently has an AIS normalizer and matching baseline, but no SAR image loader or detector. |
| Live vessel positions | An authorized live AIS feed | The backend can use AISStream when configured; without a key, it serves simulated positions. This is separate from historical training data. |

## Official sources

- HRSID paper: use the paper to identify the dataset and its maintainers; it is not included in this repository. Confirm the current download route and dataset terms with the maintainers.
- [LS-SSDD-v1.0 repository](https://github.com/TianwenZhang0825/LS-SSDD-v1.0-OPEN): its README links to the dataset download page. The repository code has an Apache-2.0 license, but that does not by itself establish the dataset's reuse terms.
- [xView3-SAR](https://iuu.xview.us/): registration is required to download. Review the current [terms and conditions](https://iuu.xview.us/terms-and-conditions) before use.
- [Danish Maritime Authority AIS](https://www.dma.dk/safety-at-sea/navigational-information/ais-data) and [MarineCadastre vessel traffic](https://hub.marinecadastre.gov/pages/vesseltraffic): potential historical AIS sources; verify the terms for the specific files you download.
- [Copernicus Sentinel-1 data access](https://documentation.dataspace.copernicus.eu/Data/SentinelMissions/Sentinel1.html): use for new SAR scenes, subject to the current access and data terms.

The source register is maintained in [`config/sources.yaml`](../config/sources.yaml)
and summarized in [`DATA_LICENSES.md`](../DATA_LICENSES.md). Commercial use is
not verified for the listed sources.

## Local layout

Store downloaded originals without renaming or modifying them, then put any
derived or normalized files in the corresponding staging folders:

```text
data/
  raw/
    hrsid/          # or ls-ssdd-v1.0/ or xview3/
    ais/            # authorized historical AIS source files
  interim/          # converted, clipped, or quality-checked data
  processed/        # model-ready or normalized outputs
```

These folders are not ignored by Git. Commit source archives or derived files
only when their terms permit sharing and they contain no credentials, personal
or confidential information, or other restricted data. Otherwise, keep them
out of version control.

The AIS CSV loader currently requires `vessel_id`, `timestamp_utc`, `lat`, and
`lon`. Optional columns are `sog_kn`, `cog_deg`, `heading_deg`, `nav_status`,
and `ship_type`. Other source headers need an explicit mapping before the file
can be loaded. See [`DATA_README.md`](../DATA_README.md) for the full data
workflow.

## Current limitation

Adding SAR files to `data/raw` does not connect them to the application. The
backend reads `data/demo/sar_detections.csv`, and no SAR image/annotation parser,
detector training code, or real-data evaluation pipeline is implemented yet.
Keep the demo fixtures intact until that pipeline is added; do not report
synthetic demo results as real-world performance.