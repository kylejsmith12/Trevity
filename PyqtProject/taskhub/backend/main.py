from fastapi import FastAPI, HTTPException
from typing import List
from .models import Task
from .database import init_db
from . import crud

app = FastAPI(title="TaskHub API")

@app.on_event("startup")
def on_startup():
    init_db()

@app.get("/tasks", response_model=List[Task])
def list_tasks():
    return crud.get_tasks()

@app.post("/tasks", response_model=Task)
def create_task(task: Task):
    return crud.add_task(task.title)

@app.put("/tasks/{task_id}", response_model=Task)
def toggle_task(task_id: int):
    task = crud.toggle_task(task_id)
    if not task:
        raise HTTPException(404, "Task not found")
    return task
