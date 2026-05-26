import tempfile
import unittest
from pathlib import Path
import sys

import numpy as np
import rasterio
from rasterio.transform import from_origin

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from urban_flood_surrogate.geospatial.dem_preprocessing import preprocess_dem


class DemPreprocessingTests(unittest.TestCase):
    def test_preprocess_dem_writes_aligned_outputs_and_report(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir = Path(tmpdir)
            input_path = tmpdir / "data" / "raw" / "dem" / "dem_original.tif"
            output_dir = tmpdir / "data" / "interim" / "aligned_rasters"
            report_path = tmpdir / "outputs" / "dem_preprocessing_report.md"
            input_path.parent.mkdir(parents=True)

            dem = np.arange(100, dtype=np.float32).reshape(10, 10)
            dem[0, 0] = -9999.0
            profile = {
                "driver": "GTiff",
                "height": 10,
                "width": 10,
                "count": 1,
                "dtype": "float32",
                "crs": "EPSG:32650",
                "transform": from_origin(0, 10, 1, 1),
                "nodata": -9999.0,
            }
            with rasterio.open(input_path, "w", **profile) as dataset:
                dataset.write(dem, 1)

            result = preprocess_dem(
                input_path=input_path,
                output_dir=output_dir,
                resolutions=[1, 5, 10],
                report_path=report_path,
            )

            self.assertTrue(result.success)
            self.assertTrue(report_path.exists())
            report_text = report_path.read_text(encoding="utf-8-sig")
            self.assertIn("原始 DEM 路径", report_text)
            self.assertIn("处理是否成功", report_text)

            expected_shapes = {1: (10, 10), 5: (2, 2), 10: (1, 1)}
            for resolution, expected_shape in expected_shapes.items():
                resolution_dir = output_dir / f"resolution_{resolution}m"
                dem_path = resolution_dir / "dem.tif"
                slope_path = resolution_dir / "slope.tif"
                mask_path = resolution_dir / "valid_mask.tif"

                self.assertTrue(dem_path.exists())
                self.assertTrue(slope_path.exists())
                self.assertTrue(mask_path.exists())

                with rasterio.open(dem_path) as dem_ds, rasterio.open(slope_path) as slope_ds, rasterio.open(mask_path) as mask_ds:
                    self.assertEqual((dem_ds.height, dem_ds.width), expected_shape)
                    self.assertEqual((slope_ds.height, slope_ds.width), expected_shape)
                    self.assertEqual((mask_ds.height, mask_ds.width), expected_shape)
                    self.assertEqual(dem_ds.crs, slope_ds.crs)
                    self.assertEqual(dem_ds.crs, mask_ds.crs)
                    self.assertEqual(dem_ds.transform, slope_ds.transform)
                    self.assertEqual(dem_ds.transform, mask_ds.transform)
                    self.assertAlmostEqual(abs(dem_ds.res[0]), resolution)
                    self.assertAlmostEqual(abs(dem_ds.res[1]), resolution)

                    mask = mask_ds.read(1)
                    self.assertTrue(set(np.unique(mask)).issubset({0, 1}))

                    slope = slope_ds.read(1)
                    valid_slope = slope[mask == 1]
                    self.assertTrue(np.all(np.isfinite(valid_slope)))
                    self.assertGreaterEqual(float(valid_slope.min()), 0.0)
                    self.assertLessEqual(float(valid_slope.max()), 90.0)

            with rasterio.open(output_dir / "resolution_1m" / "valid_mask.tif") as mask_ds:
                self.assertEqual(int(mask_ds.read(1)[0, 0]), 0)


if __name__ == "__main__":
    unittest.main()
