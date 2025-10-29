from sqlmodel import select
from .models import Task
from .database import get_session

def get_tasks():
    with get_session() as session:
        return session.exec(select(Task)).all()

def add_task(title: str):
    with get_session() as session:
        task = Task(title=title)
        session.add(task)
        session.commit()
        session.refresh(task)
        return task

def toggle_task(task_id: int):
    with get_session() as session:
        task = session.get(Task, task_id)
        if task:
            task.completed = not task.completed
            session.add(task)
            session.commit()
            session.refresh(task)
        return task
