
import asyncio
from time import perf_counter

import httpx

from app.models.tool import ToolCall
from app.models.task import TaskRecord

from app.tools.executor import execute_tool
from app.tools.rate_limiter import ArxivRateLimiter


async def main() -> None:

    start = perf_counter()

    # 1. 模拟 LLM 生成的工具调用指令
    raw_calls = [
        {
            "tool_name": "search_papers",
            "arguments": {
                "query": "Spatial Reasoning",
                "top_k": 3
            }
        },
        {
            "tool_name": "search_papers",
            "arguments": {
                "query": "3D Scene Understanding",
                "top_k": 3
            }
        },
        {
            "tool_name": "search_papers",
            "arguments": {
                "query": 'Spatial "Reasoning"',
                "top_k": 3
            }
        }
    ]

    # 2. 校验所有工具调用参数
    tool_calls = [
        ToolCall.model_validate(data)
        for data in raw_calls
    ]

    # 3. 为每次工具调用创建任务记录
    records = [
        TaskRecord(task_name=call.tool_name)
        for call in tool_calls
    ]

    # 4. 创建共享限流器
    limiter = ArxivRateLimiter()

    limits = httpx.Limits(
        max_connections=1,
        max_keepalive_connections=1
    )

    # 5. 创建共享 HTTP 客户端
    async with httpx.AsyncClient(
        timeout=30.0,
        limits=limits,
        follow_redirects=False
    ) as client:

        # 6. 创建所有工具执行协程
        coroutines = [
            execute_tool(call, record, client, limiter)
            for call, record in zip(tool_calls, records)
        ]

        # 7. 执行并收集结果
        results = await asyncio.gather(
            *coroutines,
            return_exceptions=True
        )

    # 8. 汇总任务结果
    for call, record, result in zip(
        tool_calls, records, results
    ):

        print("\n" + "=" * 50)
        print("任务 ID：", record.task_id)
        print("检索关键词：", call.arguments.query)
        print("任务状态：", record.status)
        print("执行耗时：", record.elapsed_seconds)

        if isinstance(result, BaseException):
            print("错误信息：", record.error_message or str(result))
            continue

        print("返回数量：", result.count)

        for paper in result.papers:
            print("-", paper.title)

    print(f"\n总耗时：{perf_counter() - start:.2f}s")


if __name__ == "__main__":
    asyncio.run(main())
