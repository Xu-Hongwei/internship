import asyncio
from time import perf_counter

async def search(name: str, delay: float) -> str:

    print(f"{name}：开始执行")

    await asyncio.sleep(delay)

    print(f"{name}：执行完成")

    return f"{name} 的检索结果"

async def main():

    start = perf_counter()

    # 创建并调度两个任务
    task1 = asyncio.create_task(search("任务 A", 3))
    task2 = asyncio.create_task(search("任务 B", 2))

    print("两个 TASK 已创建")

    # 等待任务结果
    result1 = await task1
    result2 = await task2

    print(result1)
    print(result2)

    print(f"总耗时： {perf_counter() - start:.2f}")

if __name__ == "__main__":
    asyncio.run(main())
