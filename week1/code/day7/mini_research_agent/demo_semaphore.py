import asyncio
from time import perf_counter

async def search(
        name: str,
        semaphore: asyncio.Semaphore
) -> str:

    print(f"{name} 等待执行")

    async with semaphore:

        print(f"{name} 开始执行")

        await asyncio.sleep(2)

        print("执行完成")

        return name

async def main():

    start = perf_counter()

    # 最多允许三个任务同时进入
        
    semaphore = asyncio.Semaphore(3)

    coroutines = [
        search(f"任务 {i + 1}", semaphore)
        for i in range(6)
    ]

    results = await asyncio.gather(*coroutines)

    print(results)
    print(f"总耗时:{perf_counter() - start:.2f} 秒")

if __name__ == "__main__":
    asyncio.run(main())