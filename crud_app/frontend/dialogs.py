"""
PyQt6 dialogs for adding and editing employees
Contains EmployeeDialog class used for both create and update operations
"""
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
                             QLineEdit, QDoubleSpinBox, QDateEdit, QPushButton,
                             QLabel, QMessageBox)
from PyQt6.QtCore import Qt, QDate
from datetime import date
from typing import Optional, Dict, Any


class EmployeeDialog(QDialog):
    """
    Dialog for adding or editing employee information
    Can be used for both create and update operations
    """
    
    def __init__(self, parent=None, employee_data: Optional[Dict[str, Any]] = None):
        """
        Initialize the employee dialog
        
        Args:
            parent: Parent widget
            employee_data: If provided, dialog is in edit mode with pre-filled data
        """
        super().__init__(parent)
        
        # Store employee data if editing
        self.employee_data = employee_data
        self.is_edit_mode = employee_data is not None
        
        # Setup dialog
        self.setup_ui()
        
        # Pre-fill data if editing
        if self.is_edit_mode:
            self.populate_fields()
    
    def setup_ui(self):
        """Setup the user interface"""
        # Set dialog title based on mode
        title = "Edit Employee" if self.is_edit_mode else "Add New Employee"
        self.setWindowTitle(title)
        self.setMinimumWidth(400)
        
        # Create main layout
        layout = QVBoxLayout()
        
        # Create form layout for input fields
        form_layout = QFormLayout()
        
        # First Name (required)
        self.first_name_input = QLineEdit()
        self.first_name_input.setPlaceholderText("Enter first name")
        form_layout.addRow("First Name*:", self.first_name_input)
        
        # Last Name (required)
        self.last_name_input = QLineEdit()
        self.last_name_input.setPlaceholderText("Enter last name")
        form_layout.addRow("Last Name*:", self.last_name_input)
        
        # Email (required)
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("example@email.com")
        form_layout.addRow("Email*:", self.email_input)
        
        # Phone (optional)
        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText("555-0101")
        form_layout.addRow("Phone:", self.phone_input)
        
        # Department (optional)
        self.department_input = QLineEdit()
        self.department_input.setPlaceholderText("e.g., Engineering, Sales")
        form_layout.addRow("Department:", self.department_input)
        
        # Salary (optional)
        self.salary_input = QDoubleSpinBox()
        self.salary_input.setRange(0, 10000000)  # 0 to 10 million
        self.salary_input.setDecimals(2)
        self.salary_input.setPrefix("$ ")
        self.salary_input.setSingleStep(1000)
        self.salary_input.setValue(0)
        form_layout.addRow("Salary:", self.salary_input)
        
        # Hire Date (optional)
        self.hire_date_input = QDateEdit()
        self.hire_date_input.setCalendarPopup(True)
        self.hire_date_input.setDate(QDate.currentDate())
        self.hire_date_input.setDisplayFormat("yyyy-MM-dd")
        form_layout.addRow("Hire Date:", self.hire_date_input)
        
        layout.addLayout(form_layout)
        
        # Add required fields note
        required_label = QLabel("* Required fields")
        required_label.setStyleSheet("color: gray; font-style: italic;")
        layout.addWidget(required_label)
        
        # Add buttons (Save/Cancel)
        button_layout = QHBoxLayout()
        
        # Cancel button
        cancel_button = QPushButton("Cancel")
        cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(cancel_button)
        
        # Save button
        save_button_text = "Update" if self.is_edit_mode else "Create"
        save_button = QPushButton(save_button_text)
        save_button.setDefault(True)  # Make it the default button (Enter key)
        save_button.clicked.connect(self.validate_and_accept)
        button_layout.addWidget(save_button)
        
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def populate_fields(self):
        """Populate form fields with existing employee data"""
        if not self.employee_data:
            return
        
        # Fill in text fields
        self.first_name_input.setText(self.employee_data.get('first_name', ''))
        self.last_name_input.setText(self.employee_data.get('last_name', ''))
        self.email_input.setText(self.employee_data.get('email', ''))
        self.phone_input.setText(self.employee_data.get('phone', '') or '')
        self.department_input.setText(self.employee_data.get('department', '') or '')
        
        # Fill in salary
        salary = self.employee_data.get('salary')
        if salary is not None:
            self.salary_input.setValue(float(salary))
        
        # Fill in hire date
        hire_date = self.employee_data.get('hire_date')
        if hire_date:
            if isinstance(hire_date, str):
                # Parse ISO format date string
                date_obj = date.fromisoformat(hire_date)
                qdate = QDate(date_obj.year, date_obj.month, date_obj.day)
            else:
                qdate = QDate(hire_date.year, hire_date.month, hire_date.day)
            self.hire_date_input.setDate(qdate)
    
    def validate_and_accept(self):
        """Validate input and accept dialog if valid"""
        # Validate required fields
        if not self.first_name_input.text().strip():
            QMessageBox.warning(self, "Validation Error", "First name is required!")
            self.first_name_input.setFocus()
            return
        
        if not self.last_name_input.text().strip():
            QMessageBox.warning(self, "Validation Error", "Last name is required!")
            self.last_name_input.setFocus()
            return
        
        if not self.email_input.text().strip():
            QMessageBox.warning(self, "Validation Error", "Email is required!")
            self.email_input.setFocus()
            return
        
        # Basic email validation
        email = self.email_input.text().strip()
        if '@' not in email or '.' not in email:
            QMessageBox.warning(self, "Validation Error", "Please enter a valid email address!")
            self.email_input.setFocus()
            return
        
        # All validations passed
        self.accept()
    
    def get_employee_data(self) -> Dict[str, Any]:
        """
        Get employee data from form fields
        
        Returns:
            Dictionary containing employee information
        """
        # Get hire date
        qdate = self.hire_date_input.date()
        hire_date = date(qdate.year(), qdate.month(), qdate.day())
        
        # Build employee data dictionary
        data = {
            'first_name': self.first_name_input.text().strip(),
            'last_name': self.last_name_input.text().strip(),
            'email': self.email_input.text().strip(),
            'phone': self.phone_input.text().strip() or None,
            'department': self.department_input.text().strip() or None,
            'salary': self.salary_input.value() if self.salary_input.value() > 0 else None,
            'hire_date': hire_date.isoformat()
        }
        
        return data