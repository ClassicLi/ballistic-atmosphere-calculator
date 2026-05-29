"""Main window with three-panel layout."""
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QSplitter, QLabel, QPushButton, QMessageBox
)
from PyQt6.QtCore import Qt
import numpy as np

from gui.input_panel import InputPanel
from gui.result_table import ResultTable
from gui.plot_panel import PlotPanel
from gui.export_dialog import ExportDialog
from atmosphere import Atmosphere


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self._atmosphere = Atmosphere()
        self._results = []
        self._init_ui()

    def _init_ui(self):
        self.setWindowTitle("弹道标准大气计算器 — 1976 U.S. Standard Atmosphere")
        self.setMinimumSize(1200, 700)
        self.resize(1400, 850)

        self.setStyleSheet("""
            QMainWindow { background-color: #0f172a; }
            QWidget { background-color: #0f172a; color: #e2e8f0; }
            QGroupBox {
                font-weight: bold; border: 1px solid #334155;
                border-radius: 6px; margin-top: 8px; padding-top: 16px;
                background-color: #1e293b;
            }
            QGroupBox::title {
                subcontrol-origin: margin; left: 10px; padding: 0 6px; color: #e2e8f0;
            }
            QTextEdit {
                background-color: #0f172a; border: 1px solid #334155;
                border-radius: 4px; color: #e2e8f0; padding: 6px;
            }
            QPushButton {
                background-color: #334155; color: #e2e8f0;
                border: 1px solid #475569; border-radius: 4px; padding: 6px 12px;
            }
            QPushButton:hover { background-color: #475569; }
            QComboBox {
                background-color: #334155; color: #e2e8f0;
                border: 1px solid #475569; border-radius: 4px; padding: 4px 8px;
            }
            QCheckBox { color: #e2e8f0; }
            QRadioButton { color: #e2e8f0; }
        """)

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(6, 6, 6, 6)
        main_layout.setSpacing(6)

        # Left panel
        self.input_panel = InputPanel()
        self.input_panel.compute_requested.connect(self._on_compute)
        self.input_panel.setMaximumWidth(300)
        self.input_panel.setMinimumWidth(250)

        # Right side
        right_splitter = QSplitter(Qt.Orientation.Vertical)
        self.result_table = ResultTable()
        right_splitter.addWidget(self.result_table)
        self.plot_panel = PlotPanel()
        right_splitter.addWidget(self.plot_panel)
        right_splitter.setStretchFactor(0, 2)
        right_splitter.setStretchFactor(1, 3)

        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(4)

        export_layout = QHBoxLayout()
        export_layout.addWidget(QLabel("📤 导出:"))
        export_layout.addStretch()
        self.export_btn = QPushButton("导出...")
        self.export_btn.clicked.connect(self._open_export_dialog)
        export_layout.addWidget(self.export_btn)
        right_layout.addLayout(export_layout)
        right_layout.addWidget(right_splitter)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.addWidget(self.input_panel)
        splitter.addWidget(right_widget)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 3)
        main_layout.addWidget(splitter)

        self.statusBar().showMessage("就绪 — 请输入弹道高度并点击计算")

    def _on_compute(self, heights: list):
        try:
            heights_array = np.array(sorted(heights))
            self._results = self._atmosphere.compute(heights_array)
            self.result_table.set_results(self._results)
            self.plot_panel.set_results(self._results)
            count = len(self._results)
            h_min = heights_array.min()
            h_max = heights_array.max()
            self.statusBar().showMessage(
                f"✅ 计算完成: {count} 个高度点 "
                f"({h_min/1000:.1f} ~ {h_max/1000:.1f} km)"
            )
        except Exception as e:
            QMessageBox.critical(self, "计算错误", f"大气参数计算失败:\n{str(e)}")

    def _open_export_dialog(self):
        if not self._results:
            QMessageBox.warning(self, "无数据", "请先输入高度数据并计算，再导出。")
            return
        dialog = ExportDialog(self._results, self.plot_panel.get_figure(), self)
        dialog.exec()

    def closeEvent(self, event):
        event.accept()
