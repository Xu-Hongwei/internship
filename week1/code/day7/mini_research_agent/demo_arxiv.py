
import httpx
import xml.etree.ElementTree as ET

from pydantic import ValidationError

from app.tools.paper_search import parse_arxiv_response


url = "https://export.arxiv.org/api/query"

params = {
    "search_query": 'all:"Spatial Reasoning"',
    "start": 0,
    "max_results": 3,
    "sortBy": "submittedDate",
    "sortOrder": "descending"
}


try:
    # 1. 请求真实论文数据
    response = httpx.get(
        url,
        params=params,
        timeout=30.0,
        follow_redirects=True
    )

    response.raise_for_status()

    # 2. 解析 XML 并构建 Paper 对象
    papers = parse_arxiv_response(response.content)

    print(f"共获取 {len(papers)} 篇论文\n")

    # 3. 遍历论文列表
    for i, paper in enumerate(papers, start=1):

        print(f"第 {i} 篇论文")
        print("论文编号：", paper.paper_id)
        print("论文标题：", paper.title)
        print("作者：", ", ".join(paper.authors))
        print("提交日期：", paper.published.date())
        print("论文链接：", paper.url)

        print("-" * 60)

except httpx.TimeoutException as e:
    print("请求超时：", e)

except httpx.HTTPStatusError as e:
    print("HTTP 状态异常：", e.response.status_code)

except httpx.RequestError as e:
    print("网络请求失败：", e)

except ET.ParseError as e:
    print("XML 格式解析失败：", e)

except ValidationError as e:
    print("论文数据校验失败：", e)

except ValueError as e:
    print("论文数据处理失败：", e)
