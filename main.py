#!/usr/bin/env python3
"""Ballistic Standard Atmosphere Calculator — entry point."""
import sys
import os

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "src"))

FONTS_DIR = os.path.join(PROJECT_ROOT, "resources", "fonts")
FONT_PATH = os.path.join(FONTS_DIR, "SimHei.ttf")


def _register_fonts():
    """Register the bundled CJK font with Qt and matplotlib.

    Qt: QFontDatabase requires a QApplication instance.
    matplotlib: font registration works standalone.
    """
    # ── matplotlib: register SimHei ───────────────────────────────
    import matplotlib
    matplotlib.use("QtAgg")

    if os.path.isfile(FONT_PATH):
        import matplotlib.font_manager as fm
        fm.fontManager.addfont(FONT_PATH)
        prop = fm.FontProperties(fname=FONT_PATH)
        font_name = prop.get_name()
        matplotlib.rcParams["font.family"] = "sans-serif"
        matplotlib.rcParams["font.sans-serif"] = [font_name, "DejaVu Sans"]

    # ── Qt: register all bundled font files ───────────────────────
    from PyQt6.QtGui import QFontDatabase
    if os.path.isdir(FONTS_DIR):
        for fname in os.listdir(FONTS_DIR):
            if fname.lower().endswith((".ttf", ".ttc", ".otf")):
                QFontDatabase.addApplicationFont(os.path.join(FONTS_DIR, fname))


def main():
    from PyQt6.QtWidgets import QApplication
    app = QApplication(sys.argv)
    app.setApplicationName("弹道标准大气计算器")
    app.setOrganizationName("BallisticAtmoCalculator")
    app.setStyle("Fusion")

    _register_fonts()

    from gui.main_window import MainWindow
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
