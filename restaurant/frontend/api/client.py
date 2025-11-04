import httpx
import asyncio

BASE_URL = "http://127.0.0.1:8001"

# Singleton AsyncClient to reuse across calls
client: httpx.AsyncClient | None = None

async def get_client() -> httpx.AsyncClient:
    global client
    if client is None:
        client = httpx.AsyncClient(base_url=BASE_URL)
    return client

async def close_client():
    global client
    if client:
        await client.aclose()
        client = None
