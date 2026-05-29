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

COLUMN_FORMATS = {
    "z_geom_m": ".1f", "z_geop_m": ".1f", "T_K": ".3f",
    "P_Pa": ".6e", "rho_kgm3": ".6e", "c_ms": ".2f",
    "mu_kgs": ".6e", "Re_per_m_per_M": ".4e",
}


class ResultTable(QTableWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()

    def _init_ui(self):
        self.setColumnCount(len(COLUMNS))
        self.setHorizontalHeaderLabels([c[0] for c in COLUMNS])
        self.setAlternatingRowColors(True)
        self.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        header = self.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        header.setStretchLastSection(True)
        self.verticalHeader().setVisible(False)
        self.setStyleSheet("""
            QTableWidget {
                gridline-color: #334155; background-color: #0f172a;
                alternate-background-color: #1e293b; color: #e2e8f0; font-size: 11px;
            }
            QTableWidget::item:selected { background-color: #2563eb; }
            QHeaderView::section {
                background-color: #1e293b; color: #94a3b8; border: 1px solid #334155;
                padding: 4px; font-weight: bold; font-size: 10px;
            }
        """)

    def set_results(self, results: List[Dict[str, float]]):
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
        self.resizeColumnsToContents()

    def clear_results(self):
        self.setRowCount(0)
