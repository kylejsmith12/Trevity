"""
Frontend data models
These mirror the backend models for type hints and data validation
"""
from dataclasses import dataclass
from datetime import date, datetime
from typing import Optional


@dataclass
class Employee:
    """
    Employee data class for frontend
    Mirrors the backend Employee model
    """
    id: int
    first_name: str
    last_name: str
    email: str
    phone: Optional[str] = None
    department: Optional[str] = None
    salary: Optional[float] = None
    hire_date: Optional[date] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Employee':
        """
        Create Employee instance from dictionary
        Handles date/datetime string conversion
        
        Args:
            data: Dictionary containing employee data from API
            
        Returns:
            Employee instance
        """
        # Convert date string to date object
        if data.get('hire_date') and isinstance(data['hire_date'], str):
            data['hire_date'] = date.fromisoformat(data['hire_date'])
        
        # Convert datetime strings to datetime objects
        if data.get('created_at') and isinstance(data['created_at'], str):
            data['created_at'] = datetime.fromisoformat(data['created_at'].replace('Z', '+00:00'))
        
        if data.get('updated_at') and isinstance(data['updated_at'], str):
            data['updated_at'] = datetime.fromisoformat(data['updated_at'].replace('Z', '+00:00'))
        
        return cls(**data)
    
    def to_dict(self) -> dict:
        """
        Convert Employee instance to dictionary for API requests
        Excludes id, created_at, updated_at for create/update operations
        
        Returns:
            Dictionary containing employee data
        """
        return {
            'first_name': self.first_name,
            'last_name': self.last_name,
            'email': self.email,
            'phone': self.phone,
            'department': self.department,
            'salary': self.salary,
            'hire_date': self.hire_date.isoformat() if self.hire_date else None
        }
    
    def get_full_name(self) -> str:
        """Get employee's full name"""
        return f"{self.first_name} {self.last_name}"
    
    def get_display_salary(self) -> str:
        """Get formatted salary for display"""
        if self.salary is not None:
            return f"${self.salary:,.2f}"
        return "N/A"
    
    def get_display_hire_date(self) -> str:
        """Get formatted hire date for display"""
        if self.hire_date:
            return self.hire_date.strftime("%Y-%m-%d")
        return "N/A"