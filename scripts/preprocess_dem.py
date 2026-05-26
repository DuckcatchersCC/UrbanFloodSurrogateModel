from __future__ import annotations

import argparse
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from urban_flood_surrogate.geospatial.dem_preprocessing import preprocess_dem


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Preprocess DEM rasters for flood surrogate modeling.")
    parser.add_argument("--input", required=True, type=Path, help="Path to the original DEM GeoTIFF.")
    parser.add_argument("--output", required=True, type=Path, help="Output directory for aligned rasters.")
    parser.add_argument("--resolutions", nargs="+", type=float, default=[1, 5, 10], help="Output resolutions in meters.")
    parser.add_argument(
        "--report",
        type=Path,
        default=Path("outputs/dem_preprocessing_report.md"),
        help="Path to the Markdown preprocessing report.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        result = preprocess_dem(
            input_path=args.input,
            output_dir=args.output,
            resolutions=args.resolutions,
            report_path=args.report,
        )
    except Exception as exc:
        print(f"DEM preprocessing failed: {exc}", file=sys.stderr)
        return 1

    print(f"DEM preprocessing completed: {result.report_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
