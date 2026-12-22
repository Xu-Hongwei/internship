import asyncio
from time import perf_counter

import httpx

from app.models.request import SearchRequest
from app.tools.paper_search import search_papers
from app.tools.rate_limiter import ArxivRateLimiter



async def main() -> None:

    start = perf_counter()

    # 定义多个检索关键词
    queries = [
        "Spatial Reasoning",
        "3D Scence Understanding",
        "Multimodal Large Language Models"
    ]

    # 构造多个 SearchRequest
    requests = [
        SearchRequest(
            query=query,
            top_k=3,
            sort_by="submittedDate"
        )
        for query in queries
    ]

    # 创建共享限流器
    limiter = ArxivRateLimiter()

    limits = httpx.Limits(
        max_connections=1,
        max_keepalive_connections=1,
        keepalive_expiry=30.0
    )

    # 创建共享客户端
    async with httpx.AsyncClient(
        timeout=30.0,
        limits=limits,
        follow_redirects=False
    ) as client:

        # 创建协程列表
        coroutines = [
            search_papers(request, client, limiter)
            for request in requests
        ]

        # 6. 执行全部任务并收集结果
        results = await asyncio.gather(
            *coroutines,
            return_exceptions=True
        )

    # 7. 汇总检索结果
    for request, result in zip(requests, results):

        print("\n" + "=" * 50)
        print("检索方向：", request.query)

        if isinstance(result, BaseException):
            print("检索失败：", result)
            continue

        print("返回数量：", result.count)
        print(f"耗时：{result.elapsed_seconds:.2f}s")

        for paper in result.papers:
            print("-", paper.title)

    print(f"\n总耗时：{perf_counter() - start:.2f}s")


if __name__ == "__main__":
    asyncio.run(main())