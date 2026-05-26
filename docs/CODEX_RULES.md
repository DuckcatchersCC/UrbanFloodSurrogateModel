# Codex 项目规则

## 文件编码

所有中文 Markdown 文件必须使用 UTF-8 with BOM 保存，以兼容 Windows PowerShell 的默认中文显示行为。

所有 Python 源码文件必须使用 UTF-8 保存。

在 Windows PowerShell 中读取中文 Markdown 文件时，建议显式指定 UTF-8 编码：

```powershell
Get-Content -Raw -Encoding UTF8 文件路径
```

示例：

```powershell
Get-Content -Raw -Encoding UTF8 docs\DEM_PREPROCESSING.md
```

## 开发范围

当前阶段聚焦数据规范、DEM 预处理设计和地理空间数据准备。

在明确进入模型阶段之前，不实现 CNN-LSTM、ConvLSTM、Transformer 或任何训练脚本。
