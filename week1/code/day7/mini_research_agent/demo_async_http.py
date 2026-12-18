import asyncio
import httpx

from time import perf_counter

from app.models.request import SearchRequest
from app.models.response import SearchResponse

from app.tools.paper_search import (
    ARXIV_API_URL,
    build_search_params,
    parse_arxiv_response
)

async def async_search_papers(
        request: SearchRequest,
        client: httpx.AsyncClient
) -> SearchResponse:

    
    start = perf_counter()

    # 1. 构造请求参数
    params = build_search_params(request)

    # 异步发送http请求
    response = await client.get(
        ARXIV_API_URL,
        params=params
    )

    response.raise_for_status()

    # 解析 XML
    papers = parse_arxiv_response(response.content)

    # 构造响应模型
    return SearchResponse(
        request=request,
        papers=papers,
        elapsed_seconds=perf_counter() - start,
        source="arxiv"
    )

async def main() -> None:

    request = SearchRequest(
        query="Spatial Reasoning",
        top_k=3,
        sort_by="submittedDate"
    )

    # 统一创建异步客户端
    async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:

        result = await async_search_papers(
            request,
            client
        )

        print("客户端已关闭： ", client.is_closed)


        print("论文数量：", result.count)
        print("检索耗时：", result.elapsed_seconds)

        for paper in result.papers:
            print(paper.title)
            print(paper.url)

    print("客户端已关闭：", client.is_closed)

if __name__ == "__main__":
    asyncio.run(main())