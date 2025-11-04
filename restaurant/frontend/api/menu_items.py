import httpx
import asyncio
import os
from dotenv import load_dotenv

load_dotenv()

API_URL = f"http://{os.getenv('API_HOST', '127.0.0.1')}:{os.getenv('API_PORT', '8001')}"

async def get_menu_items():
    async with httpx.AsyncClient() as client:
        r = await client.get(f"{API_URL}/menu_items/")
        r.raise_for_status()
        return r.json()

async def add_menu_item(category: str, name: str):
    payload = {"category": category, "name": name}
    async with httpx.AsyncClient() as client:
        r = await client.post(f"{API_URL}/menu_items/", json=payload)
        r.raise_for_status()
        return r.json()

async def update_menu_item(item_id: int, new_name: str):
    payload = {"name": new_name}
    async with httpx.AsyncClient() as client:
        r = await client.put(f"{API_URL}/menu_items/{item_id}", json=payload)
        r.raise_for_status()
        return r.json()

async def delete_menu_item(item_id: int):
    async with httpx.AsyncClient() as client:
        r = await client.delete(f"{API_URL}/menu_items/{item_id}")
        r.raise_for_status()
        return r.json()

async def get_recipe(item_id: int):
    async with httpx.AsyncClient() as client:
        r = await client.get(f"{API_URL}/menu_items/{item_id}/recipe")
        r.raise_for_status()
        return r.json()
