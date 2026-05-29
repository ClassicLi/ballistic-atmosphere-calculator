"""Export dialog for saving data and images."""
import os
from typing import List, Dict
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QComboBox,
    QPushButton, QFileDialog, QSpinBox, QGroupBox, QMessageBox
)
from PyQt6.QtCore import Qt


class ExportDialog(QDialog):
    def __init__(self, results: List[Dict[str, float]], figure, parent=None):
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

        # Data export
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
        data_layout.addWidget(self.export_data_btn)
        layout.addWidget(data_group)

        # Image export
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
        img_layout.addWidget(self.export_img_btn)
        layout.addWidget(img_group)

        self.status_label = QLabel("")
        self.status_label.setStyleSheet("color: #22c55e; font-size: 11px;")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.status_label)

        self.close_btn = QPushButton("关闭")
        self.close_btn.clicked.connect(self.accept)
        layout.addWidget(self.close_btn)

    def _export_data(self):
        fmt_map = {
            "CSV (.csv)": ("csv", "CSV Files (*.csv)"),
            "Excel (.xlsx)": ("xlsx", "Excel Files (*.xlsx)"),
            "JSON (.json)": ("json", "JSON Files (*.json)"),
            "TXT (.txt)": ("txt", "Text Files (*.txt)"),
        }
        fmt_text = self.data_fmt_combo.currentText()
        fmt, flt = fmt_map[fmt_text]
        filepath, _ = QFileDialog.getSaveFileName(
            self, "导出数据", f"atmosphere_data.{fmt}", flt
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
        fmt_map = {
            "PNG (.png)": ("png", "PNG Images (*.png)"),
            "JPG (.jpg)": ("jpg", "JPEG Images (*.jpg)"),
            "SVG (.svg)": ("svg", "SVG Images (*.svg)"),
            "PDF (.pdf)": ("pdf", "PDF Files (*.pdf)"),
        }
        fmt_text = self.img_fmt_combo.currentText()
        fmt, flt = fmt_map[fmt_text]
        filepath, _ = QFileDialog.getSaveFileName(
            self, "导出图片", f"atmosphere_chart.{fmt}", flt
        )
        if not filepath:
            return
        try:
            from export.image_export import export_figure
            export_figure(self._figure, filepath, fmt=fmt, dpi=self.dpi_spin.value())
            self.status_label.setText(f"✅ 图片已导出: {os.path.basename(filepath)}")
        except Exception as e:
            QMessageBox.critical(self, "导出失败", str(e))
