import asyncio
import time

async def task(name, seconds):
    print(f"{name} start")

    await asyncio.sleep(seconds)

    print(f"{name} end")

    return name

async def main():
    start = time.perf_counter()

    results = await asyncio.gather(task("A", 2), task("B", 1))

    print(results)
    print(f"time = {time.perf_counter() - start:.2f}s")

asyncio.run(main())