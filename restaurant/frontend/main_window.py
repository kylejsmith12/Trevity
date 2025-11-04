from PyQt6.QtWidgets import QApplication, QMainWindow
from PyQt6.QtGui import QIcon
import sys

class Window(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setGeometry(100, 100, 1200, 700)

        self.setWindowTitle("Restaraunt Menu")

        


app = QApplication(sys.argv)
window = Window()
window.show()

sys.exit(app.exec())