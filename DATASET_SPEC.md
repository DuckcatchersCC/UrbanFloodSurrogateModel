# UrbanFloodSurrogateModel 数据集规范

## 1. 数据集目标

本数据集用于训练城市内涝 AI 代理模型。模型目标是根据降雨时间序列、DEM 栅格及未来可扩展的管网响应信息，预测多个未来时刻的城市淹没水深栅格序列。

输入：

- 降雨时间序列
- DEM 栅格
- 可选：DEM 派生地形因子
- 可选：管网响应信息，例如节点溢流、管道流量、检查井水位等

输出：

- 多时刻淹没水深栅格序列

典型数据生成流程：

```text
Rainfall
-> SWMM
-> Overflow / Drainage Response
-> LISFLOOD-FP or HEC-RAS 2D
-> Flood Depth Raster Sequence
```

## 2. 一个训练样本的结构

一个训练样本对应一个独立降雨事件，或一个降雨事件中的一个时间窗口。

推荐样本结构如下：

```text
sample/
├── static/
│   ├── dem.tif
│   ├── slope.tif
│   ├── aspect.tif
│   ├── flow_accumulation.tif
│   └── valid_mask.tif
├── rainfall/
│   └── rainfall.csv
├── drainage/
│   ├── node_overflow.csv
│   ├── node_water_level.csv
│   └── pipe_flow.csv
├── target/
│   ├── depth_000.tif
│   ├── depth_001.tif
│   ├── depth_002.tif
│   └── ...
└── metadata.json
```

逻辑张量形式：

```text
static_input:
  shape: [C_static, H, W]

rainfall_input:
  shape: [T_in, C_rain]

optional_drainage_input:
  shape: [T_in, C_drainage]
  或
  shape: [T_in, C_drainage, H, W]

target_depth_sequence:
  shape: [T_out, 1, H, W]
```

其中：

- `C_static` 表示静态栅格通道数，例如 DEM、坡度、坡向、汇流累积量等。
- `T_in` 表示输入降雨时间步数。
- `C_rain` 表示降雨特征数量。
- `T_out` 表示预测水深时间步数。
- `H, W` 表示栅格高度和宽度。
- `target_depth_sequence` 的单位统一为 `m`。

## 3. 数据目录结构

推荐数据目录如下：

```text
data/
├── raw/
│   ├── dem/
│   │   └── dem_1m_original.tif
│   ├── rainfall/
│   │   ├── event_0001.csv
│   │   ├── event_0002.csv
│   │   └── ...
│   ├── swmm/
│   │   ├── event_0001/
│   │   ├── event_0002/
│   │   └── ...
│   ├── hydraulic_model/
│   │   ├── lisflood_fp/
│   │   └── hecras_2d/
│   └── flood_depth/
│       ├── event_0001/
│       ├── event_0002/
│       └── ...
├── interim/
│   ├── dem/
│   ├── aligned_rasters/
│   ├── resampled_rainfall/
│   ├── drainage_features/
│   └── quality_control/
├── processed/
│   ├── train/
│   ├── val/
│   └── test/
└── metadata/
    ├── dataset_index.csv
    ├── event_metadata.csv
    ├── split.csv
    ├── raster_grid.json
    ├── rainfall_schema.json
    ├── normalization.json
    └── preprocessing_log.json
```

目录含义：

- `raw/`：原始数据，不进行覆盖修改。原始 1m x 1m DEM 必须永久保存在 `data/raw/dem/`。
- `interim/`：中间处理结果，例如 DEM 重采样、栅格对齐、质量检查结果。
- `processed/`：模型训练直接读取的数据。
- `metadata/`：全局元数据、事件索引、数据划分、栅格网格定义和预处理记录。

## 4. 元数据格式

### 4.1 全局数据索引：`dataset_index.csv`

每一行对应一个可训练样本。

```csv
sample_id,event_id,split,static_dir,rainfall_file,drainage_dir,target_dir,metadata_file
sample_000001,event_0001,train,data/processed/train/event_0001/static,data/processed/train/event_0001/rainfall/rainfall.csv,data/processed/train/event_0001/drainage,data/processed/train/event_0001/target,data/processed/train/event_0001/metadata.json
```

### 4.2 事件元数据：`event_metadata.csv`

```csv
event_id,start_time,end_time,duration_min,total_rainfall_mm,peak_intensity_mm_per_h,return_period_year,hydraulic_model,status
event_0001,2025-01-01 00:00:00,2025-01-01 06:00:00,360,82.5,45.2,20,LISFLOOD-FP,valid
```

### 4.3 样本级元数据：`metadata.json`

```json
{
  "sample_id": "sample_000001",
  "event_id": "event_0001",
  "split": "train",
  "input": {
    "rainfall_start": "2025-01-01 00:00:00",
    "rainfall_end": "2025-01-01 06:00:00",
    "rainfall_timestep_min": 10,
    "rainfall_steps": 36
  },
  "target": {
    "depth_start": "2025-01-01 00:10:00",
    "depth_end": "2025-01-01 06:00:00",
    "depth_timestep_min": 10,
    "depth_steps": 36,
    "unit": "m"
  },
  "raster": {
    "source_dem_resolution_m": 1.0,
    "training_resolution_m": 5.0,
    "crs": "EPSG:XXXX",
    "height": 512,
    "width": 512,
    "resolution_x": 5.0,
    "resolution_y": 5.0,
    "unit": "m",
    "nodata": -9999,
    "transform": [5.0, 0.0, 0.0, 0.0, -5.0, 0.0]
  },
  "static_features": [
    "dem",
    "slope",
    "valid_mask"
  ],
  "optional_features": {
    "drainage_response": false
  }
}
```

## 5. 降雨序列存储格式

推荐使用 CSV 作为基础格式，便于检查、生成和调试。

文件路径示例：

```text
data/processed/train/event_0001/rainfall/rainfall.csv
```

推荐格式：

```csv
time_step,timestamp,rainfall_mm,rainfall_intensity_mm_per_h,cumulative_rainfall_mm
0,2025-01-01 00:00:00,0.0,0.0,0.0
1,2025-01-01 00:10:00,2.5,15.0,2.5
2,2025-01-01 00:20:00,5.0,30.0,7.5
```

基本要求：

- 时间间隔必须固定。
- 不允许缺失时间步。
- 所有事件应统一时间分辨率。
- 降雨单位统一为 `mm` 或 `mm/h`，不得混用。
- 若原始降雨间隔不同，应统一插值或聚合到标准时间步。

## 6. 淹没栅格存储格式

推荐使用 GeoTIFF 存储每个时刻的水深栅格。

文件路径示例：

```text
data/processed/train/event_0001/target/
├── depth_000.tif
├── depth_001.tif
├── depth_002.tif
└── ...
```

每个 GeoTIFF 文件要求：

- 单波段 raster。
- 像元值表示水深。
- 单位为 `m`。
- 坐标系与当前选定训练分辨率的 DEM 基准网格一致。
- 分辨率与当前选定训练分辨率一致。
- 栅格范围与当前选定训练分辨率一致。
- nodata 值统一为 `-9999`。
- 非淹没区域水深为 `0.0`。
- 无效区域使用 nodata，不得用 `0.0` 表示。

如果数据量较大，可在后续阶段支持 `Zarr`、`NetCDF` 或 `HDF5`，但第一阶段建议优先使用 GeoTIFF 序列。

## 7. 时间分辨率设计

推荐统一时间分辨率：

```text
10 min
```

建议配置：

```text
rainfall_timestep = 10 min
flood_depth_timestep = 10 min
input_length = 36
output_length = 36
```

即输入 6 小时降雨序列，预测 6 小时水深序列。

时间对齐规则：

```text
rainfall[t] -> depth[t + 1]
```

推荐避免使用同一时间步的降雨直接预测同一时间步的水深，因为水动力响应通常存在滞后。

## 8. 空间分辨率设计

原始 DEM 分辨率为：

```text
1 m x 1 m
```

原始 DEM 必须永久保存在：

```text
data/raw/dem/
```

原始 DEM 不允许覆盖、重写或直接作为中间处理文件反复修改。所有重采样、裁剪、对齐和派生地形因子都应写入 `data/interim/dem/` 或 `data/processed/`。

推荐训练分辨率策略：

| 分辨率 | 用途 | 说明 |
|---|---|---|
| 1 m | 高精度局部实验 | 数据量大，建议使用局部 patch 训练 |
| 5 m | 正式实验推荐 | 在精度和训练成本之间取得平衡 |
| 10 m | 第一阶段 baseline | 用于快速跑通数据、训练和评估流程 |

第一阶段 baseline 可使用 10m 重采样版本快速验证完整流程。正式对比实验推荐使用 5m 重采样版本。若直接使用 1m 分辨率，不建议整幅图训练，建议采用局部 patch 训练，例如：

```text
256 x 256
512 x 512
```

所有参与训练的空间数据都必须与当前选定训练分辨率对齐，包括：

- 水深栅格
- DEM 重采样版本
- `valid_mask.tif`
- `slope.tif`
- 其他 DEM 派生地形因子
- 由 SWMM 节点、管段、子汇水区等信息栅格化得到的管网特征

所有栅格必须满足：

- 相同 CRS。
- 相同空间范围。
- 相同分辨率。
- 相同 height 和 width。
- 相同 affine transform。
- 相同 nodata 规则。

`slope.tif` 必须由 DEM 派生计算得到，不从 SWMM `.inp` 文件读取。`.inp` 文件中的子汇水区坡度如果存在，只能作为补充属性或管网/汇水区特征，不能替代 DEM 派生坡度。

## 9. 训练集 / 验证集 / 测试集划分策略

推荐按降雨事件划分，而不是按时间窗口随机划分。

推荐比例：

```text
train: 70%
val:   15%
test:  15%
```

划分单位：

```text
event_id
```

推荐先按 `event_id` 划分，再从每个事件中生成样本窗口。测试集应覆盖小雨、中雨、暴雨、极端暴雨、短历时强降雨、长历时持续降雨、单峰降雨和多峰降雨。

建议在 `split.csv` 中记录划分结果：

```csv
event_id,split,rainfall_class,total_rainfall_mm,peak_intensity_mm_per_h
event_0001,train,heavy,82.5,45.2
event_0002,val,moderate,38.0,22.5
event_0003,test,extreme,156.0,82.0
```

## 10. 数据预处理流程

完整预处理流程如下：

```text
1. 原始数据检查
2. 原始 1m DEM 归档
3. 建立 DEM 空间基准网格
4. 按实验需要生成 10m、5m 或 1m 训练网格
5. 从 DEM 派生 valid_mask.tif
6. 从 DEM 派生 slope.tif
7. 水深栅格空间对齐到当前训练网格
8. 管网、子汇水区、不透水率、糙率、节点、管段等信息栅格化并对齐到当前训练网格
9. 降雨时间序列标准化
10. 构建事件级样本
11. 构建滑动窗口样本
12. 生成 train / val / test 划分
13. 写出 processed 数据
14. 生成 metadata 和质量检查报告
```

### 10.1 原始数据检查

检查内容：

- 原始 1m DEM 是否存在于 `data/raw/dem/`。
- 原始 DEM 是否被保留且未覆盖。
- DEM 坐标系是否明确。
- DEM 是否存在 nodata。
- 降雨序列是否有缺失时间步。
- 水深栅格数量是否与时间步一致。
- 水深栅格是否存在异常负值。
- 所有水深栅格是否具有相同 shape。
- 所有水深栅格是否与当前选定训练网格对齐。

### 10.2 DEM 预处理

处理内容：

- 永久保留 `data/raw/dem/` 中的原始 1m DEM。
- 根据实验设置，从原始 DEM 生成 10m、5m 或 1m 训练版本。
- 重投影到统一 CRS。
- 裁剪到研究区范围。
- 重采样到当前训练分辨率。
- 填补或标记 nodata。
- 生成有效区域 `valid_mask.tif`。
- 由 DEM 计算 `slope.tif`。
- 根据需要扩展计算其他地形因子。

`slope.tif` 的来源必须是 DEM，不是 SWMM `.inp` 文件。SWMM `.inp` 主要用于提供管网、子汇水区、不透水率、糙率、节点、管段等信息。

### 10.3 降雨预处理

处理内容：

- 统一时间间隔。
- 补齐缺失时间步。
- 单位转换。
- 计算累计降雨。
- 计算峰值强度。
- 标记降雨事件类型。
- 与水深输出时间轴对齐。

### 10.4 水深栅格预处理

处理内容：

- 重投影到当前 DEM 基准网格坐标系。
- 重采样到当前训练分辨率。
- 裁剪到当前 DEM 基准网格范围。
- 负值修正为 0 或 nodata。
- 非淹没区域设为 0。
- 无效区域设为 nodata。
- 按时间步重命名为 `depth_000.tif` 格式。

### 10.5 管网和 SWMM 信息预处理

SWMM `.inp` 文件主要用于提供以下信息：

- 管网拓扑
- 子汇水区边界
- 不透水率
- 糙率
- 节点位置
- 管段位置
- 节点、管段、子汇水区属性

这些信息可以在后续阶段转换为表格特征或栅格特征。若转换为栅格特征，必须与当前选定训练分辨率完全对齐。

`.inp` 中若存在子汇水区坡度，只能作为补充属性使用，不能替代 `slope.tif`。

### 10.6 归一化策略

建议保存归一化参数，只使用训练集统计量。

归一化参数保存到：

```text
data/metadata/normalization.json
```

示例：

```json
{
  "dem": {
    "method": "z_score",
    "mean": 12.35,
    "std": 4.82
  },
  "slope_degree": {
    "method": "min_max",
    "min": 0.0,
    "max": 90.0
  },
  "rainfall_mm": {
    "method": "max",
    "max": 180.0
  },
  "depth_m": {
    "method": "max",
    "max": 3.5
  }
}
```

## 11. 兼容 CNN-LSTM、ConvLSTM 和 Transformer

### 11.1 CNN-LSTM

CNN-LSTM 通常需要：

```text
static raster input:
  [C_static, H, W]

rainfall sequence input:
  [T_in, C_rain]

target:
  [T_out, 1, H, W]
```

适配方式：

- CNN 编码 DEM、slope 和其他地形因子。
- LSTM 编码降雨序列。
- 融合空间特征和时间特征。
- 解码为多时刻水深栅格。

### 11.2 ConvLSTM

ConvLSTM 通常需要栅格化的时间序列输入：

```text
input:
  [T_in, C, H, W]

target:
  [T_out, 1, H, W]
```

适配方式：

- 将 DEM、slope、valid_mask 等静态栅格复制到每个时间步。
- 将降雨强度广播为全域栅格。
- 如果有空间分布降雨，可直接作为 rainfall raster sequence。
- 如果有管网溢流点，可转换为空间栅格通道。

### 11.3 Transformer

Transformer 可支持多种输入形式：

```text
rainfall input:
  [T_in, C_rain]

static raster embedding:
  [N_patches, D]

target:
  [T_out, 1, H, W]
```

若采用时空 Transformer，可将训练栅格切分为 patch：

```text
input:
  [T_in, N_patches, D]

target:
  [T_out, N_patches, D_out]
```

为了兼容 Transformer，本数据规范要求保留：

- 明确的时间戳。
- 固定时间步长。
- 固定 raster grid。
- 完整 CRS 和 affine transform。
- 可转换为 patch 的规则栅格数据。
- 事件级 metadata。

## 12. 推荐的第一阶段默认设置

```text
source_dem_resolution = 1 m
baseline_training_resolution = 10 m
formal_training_resolution = 5 m
rainfall_timestep_min = 10
depth_timestep_min = 10
input_length = 36
output_length = 36
target_unit = m
rainfall_unit = mm
nodata = -9999
split_strategy = event_level_stratified
```

第一阶段建议优先完成：

```text
1. 原始 1m DEM 归档
2. 10m DEM baseline 版本生成
3. valid_mask.tif 生成
4. slope.tif 生成
5. 水深栅格与 DEM 基准网格对齐
6. 降雨序列标准化
7. event_id 级别数据划分
8. dataset_index.csv
9. metadata.json
```

## 13. 数据质量控制要求

每个事件必须通过以下检查后才能进入 `processed/`：

```text
Raw 1m DEM preserved: true
Training DEM exists: true
Valid mask exists: true
Slope derived from DEM: true
Rainfall sequence complete: true
Flood depth sequence complete: true
Raster CRS consistent: true
Raster transform consistent: true
Raster shape consistent: true
No invalid negative depth: true
Metadata complete: true
```

质量检查结果保存到：

```text
data/interim/quality_control/
```

建议输出：

```text
quality_report.csv
```

## 14. 文件命名规范

事件编号：

```text
event_0001
event_0002
event_0003
```

水深栅格：

```text
depth_000.tif
depth_001.tif
depth_002.tif
```

静态栅格：

```text
dem.tif
slope.tif
valid_mask.tif
aspect.tif
flow_accumulation.tif
```

降雨文件：

```text
rainfall.csv
```

样本元数据：

```text
metadata.json
```

## 15. 不进入 Git 的数据

以下内容不应提交到 Git：

```text
data/raw/
data/interim/
data/processed/
outputs/
experiments/runs/
*.tif
*.h5
*.zarr
*.nc
*.pt
*.pth
*.ckpt
```

建议只提交代码、配置、文档和少量示例 metadata。真实大体量数据应通过外部存储、数据服务器或 DVC 管理。

## 16. 总结

本数据规范的核心原则是：

```text
原始 1m DEM 永久保留
DEM 作为空间基准网格
slope 由 DEM 派生
SWMM .inp 提供管网和汇水区属性
事件级组织
统一时间分辨率
统一空间网格
明确元数据
保留 GeoTIFF 空间信息
支持多模型输入格式转换
```

该设计可以支持：

- CNN-LSTM baseline
- ConvLSTM baseline
- U-Net baseline
- 未来 Transformer 或 proposed model
- 后续加入 SWMM 管网响应信息
- 后续扩展到不同城市、不同降雨情景和不同二维水动力模型
