import asyncio
import httpx
from app.models.request import SearchRequest
from app.tools.paper_search import search_papers
from app.tools.rate_limiter import ArxivRateLimiter


async def main() -> None:

    # 创建检索请求
    request = SearchRequest(
        query="Spatial Reasoning",
        top_k=3,
        sort_by="submittedDate"
    )

    # 创建限流器
    limiter = ArxivRateLimiter()

    # 配置连接池
    limits = httpx.Limits(
        max_connections=1,
        max_keepalive_connections=1,
        keepalive_expiry=30.0
    )

    # 创建共享异步客户端
    async with httpx.AsyncClient(
        timeout=30.0,
        limits=limits,
        follow_redirects=False
    ) as client:

        # 执行论文检索
        response = await search_papers(
            request,
            client,
            limiter
        )


        # 6. 输出结果
        print("检索关键词：", response.request.query)
        print("返回数量：", response.count)
        print(f"检索耗时：{response.elapsed_seconds:.2f}s")

        for i, paper in enumerate(response.papers, start=1):
            print(f"\n第 {i} 篇论文")
            print("标题：", paper.title)
            print("链接：", paper.url)


if __name__ == "__main__":
    asyncio.run(main())