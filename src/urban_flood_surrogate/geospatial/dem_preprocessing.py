from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable

import numpy as np
import rasterio
from rasterio.enums import Resampling
from rasterio.transform import from_origin


DEFAULT_REPORT_PATH = Path("outputs/dem_preprocessing_report.md")


@dataclass(frozen=True)
class RasterSummary:
    path: Path
    shape: tuple[int, int]
    resolution: tuple[float, float]
    crs: str | None
    transform: tuple[float, float, float, float, float, float]


@dataclass(frozen=True)
class ResolutionReport:
    resolution_m: float
    dem: RasterSummary
    slope: RasterSummary
    valid_mask: RasterSummary
    valid_mask_ratio: float
    slope_min: float | None
    slope_max: float | None
    slope_mean: float | None
    has_abnormal_values: bool


@dataclass(frozen=True)
class DemPreprocessingResult:
    success: bool
    input_path: Path
    output_dir: Path
    report_path: Path
    warnings: tuple[str, ...] = ()
    outputs: tuple[ResolutionReport, ...] = field(default_factory=tuple)


def preprocess_dem(
    input_path: str | Path,
    output_dir: str | Path,
    resolutions: Iterable[float] = (1, 5, 10),
    report_path: str | Path = DEFAULT_REPORT_PATH,
) -> DemPreprocessingResult:
    """Generate aligned DEM, slope, and valid-mask rasters for each resolution."""
    input_path = Path(input_path)
    output_dir = Path(output_dir)
    report_path = Path(report_path)
    resolutions = tuple(float(resolution) for resolution in resolutions)

    if not input_path.exists():
        raise FileNotFoundError(f"Input DEM does not exist: {input_path}")
    if any(resolution <= 0 for resolution in resolutions):
        raise ValueError("All output resolutions must be positive.")

    input_resolved = input_path.resolve()
    output_resolved = output_dir.resolve()
    if output_resolved == input_resolved or output_resolved in input_resolved.parents:
        raise ValueError("Output directory must not be the input DEM file or inside it.")

    output_dir.mkdir(parents=True, exist_ok=True)
    report_path.parent.mkdir(parents=True, exist_ok=True)

    warnings: list[str] = []
    outputs: list[ResolutionReport] = []

    with rasterio.open(input_path) as src:
        source_profile = src.profile.copy()
        source_crs = src.crs
        source_nodata = src.nodata
        source_bounds = src.bounds
        source_resolution = tuple(abs(value) for value in src.res)
        source_shape = (src.height, src.width)
        source_transform = src.transform
        source_data = src.read(1, masked=False)

        if source_crs is None:
            warnings.append("Input DEM has no CRS.")
        if source_nodata is None:
            warnings.append("Input DEM has no nodata value; only finite values are treated as valid.")

        for resolution in resolutions:
            resolution_label = _format_resolution_label(resolution)
            resolution_dir = output_dir / f"resolution_{resolution_label}m"
            resolution_dir.mkdir(parents=True, exist_ok=True)

            width = max(1, int(np.ceil((source_bounds.right - source_bounds.left) / resolution)))
            height = max(1, int(np.ceil((source_bounds.top - source_bounds.bottom) / resolution)))
            dst_transform = from_origin(source_bounds.left, source_bounds.top, resolution, resolution)

            dem = src.read(
                1,
                out_shape=(height, width),
                resampling=Resampling.bilinear,
                masked=False,
            ).astype(np.float32)

            valid_mask = _build_valid_mask(dem, source_nodata)
            slope = calculate_slope_degrees(dem, resolution, source_nodata, valid_mask)

            dem_path = resolution_dir / "dem.tif"
            slope_path = resolution_dir / "slope.tif"
            mask_path = resolution_dir / "valid_mask.tif"

            raster_profile = source_profile.copy()
            raster_profile.update(
                driver="GTiff",
                height=height,
                width=width,
                count=1,
                crs=source_crs,
                transform=dst_transform,
                dtype="float32",
                nodata=source_nodata,
                compress="deflate",
            )

            _write_raster(dem_path, dem, raster_profile)

            slope_nodata = -9999.0
            slope_profile = raster_profile.copy()
            slope_profile.update(dtype="float32", nodata=slope_nodata)
            _write_raster(slope_path, slope, slope_profile)

            mask_profile = raster_profile.copy()
            mask_profile.update(dtype="uint8", nodata=0)
            _write_raster(mask_path, valid_mask.astype(np.uint8), mask_profile)

            outputs.append(
                ResolutionReport(
                    resolution_m=resolution,
                    dem=_summarize_raster(dem_path),
                    slope=_summarize_raster(slope_path),
                    valid_mask=_summarize_raster(mask_path),
                    valid_mask_ratio=_valid_ratio(valid_mask),
                    slope_min=_nan_stat(slope, valid_mask, "min"),
                    slope_max=_nan_stat(slope, valid_mask, "max"),
                    slope_mean=_nan_stat(slope, valid_mask, "mean"),
                    has_abnormal_values=_has_abnormal_values(dem, slope, valid_mask, source_nodata),
                )
            )

    result = DemPreprocessingResult(
        success=True,
        input_path=input_path,
        output_dir=output_dir,
        report_path=report_path,
        warnings=tuple(warnings),
        outputs=tuple(outputs),
    )
    report_path.write_text(
        _render_report(
            result=result,
            source_crs=str(source_crs) if source_crs else None,
            source_resolution=source_resolution,
            source_bounds=tuple(source_bounds),
            source_shape=source_shape,
            source_nodata=source_nodata,
            source_transform=tuple(source_transform)[:6],
        ),
        encoding="utf-8-sig",
    )
    return result


def calculate_slope_degrees(
    dem: np.ndarray,
    resolution: float,
    nodata: float | int | None,
    valid_mask: np.ndarray | None = None,
) -> np.ndarray:
    """Calculate slope in degrees from a DEM array."""
    dem = dem.astype(np.float32, copy=False)
    if valid_mask is None:
        valid_mask = _build_valid_mask(dem, nodata)

    filled = dem.copy()
    if np.any(valid_mask):
        filled[valid_mask == 0] = float(np.mean(filled[valid_mask == 1]))
    else:
        filled[:, :] = 0.0

    if filled.shape[0] < 2 and filled.shape[1] < 2:
        slope = np.zeros_like(filled, dtype=np.float32)
        slope[valid_mask == 0] = -9999.0
        return slope
    if filled.shape[0] < 2:
        grad_x = np.gradient(filled, resolution, axis=1)
        grad_y = np.zeros_like(filled, dtype=np.float32)
    elif filled.shape[1] < 2:
        grad_y = np.gradient(filled, resolution, axis=0)
        grad_x = np.zeros_like(filled, dtype=np.float32)
    else:
        grad_y, grad_x = np.gradient(filled, resolution, resolution)
    slope = np.degrees(np.arctan(np.sqrt((grad_x**2) + (grad_y**2)))).astype(np.float32)
    slope[valid_mask == 0] = -9999.0
    return slope


def _build_valid_mask(data: np.ndarray, nodata: float | int | None) -> np.ndarray:
    mask = np.isfinite(data)
    if nodata is not None:
        mask &= data != nodata
    return mask.astype(np.uint8)


def _write_raster(path: Path, data: np.ndarray, profile: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with rasterio.open(path, "w", **profile) as dst:
        dst.write(data, 1)


def _summarize_raster(path: Path) -> RasterSummary:
    with rasterio.open(path) as dataset:
        return RasterSummary(
            path=path,
            shape=(dataset.height, dataset.width),
            resolution=(abs(dataset.res[0]), abs(dataset.res[1])),
            crs=str(dataset.crs) if dataset.crs else None,
            transform=tuple(dataset.transform)[:6],
        )


def _valid_ratio(mask: np.ndarray) -> float:
    if mask.size == 0:
        return 0.0
    return float(np.count_nonzero(mask) / mask.size)


def _nan_stat(data: np.ndarray, mask: np.ndarray, stat: str) -> float | None:
    valid = data[mask == 1]
    valid = valid[np.isfinite(valid)]
    valid = valid[valid != -9999.0]
    if valid.size == 0:
        return None
    if stat == "min":
        return float(valid.min())
    if stat == "max":
        return float(valid.max())
    if stat == "mean":
        return float(valid.mean())
    raise ValueError(f"Unsupported statistic: {stat}")


def _has_abnormal_values(
    dem: np.ndarray,
    slope: np.ndarray,
    valid_mask: np.ndarray,
    nodata: float | int | None,
) -> bool:
    valid_dem = dem[valid_mask == 1]
    valid_slope = slope[valid_mask == 1]
    if not np.all(np.isfinite(valid_dem)) or not np.all(np.isfinite(valid_slope)):
        return True
    if nodata is not None and np.any(valid_dem == nodata):
        return True
    if np.any(valid_slope < 0.0) or np.any(valid_slope > 90.0):
        return True
    return False


def _format_resolution_label(resolution: float) -> str:
    if float(resolution).is_integer():
        return str(int(resolution))
    return str(resolution).replace(".", "p")


def _render_report(
    result: DemPreprocessingResult,
    source_crs: str | None,
    source_resolution: tuple[float, float],
    source_bounds: tuple[float, float, float, float],
    source_shape: tuple[int, int],
    source_nodata: float | int | None,
    source_transform: tuple[float, float, float, float, float, float],
) -> str:
    lines = [
        "# DEM 预处理报告",
        "",
        f"- 原始 DEM 路径：`{result.input_path}`",
        f"- 原始 DEM CRS：`{source_crs if source_crs else '缺失'}`",
        f"- 原始 DEM 分辨率：`{source_resolution}`",
        f"- 原始 DEM 范围 bounds：`{source_bounds}`",
        f"- 原始 DEM height、width：`{source_shape[0]}, {source_shape[1]}`",
        f"- 原始 DEM transform：`{source_transform}`",
        f"- nodata 值：`{source_nodata if source_nodata is not None else '缺失'}`",
        "",
        "## 警告",
        "",
    ]
    if result.warnings:
        lines.extend(f"- {warning}" for warning in result.warnings)
    else:
        lines.append("- 无")

    lines.extend(["", "## 各分辨率输出", ""])
    for output in result.outputs:
        lines.extend(
            [
                f"### resolution_{_format_resolution_label(output.resolution_m)}m",
                "",
                f"- dem.tif：`{output.dem.path}`",
                f"- slope.tif：`{output.slope.path}`",
                f"- valid_mask.tif：`{output.valid_mask.path}`",
                f"- dem shape：`{output.dem.shape}`",
                f"- dem resolution：`{output.dem.resolution}`",
                f"- dem CRS：`{output.dem.crs if output.dem.crs else '缺失'}`",
                f"- dem transform：`{output.dem.transform}`",
                f"- slope shape：`{output.slope.shape}`",
                f"- slope resolution：`{output.slope.resolution}`",
                f"- slope CRS：`{output.slope.crs if output.slope.crs else '缺失'}`",
                f"- slope transform：`{output.slope.transform}`",
                f"- valid_mask shape：`{output.valid_mask.shape}`",
                f"- valid_mask resolution：`{output.valid_mask.resolution}`",
                f"- valid_mask CRS：`{output.valid_mask.crs if output.valid_mask.crs else '缺失'}`",
                f"- valid_mask transform：`{output.valid_mask.transform}`",
                f"- valid_mask 有效像元比例：`{output.valid_mask_ratio:.6f}`",
                f"- slope 最小值：`{_format_optional_float(output.slope_min)}`",
                f"- slope 最大值：`{_format_optional_float(output.slope_max)}`",
                f"- slope 均值：`{_format_optional_float(output.slope_mean)}`",
                f"- 是否存在异常值：`{output.has_abnormal_values}`",
                "",
            ]
        )

    lines.extend(
        [
            "## 处理结果",
            "",
            f"- 处理是否成功：`{result.success}`",
            "",
        ]
    )
    return "\n".join(lines)


def _format_optional_float(value: float | None) -> str:
    if value is None:
        return "无有效值"
    return f"{value:.6f}"
