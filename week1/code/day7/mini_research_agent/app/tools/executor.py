
import asyncio

import httpx

from app.models.tool import ToolCall
from app.models.task import TaskRecord
from app.models.response import SearchResponse

from app.tools.paper_search import search_papers
from app.tools.rate_limiter import ArxivRateLimiter


async def execute_tool(
    tool_call: ToolCall,
    task: TaskRecord,
    client: httpx.AsyncClient,
    limiter: ArxivRateLimiter
) -> SearchResponse:

    # 1. 开始任务
    task.start()

    try:
        # 2. 根据工具名称执行对应工具
        if tool_call.tool_name == "search_papers":
            result = await search_papers(
                tool_call.arguments,
                client,
                limiter
            )
        else:
            raise ValueError("不支持的工具")

    except asyncio.CancelledError:
        # 3. 处理异步任务取消
        task.fail("任务被取消")
        raise

    except Exception as e:
        # 4. 记录普通异常
        task.fail(str(e))
        raise

    else:
        # 5. 记录任务成功
        task.succeed()

    return result
