"""
FastAPI application main file
Defines all API endpoints and application configuration
"""
from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session
from typing import List, Optional

# Import from local modules
from database import create_db_and_tables, get_session
from models import Employee, EmployeeCreate, EmployeeUpdate, EmployeeRead
from config import settings
import crud


# Create FastAPI application instance
app = FastAPI(
    title=settings.API_TITLE,
    version=settings.API_VERSION,
    description="A RESTful API for employee management with full CRUD operations",
    docs_url="/docs",  # Swagger UI documentation
    redoc_url="/redoc"  # ReDoc documentation
)


# Configure CORS (Cross-Origin Resource Sharing)
# This allows the PyQt6 frontend to communicate with the backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,  # Domains that can access the API
    allow_credentials=True,
    allow_methods=["*"],  # Allow all HTTP methods (GET, POST, PUT, DELETE)
    allow_headers=["*"],  # Allow all headers
)


@app.on_event("startup")
def on_startup():
    """
    Run on application startup
    Creates database tables if they don't exist
    """
    print("🚀 Starting up FastAPI application...")
    create_db_and_tables()
    print("✅ Application ready!")


@app.get("/", tags=["Root"])
def read_root():
    """
    Root endpoint - provides API information
    """
    return {
        "message": "Welcome to Employee CRUD API",
        "version": settings.API_VERSION,
        "docs": "/docs",
        "redoc": "/redoc"
    }


@app.get("/health", tags=["Health"])
def health_check():
    """
    Health check endpoint
    Used to verify the API is running
    """
    return {"status": "healthy", "api_version": settings.API_VERSION}


# =============================================================================
# EMPLOYEE CRUD ENDPOINTS
# =============================================================================

@app.post("/api/employees", response_model=EmployeeRead, status_code=201, tags=["Employees"])
def create_employee(
    employee: EmployeeCreate,
    session: Session = Depends(get_session)
):
    """
    Create a new employee
    
    Args:
        employee: Employee data from request body
        session: Database session (injected by FastAPI)
        
    Returns:
        Created employee with ID and timestamps
    """
    try:
        return crud.create_employee(session=session, employee=employee)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/employees", response_model=List[EmployeeRead], tags=["Employees"])
def read_employees(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of records to return"),
    search: Optional[str] = Query(None, description="Search term for filtering"),
    session: Session = Depends(get_session)
):
    """
    Get a list of employees with optional pagination and search
    
    Args:
        skip: Number of records to skip (for pagination)
        limit: Maximum number of records to return
        search: Optional search term to filter by name, email, or department
        session: Database session (injected by FastAPI)
        
    Returns:
        List of employees
    """
    employees = crud.get_employees(
        session=session,
        skip=skip,
        limit=limit,
        search=search
    )
    return employees


@app.get("/api/employees/count", tags=["Employees"])
def get_employee_count(
    search: Optional[str] = Query(None, description="Search term for filtering"),
    session: Session = Depends(get_session)
):
    """
    Get total count of employees
    Useful for pagination in frontend
    
    Args:
        search: Optional search term to filter count
        session: Database session (injected by FastAPI)
        
    Returns:
        Total count of employees
    """
    count = crud.get_employee_count(session=session, search=search)
    return {"count": count}


@app.get("/api/employees/{employee_id}", response_model=EmployeeRead, tags=["Employees"])
def read_employee(
    employee_id: int,
    session: Session = Depends(get_session)
):
    """
    Get a specific employee by ID
    
    Args:
        employee_id: The ID of the employee to retrieve
        session: Database session (injected by FastAPI)
        
    Returns:
        Employee data
        
    Raises:
        HTTPException: 404 if employee not found
    """
    employee = crud.get_employee(session=session, employee_id=employee_id)
    
    if not employee:
        raise HTTPException(status_code=404, detail=f"Employee with ID {employee_id} not found")
    
    return employee


@app.put("/api/employees/{employee_id}", response_model=EmployeeRead, tags=["Employees"])
def update_employee(
    employee_id: int,
    employee: EmployeeUpdate,
    session: Session = Depends(get_session)
):
    """
    Update an existing employee
    
    Args:
        employee_id: The ID of the employee to update
        employee: Updated employee data
        session: Database session (injected by FastAPI)
        
    Returns:
        Updated employee data
        
    Raises:
        HTTPException: 404 if employee not found
    """
    db_employee = crud.update_employee(
        session=session,
        employee_id=employee_id,
        employee_update=employee
    )
    
    if not db_employee:
        raise HTTPException(status_code=404, detail=f"Employee with ID {employee_id} not found")
    
    return db_employee


@app.delete("/api/employees/{employee_id}", tags=["Employees"])
def delete_employee(
    employee_id: int,
    session: Session = Depends(get_session)
):
    """
    Delete an employee
    
    Args:
        employee_id: The ID of the employee to delete
        session: Database session (injected by FastAPI)
        
    Returns:
        Success message
        
    Raises:
        HTTPException: 404 if employee not found
    """
    success = crud.delete_employee(session=session, employee_id=employee_id)
    
    if not success:
        raise HTTPException(status_code=404, detail=f"Employee with ID {employee_id} not found")
    
    return {"message": f"Employee {employee_id} deleted successfully"}


# =============================================================================
# RUN APPLICATION
# =============================================================================

if __name__ == "__main__":
    import uvicorn
    
    # Run the FastAPI application
    uvicorn.run(
        "main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=True,  # Auto-reload on code changes (development only)
        log_level="info"
    )