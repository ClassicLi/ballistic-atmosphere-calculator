"""Left-side input panel for altitude entry and file import."""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTextEdit, QPushButton,
    QLabel, QFileDialog, QGroupBox, QMessageBox, QRadioButton,
    QButtonGroup
)
from PyQt6.QtCore import pyqtSignal
import os
import re


class InputPanel(QWidget):
    compute_requested = pyqtSignal(list)
    heights_loaded = pyqtSignal(list)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._heights = []
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        input_group = QGroupBox("📥 输入弹道高度")
        input_layout = QVBoxLayout(input_group)

        help_label = QLabel(
            "输入高度值，支持以下格式：\n"
            "  • 米: 5000, 10000, 15000\n"
            "  • 千米: 5 km（自动转换为米）\n"
            "  • 逗号/空格/换行分隔"
        )
        help_label.setStyleSheet("color: #888; font-size: 10px;")
        help_label.setWordWrap(True)
        input_layout.addWidget(help_label)

        self.text_edit = QTextEdit()
        self.text_edit.setPlaceholderText(
            "在此粘贴高度数据...\n例如:\n0\n5000\n10000\n15000\n20000"
        )
        self.text_edit.setMaximumHeight(200)
        self.text_edit.textChanged.connect(self._on_text_changed)
        input_layout.addWidget(self.text_edit)

        btn_layout = QHBoxLayout()
        self.import_btn = QPushButton("📂 导入文件")
        self.import_btn.clicked.connect(self._import_file)
        btn_layout.addWidget(self.import_btn)
        self.clear_btn = QPushButton("清空")
        self.clear_btn.clicked.connect(self._clear_input)
        btn_layout.addWidget(self.clear_btn)
        input_layout.addLayout(btn_layout)
        layout.addWidget(input_group)

        unit_group = QGroupBox("📏 单位系统")
        unit_layout = QVBoxLayout(unit_group)
        self.unit_group = QButtonGroup(self)
        self.si_radio = QRadioButton("SI (米, K, Pa, kg/m³)")
        self.si_radio.setChecked(True)
        self.unit_group.addButton(self.si_radio, 0)
        unit_layout.addWidget(self.si_radio)
        layout.addWidget(unit_group)

        self.compute_btn = QPushButton("▶ 计算大气参数")
        self.compute_btn.setStyleSheet("""
            QPushButton {
                background-color: #2563eb; color: white; font-weight: bold;
                font-size: 14px; padding: 10px; border-radius: 6px;
            }
            QPushButton:hover { background-color: #1d4ed8; }
            QPushButton:disabled { background-color: #475569; color: #94a3b8; }
        """)
        self.compute_btn.clicked.connect(self._on_compute)
        self.compute_btn.setEnabled(False)
        layout.addWidget(self.compute_btn)

        self.count_label = QLabel("已加载: 0 个高度点")
        self.count_label.setStyleSheet("color: #94a3b8; font-size: 11px;")
        layout.addWidget(self.count_label)
        layout.addStretch()

    def _parse_heights_text(self, text: str) -> list:
        text = text.replace(",", " ").replace(";", " ").replace("\n", " ")
        tokens = text.split()
        heights = []
        for token in tokens:
            token = token.strip().lower()
            if not token:
                continue
            km_match = re.match(r'^([\d.]+)\s*km$', token)
            if km_match:
                heights.append(float(km_match.group(1)) * 1000.0)
            else:
                try:
                    val = float(token)
                    if val < 200 and val >= 0:
                        heights.append(val * 1000.0)
                    else:
                        heights.append(val)
                except ValueError:
                    continue
        return heights

    def _on_text_changed(self):
        text = self.text_edit.toPlainText()
        self._heights = self._parse_heights_text(text)
        self.count_label.setText(f"已加载: {len(self._heights)} 个高度点")
        self.compute_btn.setEnabled(len(self._heights) > 0)
        if self._heights:
            self.heights_loaded.emit(self._heights)

    def _import_file(self):
        filepath, _ = QFileDialog.getOpenFileName(
            self, "导入高度数据", os.path.expanduser("~"),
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
                with open(filepath, "r", encoding="utf-8") as f:
                    for line in f:
                        numbers = re.findall(r'[\d.]+', line.strip())
                        if numbers:
                            try:
                                heights.append(float(numbers[0]))
                            except ValueError:
                                pass
            if not heights:
                QMessageBox.warning(self, "导入失败", "未从文件中找到有效的高度数据。")
                return
            self.text_edit.setPlainText("\n".join(f"{h:.1f}" for h in heights))
            self._heights = heights
            self.count_label.setText(f"已加载: {len(self._heights)} 个高度点 (来自文件)")
            self.compute_btn.setEnabled(True)
            self.heights_loaded.emit(self._heights)
        except Exception as e:
            QMessageBox.critical(self, "导入错误", f"文件读取失败:\n{str(e)}")

    def _on_compute(self):
        if self._heights:
            self.compute_requested.emit(self._heights)

    def _clear_input(self):
        self.text_edit.clear()
        self._heights = []
        self.count_label.setText("已加载: 0 个高度点")
        self.compute_btn.setEnabled(False)

    def get_heights(self) -> list:
        return self._heights
