# DEM 预处理报告

- 原始 DEM 路径：`data\raw\dem\dem_original_epsg3857.tif`
- 原始 DEM CRS：`EPSG:3857`
- 原始 DEM 分辨率：`(0.99921552, 0.99785407)`
- 原始 DEM 范围 bounds：`(13372553.0, 3616094.1, 13372945.69169936, 3616363.5205989)`
- 原始 DEM height、width：`270, 393`
- 原始 DEM transform：`(0.99921552, 0.0, 13372553.0, 0.0, -0.99785407, 3616363.5205989)`
- nodata 值：`-9999.0`

## 警告

- 无

## 各分辨率输出

### resolution_1m

- dem.tif：`data\interim\aligned_rasters\resolution_1m\dem.tif`
- slope.tif：`data\interim\aligned_rasters\resolution_1m\slope.tif`
- valid_mask.tif：`data\interim\aligned_rasters\resolution_1m\valid_mask.tif`
- dem shape：`(270, 393)`
- dem resolution：`(1.0, 1.0)`
- dem CRS：`EPSG:3857`
- dem transform：`(1.0, 0.0, 13372553.0, 0.0, -1.0, 3616363.5205989)`
- slope shape：`(270, 393)`
- slope resolution：`(1.0, 1.0)`
- slope CRS：`EPSG:3857`
- slope transform：`(1.0, 0.0, 13372553.0, 0.0, -1.0, 3616363.5205989)`
- valid_mask shape：`(270, 393)`
- valid_mask resolution：`(1.0, 1.0)`
- valid_mask CRS：`EPSG:3857`
- valid_mask transform：`(1.0, 0.0, 13372553.0, 0.0, -1.0, 3616363.5205989)`
- valid_mask 有效像元比例：`0.700490`
- slope 最小值：`0.000000`
- slope 最大值：`85.225296`
- slope 均值：`6.237169`
- 是否存在异常值：`False`

### resolution_5m

- dem.tif：`data\interim\aligned_rasters\resolution_5m\dem.tif`
- slope.tif：`data\interim\aligned_rasters\resolution_5m\slope.tif`
- valid_mask.tif：`data\interim\aligned_rasters\resolution_5m\valid_mask.tif`
- dem shape：`(54, 79)`
- dem resolution：`(5.0, 5.0)`
- dem CRS：`EPSG:3857`
- dem transform：`(5.0, 0.0, 13372553.0, 0.0, -5.0, 3616363.5205989)`
- slope shape：`(54, 79)`
- slope resolution：`(5.0, 5.0)`
- slope CRS：`EPSG:3857`
- slope transform：`(5.0, 0.0, 13372553.0, 0.0, -5.0, 3616363.5205989)`
- valid_mask shape：`(54, 79)`
- valid_mask resolution：`(5.0, 5.0)`
- valid_mask CRS：`EPSG:3857`
- valid_mask transform：`(5.0, 0.0, 13372553.0, 0.0, -5.0, 3616363.5205989)`
- valid_mask 有效像元比例：`0.748711`
- slope 最小值：`0.000000`
- slope 最大值：`65.768257`
- slope 均值：`10.607582`
- 是否存在异常值：`False`

### resolution_10m

- dem.tif：`data\interim\aligned_rasters\resolution_10m\dem.tif`
- slope.tif：`data\interim\aligned_rasters\resolution_10m\slope.tif`
- valid_mask.tif：`data\interim\aligned_rasters\resolution_10m\valid_mask.tif`
- dem shape：`(27, 40)`
- dem resolution：`(10.0, 10.0)`
- dem CRS：`EPSG:3857`
- dem transform：`(10.0, 0.0, 13372553.0, 0.0, -10.0, 3616363.5205989)`
- slope shape：`(27, 40)`
- slope resolution：`(10.0, 10.0)`
- slope CRS：`EPSG:3857`
- slope transform：`(10.0, 0.0, 13372553.0, 0.0, -10.0, 3616363.5205989)`
- valid_mask shape：`(27, 40)`
- valid_mask resolution：`(10.0, 10.0)`
- valid_mask CRS：`EPSG:3857`
- valid_mask transform：`(10.0, 0.0, 13372553.0, 0.0, -10.0, 3616363.5205989)`
- valid_mask 有效像元比例：`0.801852`
- slope 最小值：`0.000000`
- slope 最大值：`47.142113`
- slope 均值：`10.029509`
- 是否存在异常值：`False`

## 处理结果

- 处理是否成功：`True`
