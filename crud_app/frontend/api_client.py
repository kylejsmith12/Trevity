"""
API Client for communicating with FastAPI backend
Handles all HTTP requests to the REST API
"""
import httpx
from typing import List, Dict, Any, Optional


class APIClient:
    """
    HTTP client for making requests to the FastAPI backend
    Uses httpx library for synchronous HTTP requests
    """
    
    def __init__(self, base_url: str = "http://127.0.0.1:8001"):
        """
        Initialize API client
        
        Args:
            base_url: Base URL of the FastAPI backend
        """
        self.base_url = base_url
        self.timeout = 30.0  # Request timeout in seconds
        
    def _make_request(
        self,
        method: str,
        endpoint: str,
        data: Optional[Dict[str, Any]] = None,
        params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Internal method to make HTTP requests with error handling
        
        Args:
            method: HTTP method (GET, POST, PUT, DELETE)
            endpoint: API endpoint path
            data: JSON data to send in request body
            params: Query parameters
            
        Returns:
            Response JSON data
            
        Raises:
            Exception: If request fails
        """
        url = f"{self.base_url}{endpoint}"
        
        try:
            with httpx.Client(timeout=self.timeout) as client:
                if method == "GET":
                    response = client.get(url, params=params)
                elif method == "POST":
                    response = client.post(url, json=data)
                elif method == "PUT":
                    response = client.put(url, json=data)
                elif method == "DELETE":
                    response = client.delete(url)
                else:
                    raise ValueError(f"Unsupported HTTP method: {method}")
                
                # Raise exception for bad status codes
                response.raise_for_status()
                
                # Return JSON response
                return response.json()
                
        except httpx.ConnectError:
            raise Exception("Cannot connect to API server. Make sure the backend is running.")
        except httpx.TimeoutException:
            raise Exception("Request timed out. The server might be overloaded.")
        except httpx.HTTPStatusError as e:
            raise Exception(f"HTTP error: {e.response.status_code} - {e.response.text}")
        except Exception as e:
            raise Exception(f"Request failed: {str(e)}")
    
    # =========================================================================
    # HEALTH CHECK
    # =========================================================================
    
    def health_check(self) -> Dict[str, Any]:
        """
        Check if API is healthy and reachable
        
        Returns:
            Health status information
        """
        return self._make_request("GET", "/health")
    
    # =========================================================================
    # EMPLOYEE CRUD OPERATIONS
    # =========================================================================
    
    def get_employees(
        self,
        skip: int = 0,
        limit: int = 100,
        search: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Get list of employees from API
        
        Args:
            skip: Number of records to skip (pagination)
            limit: Maximum number of records to return
            search: Optional search term
            
        Returns:
            List of employee dictionaries
        """
        params = {"skip": skip, "limit": limit}
        if search:
            params["search"] = search
            
        return self._make_request("GET", "/api/employees", params=params)
    
    def get_employee(self, employee_id: int) -> Dict[str, Any]:
        """
        Get a specific employee by ID
        
        Args:
            employee_id: ID of the employee
            
        Returns:
            Employee dictionary
        """
        return self._make_request("GET", f"/api/employees/{employee_id}")
    
    def create_employee(self, employee_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a new employee
        
        Args:
            employee_data: Dictionary containing employee information
            
        Returns:
            Created employee dictionary with ID
        """
        return self._make_request("POST", "/api/employees", data=employee_data)
    
    def update_employee(
        self,
        employee_id: int,
        employee_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Update an existing employee
        
        Args:
            employee_id: ID of the employee to update
            employee_data: Dictionary containing updated employee information
            
        Returns:
            Updated employee dictionary
        """
        return self._make_request(
            "PUT",
            f"/api/employees/{employee_id}",
            data=employee_data
        )
    
    def delete_employee(self, employee_id: int) -> Dict[str, Any]:
        """
        Delete an employee
        
        Args:
            employee_id: ID of the employee to delete
            
        Returns:
            Success message dictionary
        """
        return self._make_request("DELETE", f"/api/employees/{employee_id}")
    
    def get_employee_count(self, search: Optional[str] = None) -> int:
        """
        Get total count of employees
        
        Args:
            search: Optional search term
            
        Returns:
            Total count of employees
        """
        params = {}
        if search:
            params["search"] = search
            
        response = self._make_request("GET", "/api/employees/count", params=params)
        return response.get("count", 0)