import asyncio

async def fetch_data(name, wait_time):
    print(f"Starting {name}")
    await asyncio.sleep(wait_time)
    print(f"Done {name}")

async def main():
    await asyncio.gather(fetch_data("A", 10), fetch_data("B", 2))

asyncio.run(main())
