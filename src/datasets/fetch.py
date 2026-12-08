"""Safe fetch entry point; credentialed downloads require explicit local setup."""

import argparse
import os
from pathlib import Path

SOURCES = {"sentinel1": "copernicus_sentinel1", "dma-ais": "dma_ais", "marinecadastre": "marinecadastre_ais"}


def load_local_env(path: Path) -> None:
    """Load unset variables from a local env file without replacing shell values."""
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        name, value = stripped.split("=", 1)
        name = name.strip()
        value = value.strip().strip("\"'")
        if name and name not in os.environ:
            os.environ[name] = value


def main() -> int:
    parser = argparse.ArgumentParser(description="Prepare an official maritime data fetch.")
    parser.add_argument("source", choices=sorted(SOURCES))
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--bbox")
    parser.add_argument("--from", dest="date_from")
    parser.add_argument("--to", dest="date_to")
    args = parser.parse_args()
    project_root = Path(__file__).resolve().parents[2]
    load_local_env(project_root / "backend" / ".env")
    load_local_env(project_root / ".env")
    if args.source == "sentinel1" and not args.dry_run:
        if not os.getenv("CDSE_USERNAME") or not os.getenv("CDSE_PASSWORD"):
            parser.error("CDSE_USERNAME and CDSE_PASSWORD are required for Sentinel-1 downloads; create a CDSE account first.")
    if args.dry_run:
        print(f"Dry run: source={SOURCES[args.source]}, bbox={args.bbox}, from={args.date_from}, to={args.date_to}")
        print("No files downloaded. Verify the source terms before using data commercially.")
        return 0
    print("Download adapter is intentionally not enabled until source access and terms are verified.")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
