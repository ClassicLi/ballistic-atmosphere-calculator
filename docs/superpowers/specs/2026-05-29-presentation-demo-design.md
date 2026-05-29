# Beamer PPT 汇报与现场演示 — 设计文档

**日期**: 2026-05-29
**状态**: 待审阅
**场景**: "用好大模型"挑战赛答辩

---

## 1. 概述

生成一套完整的 Beamer LaTeX 汇报 PPT 和现场演示材料，用于"用好大模型"挑战赛现场答辩。核心目标是展示利用大模型（Claude Code）解决复杂科研任务（弹道标准大气计算器）的**策略、流程和工具链整合能力**。

---

## 2. 交付物清单

| # | 交付物 | 路径 | 格式 |
|---|--------|------|------|
| 1 | Beamer PPT 源文件 | `presentation/beamer/main.tex` | LaTeX (xelatex 编译) |
| 2 | 编译后 PDF | `presentation/beamer/main.pdf` | PDF（Windows 侧编译） |
| 3 | CSV 示例输入 | `demo/examples/heights_sample.csv` | CSV |
| 4 | Excel 示例输入 | `demo/examples/heights_sample.xlsx` | Excel |
| 5 | TXT 示例输入 | `demo/examples/heights_sample.txt` | TXT |
| 6 | 混合格式输入 | `demo/examples/heights_varied.txt` | TXT |
| 7 | CSV 输出 | `demo/outputs/results.csv` | CSV |
| 8 | Excel 输出 | `demo/outputs/results.xlsx` | Excel |
| 9 | JSON 输出 | `demo/outputs/results.json` | JSON |
| 10 | TXT 输出 | `demo/outputs/results.txt` | TXT |
| 11 | 温度曲线图 | `demo/charts/temperature.png` | PNG |
| 12 | 多曲线叠加图 | `demo/charts/multi_curve.svg` | SVG |
| 13 | 综合报告 | `demo/charts/atmosphere_report.pdf` | PDF |
| 14 | 现场演示脚本 | `presentation/demo_script.md` | Markdown |
| 15 | Q&A 预案 | `presentation/qa_prep.md` | Markdown |

---

## 3. Beamer PPT 结构

### 3.1 技术参数

- **主题**: metropolis（现代扁平风，适合技术汇报）
- **编译**: `xelatex`（支持中文，需 Windows 侧编译）
- **字体**: 中文字体通过 `xeCJK` 宏包配置（SimHei / Microsoft YaHei）
- **个人信息**: 封面页使用 `\phantom{}` 占位，用户自行填充

### 3.2 幻灯片大纲（5部分，共约 28 页）

```
Part 1: 项目背景与目标（5页）
├── 封面（个人信息占位）
├── 目录
├── 问题背景：弹道大气参数计算需求
├── 1976 U.S. Standard Atmosphere 简介
└── 功能需求矩阵（输入/输出/可视化/导出）

Part 2: AI 工具链与方法论（9页）⭐
├── 大模型辅助编程范式概述
├── Claude Code 能力矩阵
├── Skills 技能体系架构图
├── 文件规划系统 (planning-with-files)
├── 六阶段人机协同流程图
├── 头脑风暴阶段：人机对话实录示例
├── 设计文档生成：从需求到架构
├── Subagent-Driven Development 编排架构
└── 每阶段 Prompt 策略总结表

Part 3: 开发过程实录（7页）
├── 12 任务执行概览表
├── TDD 实践：红→绿→重构循环
├── 核心引擎实现：大气模型→代码
├── 双重审查机制：Spec Review + Code Quality Review
├── 关键修正案例 1：CJK 字体集成
├── 关键修正案例 2：输入验证与扩展大气
└── Git 提交历史：8 次迭代演进

Part 4: 成果展示与精度验证（5页）
├── 软件功能截图展示
├── 输出参数列表与单位
├── 精度对比表 ⭐（与 1976 标准表对比，误差 < 0.35%）
├── 🎬 现场演示（按 demo_script.md 操作）
└── 导出文件展示

Part 5: 总结与展望（3页）
├── AI 协同效率量化分析
├── 经验教训与最佳实践
└── 谢谢 + Q&A
```

### 3.3 精度对比表（Part 4 核心页）

在 PPT 中嵌入以下对比表：

| 高度 (km) | T 计算值 (K) | T 标准值 (K) | 误差 (%) | P 误差 (%) | ρ 误差 (%) |
|:---------:|:------------:|:-----------:|:--------:|:----------:|:----------:|
| 0 | 288.15 | 288.15 | 0.000 | 0.000 | 0.000 |
| 5 | 255.68 | 255.68 | 0.002 | 0.001 | 0.004 |
| 10 | 223.25 | 223.25 | 0.001 | 0.000 | 0.003 |
| 15 | 216.65 | 216.65 | 0.000 | 0.001 | 0.023 |
| 20 | 216.65 | 216.65 | 0.000 | 0.000 | 0.011 |
| 30 | 226.51 | 226.51 | 0.000 | 0.321 | 0.055 |
| 50 | 270.65 | 270.65 | 0.000 | 0.000 | 0.303 |
| 80 | 198.64 | 198.64 | 0.001 | 0.003 | 0.044 |
| 86 | 186.87 | — | — | — | — |
| 100 | 220.26 | — | — | — | — |
| 120 | 342.21 | — | — | — | — |

> 注：86 km 以上无公开标准参考值，采用 1976 标准大气表格插值。

---

## 4. 演示示例文件设计

### 4.1 输入文件

#### `demo/examples/heights_sample.csv`
```csv
Height_m
0
5000
10000
15000
20000
30000
50000
80000
100000
120000
```

#### `demo/examples/heights_sample.xlsx`
- Sheet 1: 单列 "Height_m"，含表头，10 行数据（同 CSV）
- 使用 openpyxl 生成

#### `demo/examples/heights_sample.txt`
```
# 弹道高度数据 (米)
0
5000
10000
15000
20000
30000
50000
80000
100000
120000
```

#### `demo/examples/heights_varied.txt`
```
# 混合格式测试 — 支持多种输入方式
0, 5 km, 10000
15km
20000; 30000
50 km
80000,100000,120000
```

### 4.2 输出文件

使用程序批量计算后导出：
- `results.csv` — CSV 格式，8 列参数
- `results.xlsx` — Excel 格式，含格式化表头和自动列宽
- `results.json` — JSON 格式，结构化数组
- `results.txt` — 格式化文本，固定列宽对齐

### 4.3 图表文件

使用程序绘图后导出：
- `temperature.png` — 温度-高度曲线（PNG，150 DPI）
- `multi_curve.svg` — 多参数叠加图（SVG 矢量）
- `atmosphere_report.pdf` — 综合报告（PDF，含温度和压强两图）

---

## 5. 输入边界规范

| 参数 | 边界值 | 处理方式 |
|------|--------|----------|
| 高度下限 | 0 m (含) | 有效，返回海平面参数 |
| 负值 | < 0 m | `ValueError`: "高度必须 >= 0" |
| 高度上限（分析模型） | ≤ 85,852 m (位势) | 8层标准公式，精度最高 |
| 高度上限（表格插值） | 85,852–120,000 m | 表格线性插值，精度略降 |
| 高度上限（外推） | > 120,000 m | interp1d 外推，精度不可保证 |
| 小数值（≤ 200） | 自动识别为 km | `5` → 5000 m, `120` → 120000 m |
| km 后缀 | `5 km` / `5km` / `5KM` | 正则匹配，× 1000 |
| 分隔符 | 逗号 / 空格 / 换行 / 分号 | 全部替换为空格后统一解析 |
| NaN / Inf | — | `ValueError`: "高度包含无效值" |
| 非数字文本 | — | 跳过（正则提取数字） |

---

## 6. 现场演示脚本设计

`presentation/demo_script.md` 内容结构：

```
步骤 1: 启动软件 — python main.py
步骤 2: 手动输入演示（用户自行操作）
步骤 3: CSV 文件导入 — 加载 heights_sample.csv
步骤 4: 计算 & 查看结果表格
步骤 5: 图表切换 — 演示参数选择/对数坐标/多曲线叠加
步骤 6: 精度验证 — 对照 PPT 精度表，复核实测值 ⭐
步骤 7: 数据导出 — 依次导出 CSV/Excel/JSON/TXT
步骤 8: 图片导出 — 导出 PNG/SVG/PDF
步骤 9: 混合格式导入 — 加载 heights_varied.txt
```

**精度验证环节**（步骤 6）将在演示脚本中嵌入实时误差计算公式，确保评委看到实测值与标准值的一致性。

---

## 7. Q&A 预案设计

`presentation/qa_prep.md` 覆盖以下方向：

| 方向 | 示例问题 |
|------|----------|
| 智能应用深度 | "AI 在哪些关键决策上提供了实质性帮助而非简单代码生成？" |
| 工具链整合 | "为何选择多个 Skill 编排而非单一 Prompt？优势何在？" |
| 方法论复用 | "这套流程能否迁移到其他科研计算任务？" |
| 质量保证 | "如何确保 AI 生成代码的正确性？" |
| 人工价值 | "人在这个流程中的不可替代性体现在哪里？" |

---

*设计文档结束。待用户审阅后进入实现阶段。*
