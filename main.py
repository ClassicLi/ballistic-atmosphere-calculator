#!/usr/bin/env python3
"""Ballistic Standard Atmosphere Calculator — entry point."""
import sys
import os

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "src"))

from PyQt6.QtWidgets import QApplication


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("弹道标准大气计算器")
    app.setOrganizationName("BallisticAtmoCalculator")
    app.setStyle("Fusion")
    from gui.main_window import MainWindow
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
