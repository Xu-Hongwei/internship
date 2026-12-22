import asyncio
from time import perf_counter

import httpx

from app.tools.rate_limiter import ArxivRateLimiter


async def main():

    start = perf_counter()

    # 模拟服务处理请求
    async def mock_handler(
            request: httpx.Request
    ) -> httpx.Response:

        query = request.url.params["search_query"]

        elapsed = perf_counter() - start

        print(f"{elapsed:.2f}s: 发送请求 {query}")

        # 模拟网络响应耗时
        await asyncio.sleep(0.2)

        return httpx.Response(
            status_code=200,
            text=f"{query} 检索成功"
        )

    # 创建共享限流器
    limiter = ArxivRateLimiter()

    # 创建模拟 http 传输层
    transport = httpx.MockTransport(mock_handler)

    async with httpx.AsyncClient(
        transport=transport
    ) as client:

        queries = ["A", "B", "C"]

        coroutines = [
            limiter.get(
                client,
                "https://export.arxiv.org/api/query",
                {"search_query": query}
            )
            for query in queries
        ]

        responses = await asyncio.gather(*coroutines)

        for response in responses:
            print(response.text)

    print(f"总耗时：{perf_counter() - start:.2f}s")


if __name__ == "__main__":
    asyncio.run(main())