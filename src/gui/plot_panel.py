"""Visualization panel with embedded matplotlib charts.

Uses the bundled CJK font (SimHei) configured in main.py for Chinese
text rendering in charts. Qt widget labels are rendered by the system
font engine, also configured in main.py via QFontDatabase.
"""
from typing import List, Dict
import numpy as np
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QComboBox, QLabel, QCheckBox
)
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib
matplotlib.use("QtAgg")


PLOT_PARAMS = {
    "温度 T (K)":         {"key": "T_K",              "color": "#ef4444", "scale": "linear"},
    "压强 P (Pa)":        {"key": "P_Pa",             "color": "#3b82f6", "scale": "log"},
    "密度 ρ (kg/m³)":     {"key": "rho_kgm3",          "color": "#22c55e", "scale": "log"},
    "音速 c (m/s)":       {"key": "c_ms",              "color": "#eab308", "scale": "linear"},
    "粘性 μ (kg/(m·s))":  {"key": "mu_kgs",            "color": "#a855f7", "scale": "linear"},
    "雷诺数 Re/(m·M)":    {"key": "Re_per_m_per_M",    "color": "#f97316", "scale": "log"},
}

SCALE_OPTIONS = {"线性": "linear", "对数": "log"}


class PlotPanel(QWidget):
    """Embedded matplotlib chart panel for atmosphere data visualization."""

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

        # Controls
        controls = QHBoxLayout()
        controls.addWidget(QLabel("参数:"))
        self.param_combo = QComboBox()
        for name in PLOT_PARAMS:
            self.param_combo.addItem(name)
        self.param_combo.currentTextChanged.connect(self._on_param_changed)
        controls.addWidget(self.param_combo)
        controls.addSpacing(12)
        controls.addWidget(QLabel("坐标:"))
        self.scale_combo = QComboBox()
        for name, val in SCALE_OPTIONS.items():
            self.scale_combo.addItem(name, val)
        self.scale_combo.currentIndexChanged.connect(self._on_scale_changed)
        controls.addWidget(self.scale_combo)
        controls.addSpacing(12)
        self.multi_check = QCheckBox("多参数叠加")
        self.multi_check.toggled.connect(self._update_plot)
        controls.addWidget(self.multi_check)
        controls.addStretch()
        layout.addLayout(controls)

        self.figure = Figure(figsize=(8, 5), dpi=100)
        self.figure.set_facecolor("#0f172a")
        self.canvas = FigureCanvas(self.figure)
        self.canvas.setMinimumHeight(250)
        layout.addWidget(self.canvas)
        self._update_plot()

    def set_results(self, results: List[Dict[str, float]]):
        """Set results data and redraw the plot."""
        self._results = results
        self._update_plot()

    def _on_param_changed(self, name: str):
        if name in PLOT_PARAMS:
            self._current_param_key = PLOT_PARAMS[name]["key"]
            self._update_plot()

    def _on_scale_changed(self):
        self._current_scale = self.scale_combo.currentData()
        self._update_plot()

    def _update_plot(self):
        """Redraw the chart with current data and settings."""
        self.figure.clear()

        if not self._results:
            ax = self.figure.add_subplot(111)
            ax.set_facecolor("#1e293b")
            ax.text(0.5, 0.5, "请输入高度并点击计算\n以显示可视化图表",
                    ha="center", va="center", transform=ax.transAxes,
                    color="#64748b", fontsize=12)
            ax.tick_params(colors="#94a3b8")
            for spine in ax.spines.values():
                spine.set_color("#334155")
            ax.spines["top"].set_visible(False)
            ax.spines["right"].set_visible(False)
            self.canvas.draw()
            return

        h_km = np.array([r["z_geom_m"] for r in self._results]) / 1000.0
        ax = self.figure.add_subplot(111)
        ax.set_facecolor("#1e293b")

        if self.multi_check.isChecked():
            # Multi-parameter overlay mode
            for name, param in PLOT_PARAMS.items():
                key = param["key"]
                values = np.array([r[key] for r in self._results])
                use_log = param["scale"] == "log"
                if use_log and np.any(values <= 0):
                    values = np.maximum(values, 1e-30)
                ax.plot(h_km, values, color=param["color"], label=name,
                        linewidth=1.5, alpha=0.8)
            ax.set_yscale("log")
            ax.set_xlabel("高度 (km)", color="#94a3b8")
            ax.set_ylabel("参数值 (多曲线叠加)", color="#94a3b8")
            ax.legend(loc="upper right", fontsize=7,
                      facecolor="#1e293b", edgecolor="#334155", labelcolor="#e2e8f0")
        else:
            # Single parameter mode
            key = self._current_param_key
            values = np.array([r[key] for r in self._results])

            # Find display name for the current parameter
            display_name = key
            for name, param in PLOT_PARAMS.items():
                if param["key"] == key:
                    display_name = name
                    break

            color = PLOT_PARAMS.get(display_name, {}).get("color", "#3b82f6")
            use_log = self._current_scale == "log"
            if use_log:
                min_pos = values[values > 0].min() if np.any(values > 0) else 1e-30
                values = np.maximum(values, min_pos * 0.1)

            ax.plot(h_km, values, color=color, linewidth=2, marker="o",
                    markersize=4, markerfacecolor=color)
            if use_log:
                ax.set_yscale("log")
            ax.set_xlabel("高度 (km)", color="#94a3b8")
            ax.set_ylabel(display_name, color="#94a3b8")
            ax.set_title(f"标准大气参数 — {display_name}", color="#e2e8f0", fontsize=12)

        # Common dark theme styling
        ax.tick_params(colors="#94a3b8")
        for spine in ax.spines.values():
            spine.set_color("#334155")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.grid(True, alpha=0.2, color="#475569")
        self.figure.tight_layout()
        self.canvas.draw()

    def get_figure(self):
        """Return the matplotlib figure (for export)."""
        return self.figure

    def clear_plot(self):
        """Clear data and reset chart."""
        self._results = []
        self._update_plot()
