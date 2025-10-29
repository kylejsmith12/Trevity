"""
CRUD (Create, Read, Update, Delete) operations
Contains all database query functions
"""
from sqlmodel import Session, select
from models import Employee, EmployeeCreate, EmployeeUpdate
from typing import List, Optional
from datetime import datetime


def create_employee(session: Session, employee: EmployeeCreate) -> Employee:
    """
    Create a new employee in the database
    
    Args:
        session: Database session
        employee: EmployeeCreate object with employee data
        
    Returns:
        Created Employee object with ID and timestamps
    """
    # Convert EmployeeCreate to Employee (adds id, created_at, updated_at)
    db_employee = Employee.model_validate(employee)
    
    # Add to session and commit to database
    session.add(db_employee)
    session.commit()
    session.refresh(db_employee)  # Refresh to get the generated ID
    
    print(f"✅ Created employee: {db_employee.first_name} {db_employee.last_name} (ID: {db_employee.id})")
    return db_employee


def get_employee(session: Session, employee_id: int) -> Optional[Employee]:
    """
    Get a single employee by ID
    
    Args:
        session: Database session
        employee_id: The ID of the employee to retrieve
        
    Returns:
        Employee object if found, None otherwise
    """
    employee = session.get(Employee, employee_id)
    
    if employee:
        print(f"✅ Found employee: {employee.first_name} {employee.last_name}")
    else:
        print(f"❌ Employee with ID {employee_id} not found")
    
    return employee


def get_employees(
    session: Session,
    skip: int = 0,
    limit: int = 100,
    search: Optional[str] = None
) -> List[Employee]:
    """
    Get a list of employees with optional pagination and search
    
    Args:
        session: Database session
        skip: Number of records to skip (for pagination)
        limit: Maximum number of records to return
        search: Optional search term to filter by name or email
        
    Returns:
        List of Employee objects
    """
    # Build query
    statement = select(Employee)
    
    # Add search filter if provided
    if search:
        search_term = f"%{search}%"
        statement = statement.where(
            (Employee.first_name.ilike(search_term)) |
            (Employee.last_name.ilike(search_term)) |
            (Employee.email.ilike(search_term)) |
            (Employee.department.ilike(search_term))
        )
    
    # Add pagination
    statement = statement.offset(skip).limit(limit)
    
    # Execute query
    employees = session.exec(statement).all()
    
    print(f"✅ Retrieved {len(employees)} employee(s)")
    return employees


def update_employee(
    session: Session,
    employee_id: int,
    employee_update: EmployeeUpdate
) -> Optional[Employee]:
    """
    Update an existing employee
    
    Args:
        session: Database session
        employee_id: ID of the employee to update
        employee_update: EmployeeUpdate object with fields to update
        
    Returns:
        Updated Employee object if found, None otherwise
    """
    # Get existing employee
    db_employee = session.get(Employee, employee_id)
    
    if not db_employee:
        print(f"❌ Employee with ID {employee_id} not found")
        return None
    
    # Update only the fields that were provided (not None)
    employee_data = employee_update.model_dump(exclude_unset=True)
    
    for key, value in employee_data.items():
        setattr(db_employee, key, value)
    
    # Update the updated_at timestamp
    db_employee.updated_at = datetime.utcnow()
    
    # Commit changes
    session.add(db_employee)
    session.commit()
    session.refresh(db_employee)
    
    print(f"✅ Updated employee: {db_employee.first_name} {db_employee.last_name}")
    return db_employee


def delete_employee(session: Session, employee_id: int) -> bool:
    """
    Delete an employee from the database
    
    Args:
        session: Database session
        employee_id: ID of the employee to delete
        
    Returns:
        True if deleted successfully, False if employee not found
    """
    # Get existing employee
    db_employee = session.get(Employee, employee_id)
    
    if not db_employee:
        print(f"❌ Employee with ID {employee_id} not found")
        return False
    
    # Delete from database
    session.delete(db_employee)
    session.commit()
    
    print(f"✅ Deleted employee: {db_employee.first_name} {db_employee.last_name} (ID: {employee_id})")
    return True


def get_employee_count(session: Session, search: Optional[str] = None) -> int:
    """
    Get the total count of employees
    Useful for pagination in the frontend
    
    Args:
        session: Database session
        search: Optional search term to filter count
        
    Returns:
        Total number of employees
    """
    statement = select(Employee)
    
    # Add search filter if provided
    if search:
        search_term = f"%{search}%"
        statement = statement.where(
            (Employee.first_name.ilike(search_term)) |
            (Employee.last_name.ilike(search_term)) |
            (Employee.email.ilike(search_term)) |
            (Employee.department.ilike(search_term))
        )
    
    employees = session.exec(statement).all()
    count = len(employees)
    
    print(f"✅ Total employee count: {count}")
    return count