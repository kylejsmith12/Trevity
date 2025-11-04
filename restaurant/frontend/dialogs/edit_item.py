from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLabel, QLineEdit, QPushButton

class EditItemDialog(QDialog):
    def __init__(self, current_name, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Edit Menu Item")
        self.setFixedSize(300, 120)

        layout = QVBoxLayout(self)

        layout.addWidget(QLabel("Item Name:"))
        self.item_input = QLineEdit(current_name)
        layout.addWidget(self.item_input)

        self.ok_button = QPushButton("OK")
        self.ok_button.clicked.connect(self.accept)
        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.clicked.connect(self.reject)
        layout.addWidget(self.ok_button)
        layout.addWidget(self.cancel_button)

    def get_new_name(self):
        return self.item_input.text()
