"""
Main PyQt6 application window
Displays employee list and handles CRUD operations
"""
from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QPushButton, QTableWidget, QTableWidgetItem,
                             QMessageBox, QLineEdit, QLabel, QHeaderView,
                             QApplication, QStatusBar)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QIcon
import sys
from typing import List, Dict, Any

# Import from local modules
from api_client import APIClient
from dialogs import EmployeeDialog


class MainWindow(QMainWindow):
    """Main application window for employee management"""
    
    def __init__(self):
        super().__init__()
        
        # Initialize API client
        self.api_client = APIClient(base_url="http://127.0.0.1:8001")
        
        # Store employee data
        self.employees: List[Dict[str, Any]] = []
        
        # Setup UI
        self.setup_ui()
        
        # Check API connection and load data
        QTimer.singleShot(100, self.initial_load)
    
    def setup_ui(self):
        """Setup the user interface"""
        # Window properties
        self.setWindowTitle("Employee Management System")
        self.setGeometry(100, 100, 1200, 700)
        
        # Create central widget and main layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        
        # Title section
        title_layout = QHBoxLayout()
        title_label = QLabel("Employee Management System")
        title_label.setStyleSheet("font-size: 24px; font-weight: bold; padding: 10px;")
        title_layout.addWidget(title_label)
        title_layout.addStretch()
        main_layout.addLayout(title_layout)
        
        # Search and action buttons section
        top_layout = QHBoxLayout()
        
        # Search box
        search_label = QLabel("Search:")
        top_layout.addWidget(search_label)
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search by name, email, or department...")
        self.search_input.setMinimumWidth(300)
        self.search_input.textChanged.connect(self.on_search)
        top_layout.addWidget(self.search_input)
        
        top_layout.addStretch()
        
        # Action buttons
        self.refresh_button = QPushButton("🔄 Refresh")
        self.refresh_button.clicked.connect(self.load_employees)
        top_layout.addWidget(self.refresh_button)
        
        self.add_button = QPushButton("➕ Add Employee")
        self.add_button.clicked.connect(self.add_employee)
        self.add_button.setStyleSheet("background-color: #4CAF50; color: white; padding: 5px 15px;")
        top_layout.addWidget(self.add_button)
        
        main_layout.addLayout(top_layout)
        
        # Table widget for displaying employees
        self.table = QTableWidget()
        self.setup_table()
        main_layout.addWidget(self.table)
        
        # Bottom action buttons
        bottom_layout = QHBoxLayout()
        bottom_layout.addStretch()
        
        self.edit_button = QPushButton("✏️ Edit Selected")
        self.edit_button.clicked.connect(self.edit_employee)
        self.edit_button.setEnabled(False)
        bottom_layout.addWidget(self.edit_button)
        
        self.delete_button = QPushButton("🗑️ Delete Selected")
        self.delete_button.clicked.connect(self.delete_employee)
        self.delete_button.setEnabled(False)
        self.delete_button.setStyleSheet("background-color: #f44336; color: white; padding: 5px 15px;")
        bottom_layout.addWidget(self.delete_button)
        
        main_layout.addLayout(bottom_layout)
        
        # Status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready")
        
        # Connect table selection change
        self.table.itemSelectionChanged.connect(self.on_selection_changed)
    
    def setup_table(self):
        """Configure the table widget"""
        # Define columns
        headers = ["ID", "First Name", "Last Name", "Email", "Phone", 
                  "Department", "Salary", "Hire Date"]
        self.table.setColumnCount(len(headers))
        self.table.setHorizontalHeaderLabels(headers)
        
        # Table properties
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSortingEnabled(True)
        
        # Column sizing
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)  # ID
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)  # First Name
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)  # Last Name
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)  # Email
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)  # Phone
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.Stretch)  # Department
        header.setSectionResizeMode(6, QHeaderView.ResizeMode.ResizeToContents)  # Salary
        header.setSectionResizeMode(7, QHeaderView.ResizeMode.ResizeToContents)  # Hire Date
        
        # Double-click to edit
        self.table.doubleClicked.connect(self.edit_employee)
    
    def initial_load(self):
        """Perform initial API connection check and data load"""
        try:
            # Check API health
            health = self.api_client.health_check()
            self.status_bar.showMessage(f"✅ Connected to API - {health.get('status', 'unknown')}", 3000)
            
            # Load employee data
            self.load_employees()
            
        except Exception as e:
            QMessageBox.critical(
                self,
                "Connection Error",
                f"Failed to connect to the API:\n\n{str(e)}\n\n"
                "Please make sure the FastAPI backend is running:\n"
                "cd backend\n"
                "python main.py"
            )
            self.status_bar.showMessage("❌ Not connected to API")
    
    def load_employees(self, search: str = ""):
        """
        Load employees from API and display in table
        
        Args:
            search: Optional search term to filter results
        """
        try:
            self.status_bar.showMessage("Loading employees...")
            
            # Fetch employees from API
            if search:
                self.employees = self.api_client.get_employees(search=search)
            else:
                self.employees = self.api_client.get_employees()
            
            # Display in table
            self.populate_table()
            
            # Update status bar
            count = len(self.employees)
            search_text = f" (filtered)" if search else ""
            self.status_bar.showMessage(f"✅ Loaded {count} employee(s){search_text}", 3000)
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load employees:\n{str(e)}")
            self.status_bar.showMessage("❌ Failed to load employees")
    
    def populate_table(self):
        """Populate table with employee data"""
        # Disable sorting while populating
        self.table.setSortingEnabled(False)
        
        # Clear existing rows
        self.table.setRowCount(0)
        
        # Add rows
        for employee in self.employees:
            row_position = self.table.rowCount()
            self.table.insertRow(row_position)
            
            # Add data to columns
            self.table.setItem(row_position, 0, QTableWidgetItem(str(employee.get('id', ''))))
            self.table.setItem(row_position, 1, QTableWidgetItem(employee.get('first_name', '')))
            self.table.setItem(row_position, 2, QTableWidgetItem(employee.get('last_name', '')))
            self.table.setItem(row_position, 3, QTableWidgetItem(employee.get('email', '')))
            self.table.setItem(row_position, 4, QTableWidgetItem(employee.get('phone', '') or ''))
            self.table.setItem(row_position, 5, QTableWidgetItem(employee.get('department', '') or ''))
            
            # Format salary
            salary = employee.get('salary')
            salary_text = f"${salary:,.2f}" if salary is not None else ''
            self.table.setItem(row_position, 6, QTableWidgetItem(salary_text))
            
            # Format hire date
            hire_date = employee.get('hire_date')
            hire_date_text = hire_date if hire_date else ''
            self.table.setItem(row_position, 7, QTableWidgetItem(hire_date_text))
        
        # Re-enable sorting
        self.table.setSortingEnabled(True)
    
    def on_search(self, text: str):
        """
        Handle search input changes
        
        Args:
            text: Search text entered by user
        """
        # Only search if text is at least 2 characters or empty (to show all)
        if len(text) >= 2 or len(text) == 0:
            self.load_employees(search=text)
    
    def on_selection_changed(self):
        """Handle table selection changes"""
        has_selection = len(self.table.selectedItems()) > 0
        self.edit_button.setEnabled(has_selection)
        self.delete_button.setEnabled(has_selection)
    
    def get_selected_employee(self) -> Dict[str, Any] | None:
        """
        Get the currently selected employee data
        
        Returns:
            Employee dictionary or None if no selection
        """
        selected_rows = self.table.selectionModel().selectedRows()
        
        if not selected_rows:
            return None
        
        # Get employee ID from first column
        row = selected_rows[0].row()
        employee_id = int(self.table.item(row, 0).text())
        
        # Find employee in stored data
        for employee in self.employees:
            if employee['id'] == employee_id:
                return employee
        
        return None
    
    def add_employee(self):
        """Open dialog to add a new employee"""
        dialog = EmployeeDialog(self)
        if dialog.exec():
            print("dialog: ", dialog)
            print("dialog exec: ", dialog.exec())
            try:
                self.status_bar.showMessage("Creating employee...")
                
                # Get employee data from dialog
                employee_data = dialog.get_employee_data()
                
                # Create employee via API
                created_employee = self.api_client.create_employee(employee_data)
                
                # Reload table
                self.load_employees()
                
                QMessageBox.information(
                    self,
                    "Success",
                    f"Employee '{created_employee['first_name']} {created_employee['last_name']}' created successfully!"
                )
                
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to create employee:\n{str(e)}")
                self.status_bar.showMessage("❌ Failed to create employee")
    
    def edit_employee(self):
        """Open dialog to edit the selected employee"""
        employee = self.get_selected_employee()
        
        if not employee:
            QMessageBox.warning(self, "No Selection", "Please select an employee to edit.")
            return
        
        dialog = EmployeeDialog(self, employee_data=employee)
        
        if dialog.exec():
            try:
                self.status_bar.showMessage("Updating employee...")
                
                # Get updated employee data from dialog
                employee_data = dialog.get_employee_data()
                
                # Update employee via API
                updated_employee = self.api_client.update_employee(
                    employee['id'],
                    employee_data
                )
                
                # Reload table
                self.load_employees()
                
                QMessageBox.information(
                    self,
                    "Success",
                    f"Employee '{updated_employee['first_name']} {updated_employee['last_name']}' updated successfully!"
                )
                
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to update employee:\n{str(e)}")
                self.status_bar.showMessage("❌ Failed to update employee")
    
    def delete_employee(self):
        """Delete the selected employee after confirmation"""
        employee = self.get_selected_employee()
        
        if not employee:
            QMessageBox.warning(self, "No Selection", "Please select an employee to delete.")
            return
        
        # Confirmation dialog
        reply = QMessageBox.question(
            self,
            "Confirm Delete",
            f"Are you sure you want to delete employee:\n\n"
            f"{employee['first_name']} {employee['last_name']}\n"
            f"{employee['email']}\n\n"
            f"This action cannot be undone!",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                self.status_bar.showMessage("Deleting employee...")
                
                # Delete employee via API
                self.api_client.delete_employee(employee['id'])
                
                # Reload table
                self.load_employees()
                
                QMessageBox.information(
                    self,
                    "Success",
                    f"Employee '{employee['first_name']} {employee['last_name']}' deleted successfully!"
                )
                
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to delete employee:\n{str(e)}")
                self.status_bar.showMessage("❌ Failed to delete employee")


def main():
    """Main application entry point"""
    app = QApplication(sys.argv)
    
    # Set application style
    app.setStyle('Fusion')
    
    # Create and show main window
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()