import asyncio
from time import perf_counter

from app.models.task import TaskRecord

async def search(
        query: str,
        delay: float,
        task: TaskRecord
) -> str:

    task.start()

    try:
        print(f"开始检索：{query}")

        await asyncio.sleep(delay)

        # 模拟一个任务失败
        if query == "error":
            raise ValueError("模拟检索失败")

        result = f"{query} 的论文检索结果"

    except asyncio.CancelledError:
        task.fail("任务被取消")
        raise

    except Exception as e:
        task.fail(str(e))
        raise

    else:
        task.succeed()

    return result

async def main():

    start = perf_counter()

    queries = [
        ("Spatial Reasoning", 3),
        ("error", 2),
        ("Multimodal Agent", 4)
    ]

    # 创建业务任务记录
    records = [
        TaskRecord(task_name=query)
        for query, _ in queries
    ]

    # 创建协程对象
    coroutines = [
        search(query, delay, record)
        for (query, delay), record in zip(queries, records)
    ]

    # 并发执行所有任务
    results = await asyncio.gather(
        *coroutines,
        return_exceptions=True
    )

    # 汇总任务结果
    for record, result in zip(records, results):

        print(f"\n任务：, {record.task_name}")
        print("状态： ", record.status)
        print("耗时： ", record.elapsed_seconds)

        if isinstance(result, BaseException):
            print("错误： ", result)
        else:
            print("结果: ", result)

    print(f"\n总耗时：{perf_counter() - start:.2f} 秒")

if __name__ == "__main__":
    asyncio.run(main())