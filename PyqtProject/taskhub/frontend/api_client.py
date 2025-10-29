import httpx
from .models import Task

BASE_URL = "http://127.0.0.1:8000"

class APIClient:
    async def get_tasks(self) -> list[Task]:
        async with httpx.AsyncClient() as client:
            r = await client.get(f"{BASE_URL}/tasks")
            return [Task(**t) for t in r.json()]

    async def add_task(self, title: str) -> Task:
        async with httpx.AsyncClient() as client:
            r = await client.post(f"{BASE_URL}/tasks", json={"title": title})
            return Task(**r.json())

    async def toggle_task(self, task_id: int) -> Task:
        async with httpx.AsyncClient() as client:
            r = await client.put(f"{BASE_URL}/tasks/{task_id}")
            return Task(**r.json())
