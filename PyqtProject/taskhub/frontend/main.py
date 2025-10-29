from PyQt6.QtWidgets import QApplication
from qt_material import apply_stylesheet
from frontend.ui_main import MainWindow

if __name__ == "__main__":
    import sys
    app = QApplication(sys.argv)
    apply_stylesheet(app, theme='dark_teal.xml')
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
