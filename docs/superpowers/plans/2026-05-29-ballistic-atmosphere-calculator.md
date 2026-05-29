# 弹道标准大气计算软件 — 实现计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 开发一个基于 PyQt6 的桌面 GUI 弹道标准大气计算软件，支持批量高度输入，输出 1976 标准大气参数并可视化。

**Architecture:** MVC 分离 — `atmosphere.py` 为核心计算引擎（纯 NumPy 向量化），`src/gui/` 为 PyQt6 三面板界面，计算引擎与 GUI 完全解耦。

**Tech Stack:** Python 3.10+, NumPy, SciPy, PyQt6, Matplotlib, openpyxl, Pandas

---

## 文件结构

```
AI_for/
├── main.py                        # 应用入口
├── requirements.txt               # 依赖清单
├── resources/
│   └── atmosphere_1976.json       # 大气分层参数配置
├── src/
│   ├── __init__.py
│   ├── atmosphere.py              # 核心：1976标准大气模型计算引擎
│   ├── viscosity.py               # Sutherland粘性系数
│   ├── reynolds.py                # 雷诺数计算
│   ├── export/
│   │   ├── __init__.py
│   │   ├── data_export.py         # 数据导出 (CSV/Excel/JSON/TXT)
│   │   └── image_export.py        # 图片导出 (PNG/JPG/SVG/PDF)
│   └── gui/
│       ├── __init__.py
│       ├── main_window.py         # 主窗口（三面板布局）
│       ├── input_panel.py         # 左侧输入面板
│       ├── result_table.py        # 右上结果表格
│       ├── plot_panel.py          # 右下可视化图表面板
│       └── export_dialog.py       # 导出设置对话框
└── tests/
    ├── test_atmosphere.py
    ├── test_viscosity.py
    └── test_reynolds.py
```

---

### Task 1: 项目基础设施搭建

**Files:**
- Create: `requirements.txt`
- Create: `resources/atmosphere_1976.json`
- Create: `src/__init__.py`
- Create: `src/export/__init__.py`
- Create: `src/gui/__init__.py`

- [ ] **Step 1: 安装缺失的依赖**

Run: `pip3 install PyQt6 openpyxl pandas --user`
Expected: 成功安装，无错误

- [ ] **Step 2: 创建 requirements.txt**

```text
numpy>=1.24.0
scipy>=1.10.0
matplotlib>=3.7.0
PyQt6>=6.5.0
openpyxl>=3.1.0
pandas>=2.0.0
```

- [ ] **Step 3: 创建大气分层参数配置文件 resources/atmosphere_1976.json**

```json
{
  "constants": {
    "T0": 288.15,
    "P0": 101325.0,
    "rho0": 1.225,
    "g0": 9.80665,
    "M0": 28.9644,
    "R_star": 8314.32,
    "gamma": 1.4,
    "r0": 6356766.0,
    "S": 110.4,
    "C1": 1.458e-06,
    "T_ref_suth": 273.15,
    "mu_ref_suth": 1.716e-05
  },
  "layers": [
    {"h_base": 0.0,     "T_base": 288.15, "L": -0.0065},
    {"h_base": 11000.0, "T_base": 216.65, "L":  0.0},
    {"h_base": 20000.0, "T_base": 216.65, "L":  0.001},
    {"h_base": 32000.0, "T_base": 228.65, "L":  0.0028},
    {"h_base": 47000.0, "T_base": 270.65, "L":  0.0},
    {"h_base": 51000.0, "T_base": 270.65, "L": -0.0028},
    {"h_base": 71000.0, "T_base": 214.65, "L": -0.002},
    {"h_base": 84852.0, "T_base": 186.867,"L":  0.0}
  ],
  "extended": {
    "description": "86km-120km table interpolation data from 1976 US Standard Atmosphere",
    "h_km": [86.0, 87.0, 88.0, 89.0, 90.0, 91.0, 92.0, 93.0, 94.0, 95.0,
             96.0, 97.0, 98.0, 99.0, 100.0, 102.0, 104.0, 106.0, 108.0, 110.0, 115.0, 120.0],
    "T_K":  [186.87, 186.87, 186.87, 186.87, 186.87, 186.87, 190.0, 194.0, 198.0,
             203.0, 208.0, 213.0, 218.0, 223.0, 228.0, 238.0, 248.0, 258.0, 268.0,
             280.0, 320.0, 360.0],
    "P_Pa": [3.73e-01, 2.95e-01, 2.33e-01, 1.85e-01, 1.47e-01, 1.17e-01, 9.32e-02,
             7.46e-02, 5.99e-02, 4.83e-02, 3.91e-02, 2.58e-02, 1.73e-02, 1.18e-02,
             8.20e-03, 4.10e-03, 2.15e-03, 1.18e-03, 6.70e-04, 3.90e-04, 1.20e-04, 4.00e-05]
  }
}
```

- [ ] **Step 4: 创建空的 __init__.py 文件**

创建 `src/__init__.py`、`src/export/__init__.py`、`src/gui/__init__.py`，每个文件内容为单行注释 `# <module>`。

- [ ] **Step 5: 验证目录结构**

Run: `find /home/nvkfnvk/fortran_code/AI_for -type f | sort`
Expected: 看到 requirements.txt, resources/atmosphere_1976.json 及各 __init__.py 文件

---

### Task 2: 核心大气计算引擎 — atmosphere.py

**Files:**
- Create: `src/atmosphere.py`
- Create: `tests/test_atmosphere.py`

- [ ] **Step 1: 创建测试文件 tests/test_atmosphere.py（TDD 先写测试）**

```python
"""Tests for atmosphere calculation engine."""
import numpy as np
from src.atmosphere import Atmosphere


def test_sea_level_values():
    """Verify sea level (0 km geometric) returns standard conditions."""
    atm = Atmosphere()
    results = atm.compute(np.array([0.0]))
    r = results[0]
    assert abs(r["T_K"] - 288.15) < 0.1
    assert abs(r["P_Pa"] - 101325.0) < 1.0
    assert abs(r["rho_kgm3"] - 1.225) < 0.001


def test_tropopause_isothermal():
    """At 11-20 km, temperature should be constant at 216.65 K."""
    atm = Atmosphere()
    results = atm.compute(np.array([11.0, 15.0, 20.0]))
    for r in results:
        assert abs(r["T_K"] - 216.65) < 0.5


def test_layer_continuity():
    """Pressure should be continuous across layer boundaries."""
    atm = Atmosphere()
    eps = 1.0  # 1 meter below boundary
    for h_boundary in [11.0, 20.0, 32.0, 47.0, 51.0, 71.0]:
        h_geom = h_boundary * 1000.0  # convert km to m
        results = atm.compute(np.array([h_geom - eps, h_geom + eps]))
        # Pressure difference should be tiny at boundary
        p_diff_ratio = abs(results[1]["P_Pa"] - results[0]["P_Pa"]) / results[0]["P_Pa"]
        assert p_diff_ratio < 0.01, f"Layer boundary {h_boundary}km not continuous: ratio={p_diff_ratio}"


def test_temperature_lapse_rate():
    """Verify temperature lapse rate in troposphere (0-11 km)."""
    atm = Atmosphere()
    results = atm.compute(np.array([0.0, 10000.0]))
    # Expected: T at 10km = 288.15 - 6.5*10 = 223.15 K (using geopotential approximation)
    # At 10km geometric ≈ 9.985km geopotential → T ≈ 223.25 K
    T_diff = results[0]["T_K"] - results[1]["T_K"]
    assert 60 < T_diff < 70, f"Expected ~65K drop, got {T_diff}"


def test_batch_computation():
    """Verify batch computation returns correct number of results."""
    atm = Atmosphere()
    heights = np.linspace(0, 120000, 121)  # 0 to 120km every 1km
    results = atm.compute(heights)
    assert len(results) == 121
    assert all("T_K" in r for r in results)
    assert all("P_Pa" in r for r in results)
    assert all("rho_kgm3" in r for r in results)
    assert all("c_ms" in r for r in results)
    assert all("mu_kgs" in r for r in results)
    assert all("Re_per_m_per_M" in r for r in results)


def test_geometric_to_geopotential():
    """Verify geopotential altitude conversion."""
    atm = Atmosphere()
    h_geo = 100000.0  # 100 km geometric
    h_geop = atm.geometric_to_geopotential(h_geo)
    # Geopotential should be slightly less than geometric
    expected = 6356766.0 * 100000.0 / (6356766.0 + 100000.0)
    assert abs(h_geop - expected) < 1.0
    # Should be less than geometric
    assert h_geop < h_geo
```

- [ ] **Step 2: 运行测试确认失败**

Run: `cd /home/nvkfnvk/fortran_code/AI_for && python3 -m pytest tests/test_atmosphere.py -v 2>&1 | head -30`
Expected: 全部 FAIL（Atmosphere 类尚未实现）

- [ ] **Step 3: 实现 src/atmosphere.py**

```python
"""1976 U.S. Standard Atmosphere model calculation engine.

Supports geometric altitudes from 0 to 120+ km. Uses the 7-layer model
for 0-86 km and table interpolation for 86-120 km.

Reference: NOAA/NASA/USAF U.S. Standard Atmosphere, 1976.
"""
import json
import os
from typing import Dict, List, Any

import numpy as np
from scipy.interpolate import interp1d


class Atmosphere:
    """1976 U.S. Standard Atmosphere calculator."""

    def __init__(self, config_path: str = None):
        """Load atmosphere configuration.

        Args:
            config_path: Path to atmosphere_1976.json. If None, uses default
                         relative to this file.
        """
        if config_path is None:
            config_path = os.path.join(
                os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                "resources", "atmosphere_1976.json"
            )
        with open(config_path, "r") as f:
            config = json.load(f)

        self._load_constants(config["constants"])
        self._load_layers(config["layers"])
        self._load_extended(config["extended"])

    def _load_constants(self, c: Dict[str, float]):
        """Load physical constants."""
        self.T0 = c["T0"]           # Sea level temperature (K)
        self.P0 = c["P0"]          # Sea level pressure (Pa)
        self.rho0 = c["rho0"]      # Sea level density (kg/m3)
        self.g0 = c["g0"]          # Standard gravity (m/s2)
        self.M0 = c["M0"]          # Mean molecular weight (kg/kmol)
        self.R_star = c["R_star"]  # Universal gas constant (J/(kmol·K))
        self.gamma = c["gamma"]     # Ratio of specific heats
        self.r0 = c["r0"]          # Effective Earth radius (m)
        # Sutherland constants
        self.C1 = c["C1"]
        self.S = c["S"]
        # Speed of sound coefficient: sqrt(gamma * R_star / M0)
        self._c_coeff = np.sqrt(self.gamma * self.R_star / self.M0)
        # Pre-compute exponent coefficient: g0 * M0 / R_star
        self._exp_coeff = self.g0 * self.M0 / self.R_star

    def _load_layers(self, layers: List[Dict[str, float]]):
        """Load atmospheric layer definitions."""
        self.layers = []
        for i, layer in enumerate(layers):
            self.layers.append({
                "h_base": layer["h_base"],     # Geopotential base height (m)
                "T_base": layer["T_base"],     # Base temperature (K)
                "L": layer["L"],               # Lapse rate (K/m)
                "layer_idx": i,
            })
            if i > 0:
                # Compute base pressure from previous layer
                prev = self.layers[i - 1]
                P_prev = prev.get("P_base", self.P0 if i == 1 else None)
                if P_prev is None and i == 1:
                    P_prev = self.P0
                if i > 0:
                    # Base pressure will be computed dynamically
                    pass

        # Compute base pressures for each layer
        self._compute_layer_base_pressures()

    def _compute_layer_base_pressures(self):
        """Pre-compute base pressure at each layer boundary."""
        # Layer 0 base pressure = P0
        self.layers[0]["P_base"] = self.P0

        for i in range(1, len(self.layers)):
            prev = self.layers[i - 1]
            curr = self.layers[i]
            h_prev = prev["h_base"]
            h_curr = curr["h_base"]
            T_prev_base = prev["T_base"]
            L = prev["L"]
            P_prev_base = prev["P_base"]

            if L == 0.0:
                # Isothermal layer
                P_base = P_prev_base * np.exp(
                    -self._exp_coeff * (h_curr - h_prev) / T_prev_base
                )
            else:
                # Linear temperature gradient layer
                T_at_boundary = T_prev_base + L * (h_curr - h_prev)
                P_base = P_prev_base * (T_at_boundary / T_prev_base) ** (-self._exp_coeff / L)
            curr["P_base"] = P_base

    def _load_extended(self, ext: Dict[str, Any]):
        """Load extended atmosphere data (86-120 km)."""
        self.ext_h = np.array(ext["h_km"]) * 1000.0  # Convert to meters
        self.ext_T = np.array(ext["T_K"])
        self.ext_P = np.array(ext["P_Pa"])
        # Create interpolation functions
        self._T_interp = interp1d(self.ext_h, self.ext_T, kind="linear",
                                   fill_value="extrapolate")
        self._P_interp = interp1d(self.ext_h, np.log(self.ext_P), kind="linear",
                                   fill_value="extrapolate")

    def geometric_to_geopotential(self, z: np.ndarray) -> np.ndarray:
        """Convert geometric altitude (m) to geopotential altitude (m).

        Args:
            z: Geometric altitude in meters, scalar or array.

        Returns:
            Geopotential altitude in meters.
        """
        return self.r0 * z / (self.r0 + z)

    def compute(self, z_geometric: np.ndarray) -> List[Dict[str, float]]:
        """Compute atmospheric properties at given geometric altitudes.

        Args:
            z_geometric: Array of geometric altitudes in meters.

        Returns:
            List of dicts, each containing:
                - z_geom_m: Geometric altitude (m)
                - z_geop_m: Geopotential altitude (m)
                - T_K: Temperature (K)
                - P_Pa: Pressure (Pa)
                - rho_kgm3: Density (kg/m^3)
                - c_ms: Speed of sound (m/s)
                - mu_kgs: Dynamic viscosity (kg/(m·s))
                - Re_per_m_per_M: Reynolds number per meter per Mach (1/m)
        """
        z_geometric = np.atleast_1d(np.asarray(z_geometric, dtype=float))
        h = self.geometric_to_geopotential(z_geometric)  # Geopotential altitude

        results = []
        for i, (z_geom, h_val) in enumerate(zip(z_geometric, h)):
            T = self._compute_temperature(h_val)
            P = self._compute_pressure(h_val, T)
            rho = self._compute_density(P, T)
            c = self._compute_speed_of_sound(T)
            mu = self._compute_viscosity(T)
            Re_per_m_per_M = rho * c / mu if mu > 0 else 0.0

            results.append({
                "z_geom_m": float(z_geom),
                "z_geop_m": float(h_val),
                "T_K": float(T),
                "P_Pa": float(P),
                "rho_kgm3": float(rho),
                "c_ms": float(c),
                "mu_kgs": float(mu),
                "Re_per_m_per_M": float(Re_per_m_per_M),
            })

        return results

    def _find_layer(self, h_geop: float):
        """Find which atmospheric layer contains the given geopotential altitude.

        Returns:
            Tuple of (layer_dict, index). If above all layers, returns last layer.
        """
        for i in range(len(self.layers) - 1, -1, -1):
            if h_geop >= self.layers[i]["h_base"]:
                return self.layers[i], i
        return self.layers[0], 0

    def _compute_temperature(self, h_geop: float) -> float:
        """Compute temperature at given geopotential altitude."""
        # Use standard layer model for 0-86 km, extended model above
        max_layer_h = self.layers[-1]["h_base"]
        max_layer_T = self.layers[-1]["T_base"]

        if h_geop <= max_layer_h + 1000:  # Slightly beyond last layer base
            # Standard layer model
            layer, idx = self._find_layer(h_geop)
            if layer["L"] == 0.0:
                return layer["T_base"]
            else:
                return layer["T_base"] + layer["L"] * (h_geop - layer["h_base"])
        else:
            # Extended model (86+ km)
            return float(self._T_interp(h_geop))

    def _compute_pressure(self, h_geop: float, T: float) -> float:
        """Compute pressure at given geopotential altitude."""
        max_layer_h = self.layers[-1]["h_base"]

        if h_geop <= max_layer_h + 1000:
            layer, idx = self._find_layer(h_geop)
            if layer["L"] == 0.0:
                return layer["P_base"] * np.exp(
                    -self._exp_coeff * (h_geop - layer["h_base"]) / layer["T_base"]
                )
            else:
                T_base = layer["T_base"]
                T_ratio = T / T_base
                return layer["P_base"] * T_ratio ** (-self._exp_coeff / layer["L"])
        else:
            # Extended model
            return float(np.exp(self._P_interp(h_geop)))

    def _compute_density(self, P: float, T: float) -> float:
        """Compute density using ideal gas law."""
        return P * self.M0 / (self.R_star * T)

    def _compute_speed_of_sound(self, T: float) -> float:
        """Compute speed of sound."""
        return self._c_coeff * np.sqrt(T)

    def _compute_viscosity(self, T: float) -> float:
        """Compute dynamic viscosity using Sutherland's law."""
        return self.C1 * T ** 1.5 / (T + self.S)

    def compute_parameters_at(self, z_geometric: float) -> Dict[str, float]:
        """Convenience method for single altitude."""
        results = self.compute(np.array([z_geometric]))
        return results[0]
```

- [ ] **Step 4: 运行测试验证通过**

Run: `cd /home/nvkfnvk/fortran_code/AI_for && python3 -m pytest tests/test_atmosphere.py -v`
Expected: 所有 6 个测试 PASS

- [ ] **Step 5: 验证海平面基准值**

Run: `cd /home/nvkfnvk/fortran_code/AI_for && python3 -c "
from src.atmosphere import Atmosphere
atm = Atmosphere()
r = atm.compute_parameters_at(0.0)
for k, v in r.items():
    print(f'{k}: {v:.6g}')
"`
Expected: T_K=288.15, P_Pa=101325, rho_kgm3≈1.225, c_ms≈340.3, mu_kgs≈1.79e-05

---

### Task 3: 粘性与雷诺数模块

**Files:**
- Create: `src/viscosity.py`
- Create: `tests/test_viscosity.py`
- Create: `src/reynolds.py`
- Create: `tests/test_reynolds.py`

- [ ] **Step 1: 创建粘性系数测试 tests/test_viscosity.py**

```python
"""Tests for viscosity calculation."""
import numpy as np
from src.viscosity import sutherland_viscosity


def test_sutherland_sea_level():
    """At 288.15 K, viscosity should be ~1.789e-5 kg/(m·s)."""
    mu = sutherland_viscosity(288.15)
    assert abs(mu - 1.789e-5) < 1e-7


def test_sutherland_cold():
    """At 216.65 K (tropopause), viscosity should be ~1.42e-5."""
    mu = sutherland_viscosity(216.65)
    assert 1.4e-5 < mu < 1.5e-5


def test_sutherland_hot():
    """At 360 K (thermosphere), viscosity should increase."""
    mu = sutherland_viscosity(360.0)
    assert 1.9e-5 < mu < 2.5e-5


def test_sutherland_vectorized():
    """Should handle numpy arrays."""
    T = np.array([200.0, 250.0, 300.0, 350.0])
    mu = sutherland_viscosity(T)
    assert len(mu) == 4
    assert np.all(mu > 0)


def test_sutherland_monotonic():
    """Viscosity should increase monotonically with temperature."""
    T = np.linspace(100, 500, 100)
    mu = sutherland_viscosity(T)
    assert np.all(np.diff(mu) > 0)
```

- [ ] **Step 2: 运行测试确认失败**

Run: `cd /home/nvkfnvk/fortran_code/AI_for && python3 -m pytest tests/test_viscosity.py -v 2>&1 | head -20`
Expected: 全部 FAIL

- [ ] **Step 3: 实现 src/viscosity.py**

```python
"""Dynamic viscosity calculation using Sutherland's law.

Sutherland's formula: mu = C1 * T^(3/2) / (T + S)

Constants:
    C1 = 1.458e-06 kg/(m·s·K^(3/2))
    S  = 110.4 K
"""
import numpy as np

# Sutherland constants for air
SUTHERLAND_C1 = 1.458e-06  # kg/(m·s·K^(3/2))
SUTHERLAND_S = 110.4       # K


def sutherland_viscosity(T: np.ndarray) -> np.ndarray:
    """Compute dynamic viscosity of air using Sutherland's law.

    Args:
        T: Absolute temperature in Kelvin, scalar or numpy array.

    Returns:
        Dynamic viscosity in kg/(m·s) [Pa·s].
    """
    T = np.atleast_1d(np.asarray(T, dtype=float))
    return SUTHERLAND_C1 * T ** 1.5 / (T + SUTHERLAND_S)
```

- [ ] **Step 4: 运行测试验证**

Run: `cd /home/nvkfnvk/fortran_code/AI_for && python3 -m pytest tests/test_viscosity.py -v`
Expected: 全部 PASS

- [ ] **Step 5: 创建雷诺数测试 tests/test_reynolds.py**

```python
"""Tests for Reynolds number calculation."""
import numpy as np
from src.reynolds import reynolds_per_m_per_mach


def test_reynolds_sea_level():
    """At sea level: rho=1.225, c=340.3, mu=1.789e-5 → Re/(m·M) ≈ 2.33e7."""
    Re = reynolds_per_m_per_mach(rho=1.225, c=340.3, mu=1.789e-5)
    expected = 1.225 * 340.3 / 1.789e-5
    assert abs(Re - expected) < 1.0


def test_reynolds_array():
    """Should handle arrays."""
    rho = np.array([1.225, 0.736, 0.088])
    c = np.array([340.3, 320.5, 295.1])
    mu = np.array([1.789e-5, 1.63e-5, 1.42e-5])
    Re = reynolds_per_m_per_mach(rho, c, mu)
    assert len(Re) == 3
    assert np.all(Re > 0)


def test_reynolds_zero_viscosity():
    """Should handle zero viscosity gracefully."""
    Re = reynolds_per_m_per_mach(1.0, 300.0, 0.0)
    assert Re == 0.0
```

- [ ] **Step 6: 运行测试确认失败**

Run: `cd /home/nvkfnvk/fortran_code/AI_for && python3 -m pytest tests/test_reynolds.py -v 2>&1 | head -20`
Expected: 全部 FAIL

- [ ] **Step 7: 实现 src/reynolds.py**

```python
"""Reynolds number calculations for atmospheric flight.

Re/(m·M) = rho * c / mu

Where:
    rho = air density (kg/m^3)
    c   = speed of sound (m/s)
    mu  = dynamic viscosity (kg/(m·s))
"""
import numpy as np


def reynolds_per_m_per_mach(rho: np.ndarray, c: np.ndarray,
                             mu: np.ndarray) -> np.ndarray:
    """Compute Reynolds number per meter per Mach number.

    Re/(m·M) = rho * c / mu

    This is a convenience parameter for aerodynamic calculations:
    Re = rho * V * L / mu = rho * M * c * L / mu
    → Re/(L·M) = rho * c / mu

    Where L is the characteristic length in meters.

    Args:
        rho: Air density (kg/m^3).
        c: Speed of sound (m/s).
        mu: Dynamic viscosity (kg/(m·s)).

    Returns:
        Reynolds number per meter per Mach (1/m).
    """
    rho = np.atleast_1d(np.asarray(rho, dtype=float))
    c = np.atleast_1d(np.asarray(c, dtype=float))
    mu = np.atleast_1d(np.asarray(mu, dtype=float))

    # Avoid division by zero
    with np.errstate(divide="ignore", invalid="ignore"):
        result = np.where(mu > 0, rho * c / mu, 0.0)

    return result
```

- [ ] **Step 8: 运行测试验证**

Run: `cd /home/nvkfnvk/fortran_code/AI_for && python3 -m pytest tests/test_reynolds.py -v`
Expected: 全部 PASS

---

### Task 4: 数据导出模块 — data_export.py

**Files:**
- Create: `src/export/data_export.py`

- [ ] **Step 1: 实现 src/export/data_export.py**

```python
"""Export atmospheric calculation results to various data formats.

Supported formats: CSV, Excel (.xlsx), JSON, TXT.
"""
import csv
import json
import os
from typing import List, Dict


def export_csv(results: List[Dict[str, float]], filepath: str) -> None:
    """Export results to CSV file.

    Args:
        results: List of result dicts from Atmosphere.compute().
        filepath: Output file path (.csv).
    """
    if not results:
        raise ValueError("No results to export")

    fieldnames = [
        "z_geom_m", "z_geop_m", "T_K", "P_Pa", "rho_kgm3",
        "c_ms", "mu_kgs", "Re_per_m_per_M"
    ]
    headers = [
        "Geometric_Alt_m", "Geopotential_Alt_m", "Temperature_K",
        "Pressure_Pa", "Density_kgm3", "Speed_of_Sound_ms",
        "Viscosity_kgms", "Re_per_m_per_Mach"
    ]

    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        for r in results:
            writer.writerow([f"{r.get(fn, '')}" for fn in fieldnames])


def export_excel(results: List[Dict[str, float]], filepath: str) -> None:
    """Export results to Excel (.xlsx) file.

    Args:
        results: List of result dicts from Atmosphere.compute().
        filepath: Output file path (.xlsx).
    """
    import openpyxl

    if not results:
        raise ValueError("No results to export")

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Atmosphere Data"

    headers = [
        "Geometric Alt (m)", "Geopotential Alt (m)", "Temperature (K)",
        "Pressure (Pa)", "Density (kg/m^3)", "Speed of Sound (m/s)",
        "Viscosity (kg/(m·s))", "Re/(m·M) (1/m)"
    ]
    fieldnames = [
        "z_geom_m", "z_geop_m", "T_K", "P_Pa", "rho_kgm3",
        "c_ms", "mu_kgs", "Re_per_m_per_M"
    ]

    # Write headers
    for col, header in enumerate(headers, 1):
        ws.cell(row=1, column=col, value=header)
        ws.cell(row=1, column=col).font = openpyxl.styles.Font(bold=True)

    # Write data
    for row_idx, r in enumerate(results, 2):
        for col_idx, fn in enumerate(fieldnames, 1):
            ws.cell(row=row_idx, column=col_idx, value=r.get(fn))

    # Auto-adjust column widths
    for col in range(1, len(headers) + 1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(col)].width = 20

    wb.save(filepath)


def export_json(results: List[Dict[str, float]], filepath: str) -> None:
    """Export results to JSON file.

    Args:
        results: List of result dicts from Atmosphere.compute().
        filepath: Output file path (.json).
    """
    if not results:
        raise ValueError("No results to export")

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)


def export_txt(results: List[Dict[str, float]], filepath: str) -> None:
    """Export results to formatted text file (fixed-width columns).

    Args:
        results: List of result dicts from Atmosphere.compute().
        filepath: Output file path (.txt).
    """
    if not results:
        raise ValueError("No results to export")

    header = (
        f"{'H_geom(m)':>12s} {'H_geop(m)':>12s} {'T(K)':>10s} {'P(Pa)':>14s} "
        f"{'rho(kg/m3)':>12s} {'c(m/s)':>10s} {'mu(kg/ms)':>14s} {'Re/(m*M)':>14s}"
    )
    separator = "-" * len(header)

    with open(filepath, "w", encoding="utf-8") as f:
        f.write("1976 U.S. Standard Atmosphere Calculation Results\n")
        f.write("=" * len(header) + "\n\n")
        f.write(header + "\n")
        f.write(separator + "\n")
        for r in results:
            line = (
                f"{r['z_geom_m']:12.2f} {r['z_geop_m']:12.2f} {r['T_K']:10.3f} "
                f"{r['P_Pa']:14.6e} {r['rho_kgm3']:12.6e} {r['c_ms']:10.2f} "
                f"{r['mu_kgs']:14.6e} {r['Re_per_m_per_M']:14.4e}"
            )
            f.write(line + "\n")
        f.write("\n" + separator + "\n")
        f.write(f"Total: {len(results)} altitude points\n")


def export_data(results: List[Dict[str, float]], filepath: str,
                fmt: str = None) -> str:
    """Export results to specified format.

    Args:
        results: List of result dicts.
        filepath: Output file path.
        fmt: Format hint. If None, inferred from extension.
             One of: 'csv', 'excel', 'json', 'txt'.

    Returns:
        The filepath of the exported file.

    Raises:
        ValueError: If format is unsupported.
    """
    if fmt is None:
        _, ext = os.path.splitext(filepath)
        fmt = ext.lower().lstrip(".")

    exporters = {
        "csv": export_csv,
        "xlsx": export_excel,
        "excel": export_excel,
        "json": export_json,
        "txt": export_txt,
    }

    if fmt not in exporters:
        raise ValueError(f"Unsupported export format: {fmt}. "
                         f"Supported: {list(exporters.keys())}")

    exporters[fmt](results, filepath)
    return filepath
```

---

### Task 5: 图片导出模块 — image_export.py

**Files:**
- Create: `src/export/image_export.py`

- [ ] **Step 1: 实现 src/export/image_export.py**

```python
"""Export matplotlib figures to image formats.

Supported formats: PNG, JPG, SVG, PDF.
"""
import os
from typing import Optional


SUPPORTED_FORMATS = {
    "png": {"format": "png", "dpi_default": 150},
    "jpg": {"format": "jpg", "dpi_default": 150},
    "jpeg": {"format": "jpg", "dpi_default": 150},
    "svg": {"format": "svg", "dpi_default": None},
    "pdf": {"format": "pdf", "dpi_default": None},
}


def export_figure(fig, filepath: str, fmt: str = None,
                  dpi: Optional[int] = None) -> str:
    """Export a matplotlib figure to an image file.

    Args:
        fig: matplotlib.figure.Figure to export.
        filepath: Output file path.
        fmt: Format hint ('png', 'jpg', 'svg', 'pdf'). Inferred from extension if None.
        dpi: Resolution in DPI. Uses default for format if None.

    Returns:
        The filepath of the exported file.

    Raises:
        ValueError: If format is unsupported.
    """
    if fmt is None:
        _, ext = os.path.splitext(filepath)
        fmt = ext.lower().lstrip(".")

    fmt = fmt.lower()
    if fmt == "jpeg":
        fmt = "jpg"

    if fmt not in SUPPORTED_FORMATS:
        raise ValueError(f"Unsupported image format: {fmt}. "
                         f"Supported: {list(SUPPORTED_FORMATS.keys())}")

    info = SUPPORTED_FORMATS[fmt]
    save_kwargs = {"format": info["format"], "bbox_inches": "tight"}

    if dpi is not None:
        save_kwargs["dpi"] = dpi
    elif info["dpi_default"] is not None:
        save_kwargs["dpi"] = info["dpi_default"]

    if fmt == "svg":
        save_kwargs.pop("dpi", None)

    fig.savefig(filepath, **save_kwargs)
    return filepath
```

---

### Task 6: GUI — 输入面板 (input_panel.py)

**Files:**
- Create: `src/gui/input_panel.py`

- [ ] **Step 1: 实现 src/gui/input_panel.py**

```python
"""Left-side input panel for altitude entry and file import."""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTextEdit, QPushButton,
    QLabel, QFileDialog, QGroupBox, QMessageBox, QRadioButton,
    QButtonGroup
)
from PyQt6.QtCore import pyqtSignal
import os


class InputPanel(QWidget):
    """Input panel with text entry and file import capabilities."""

    # Signal emitted when user wants to compute with a list of heights
    compute_requested = pyqtSignal(list)  # list of float heights in meters
    # Signal emitted when heights are loaded (for preview)
    heights_loaded = pyqtSignal(list)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._heights = []
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        # --- Input section ---
        input_group = QGroupBox("📥 输入弹道高度")
        input_layout = QVBoxLayout(input_group)

        # Help text
        help_label = QLabel(
            "输入高度值（每行一个），支持以下格式：\n"
            "  • 米: 5000, 10000, 15000\n"
            "  • 千米: 5 km, 10 km（自动识别单位）\n"
            "  • 逗号/空格/换行分隔"
        )
        help_label.setStyleSheet("color: #888; font-size: 10px;")
        help_label.setWordWrap(True)
        input_layout.addWidget(help_label)

        # Text input area
        self.text_edit = QTextEdit()
        self.text_edit.setPlaceholderText(
            "在此粘贴高度数据...\n例如:\n0\n5000\n10000\n15000\n20000"
        )
        self.text_edit.setMaximumHeight(200)
        self.text_edit.textChanged.connect(self._on_text_changed)
        input_layout.addWidget(self.text_edit)

        # File import button
        btn_layout = QHBoxLayout()
        self.import_btn = QPushButton("📂 导入文件")
        self.import_btn.clicked.connect(self._import_file)
        btn_layout.addWidget(self.import_btn)

        self.clear_btn = QPushButton("清空")
        self.clear_btn.clicked.connect(self._clear_input)
        btn_layout.addWidget(self.clear_btn)
        input_layout.addLayout(btn_layout)

        layout.addWidget(input_group)

        # --- Unit section ---
        unit_group = QGroupBox("📏 单位系统")
        unit_layout = QVBoxLayout(unit_group)

        self.unit_group = QButtonGroup(self)
        self.si_radio = QRadioButton("SI (米, K, Pa, kg/m³)")
        self.si_radio.setChecked(True)
        self.unit_group.addButton(self.si_radio, 0)
        unit_layout.addWidget(self.si_radio)

        layout.addWidget(unit_group)

        # --- Compute button ---
        self.compute_btn = QPushButton("▶ 计算大气参数")
        self.compute_btn.setStyleSheet("""
            QPushButton {
                background-color: #2563eb;
                color: white;
                font-weight: bold;
                font-size: 14px;
                padding: 10px;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #1d4ed8;
            }
            QPushButton:disabled {
                background-color: #475569;
                color: #94a3b8;
            }
        """)
        self.compute_btn.clicked.connect(self._on_compute)
        self.compute_btn.setEnabled(False)
        layout.addWidget(self.compute_btn)

        # --- Height count label ---
        self.count_label = QLabel("已加载: 0 个高度点")
        self.count_label.setStyleSheet("color: #94a3b8; font-size: 11px;")
        layout.addWidget(self.count_label)

        layout.addStretch()

    def _parse_heights_text(self, text: str) -> list:
        """Parse heights from text input.

        Supports:
            - Plain numbers (assumed meters)
            - Numbers with 'km' suffix (converted to meters)
            - Comma, space, newline, semicolon separators
        """
        import re

        # Replace common separators
        text = text.replace(",", " ").replace(";", " ").replace("\n", " ")
        tokens = text.split()
        heights = []

        for token in tokens:
            token = token.strip().lower()
            if not token:
                continue
            # Check for km suffix
            km_match = re.match(r'^([\d.]+)\s*km$', token)
            if km_match:
                heights.append(float(km_match.group(1)) * 1000.0)
            else:
                # Try as plain number (assume meters)
                try:
                    val = float(token)
                    # If value is small (< 200), assume it's in km
                    if val < 200 and val >= 0:
                        # Heuristic: if user types small numbers like 5, 10, 20,
                        # they likely mean km. Values 0-200 are ambiguous.
                        # We'll treat them as km for convenience.
                        heights.append(val * 1000.0)
                    else:
                        heights.append(val)
                except ValueError:
                    continue

        return heights

    def _on_text_changed(self):
        """Parse text and update height preview."""
        text = self.text_edit.toPlainText()
        self._heights = self._parse_heights_text(text)
        self.count_label.setText(f"已加载: {len(self._heights)} 个高度点")
        self.compute_btn.setEnabled(len(self._heights) > 0)
        if self._heights:
            self.heights_loaded.emit(self._heights)

    def _import_file(self):
        """Import heights from a file."""
        filepath, _ = QFileDialog.getOpenFileName(
            self, "导入高度数据",
            os.path.expanduser("~"),
            "Data Files (*.csv *.txt *.xlsx *.xls);;CSV (*.csv);;"
            "Text (*.txt);;Excel (*.xlsx *.xls);;All Files (*)"
        )
        if not filepath:
            return

        try:
            heights = []
            ext = os.path.splitext(filepath)[1].lower()

            if ext in (".xlsx", ".xls"):
                import openpyxl
                wb = openpyxl.load_workbook(filepath, read_only=True)
                ws = wb.active
                for row in ws.iter_rows(min_col=1, max_col=1, values_only=True):
                    if row[0] is not None:
                        try:
                            heights.append(float(row[0]))
                        except (ValueError, TypeError):
                            pass
                wb.close()
            else:
                # CSV or TXT
                with open(filepath, "r", encoding="utf-8") as f:
                    for line in f:
                        line = line.strip()
                        if not line:
                            continue
                        # Try to extract numbers from the line
                        import re
                        numbers = re.findall(r'[\d.]+', line)
                        if numbers:
                            try:
                                heights.append(float(numbers[0]))
                            except ValueError:
                                pass

            if not heights:
                QMessageBox.warning(self, "导入失败", "未从文件中找到有效的高度数据。")
                return

            # Populate text edit with imported heights (in meters)
            self.text_edit.setPlainText("\n".join(f"{h:.1f}" for h in heights))
            self._heights = heights
            self.count_label.setText(f"已加载: {len(self._heights)} 个高度点 (来自文件)")
            self.compute_btn.setEnabled(True)
            self.heights_loaded.emit(self._heights)

        except Exception as e:
            QMessageBox.critical(self, "导入错误", f"文件读取失败:\n{str(e)}")

    def _on_compute(self):
        """Emit compute signal with current heights."""
        if self._heights:
            self.compute_requested.emit(self._heights)

    def _clear_input(self):
        """Clear all input."""
        self.text_edit.clear()
        self._heights = []
        self.count_label.setText("已加载: 0 个高度点")
        self.compute_btn.setEnabled(False)

    def get_heights(self) -> list:
        """Return current heights list in meters."""
        return self._heights
```

---

### Task 7: GUI — 结果表格 (result_table.py)

**Files:**
- Create: `src/gui/result_table.py`

- [ ] **Step 1: 实现 src/gui/result_table.py**

```python
"""Results table widget for displaying atmospheric parameters."""
from PyQt6.QtWidgets import QTableWidget, QTableWidgetItem, QHeaderView
from PyQt6.QtCore import Qt
from typing import List, Dict


COLUMNS = [
    ("高度\n几何(m)", "z_geom_m"),
    ("高度\n位势(m)", "z_geop_m"),
    ("温度\nT (K)", "T_K"),
    ("压强\nP (Pa)", "P_Pa"),
    ("密度\nρ (kg/m³)", "rho_kgm3"),
    ("音速\nc (m/s)", "c_ms"),
    ("粘性系数\nμ (kg/(m·s))", "mu_kgs"),
    ("雷诺数\nRe/(m·M)", "Re_per_m_per_M"),
]

# Display format for each column
COLUMN_FORMATS = {
    "z_geom_m": ".1f",
    "z_geop_m": ".1f",
    "T_K": ".3f",
    "P_Pa": ".6e",
    "rho_kgm3": ".6e",
    "c_ms": ".2f",
    "mu_kgs": ".6e",
    "Re_per_m_per_M": ".4e",
}


class ResultTable(QTableWidget):
    """Table widget for displaying atmospheric calculation results."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()

    def _init_ui(self):
        self.setColumnCount(len(COLUMNS))
        self.setHorizontalHeaderLabels([c[0] for c in COLUMNS])

        # Styling
        self.setAlternatingRowColors(True)
        self.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

        # Header styling
        header = self.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        header.setStretchLastSection(True)

        # Vertical header (row numbers)
        self.verticalHeader().setVisible(False)

        self.setStyleSheet("""
            QTableWidget {
                gridline-color: #334155;
                background-color: #0f172a;
                alternate-background-color: #1e293b;
                color: #e2e8f0;
                font-size: 11px;
            }
            QTableWidget::item:selected {
                background-color: #2563eb;
            }
            QHeaderView::section {
                background-color: #1e293b;
                color: #94a3b8;
                border: 1px solid #334155;
                padding: 4px;
                font-weight: bold;
                font-size: 10px;
            }
        """)

    def set_results(self, results: List[Dict[str, float]]):
        """Populate table with calculation results.

        Args:
            results: List of result dicts from Atmosphere.compute().
        """
        self.setRowCount(len(results))

        for row, r in enumerate(results):
            for col, (_, key) in enumerate(COLUMNS):
                value = r.get(key, "")
                if isinstance(value, float):
                    fmt = COLUMN_FORMATS.get(key, ".6g")
                    text = format(value, fmt)
                else:
                    text = str(value)
                item = QTableWidgetItem(text)
                item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                self.setItem(row, col, item)

        # Resize columns to content
        self.resizeColumnsToContents()

    def clear_results(self):
        """Clear all data from table."""
        self.setRowCount(0)
```

---

### Task 8: GUI — 图表面板 (plot_panel.py)

**Files:**
- Create: `src/gui/plot_panel.py`

- [ ] **Step 1: 实现 src/gui/plot_panel.py**

```python
"""Visualization panel with embedded matplotlib charts."""
from typing import List, Dict, Optional
import numpy as np

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QComboBox, QLabel,
    QCheckBox, QPushButton
)
from PyQt6.QtCore import pyqtSignal

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib
matplotlib.use("QtAgg")


# Plot parameter definitions
PLOT_PARAMS = {
    "温度 T (K)": {"key": "T_K", "color": "#ef4444", "scale": "linear"},
    "压强 P (Pa)": {"key": "P_Pa", "color": "#3b82f6", "scale": "log"},
    "密度 ρ (kg/m³)": {"key": "rho_kgm3", "color": "#22c55e", "scale": "log"},
    "音速 c (m/s)": {"key": "c_ms", "color": "#eab308", "scale": "linear"},
    "粘性 μ (kg/(m·s))": {"key": "mu_kgs", "color": "#a855f7", "scale": "linear"},
    "雷诺数 Re/(m·M)": {"key": "Re_per_m_per_M", "color": "#f97316", "scale": "log"},
}

# Scale options
SCALE_OPTIONS = {"线性": "linear", "对数": "log"}


class PlotPanel(QWidget):
    """Panel with embedded matplotlib charts for atmosphere data visualization."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._results: List[Dict[str, float]] = []
        self._current_param_key = "T_K"
        self._current_scale = "linear"
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(4)

        # --- Controls ---
        controls = QHBoxLayout()

        # Parameter selector
        controls.addWidget(QLabel("参数:"))
        self.param_combo = QComboBox()
        for name in PLOT_PARAMS:
            self.param_combo.addItem(name)
        self.param_combo.currentTextChanged.connect(self._on_param_changed)
        controls.addWidget(self.param_combo)

        controls.addSpacing(12)

        # Scale selector
        controls.addWidget(QLabel("坐标:"))
        self.scale_combo = QComboBox()
        for name, val in SCALE_OPTIONS.items():
            self.scale_combo.addItem(name, val)
        self.scale_combo.currentIndexChanged.connect(self._on_scale_changed)
        controls.addWidget(self.scale_combo)

        controls.addSpacing(12)

        # Multi-curve toggle
        self.multi_check = QCheckBox("多参数叠加")
        self.multi_check.toggled.connect(self._update_plot)
        controls.addWidget(self.multi_check)

        controls.addStretch()

        layout.addLayout(controls)

        # --- Matplotlib canvas ---
        self.figure = Figure(figsize=(8, 5), dpi=100)
        self.figure.set_facecolor("#0f172a")
        self.canvas = FigureCanvas(self.figure)
        self.canvas.setMinimumHeight(250)
        layout.addWidget(self.canvas)

        # Initialize with empty plot
        self._update_plot()

    def set_results(self, results: List[Dict[str, float]]):
        """Set results data and update plot.

        Args:
            results: List of result dicts from Atmosphere.compute().
        """
        self._results = results
        self._update_plot()

    def _on_param_changed(self, name: str):
        """Handle parameter selection change."""
        if name in PLOT_PARAMS:
            self._current_param_key = PLOT_PARAMS[name]["key"]
            self._update_plot()

    def _on_scale_changed(self):
        """Handle scale selection change."""
        self._current_scale = self.scale_combo.currentData()
        self._update_plot()

    def _update_plot(self):
        """Redraw the plot with current data and settings."""
        self.figure.clear()

        if not self._results:
            # Draw empty placeholder
            ax = self.figure.add_subplot(111)
            ax.set_facecolor("#1e293b")
            ax.text(0.5, 0.5, "请输入高度并点击计算\n以显示可视化图表",
                    ha="center", va="center", transform=ax.transAxes,
                    color="#64748b", fontsize=12)
            ax.set_xlabel("高度 (km)")
            ax.set_ylabel("参数值")
            ax.tick_params(colors="#94a3b8")
            ax.spines["bottom"].set_color("#334155")
            ax.spines["left"].set_color("#334155")
            ax.spines["top"].set_visible(False)
            ax.spines["right"].set_visible(False)
            self.canvas.draw()
            return

        # Extract data
        h_km = np.array([r["z_geom_m"] for r in self._results]) / 1000.0

        if self.multi_check.isChecked():
            # Multi-parameter overlay
            ax = self.figure.add_subplot(111)
            ax.set_facecolor("#1e293b")

            for name, param in PLOT_PARAMS.items():
                key = param["key"]
                values = np.array([r[key] for r in self._results])
                # Determine scale for each parameter
                use_log = param["scale"] == "log"
                if use_log and np.any(values <= 0):
                    values = np.maximum(values, 1e-30)
                ax.plot(h_km, values, color=param["color"], label=name,
                        linewidth=1.5, alpha=0.8)

            ax.set_yscale("log")
            ax.set_xlabel("高度 (km)", color="#94a3b8")
            ax.set_ylabel("参数值 (多曲线叠加)", color="#94a3b8")
            ax.legend(loc="upper right", fontsize=7,
                      facecolor="#1e293b", edgecolor="#334155",
                      labelcolor="#e2e8f0")
        else:
            # Single parameter
            ax = self.figure.add_subplot(111)
            ax.set_facecolor("#1e293b")

            key = self._current_param_key
            values = np.array([r[key] for r in self._results])

            # Find display name
            display_name = key
            for name, param in PLOT_PARAMS.items():
                if param["key"] == key:
                    display_name = name
                    break

            use_log = self._current_scale == "log"
            if use_log:
                min_positive = values[values > 0].min() if np.any(values > 0) else 1e-30
                values = np.maximum(values, min_positive * 0.1)

            color = PLOT_PARAMS.get(display_name, {}).get("color", "#3b82f6")

            ax.plot(h_km, values, color=color, linewidth=2, marker="o",
                    markersize=4, markerfacecolor=color)

            if use_log:
                ax.set_yscale("log")

            ax.set_xlabel("高度 (km)", color="#94a3b8")
            ax.set_ylabel(display_name, color="#94a3b8")
            ax.set_title(f"标准大气参数: {display_name}", color="#e2e8f0", fontsize=12)

        # Common styling
        ax.tick_params(colors="#94a3b8")
        ax.spines["bottom"].set_color("#334155")
        ax.spines["left"].set_color("#334155")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.grid(True, alpha=0.2, color="#475569")

        self.figure.tight_layout()
        self.canvas.draw()

    def get_figure(self) -> Figure:
        """Return the matplotlib figure for export.

        Returns:
            The current matplotlib Figure instance.
        """
        return self.figure

    def clear_plot(self):
        """Clear data and reset plot."""
        self._results = []
        self._update_plot()
```

---

### Task 9: GUI — 导出对话框 (export_dialog.py)

**Files:**
- Create: `src/gui/export_dialog.py`

- [ ] **Step 1: 实现 src/gui/export_dialog.py**

```python
"""Export dialog for saving data and images."""
import os
from typing import List, Dict, Optional

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QComboBox,
    QPushButton, QFileDialog, QSpinBox, QGroupBox, QMessageBox
)
from PyQt6.QtCore import Qt


class ExportDialog(QDialog):
    """Dialog for configuring and executing data/image exports."""

    def __init__(self, results: List[Dict[str, float]], figure,
                 parent=None):
        super().__init__(parent)
        self._results = results
        self._figure = figure
        self._init_ui()

    def _init_ui(self):
        self.setWindowTitle("导出设置")
        self.setMinimumWidth(420)
        self.setModal(True)

        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        # --- Data Export Section ---
        data_group = QGroupBox("📊 数据导出")
        data_layout = QVBoxLayout(data_group)

        fmt_layout = QHBoxLayout()
        fmt_layout.addWidget(QLabel("格式:"))
        self.data_fmt_combo = QComboBox()
        self.data_fmt_combo.addItems(["CSV (.csv)", "Excel (.xlsx)",
                                        "JSON (.json)", "TXT (.txt)"])
        fmt_layout.addWidget(self.data_fmt_combo)
        fmt_layout.addStretch()
        data_layout.addLayout(fmt_layout)

        self.export_data_btn = QPushButton("导出数据...")
        self.export_data_btn.clicked.connect(self._export_data)
        self.export_data_btn.setStyleSheet("""
            QPushButton {
                background-color: #334155;
                color: #e2e8f0;
                padding: 8px;
                border-radius: 4px;
            }
            QPushButton:hover { background-color: #475569; }
        """)
        data_layout.addWidget(self.export_data_btn)

        layout.addWidget(data_group)

        # --- Image Export Section ---
        img_group = QGroupBox("📈 图片导出")
        img_layout = QVBoxLayout(img_group)

        img_fmt_layout = QHBoxLayout()
        img_fmt_layout.addWidget(QLabel("格式:"))
        self.img_fmt_combo = QComboBox()
        self.img_fmt_combo.addItems(["PNG (.png)", "JPG (.jpg)",
                                       "SVG (.svg)", "PDF (.pdf)"])
        img_fmt_layout.addWidget(self.img_fmt_combo)
        img_fmt_layout.addStretch()
        img_layout.addLayout(img_fmt_layout)

        dpi_layout = QHBoxLayout()
        dpi_layout.addWidget(QLabel("DPI:"))
        self.dpi_spin = QSpinBox()
        self.dpi_spin.setRange(72, 600)
        self.dpi_spin.setValue(150)
        dpi_layout.addWidget(self.dpi_spin)
        dpi_layout.addStretch()
        img_layout.addLayout(dpi_layout)

        self.export_img_btn = QPushButton("导出图片...")
        self.export_img_btn.clicked.connect(self._export_image)
        self.export_img_btn.setStyleSheet("""
            QPushButton {
                background-color: #334155;
                color: #e2e8f0;
                padding: 8px;
                border-radius: 4px;
            }
            QPushButton:hover { background-color: #475569; }
        """)
        img_layout.addWidget(self.export_img_btn)

        layout.addWidget(img_group)

        # --- Status label ---
        self.status_label = QLabel("")
        self.status_label.setStyleSheet("color: #22c55e; font-size: 11px;")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.status_label)

        # --- Close ---
        self.close_btn = QPushButton("关闭")
        self.close_btn.clicked.connect(self.accept)
        layout.addWidget(self.close_btn)

    def _export_data(self):
        """Handle data export."""
        fmt_map = {
            "CSV (.csv)": ("csv", "CSV Files (*.csv)"),
            "Excel (.xlsx)": ("xlsx", "Excel Files (*.xlsx)"),
            "JSON (.json)": ("json", "JSON Files (*.json)"),
            "TXT (.txt)": ("txt", "Text Files (*.txt)"),
        }
        fmt_text = self.data_fmt_combo.currentText()
        fmt, filter_str = fmt_map.get(fmt_text, ("csv", "CSV Files (*.csv)"))

        filepath, _ = QFileDialog.getSaveFileName(
            self, "导出数据", f"atmosphere_data.{fmt}", filter_str
        )
        if not filepath:
            return

        try:
            from export.data_export import export_data
            export_data(self._results, filepath, fmt=fmt)
            self.status_label.setText(f"✅ 数据已导出: {os.path.basename(filepath)}")
        except Exception as e:
            QMessageBox.critical(self, "导出失败", str(e))

    def _export_image(self):
        """Handle image export."""
        fmt_map = {
            "PNG (.png)": ("png", "PNG Images (*.png)"),
            "JPG (.jpg)": ("jpg", "JPEG Images (*.jpg)"),
            "SVG (.svg)": ("svg", "SVG Images (*.svg)"),
            "PDF (.pdf)": ("pdf", "PDF Files (*.pdf)"),
        }
        fmt_text = self.img_fmt_combo.currentText()
        fmt, filter_str = fmt_map.get(fmt_text, ("png", "PNG Images (*.png)"))

        filepath, _ = QFileDialog.getSaveFileName(
            self, "导出图片", f"atmosphere_chart.{fmt}", filter_str
        )
        if not filepath:
            return

        try:
            from export.image_export import export_figure
            export_figure(self._figure, filepath, fmt=fmt,
                          dpi=self.dpi_spin.value())
            self.status_label.setText(f"✅ 图片已导出: {os.path.basename(filepath)}")
        except Exception as e:
            QMessageBox.critical(self, "导出失败", str(e))
```

---

### Task 10: GUI — 主窗口 (main_window.py) + 入口 (main.py)

**Files:**
- Create: `src/gui/main_window.py`
- Create: `main.py`

- [ ] **Step 1: 实现 src/gui/main_window.py**

```python
"""Main window with three-panel layout."""
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QSplitter, QLabel, QMessageBox
)
from PyQt6.QtCore import Qt
import numpy as np

from gui.input_panel import InputPanel
from gui.result_table import ResultTable
from gui.plot_panel import PlotPanel
from gui.export_dialog import ExportDialog
from atmosphere import Atmosphere


class MainWindow(QMainWindow):
    """Main application window with three-panel layout."""

    def __init__(self):
        super().__init__()
        self._atmosphere = Atmosphere()
        self._results = []
        self._init_ui()

    def _init_ui(self):
        self.setWindowTitle("弹道标准大气计算器 — 1976 U.S. Standard Atmosphere")
        self.setMinimumSize(1200, 700)
        self.resize(1400, 850)

        # Apply dark theme stylesheet
        self.setStyleSheet("""
            QMainWindow {
                background-color: #0f172a;
            }
            QWidget {
                background-color: #0f172a;
                color: #e2e8f0;
            }
            QGroupBox {
                font-weight: bold;
                border: 1px solid #334155;
                border-radius: 6px;
                margin-top: 8px;
                padding-top: 16px;
                background-color: #1e293b;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 6px;
                color: #e2e8f0;
            }
            QTextEdit {
                background-color: #0f172a;
                border: 1px solid #334155;
                border-radius: 4px;
                color: #e2e8f0;
                padding: 6px;
            }
            QPushButton {
                background-color: #334155;
                color: #e2e8f0;
                border: 1px solid #475569;
                border-radius: 4px;
                padding: 6px 12px;
            }
            QPushButton:hover {
                background-color: #475569;
            }
            QComboBox {
                background-color: #334155;
                color: #e2e8f0;
                border: 1px solid #475569;
                border-radius: 4px;
                padding: 4px 8px;
            }
            QCheckBox {
                color: #e2e8f0;
            }
            QRadioButton {
                color: #e2e8f0;
            }
        """)

        # Central widget with horizontal splitter
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(6, 6, 6, 6)
        main_layout.setSpacing(6)

        # --- Left panel: Input ---
        self.input_panel = InputPanel()
        self.input_panel.compute_requested.connect(self._on_compute)
        self.input_panel.setMaximumWidth(300)
        self.input_panel.setMinimumWidth(250)

        # --- Right side: Table + Plot (vertical split) ---
        right_splitter = QSplitter(Qt.Orientation.Vertical)

        # Results table
        self.result_table = ResultTable()
        right_splitter.addWidget(self.result_table)

        # Plot panel
        self.plot_panel = PlotPanel()
        right_splitter.addWidget(self.plot_panel)

        right_splitter.setStretchFactor(0, 2)  # Table gets 2/5
        right_splitter.setStretchFactor(1, 3)  # Plot gets 3/5

        # --- Add export button to right panel layout ---
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(4)

        # Export toolbar
        export_layout = QHBoxLayout()
        export_label = QLabel("📤 导出:")
        export_label.setStyleSheet("color: #94a3b8;")
        export_layout.addWidget(export_label)
        export_layout.addStretch()

        self.export_data_btn = QPushButton("导出数据")
        self.export_data_btn.clicked.connect(self._open_export_dialog)
        export_layout.addWidget(self.export_data_btn)

        self.export_img_btn = QPushButton("导出图片")
        self.export_img_btn.clicked.connect(self._open_export_dialog)
        export_layout.addWidget(self.export_img_btn)

        right_layout.addLayout(export_layout)
        right_layout.addWidget(right_splitter)

        # --- Assemble main layout ---
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.addWidget(self.input_panel)
        splitter.addWidget(right_widget)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 3)

        main_layout.addWidget(splitter)

        # Status bar
        self.statusBar().showMessage("就绪 — 请输入弹道高度并点击计算")

    def _on_compute(self, heights: list):
        """Handle compute request from input panel.

        Args:
            heights: List of geometric altitudes in meters.
        """
        try:
            heights_array = np.array(sorted(heights))
            self._results = self._atmosphere.compute(heights_array)

            # Update table
            self.result_table.set_results(self._results)

            # Update plot
            self.plot_panel.set_results(self._results)

            # Update status
            count = len(self._results)
            h_min = heights_array.min()
            h_max = heights_array.max()
            self.statusBar().showMessage(
                f"✅ 计算完成: {count} 个高度点 "
                f"({h_min/1000:.1f} ~ {h_max/1000:.1f} km)"
            )

        except Exception as e:
            QMessageBox.critical(self, "计算错误",
                                 f"大气参数计算失败:\n{str(e)}")
            self.statusBar().showMessage("❌ 计算失败")

    def _open_export_dialog(self):
        """Open the export settings dialog."""
        if not self._results:
            QMessageBox.warning(self, "无数据",
                                "请先输入高度数据并计算，再导出。")
            return

        dialog = ExportDialog(self._results, self.plot_panel.get_figure(), self)
        dialog.exec()

    def closeEvent(self, event):
        """Handle window close event."""
        event.accept()
```

- [ ] **Step 2: 实现 main.py（应用入口）**

```python
#!/usr/bin/env python3
"""Ballistic Standard Atmosphere Calculator.

Entry point for the PyQt6 desktop application.
Computes 1976 U.S. Standard Atmosphere parameters for
given geometric altitudes with visualization and export.
"""
import sys
import os

# Ensure project root is on path for imports
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "src"))

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("弹道标准大气计算器")
    app.setOrganizationName("BallisticAtmoCalculator")

    # Apply application-wide dark palette
    app.setStyle("Fusion")

    from gui.main_window import MainWindow
    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
```

- [ ] **Step 3: 验证模块导入**

Run: `cd /home/nvkfnvk/fortran_code/AI_for && PYTHONPATH=src python3 -c "
from atmosphere import Atmosphere
atm = Atmosphere()
r = atm.compute_parameters_at(0.0)
print('T:', r['T_K'], 'K')
print('P:', r['P_Pa'], 'Pa')
print('c:', r['c_ms'], 'm/s')
print('All OK')
"`
Expected: 输出海平面参数，无导入错误

---

### Task 11: 运行与功能验证

**Files:** None

- [ ] **Step 1: 运行所有单元测试**

Run: `cd /home/nvkfnvk/fortran_code/AI_for && python3 -m pytest tests/ -v`
Expected: 所有测试 PASS

- [ ] **Step 2: 验证与参考数据对比**

Run: `cd /home/nvkfnvk/fortran_code/AI_for && python3 -c "
import numpy as np
import sys
sys.path.insert(0, 'src')
from atmosphere import Atmosphere

atm = Atmosphere()

# Test at various altitudes and compare with known values from 1976 standard
test_altitudes = [0, 5000, 10000, 15000, 20000, 30000, 50000, 80000, 100000]
results = atm.compute(np.array(test_altitudes))

print(f'{'Alt(km)':>8s} {'T(K)':>10s} {'P(Pa)':>14s} {'rho(kg/m3)':>14s} {'c(m/s)':>10s} {'mu(kg/ms)':>14s} {'Re/(m*M)':>14s}')
print('-' * 88)
for r in results:
    alt_km = r['z_geom_m'] / 1000.0
    print(f'{alt_km:8.1f} {r[\"T_K\"]:10.3f} {r[\"P_Pa\"]:14.6e} {r[\"rho_kgm3\"]:14.6e} {r[\"c_ms\"]:10.2f} {r[\"mu_kgs\"]:14.6e} {r[\"Re_per_m_per_M\"]:14.4e}')
" 2>&1`
Expected: 输出合理的数值表格

- [ ] **Step 3: 验证导出功能**

Run: `cd /home/nvkfnvk/fortran_code/AI_for && python3 -c "
import sys, os, tempfile
sys.path.insert(0, 'src')
import numpy as np
from atmosphere import Atmosphere
from export.data_export import export_csv, export_json, export_txt

atm = Atmosphere()
results = atm.compute(np.array([0.0, 5000.0, 10000.0]))

# Test CSV export
with tempfile.TemporaryDirectory() as tmpdir:
    export_csv(results, os.path.join(tmpdir, 'test.csv'))
    export_json(results, os.path.join(tmpdir, 'test.json'))
    export_txt(results, os.path.join(tmpdir, 'test.txt'))
    print('CSV size:', os.path.getsize(os.path.join(tmpdir, 'test.csv')))
    print('JSON size:', os.path.getsize(os.path.join(tmpdir, 'test.json')))
    print('TXT size:', os.path.getsize(os.path.join(tmpdir, 'test.txt')))
    print('All exports OK')
" 2>&1`
Expected: 输出文件大小，无错误

---

### Task 12: 最终检查与打包配置

**Files:**
- Create: `README.md`

- [ ] **Step 1: 创建 README.md**

```markdown
# 弹道标准大气计算器

基于 1976 美国标准大气模型（NOAA/NASA/USAF）的桌面计算工具。

## 功能

- 📥 批量弹道高度输入（手动输入 / CSV/Excel/TXT 文件导入）
- 📊 6 项大气参数输出（温度、压强、密度、音速、粘性系数、每米每马赫数雷诺数）
- 📈 交互式可视化（多参数切换、对数/线性坐标、多曲线叠加）
- 📤 数据导出（CSV/Excel/JSON/TXT）
- 🖼️ 图片导出（PNG/JPG/SVG/PDF）
- 🌡️ 覆盖 0–120+ km 高度范围

## 安装

```bash
pip install -r requirements.txt
```

## 运行

```bash
python main.py
```

## 参考

- 1976 U.S. Standard Atmosphere (NOAA/NASA/USAF)
- https://aerospaceweb.org/design/scripts/atmosphere/
```

- [ ] **Step 2: 最终文件清单验证**

Run: `cd /home/nvkfnvk/fortran_code/AI_for && find . -type f -not -path './.superpowers/*' -not -path './docs/*' | sort`
Expected: 所有项目文件完整，无缺失

- [ ] **Step 3: 运行完整测试套件确认全部通过**

Run: `cd /home/nvkfnvk/fortran_code/AI_for && python3 -m pytest tests/ -v 2>&1`
Expected: 所有测试 PASS，无失败
