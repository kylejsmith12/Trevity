from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton

class RemoveItemDialog(QDialog):
    def __init__(self, item_name, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Remove Menu Item")
        self.setFixedSize(300, 120)

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel(f"Are you sure you want to delete '{item_name}'?"))

        self.ok_button = QPushButton("OK")
        self.ok_button.clicked.connect(self.accept)
        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.clicked.connect(self.reject)
        layout.addWidget(self.ok_button)
        layout.addWidget(self.cancel_button)
