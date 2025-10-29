from PyQt6.QtWidgets import QApplication, QMainWindow
from PyQt6.QtGui import QAction
from PyQt6.QtCore import Qt
import sys

app = QApplication(sys.argv)

app.setAttribute(Qt.ApplicationAttribute.AA_DontUseNativeMenuBar)

app.setApplicationName("PyQt6App")
app.setDesktopFileName("PyQt6App")


window = QMainWindow()
window.setWindowTitle("PyQT6 Application")
window.resize(400, 300)
window.statusBar().showMessage("Welcome to PqQT6 course")
menu_bar = window.menuBar()
file_menu = menu_bar.addMenu("File")

exit_action = QAction("Exit", window)
exit_action.setShortcut("Ctrl+Q") 
exit_action.triggered.connect(window.close)
file_menu.addAction(exit_action)

window.show()

sys.exit(app.exec())