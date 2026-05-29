# 弹道标准大气计算器

基于 **1976 美国标准大气模型**（NOAA/NASA/USAF）的桌面计算工具。

## 功能

- 📥 **批量弹道高度输入** — 手动输入 / CSV/Excel/TXT 文件导入
- 📊 **6 项大气参数输出** — 温度(K)、压强(Pa)、密度(kg/m³)、音速(m/s)、粘性系数(kg/(m·s))、每米每马赫数雷诺数(1/m)
- 📈 **交互式可视化** — 参数切换、对数/线性坐标、多曲线叠加
- 📤 **数据导出** — CSV / Excel (.xlsx) / JSON / TXT
- 🖼️ **图片导出** — PNG / JPG / SVG / PDF（可调 DPI）
- 🌡️ **覆盖 0–120+ km** — 包含对流层至热层的完整大气剖面

## 安装

```bash
pip install -r requirements.txt
```

## 运行

```bash
python main.py
```

## 使用说明

1. 在左侧输入面板中直接输入高度值（每行一个，支持米或千米 `5 km` 格式）
2. 或点击「📂 导入文件」从 CSV/Excel/TXT 导入高度数据
3. 点击「▶ 计算大气参数」
4. 在右侧表格中查看详细参数
5. 在下方面板中可视化查看参数随高度变化曲线
6. 点击「导出...」保存数据或图表

## 项目结构

```
AI_for/
├── main.py                    # 应用入口
├── requirements.txt           # 依赖清单
├── resources/
│   └── atmosphere_1976.json   # 大气分层参数配置
├── src/
│   ├── atmosphere.py          # 核心：1976标准大气模型计算引擎
│   ├── viscosity.py           # Sutherland粘性系数
│   ├── reynolds.py            # 雷诺数计算
│   ├── export/
│   │   ├── data_export.py     # 数据导出 (CSV/Excel/JSON/TXT)
│   │   └── image_export.py    # 图片导出 (PNG/JPG/SVG/PDF)
│   └── gui/
│       ├── main_window.py     # 主窗口（三面板布局）
│       ├── input_panel.py     # 左侧输入面板
│       ├── result_table.py    # 右上结果表格
│       ├── plot_panel.py      # 右下可视化图表面板
│       └── export_dialog.py   # 导出设置对话框
└── tests/
    ├── test_atmosphere.py
    ├── test_viscosity.py
    └── test_reynolds.py
```

## 运行测试

```bash
PYTHONPATH=. python3 -m pytest tests/ -v
```

## 技术栈

- **语言**: Python 3.10+
- **GUI**: PyQt6
- **科学计算**: NumPy, SciPy
- **可视化**: Matplotlib
- **导出**: openpyxl, Pandas
- **打包**: PyInstaller

## 参考

- 1976 U.S. Standard Atmosphere (NOAA/NASA/USAF)
- https://aerospaceweb.org/design/scripts/atmosphere/
