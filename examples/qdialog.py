import sys
from PyQt6.QtWidgets import (QApplication, QDialog, QVBoxLayout, 
                              QLabel, QLineEdit, QDialogButtonBox, QPushButton, QWidget)

class LoginDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("QDialog Example")
        
        layout = QVBoxLayout()
        
        # Input fields
        layout.addWidget(QLabel("Username:"))
        self.username = QLineEdit()
        layout.addWidget(self.username)
        
        layout.addWidget(QLabel("Password:"))
        self.password = QLineEdit()
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addWidget(self.password)
        
        # Standard dialog buttons
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | 
            QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        
        self.setLayout(layout)

# Main window to launch dialog
class MainWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Main Window")
        layout = QVBoxLayout()
        
        btn = QPushButton("Open Login Dialog")
        btn.clicked.connect(self.show_dialog)
        layout.addWidget(btn)
        
        self.result_label = QLabel("No login yet")
        layout.addWidget(self.result_label)
        
        self.setLayout(layout)
    
    def show_dialog(self):
        dialog = LoginDialog()
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.result_label.setText(f"Logged in as: {dialog.username.text()}")
        else:
            self.result_label.setText("Login cancelled")

app = QApplication(sys.argv)
window = MainWidget()
window.show()
sys.exit(app.exec())