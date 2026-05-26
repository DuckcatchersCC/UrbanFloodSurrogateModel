# DEM CRS 安全补写报告

## 1. 操作说明

本次操作创建了一个新的 DEM 文件，并只在新文件中写入 CRS = EPSG:3857。

未执行以下操作：

- 未修改 `data/raw/dem/dem_original.tif`；
- 未覆盖原始 DEM；
- 未执行 reproject；
- 未改变像元值；
- 未改变 transform；
- 未改变 bounds；
- 未改变 resolution；
- 未 rasterize 管网；
- 未写模型训练代码。

## 2. 文件路径

- 原始 DEM：`data/raw/dem/dem_original.tif`
- 新 DEM：`data/raw/dem/dem_original_epsg3857.tif`

## 3. CRS 补写依据

EPSG:3857 是基于 `swmm.inp` 节点坐标在 EPSG:4326 或 EPSG:4490 假设下临时转换到 EPSG:3857 后，50 个节点全部落入 DEM bounds 的工作 CRS 假设。

该判断仍应结合数据来源说明、QGIS 叠加检查、控制点或其他带 CRS 的参考图层进行人工确认。

## 4. 原始 DEM 信息

| 项目 | 值 |
|---|---|
| crs | `缺失` |
| bounds | `(13372553.0, 3616094.1, 13372945.69169936, 3616363.5205989)` |
| transform | `(0.99921552, 0.0, 13372553.0, 0.0, -0.99785407, 3616363.5205989)` |
| resolution | `(0.99921552, 0.99785407)` |
| height | `270` |
| width | `393` |
| nodata | `-9999.0` |

## 5. 新 DEM 信息

| 项目 | 值 |
|---|---|
| crs | `EPSG:3857` |
| bounds | `(13372553.0, 3616094.1, 13372945.69169936, 3616363.5205989)` |
| transform | `(0.99921552, 0.0, 13372553.0, 0.0, -0.99785407, 3616363.5205989)` |
| resolution | `(0.99921552, 0.99785407)` |
| height | `270` |
| width | `393` |
| nodata | `-9999.0` |

## 6. 一致性检查

| 检查项 | 结果 |
|---|---|
| 像元值是否一致 | `True` |
| transform 是否一致 | `True` |
| bounds 是否一致 | `True` |
| resolution 是否一致 | `True` |
| height、width 是否一致 | `True` |
| nodata 是否一致 | `True` |
| 新文件 CRS 是否为 EPSG:3857 | `True` |

## 7. 结论

已生成新的 CRS 补写 DEM 文件：

```text
data/raw/dem/dem_original_epsg3857.tif
```

该文件仅补写 CRS 为 EPSG:3857，没有改变 DEM 像元值和空间网格参数。

EPSG:3857 仍是当前工作 CRS 假设，后续仍建议结合数据来源或 QGIS 叠加进行人工确认。
