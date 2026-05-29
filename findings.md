# Findings & Decisions

## Requirements
<!-- 从用户需求中提取 -->
- 输入：批量弹道高度
- 输出：国际大气标准参数
  - 温度 (Temperature)
  - 压强 (Pressure)
  - 密度 (Density)
  - 音速 (Speed of Sound)
  - 粘性系数 (Viscosity)
  - 每米每马赫数雷诺数 (Reynolds Number per meter per Mach)
- 支持可视化
- 支持数据导出
- 支持图片导出
- 高度范围：0–120+ km（高超音速/航天应用，需扩展标准大气模型）
- 语言：Python
- 界面：桌面 GUI
- 输入方式：手动输入/粘贴 + 文件导入（CSV/Excel/TXT）
- 数据导出格式：CSV、Excel (.xlsx)、JSON、TXT
- 图片导出格式：PNG、JPG、SVG、PDF

## Research Findings
<!-- 关键研究发现 -->

### 1976 美国标准大气模型（0–120 km）

**分层结构（按位势高度）：**

| 层 | 基底高度 (km) | 温度递减率 (K/km) | 基底温度 (K) | 类型 |
|:--:|:------------:|:-----------------:|:------------:|:----:|
| 0  | 0            | -6.5              | 288.15       | 线性（对流层） |
| 1  | 11           | 0.0               | 216.65       | 等温（对流层顶） |
| 2  | 20           | +1.0              | 216.65       | 线性（平流层下部） |
| 3  | 32           | +2.8              | 228.65       | 线性（平流层上部） |
| 4  | 47           | 0.0               | 270.65       | 等温（平流层顶） |
| 5  | 51           | -2.8              | 270.65       | 线性（中间层下部） |
| 6  | 71           | -2.0              | 214.65       | 线性（中间层上部） |
| 7  | 84.852       | 0.0               | 186.867      | 等温（中间层顶） |
| 8  | 91           | —                 | 186.867→240  | 椭圆过渡（热层下部） |
| 9  | 110          | +12.0             | 240.0        | 线性（热层） |
| 10 | 120          | —                 | 360.0        | 指数（热层） |

**关键常数：**
- 海平面温度 T₀ = 288.15 K (15°C)
- 海平面压强 P₀ = 101,325 Pa
- 海平面密度 ρ₀ = 1.225 kg/m³
- 标准重力 g₀ = 9.80665 m/s²
- 分子量 M₀ = 28.9644 kg/kmol
- 通用气体常数 R* = 8,314.32 J/(kmol·K)
- 地球有效半径 r₀ = 6,356.766 km

**核心公式：**
- 温度 (L≠0): T = T_b + L_b × (h − h_b)
- 温度 (L=0): T = T_b (常数)
- 压强 (L≠0): P = P_b × [T_b / (T_b + L_b(h−h_b))]^(g₀·M₀ / R*·L_b)
- 压强 (L=0): P = P_b × exp[−g₀·M₀·(h−h_b) / (R*·T_b)]
- 密度: ρ = P·M / (R*·T)

### 音速 (Speed of Sound)
- c = √(γ·R·T/M) ≈ 20.0468 × √T  m/s
- γ = 1.4 (空气比热比)，仅依赖于温度，与压强无关
- 海平面(288.15K): c ≈ 340.3 m/s

### 粘性系数 (Sutherland's Law)
- μ = μ₀ × (T/T₀)^(3/2) × (T₀ + S)/(T + S)
- μ₀ = 1.716 × 10⁻⁵ Pa·s (参考温度 T₀ = 273.15K)
- S = 110.4 K (Sutherland 常数)
- 或: μ = C₁×T^(3/2) / (T + C₂)，其中 C₁ = 1.458×10⁻⁶, C₂ = 110.4

### 雷诺数 (Reynolds Number)
- Re = ρ·V·L / μ
- Re/m = ρ·V / μ
- Re/(m·M) = ρ·c / μ（每米每马赫数雷诺数，其中 c 为音速）

### 大气模型扩展 (86–120 km)
- 86 km 以下：标准 7 层线性/等温模型
- 86–91 km：等温延伸
- 91–110 km：椭圆过渡层
- 110–120 km：线性升温 (+12 K/km)
- 120 km 以上：指数外推
- 注：86 km 以上分子量开始变化，可采用表格插值法

## Technical Decisions
<!-- 技术决策及理由 -->
| Decision | Rationale |
|----------|-----------|
| Python 作为编程语言 | 用户无特定偏好，Python 生态丰富（NumPy、SciPy、Matplotlib、PyQt/Tkinter），适合科学计算+GUI |
| 桌面 GUI 应用 | 用户明确选择，独立窗口程序，专业感强，无需网络依赖 |
| PyQt6/PySide6 作为 GUI 框架 | 用户选择，专业级组件丰富，与 Matplotlib 无缝集成，界面现代 |
| 全格式导出支持 | 用户选择：CSV/Excel/JSON/TXT 数据导出 + PNG/JPG/SVG/PDF 图片导出 |
| 模块化架构 (MVC模式) | 用户选择方案A：计算核心独立为纯Python模块，PyQt6作为GUI层，解耦可测试

## Issues Encountered
<!-- 遇到的问题及解决 -->
| Issue | Resolution |
|-------|------------|
|       |            |

## Resources
<!-- 有用的资源链接 -->
- https://aerospaceweb.org/design/scripts/atmosphere/
-

## Visual/Browser Findings


## Phase 6 需求: 汇报PPT与演示准备

### 场景
- "用好大模型"挑战赛 — 评估参赛人员利用大模型解决复杂科研任务的策略、流程、和工具链整合能力

### 需求
- Beamer PPT: 全流程展示（需求→设计→实现→测试→交付），每阶段 AI 参与方式
- 演示示例文件: CSV、Excel、TXT 三种输入格式全覆盖 + 输出全覆盖
- 现场演示脚本: 分步骤操作指南
- 输入边界说明: 在设计文档中体现高度有效范围、支持的分隔符等
- 评委 Q&A 预案
- AI 工具与人机协同流程详述
- Beamer 主题: metropolis（现代扁平风）
- LaTeX 环境: 当前未安装，需 texlive 或替代方案
<!-- 从网页/图片获取的关键信息 -->
-

---
*Update this file after every 2 view/browser/search operations*
*This prevents visual information from being lost*
