import sys
from PyQt6.QtWidgets import QApplication, QWidget, QVBoxLayout, QLabel, QPushButton

class SimpleWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("QWidget Example")
        self.setGeometry(100, 100, 300, 200)
        
        # Layout
        layout = QVBoxLayout()
        
        # Add widgets
        label = QLabel("This is a simple widget window")
        button = QPushButton("Click Me")
        button.clicked.connect(lambda: label.setText("Button clicked!"))
        
        layout.addWidget(label)
        layout.addWidget(button)
        
        self.setLayout(layout)

app = QApplication(sys.argv)
window = SimpleWidget()
window.show()
sys.exit(app.exec())