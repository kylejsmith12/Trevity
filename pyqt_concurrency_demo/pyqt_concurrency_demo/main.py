"""Entry point for the concurrency demo app."""

from PyQt6.QtWidgets import QApplication
from qt_material import apply_stylesheet
from pyqt_concurrency_demo.ui.main_window import MainWindow
import sys

def run():
    app = QApplication(sys.argv)
    # pick a qt-material theme you like
    apply_stylesheet(app, theme="dark_cyan.xml")
    win = MainWindow()
    win.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    run()
