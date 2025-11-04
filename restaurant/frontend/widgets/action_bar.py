from PyQt6.QtWidgets import QWidget, QHBoxLayout, QPushButton, QLineEdit
from PyQt6.QtCore import pyqtSignal

class ActionBar(QWidget):
    search_triggered = pyqtSignal(str)
    add_triggered = pyqtSignal()
    remove_triggered = pyqtSignal()
    edit_triggered = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search recipes...")
        self.search_input.returnPressed.connect(self.on_search)

        self.search_button = QPushButton("Search")
        self.search_button.clicked.connect(self.on_search)

        self.add_button = QPushButton("Add")
        self.add_button.clicked.connect(lambda: self.add_triggered.emit())

        self.remove_button = QPushButton("Remove")
        self.remove_button.clicked.connect(lambda: self.remove_triggered.emit())

        self.edit_button = QPushButton("Edit")
        self.edit_button.clicked.connect(lambda: self.edit_triggered.emit())

        layout.addWidget(self.search_input)
        layout.addWidget(self.search_button)
        layout.addWidget(self.add_button)
        layout.addWidget(self.remove_button)
        layout.addWidget(self.edit_button)

    def on_search(self):
        self.search_triggered.emit(self.search_input.text())
