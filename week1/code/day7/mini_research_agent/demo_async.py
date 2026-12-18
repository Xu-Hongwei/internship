import asyncio
import time

async def search_task(name: str, delay: float) -> str:
    print(f"{name} 开始执行")

    # 模拟异步请求
    await asyncio.sleep(delay)

    print(f"{name} 执行完成")

    return f"{name} 执行结果"

async def main() -> None:

    start = time.perf_counter()

    results = await asyncio.gather(
        search_task("任务 A", 3),
        search_task("任务 B", 2),
        search_task("任务 C", 4)
    )

    print(results)

    elapsed = time.perf_counter() - start

    print(f"总耗时： {elapsed:.2f} 秒")

if __name__ == "__main__":
    asyncio.run(main())