# PPT汇报与演示材料 — 实现计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 生成 Beamer PPT（含精度对比）、演示示例文件（4种输入+4种输出+3张图表）、现场演示脚本和Q&A预案。

**Architecture:** 5个独立任务——示例文件生成 → 输出/图表生成 → Beamer LaTeX编写 → 演示脚本 → Q&A预案，全部为文件创建任务。

**Tech Stack:** Python (openpyxl/csv/json for demo files), LaTeX/Beamer (metropolis主题, xelatex编译), Markdown

---

## 文件结构

```
AI_for/
├── presentation/
│   ├── beamer/
│   │   └── main.tex              # Beamer PPT 源文件
│   ├── demo_script.md            # 现场演示操作脚本
│   └── qa_prep.md                # 评委 Q&A 预案
└── demo/
    ├── examples/
    │   ├── heights_sample.csv     # CSV 格式输入示例
    │   ├── heights_sample.xlsx    # Excel 格式输入示例
    │   ├── heights_sample.txt     # TXT 格式输入示例（含注释）
    │   └── heights_varied.txt     # 混合格式输入示例
    ├── outputs/
    │   ├── results.csv            # 数据导出 CSV
    │   ├── results.xlsx           # 数据导出 Excel
    │   ├── results.json           # 数据导出 JSON
    │   └── results.txt            # 数据导出 TXT
    └── charts/
        ├── temperature.png        # 温度曲线 (PNG)
        ├── multi_curve.svg        # 多曲线叠加 (SVG)
        └── atmosphere_report.pdf  # 综合报告 (PDF)
```

---

### Task 1: 创建演示示例输入文件

**Files:**
- Create: `demo/examples/heights_sample.csv`
- Create: `demo/examples/heights_sample.xlsx`
- Create: `demo/examples/heights_sample.txt`
- Create: `demo/examples/heights_varied.txt`

- [ ] **Step 1: Create CSV example `demo/examples/heights_sample.csv`**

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

- [ ] **Step 2: Create Excel example `demo/examples/heights_sample.xlsx`**

Run: `python3 << 'EOF'
import openpyxl
wb = openpyxl.Workbook()
ws = wb.active
ws.title = "Heights"
ws.cell(1, 1, "Height_m")
ws.cell(1, 1).font = openpyxl.styles.Font(bold=True)
heights = [0, 5000, 10000, 15000, 20000, 30000, 50000, 80000, 100000, 120000]
for i, h in enumerate(heights, 2):
    ws.cell(i, 1, h)
ws.column_dimensions['A'].width = 15
wb.save("demo/examples/heights_sample.xlsx")
print("OK")
EOF`

- [ ] **Step 3: Create TXT example `demo/examples/heights_sample.txt`**

```
# 弹道高度数据（单位：米）
# 每行一个高度值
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

- [ ] **Step 4: Create mixed-format example `demo/examples/heights_varied.txt`**

```
# 混合格式测试 — 展示多种输入方式
# 支持：纯数字(米)、km后缀、逗号分隔、分号分隔、换行分隔
0, 5 km, 10000
15km
20000; 30000
50 km
80000,100000,120000
```

- [ ] **Step 5: Verify files**

Run: `ls -la demo/examples/`
Expected: 4 files with reasonable sizes

- [ ] **Step 6: Commit**

---

### Task 2: 生成演示输出文件和图表

**Files:**
- Create: `demo/outputs/results.csv`
- Create: `demo/outputs/results.xlsx`
- Create: `demo/outputs/results.json`
- Create: `demo/outputs/results.txt`
- Create: `demo/charts/temperature.png`
- Create: `demo/charts/multi_curve.svg`
- Create: `demo/charts/atmosphere_report.pdf`

- [ ] **Step 1: Generate all outputs and charts in one script**

Run: `cd /home/nvkfnvk/fortran_code/AI_for && PYTHONPATH=src python3 << 'PYEOF'
import os, sys, numpy as np
sys.path.insert(0, "src")
from atmosphere import Atmosphere
from export.data_export import export_data
from export.image_export import export_figure
import matplotlib
matplotlib.use("Agg")
from matplotlib.figure import Figure

# Register font
import matplotlib.font_manager as fm
font_path = "resources/fonts/SimHei.ttf"
if os.path.isfile(font_path):
    fm.fontManager.addfont(font_path)
    prop = fm.FontProperties(fname=font_path)
    matplotlib.rcParams["font.family"] = "sans-serif"
    matplotlib.rcParams["font.sans-serif"] = [prop.get_name(), "DejaVu Sans"]

# Compute altitudes
atm = Atmosphere()
heights = [0, 5000, 10000, 15000, 20000, 30000, 50000, 80000, 100000, 120000]
results = atm.compute(np.array(heights))

# Export data in all 4 formats
for fmt in ["csv", "xlsx", "json", "txt"]:
    path = f"demo/outputs/results.{fmt}"
    export_data(results, path, fmt=fmt)
    print(f"  ✅ {path} ({os.path.getsize(path)} bytes)")

# Generate temperature chart (PNG)
fig = Figure(figsize=(10, 6), dpi=150)
fig.set_facecolor("#ffffff")
ax = fig.add_subplot(111)
h_km = [r["z_geom_m"]/1000 for r in results]
T = [r["T_K"] for r in results]
ax.plot(h_km, T, 'o-', color="#ef4444", linewidth=2, markersize=6)
ax.fill_between(h_km, T, alpha=0.1, color="#ef4444")
ax.set_xlabel("Altitude (km)", fontsize=12)
ax.set_ylabel("Temperature (K)", fontsize=12)
ax.set_title("1976 U.S. Standard Atmosphere — Temperature Profile", fontsize=14)
ax.grid(True, alpha=0.3)
fig.tight_layout()
export_figure(fig, "demo/charts/temperature.png", fmt="png", dpi=150)
print(f"  ✅ demo/charts/temperature.png ({os.path.getsize('demo/charts/temperature.png')} bytes)")

# Generate multi-curve SVG
fig2 = Figure(figsize=(12, 8), dpi=150)
fig2.set_facecolor("#ffffff")
colors = {"T_K": "#ef4444", "P_Pa": "#3b82f6", "rho_kgm3": "#22c55e",
          "c_ms": "#eab308", "mu_kgs": "#a855f7", "Re_per_m_per_M": "#f97316"}
labels_en = {"T_K": "Temperature (K)", "P_Pa": "Pressure (Pa)",
             "rho_kgm3": "Density (kg/m^3)", "c_ms": "Speed of Sound (m/s)",
             "mu_kgs": "Viscosity (kg/(m*s))", "Re_per_m_per_M": "Re/(m*M) (1/m)"}

for idx, (key, label) in enumerate(labels_en.items()):
    ax = fig2.add_subplot(3, 2, idx + 1)
    values = [r[key] for r in results]
    ax.plot(h_km, values, 'o-', color=colors[key], linewidth=1.5, markersize=3)
    ax.set_xlabel("Altitude (km)", fontsize=9)
    ax.set_ylabel(label, fontsize=9)
    ax.set_title(label, fontsize=10)
    ax.grid(True, alpha=0.3)
    if key in ("P_Pa", "rho_kgm3", "Re_per_m_per_M"):
        ax.set_yscale("log")

fig2.tight_layout()
export_figure(fig2, "demo/charts/multi_curve.svg", fmt="svg")
print(f"  ✅ demo/charts/multi_curve.svg ({os.path.getsize('demo/charts/multi_curve.svg')} bytes)")

# Generate PDF report (2 pages: temperature + pressure)
from matplotlib.backends.backend_pdf import PdfPages
with PdfPages("demo/charts/atmosphere_report.pdf") as pdf:
    fig3 = Figure(figsize=(10, 6))
    ax = fig3.add_subplot(111)
    ax.plot(h_km, [r["T_K"] for r in results], 'o-', color="#ef4444", linewidth=2)
    ax.set_xlabel("Altitude (km)")
    ax.set_ylabel("Temperature (K)")
    ax.set_title("1976 U.S. Standard Atmosphere — Temperature")
    ax.grid(True, alpha=0.3)
    fig3.tight_layout()
    pdf.savefig(fig3)
    
    fig4 = Figure(figsize=(10, 6))
    ax = fig4.add_subplot(111)
    P = [r["P_Pa"] for r in results]
    ax.plot(h_km, P, 's-', color="#3b82f6", linewidth=2)
    ax.set_yscale("log")
    ax.set_xlabel("Altitude (km)")
    ax.set_ylabel("Pressure (Pa)")
    ax.set_title("1976 U.S. Standard Atmosphere — Pressure (log scale)")
    ax.grid(True, alpha=0.3)
    fig4.tight_layout()
    pdf.savefig(fig4)

print(f"  ✅ demo/charts/atmosphere_report.pdf ({os.path.getsize('demo/charts/atmosphere_report.pdf')} bytes)")
print("\n🎉 All demo outputs and charts generated!")
PYEOF`

Expected: 7 files created successfully

- [ ] **Step 2: Verify all output files**

Run: `ls -la demo/outputs/ demo/charts/`
Expected: 4 output files + 3 chart files

- [ ] **Step 3: Commit**

---

### Task 3: 编写 Beamer LaTeX PPT

**Files:**
- Create: `presentation/beamer/main.tex`

- [ ] **Step 1: Write `presentation/beamer/main.tex`**

Content: Complete Beamer LaTeX source file (~28 slides) with:
- metropolis theme, xelatex compilation
- xeCJK for Chinese support (SimHei/Microsoft YaHei fallback)
- 5 parts as specified in design doc
- Personal/Institution info left blank with placeholders
- Precision comparison table (Part 4)
- AI tools methodology diagrams (Part 2)
- tikz flowchart for human-AI collaboration workflow

- [ ] **Step 2: Verify LaTeX syntax (no compilation)**

Run: `head -5 presentation/beamer/main.tex && echo "---" && grep -c '\\begin{frame}' presentation/beamer/main.tex`
Expected: 5-line header OK, ~28 frame count

- [ ] **Step 3: Commit**

---

### Task 4: 编写现场演示脚本

**Files:**
- Create: `presentation/demo_script.md`

- [ ] **Step 1: Write `presentation/demo_script.md`**

9-step walkthrough for live demo:
1. Launch software
2. Manual input (user-operated)
3. CSV import demonstration
4. Compute and view results
5. Chart interaction (parameter switch / log scale / multi-curve)
6. **Precision verification** (compare with standard values, compute real-time errors)
7. Data export (CSV → Excel → JSON → TXT)
8. Image export (PNG → SVG → PDF)
9. Mixed format import demo

Include expected output at each step. Include precision verification commands.

- [ ] **Step 2: Verify script completeness**

Run: `grep -c "^## " presentation/demo_script.md`
Expected: 9 or more sections

- [ ] **Step 3: Commit**

---

### Task 5: 编写 Q&A 预案

**Files:**
- Create: `presentation/qa_prep.md`

- [ ] **Step 1: Write `presentation/qa_prep.md`**

Cover 5 key domains with 3-4 questions each (~15-20 questions total):
1. 智能应用深度 — AI实质性帮助 vs 简单代码生成
2. 工具链整合 — 多Skill编排优势
3. 方法论复用 — 迁移到其他科研任务
4. 质量保证 — AI生成代码正确性验证
5. 人工价值 — 人的不可替代性

Each question with prepared answer outline.

- [ ] **Step 2: Commit**

- [ ] **Step 3: Final verification**

Run: `find presentation/ demo/ -type f | sort`
Expected: all 13 files present

---

### Task 6: 最终交付审查

- [ ] **Step 1: Full file listing**

Run: `find presentation/ demo/ -type f | sort && echo "---" && wc -l presentation/beamer/main.tex`

- [ ] **Step 2: Update progress.md and task_plan.md**

- [ ] **Step 3: Final commit**

```bash
git add -A && git commit -m "feat: add Beamer PPT, demo files, demo script, and Q&A prep"
```
