"""
Script to run both backend and frontend
Starts FastAPI backend in a separate process and then launches PyQt6 frontend
"""
import subprocess
import sys
import time
import os
from pathlib import Path


def start_backend():
    """Start the FastAPI backend server"""
    print("🚀 Starting FastAPI backend...")
    
    backend_dir = Path(__file__).parent / "backend"
    
    # Start uvicorn server
    backend_process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "main:app", "--reload", "--host", "127.0.0.1", "--port", "8001"],
        cwd=backend_dir,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    
    print("⏳ Waiting for backend to start...")
    time.sleep(3)  # Give backend time to start
    
    return backend_process


def start_frontend():
    """Start the PyQt6 frontend"""
    print("🖥️  Starting PyQt6 frontend...")
    
    frontend_dir = Path(__file__).parent / "frontend"
    
    # Start frontend
    frontend_process = subprocess.Popen(
        [sys.executable, "main_window.py"],
        cwd=frontend_dir
    )
    
    return frontend_process


def main():
    """Main function to start both backend and frontend"""
    print("=" * 60)
    print("Employee Management System - Starting Application")
    print("=" * 60)
    
    backend_process = None
    frontend_process = None
    
    try:
        # Start backend
        backend_process = start_backend()
        
        # Check if backend started successfully
        if backend_process.poll() is not None:
            print("❌ Backend failed to start!")
            return
        
        print("✅ Backend started successfully!")
        print("📚 API Documentation available at: http://127.0.0.1:8001/docs")
        print()
        
        # Start frontend
        frontend_process = start_frontend()
        
        print("✅ Frontend started successfully!")
        print()
        print("=" * 60)
        print("Application is running!")
        print("Close the PyQt6 window to stop the application")
        print("=" * 60)
        
        # Wait for frontend to close
        frontend_process.wait()
        
    except KeyboardInterrupt:
        print("\n⏹️  Stopping application...")
    
    except Exception as e:
        print(f"❌ Error: {str(e)}")
    
    finally:
        # Cleanup processes
        if backend_process:
            print("Stopping backend...")
            backend_process.terminate()
            backend_process.wait()
        
        if frontend_process and frontend_process.poll() is None:
            print("Stopping frontend...")
            frontend_process.terminate()
            frontend_process.wait()
        
        print("✅ Application stopped")


if __name__ == "__main__":
    main()