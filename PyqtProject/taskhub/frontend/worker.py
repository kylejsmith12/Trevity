from PyQt6.QtCore import QThread, pyqtSignal
import asyncio
from .api_client import APIClient
from .models import Task

class TaskLoader(QThread):
    tasks_loaded = pyqtSignal(list)

    def run(self):
        asyncio.run(self._fetch())

    async def _fetch(self):
        api = APIClient()
        tasks = await api.get_tasks()
        self.tasks_loaded.emit(tasks)

class TaskAdder(QThread):
    task_added = pyqtSignal(Task)
    def __init__(self, title: str):
        super().__init__()
        self.title = title

    def run(self):
        asyncio.run(self._add())

    async def _add(self):
        api = APIClient()
        task = await api.add_task(self.title)
        self.task_added.emit(task)
