import asyncio

from app.models.task import TaskRecord

async def search(record: TaskRecord):

    record.start()

    try:
        print("开始检索")

        await asyncio.sleep(5)

    except asyncio.CancelledError:
        record.fail("任务被取消")
        print("捕获取消异常")
        raise

    else:
        record.succeed()

async def main():

    record = TaskRecord(task_name="Search_papers")

    # 创建asyncio运行任务
    task = asyncio.create_task(search(record))

    # 等待1秒后取消
    await asyncio.sleep(1)

    print("准备取消任务")
    task.cancel()

    try:
        await task

    except asyncio.CancelledError:
        print("main 捕获取消异常")

    print("业务任务状态：", record.status)
    print("错误信息：", record.error_message)
    print("是否已取消：", task.cancelled())


if __name__ == "__main__":
    asyncio.run(main())