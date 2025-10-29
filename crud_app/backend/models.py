"""
SQLModel database models
These models define both the database schema and API validation
"""
from sqlmodel import SQLModel, Field
from datetime import date, datetime
from typing import Optional


class EmployeeBase(SQLModel):
    """
    Base model with shared fields for Employee
    This is inherited by other models to avoid duplication
    """
    first_name: str = Field(max_length=100, description="Employee's first name")
    last_name: str = Field(max_length=100, description="Employee's last name")
    email: str = Field(max_length=150, unique=True, index=True, description="Employee's email address")
    phone: Optional[str] = Field(default=None, max_length=20, description="Employee's phone number")
    department: Optional[str] = Field(default=None, max_length=100, description="Department name")
    salary: Optional[float] = Field(default=None, ge=0, description="Employee's salary (must be >= 0)")
    hire_date: Optional[date] = Field(default=None, description="Date employee was hired")


class Employee(EmployeeBase, table=True):
    """
    Main Employee model - represents the database table
    Inherits all fields from EmployeeBase and adds database-specific fields
    """
    __tablename__ = "employees"
    __table_args__ = {"schema": "trevity"}  # <-- specify your schema here
    
    id: Optional[int] = Field(default=None, primary_key=True, description="Unique employee ID")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Record creation timestamp")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="Record last update timestamp")
    
    class Config:
        """Pydantic configuration"""
        json_schema_extra = {
            "example": {
                "first_name": "John",
                "last_name": "Doe",
                "email": "john.doe@example.com",
                "phone": "555-0101",
                "department": "Engineering",
                "salary": 85000.00,
                "hire_date": "2022-01-15"
            }
        }


class EmployeeCreate(EmployeeBase):
    """
    Model for creating a new employee
    Only includes fields that the user should provide
    Excludes: id, created_at, updated_at (automatically generated)
    """
    pass


class EmployeeUpdate(SQLModel):
    """
    Model for updating an employee
    All fields are optional so users can update only specific fields
    """
    first_name: Optional[str] = Field(default=None, max_length=100)
    last_name: Optional[str] = Field(default=None, max_length=100)
    email: Optional[str] = Field(default=None, max_length=150)
    phone: Optional[str] = Field(default=None, max_length=20)
    department: Optional[str] = Field(default=None, max_length=100)
    salary: Optional[float] = Field(default=None, ge=0)
    hire_date: Optional[date] = None


class EmployeeRead(EmployeeBase):
    """
    Model for reading employee data from API
    Includes all fields that should be returned to the client
    """
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        """Allow reading from ORM objects"""
        from_attributes = True


# =============================================================================
# Additional Model Examples - Uncomment to use
# =============================================================================

# class Product(SQLModel, table=True):
#     """Product model for inventory management"""
#     __tablename__ = "products"
#     
#     id: Optional[int] = Field(default=None, primary_key=True)
#     name: str = Field(max_length=200)
#     description: Optional[str] = None
#     price: float = Field(ge=0)
#     quantity: int = Field(default=0, ge=0)
#     category: Optional[str] = Field(default=None, max_length=100)
#     sku: Optional[str] = Field(default=None, max_length=50, unique=True)
#     created_at: datetime = Field(default_factory=datetime.utcnow)
#     updated_at: datetime = Field(default_factory=datetime.utcnow)


# class Customer(SQLModel, table=True):
#     """Customer model for CRM"""
#     __tablename__ = "customers"
#     
#     id: Optional[int] = Field(default=None, primary_key=True)
#     company_name: Optional[str] = Field(default=None, max_length=200)
#     contact_name: str = Field(max_length=150)
#     email: str = Field(max_length=150, unique=True, index=True)
#     phone: Optional[str] = Field(default=None, max_length=20)
#     address: Optional[str] = None
#     city: Optional[str] = Field(default=None, max_length=100)
#     country: Optional[str] = Field(default=None, max_length=100)
#     created_at: datetime = Field(default_factory=datetime.utcnow)