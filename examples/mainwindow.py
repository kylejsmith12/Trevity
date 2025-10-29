import sys
from PyQt6.QtWidgets import QApplication, QMainWindow, QTextEdit, QPushButton, QToolBar
from PyQt6.QtGui import QAction

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("QMainWindow Example")
        self.setGeometry(100, 100, 600, 400)
        
        # Central widget
        self.text_edit = QTextEdit()
        self.setCentralWidget(self.text_edit)
        
        # Menu bar
        menu = self.menuBar()
        file_menu = menu.addMenu("File")
        file_menu.addAction("New")
        file_menu.addAction("Open")
        
        # Toolbar
        toolbar = QToolBar("Main Toolbar")
        self.addToolBar(toolbar)
        toolbar.addAction("Save")
        
        # Status bar
        self.statusBar().showMessage("Ready")

app = QApplication(sys.argv)
window = MainWindow()
window.show()
sys.exit(app.exec())