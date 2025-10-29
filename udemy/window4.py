from PyQt6.QtWidgets import QApplication, QWidget, QDialog
from PyQt6.QtGui import QIcon
import sys

class Window(QWidget):
    def __init__(self):
        super().__init__()

        self.setGeometry(200, 200, 700, 400)

        self.setWindowTitle("Python GUI Development")

        # doesn't work on mac
        self.setWindowIcon(QIcon("images/test.jpg"))

        self.setFixedHeight(400)
        self.setFixedWidth(700)

        self.setStyleSheet('background-color:green')
        self.setWhatsThis("test")

app = QApplication(sys.argv)
# sets icon at application level for mac
app.setWindowIcon(QIcon("images/test.jpg"))
window = Window()
window.show()

sys.exit(app.exec())