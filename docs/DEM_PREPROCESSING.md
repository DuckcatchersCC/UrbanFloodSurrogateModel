# DEM 预处理设计说明

## 1. 原始 DEM 保存规范

项目提供的原始 DEM 分辨率为：

```text
1 m x 1 m
```

原始 DEM 必须永久保存在：

```text
data/raw/dem/
```

推荐命名：

```text
data/raw/dem/dem_1m_original.tif
```

原始 DEM 是项目最重要的空间基准数据之一，不允许覆盖、重写或直接作为预处理输出文件。任何裁剪、重投影、重采样、平滑、填洼或派生地形因子计算，都必须写入 `data/interim/` 或 `data/processed/`。

## 2. DEM 作为空间基准网格的原则

DEM 用于定义模型训练所需的空间基准网格，包括：

- CRS
- 空间范围
- 分辨率
- height 和 width
- affine transform
- nodata 规则
- 有效计算区域

所有参与训练或评估的空间数据都必须对齐到当前选定 DEM 训练网格，包括：

- 淹没水深栅格
- `valid_mask.tif`
- `slope.tif`
- 其他 DEM 派生地形因子
- 由 SWMM 节点、管段、子汇水区等信息栅格化得到的管网特征

SWMM `.inp` 文件不作为 DEM 坡度来源。`.inp` 主要用于提供管网、子汇水区、不透水率、糙率、节点、管段等信息。

## 3. 从 DEM 派生 `valid_mask.tif`

`valid_mask.tif` 用于标识模型训练、损失计算和评估中有效的空间区域。

推荐取值：

```text
1 = 有效区域
0 = 无效区域
```

无效区域通常包括：

- DEM nodata 区域
- 研究区范围外区域
- 不参与建模的裁剪区域
- 明确不需要计算损失的边界填充值区域

`valid_mask.tif` 必须与当前训练 DEM 版本完全对齐，具有相同 CRS、分辨率、范围、shape 和 affine transform。

## 4. 从 DEM 派生 `slope.tif`

`slope.tif` 必须由 DEM 计算得到，不从 SWMM `.inp` 文件读取。

推荐流程：

```text
原始 1m DEM
-> 选择训练分辨率
-> 重投影 / 裁剪 / 重采样
-> 生成训练 DEM
-> 由训练 DEM 计算 slope.tif
```

这样可以保证 `slope.tif` 与训练 DEM、水深栅格和其他地形因子处于同一空间网格。

如果 `.inp` 中存在子汇水区坡度，该字段只能作为子汇水区补充属性，不能替代 DEM 派生坡度。原因是 `.inp` 中的坡度通常是汇水区尺度或工程概化尺度属性，而 `slope.tif` 是逐像元地形坡度。

## 5. slope 的计算含义和单位

`slope.tif` 表示 DEM 表面在每个像元位置的局部坡度。

推荐单位：

```text
degree
```

取值范围通常为：

```text
0 至 90
```

含义：

- `0 degree` 表示完全平坦。
- 数值越大表示地形越陡。

也可以在后续实验中保存百分比坡度：

```text
percent rise
```

但第一阶段建议优先使用 `degree`，并在 metadata 中明确记录：

```json
{
  "slope": {
    "unit": "degree",
    "source": "derived_from_dem",
    "dem_resolution_m": 5.0
  }
}
```

## 6. 1m、5m、10m 三种分辨率版本的用途

| 分辨率 | 用途 | 说明 |
|---|---|---|
| 1m | 原始数据和高精度局部实验 | 必须永久保留；若训练，建议使用 patch |
| 5m | 正式实验推荐版本 | 精度和计算成本较平衡 |
| 10m | 第一阶段 baseline 版本 | 用于快速跑通数据、训练、评估全流程 |

### 1m 版本

1m DEM 保留最完整地形细节，但整幅图训练通常显存和 IO 成本较高。若使用 1m 分辨率，建议采用局部 patch 训练：

```text
256 x 256
512 x 512
```

### 5m 版本

5m 版本建议作为正式实验默认空间分辨率。它能保留较多地形信息，同时降低栅格序列训练成本。

### 10m 版本

10m 版本建议作为第一阶段 baseline，用于快速验证：

- 数据读取是否正确
- 栅格对齐是否正确
- 降雨和水深时间轴是否正确
- 模型输入输出 shape 是否正确
- 评估指标是否可运行

## 7. DEM 重采样原则

DEM 重采样应遵循以下原则：

- 原始 DEM 不覆盖。
- 所有重采样结果单独输出。
- 重采样后的 DEM 是当前训练分辨率的空间基准。
- 水深栅格、管网栅格和地形因子都必须对齐到同一个训练网格。
- 不同实验分辨率之间的结果应分目录保存，避免混用。

推荐重采样方法：

| 数据类型 | 推荐方法 |
|---|---|
| DEM 高程 | bilinear 或 cubic |
| valid mask | nearest |
| 分类栅格 | nearest |
| 连续管网密度或属性栅格 | bilinear |
| 水深栅格 | bilinear，必要时结合阈值检查 |

如果水深栅格用于严格面积统计，应谨慎评估重采样对淹没范围和体积的影响。

## 8. 输出目录设计

推荐 DEM 预处理输出目录：

```text
data/
├── raw/
│   └── dem/
│       └── dem_1m_original.tif
├── interim/
│   └── dem/
│       ├── 1m/
│       │   ├── dem.tif
│       │   ├── valid_mask.tif
│       │   └── slope.tif
│       ├── 5m/
│       │   ├── dem.tif
│       │   ├── valid_mask.tif
│       │   └── slope.tif
│       └── 10m/
│           ├── dem.tif
│           ├── valid_mask.tif
│           └── slope.tif
└── metadata/
    ├── raster_grid_1m.json
    ├── raster_grid_5m.json
    └── raster_grid_10m.json
```

当某个分辨率被选定为训练分辨率时，对应 DEM、mask 和 slope 可复制或链接到样本目录：

```text
data/processed/train/event_0001/static/
├── dem.tif
├── valid_mask.tif
└── slope.tif
```

## 9. DEM 预处理质量检查项

DEM 预处理完成后，应检查以下项目：

```text
Raw DEM preserved: true
Raw DEM resolution is 1m x 1m: true
Output DEM CRS valid: true
Output DEM resolution correct: true
Output DEM transform valid: true
Output DEM shape consistent: true
valid_mask exists: true
valid_mask aligned with DEM: true
slope exists: true
slope derived from DEM: true
slope unit is degree: true
slope aligned with DEM: true
No unexpected nodata inside valid area: true
```

建议输出质量检查表：

```text
data/interim/quality_control/dem_quality_report.csv
```

示例：

```csv
resolution_m,dem_exists,mask_exists,slope_exists,crs_valid,shape_match,transform_match,slope_unit,passed,notes
10,true,true,true,true,true,true,degree,true,
5,true,true,true,true,true,true,degree,true,
1,true,true,true,true,true,true,degree,true,
```

## 10. 后续地形因子扩展

第一阶段建议最小静态输入为：

```text
dem.tif
slope.tif
valid_mask.tif
```

后续可以从 DEM 扩展更多地形因子：

- `aspect.tif`
- `curvature.tif`
- `flow_direction.tif`
- `flow_accumulation.tif`
- `topographic_index.tif`
- `depression_depth.tif`
- `relative_elevation.tif`

### `flow_accumulation`

`flow_accumulation.tif` 表示上游汇流累积程度，可用于帮助模型识别易汇水区域。该因子通常依赖 DEM 填洼、流向计算和汇流累积计算。

推荐后续流程：

```text
DEM
-> sink filling
-> flow direction
-> flow accumulation
```

### `depression_depth`

`depression_depth.tif` 表示局部洼地深度，可用于识别容易积水的低洼区域。

推荐后续流程：

```text
DEM
-> hydrologically corrected DEM
-> depression identification
-> depression depth raster
```

### 扩展原则

新增地形因子必须满足：

- 来源清晰。
- 单位明确。
- 与当前训练 DEM 网格完全对齐。
- 写入 metadata。
- 归一化参数只从训练集统计。
- 在实验配置中显式声明是否使用。
