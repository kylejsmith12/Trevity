import sys
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                              QHBoxLayout, QLabel, QLineEdit, QPushButton, QGroupBox)

class ContactWidget(QWidget):
    """Custom widget for a single contact entry"""
    def __init__(self, name="", email=""):
        super().__init__()
        layout = QHBoxLayout()
        
        self.name_input = QLineEdit(name)
        self.name_input.setPlaceholderText("Name")
        
        self.email_input = QLineEdit(email)
        self.email_input.setPlaceholderText("Email")
        
        delete_btn = QPushButton("Delete")
        delete_btn.clicked.connect(self.deleteLater)
        
        layout.addWidget(QLabel("Name:"))
        layout.addWidget(self.name_input)
        layout.addWidget(QLabel("Email:"))
        layout.addWidget(self.email_input)
        layout.addWidget(delete_btn)
        
        self.setLayout(layout)

class ContactListWidget(QWidget):
    """Widget containing multiple ContactWidgets"""
    def __init__(self):
        super().__init__()
        self.layout = QVBoxLayout()
        
        # Add button at the top - FIX: Use lambda to avoid argument mismatch
        add_btn = QPushButton("Add Contact")
        add_btn.clicked.connect(lambda: self.add_contact())  # <-- FIXED
        self.layout.addWidget(add_btn)
        
        # Container for contacts
        self.contacts_container = QWidget()
        self.contacts_layout = QVBoxLayout()
        self.contacts_container.setLayout(self.contacts_layout)
        self.layout.addWidget(self.contacts_container)
        
        # Add some initial contacts
        self.add_contact("Alice", "alice@example.com")
        self.add_contact("Bob", "bob@example.com")
        
        self.layout.addStretch()
        self.setLayout(self.layout)
    
    def add_contact(self, name="", email=""):
        contact = ContactWidget(name, email)
        self.contacts_layout.addWidget(contact)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Nested Widgets Example")
        self.setGeometry(100, 100, 700, 400)
        
        # Main widget
        main_widget = QWidget()
        main_layout = QHBoxLayout()
        
        # Left side - Contact list (embedded widget)
        contact_group = QGroupBox("Contacts")
        contact_layout = QVBoxLayout()
        self.contact_list = ContactListWidget()
        contact_layout.addWidget(self.contact_list)
        contact_group.setLayout(contact_layout)
        
        # Right side - Info panel (another embedded widget)
        info_group = QGroupBox("Information")
        info_layout = QVBoxLayout()
        info_layout.addWidget(QLabel("This demonstrates:"))
        info_layout.addWidget(QLabel("• ContactWidget (custom widget)"))
        info_layout.addWidget(QLabel("• ContactListWidget (contains ContactWidgets)"))
        info_layout.addWidget(QLabel("• QGroupBox (contains other widgets)"))
        info_layout.addWidget(QLabel("• All embedded in QMainWindow"))
        info_layout.addStretch()
        info_group.setLayout(info_layout)
        
        # Add both groups to main layout
        main_layout.addWidget(contact_group, 2)
        main_layout.addWidget(info_group, 1)
        
        main_widget.setLayout(main_layout)
        self.setCentralWidget(main_widget)

app = QApplication(sys.argv)
window = MainWindow()
window.show()
sys.exit(app.exec())