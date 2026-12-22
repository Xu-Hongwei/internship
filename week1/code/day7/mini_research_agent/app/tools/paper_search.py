import xml.etree.ElementTree as ET

from datetime import date, datetime, timezone

from app.models.request import SearchRequest


from app.models.paper import Paper


from time import perf_counter

import httpx

from app.models.response import SearchResponse

from app.tools.rate_limiter import ArxivRateLimiter


ARXIV_API_URL = "https://export.arxiv.org/api/query"


NS = {
    "atom": "http://www.w3.org/2005/Atom"
}

def parse_arxiv_response(xml_data: str | bytes) -> list[Paper]:

    # 将原始的 XML 转化为树形结构
    root = ET.fromstring(xml_data)

    # 检查时候为预期的 Atom 响应
    if root.tag != f"{{{NS['atom']}}}feed":
        raise ValueError("无效的 arxiv XML 响应")

    # 创建论文列表
    papers: list[Paper] = []

    # 遍历所有节点
    for entry in root.findall("atom:entry", NS):

        # 提取论文链接
        url = entry.findtext(
            "atom:id", default="", namespaces=NS
        ).strip()

        if "/api/errors" in url:
            message = entry.findtext(
                "atom:summary", namespaces=NS
            )
            raise ValueError(f"arXiv API 错误：{message}")

        authors = [
            name.text.strip()
            for name in entry.findall("atom:author/atom:name", NS)
            if name.text and name.text.strip()
        ]

        # 构造统一的论文数据
        data = {
            "paper_id": url.partition("/abs/")[2],
            "title": entry.findtext("atom:title", namespaces=NS),
            "authors": authors,
            "abstract": entry.findtext("atom:summary", namespaces=NS),
            "published": entry.findtext("atom:published", namespaces=NS),
            "url": url
        }

        # 4. 使用 Pydantic 校验并转换数据
        paper = Paper.model_validate(data)

        # 5. 保存论文对象
        papers.append(paper)

    return papers

def build_search_query(request: SearchRequest) -> str:

    # 第一版只支持普通关键词短语
    if '"' in request.query or "\\" in request.query:
        raise ValueError("检索关键词暂不支持双引号或者反斜杠")

    search_query = f'all:"{request.query}"'

    # 如果用户制定了日期范围
    if request.start_date is not None or request.end_date is not None:

        today = datetime.now(timezone.utc).date()

        # 未指定起始日期时，使用足够早的日期
        start_date = request.start_date or date(1900, 1, 1)

        # 未指定结束日期时，默认截至今天
        end_date = request.end_date or today

        # 处理单侧日期超出默认边界的情况
        if start_date > end_date:
            if request.start_date is None:
                start_date = end_date
            elif request.end_date is None:
                end_date = start_date

        start = start_date.strftime("%Y%m%d") + "0000"
        end = end_date.strftime("%Y%m%d") + "2359"

        search_query += (
            f" AND submittedDate:[{start} TO {end}]"
        )

    return search_query


def build_search_params(
    request: SearchRequest
) -> dict[str, str | int]:

    return {
        "search_query": build_search_query(request),
        "start": 0,
        "max_results": request.top_k,
        "sortBy": request.sort_by,
        "sortOrder": request.sort_order
    }


async def search_papers(
        request: SearchRequest,
        client: httpx.AsyncClient,
        limiter: ArxivRateLimiter
) -> SearchResponse:

    # 开始计时
    start_time = perf_counter()

    # 构造检索参数
    params = build_search_params(request)

    # 通过限流器发送异步请求
    response = await limiter.get(
        client,
        ARXIV_API_URL,
        params
    )

    # 4. 检查 HTTP 状态码
    response.raise_for_status()

    # 5. 解析 XML 数据
    papers = parse_arxiv_response(response.content)

    # 6. 计算总耗时
    elapsed = perf_counter() - start_time

    # 7. 返回结构化响应
    return SearchResponse(
        request=request,
        papers=papers,
        elapsed_seconds=elapsed,
        source="arxiv"
    )


# def search_papers(request: SearchRequest) -> SearchResponse:

#     # 1. 记录任务计时起点
#     start_time = perf_counter()

#     # 2. 构造 HTTP 请求参数
#     params = build_search_params(request)

#     # 3. 发送网络请求
#     response = httpx.get(
#         ARXIV_API_URL,
#         params=params,
#         timeout=30.0,
#         follow_redirects=True
#     )

#     # 4. 检查 HTTP 状态码
#     response.raise_for_status()

#     # 5. 解析 XML，获得论文对象列表
#     papers = parse_arxiv_response(response.content)

#     # 6. 计算检索总耗时
#     elapsed = perf_counter() - start_time

#     # 7. 封装检索结果
#     return SearchResponse(
#         request=request,
#         papers=papers,
#         elapsed_seconds=elapsed,
#         source="arxiv"
#     )
