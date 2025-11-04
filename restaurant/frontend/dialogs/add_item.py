from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLineEdit, QPushButton, QLabel, QComboBox

class AddItemDialog(QDialog):
    def __init__(self, categories=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add Menu Item")
        self.setFixedSize(300, 150)

        layout = QVBoxLayout(self)

        layout.addWidget(QLabel("Category:"))
        self.category_dropdown = QComboBox()
        if categories:
            self.category_dropdown.addItems(categories)
        layout.addWidget(self.category_dropdown)

        layout.addWidget(QLabel("Item Name:"))
        self.item_input = QLineEdit()
        layout.addWidget(self.item_input)

        self.add_button = QPushButton("Add")
        self.add_button.clicked.connect(self.accept)
        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.clicked.connect(self.reject)
        layout.addWidget(self.add_button)
        layout.addWidget(self.cancel_button)

    def get_data(self):
        return self.category_dropdown.currentText(), self.item_input.text()
