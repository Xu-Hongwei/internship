
import httpx
import xml.etree.ElementTree as ET

from pydantic import ValidationError

from app.models.request import SearchRequest
from app.tools.paper_search import search_papers


def main() -> None:

    try:
        # 1. 创建检索请求
        request = SearchRequest.model_validate({
            "query": "Spatial Reasoning",
            "top_k": 5,
            "sort_by": "submittedDate",
            "start_date": "2026-11-01",
            "end_date": "2026-11-30"
        })

        # 2. 调用完整检索工具
        response = search_papers(request)

        # 3. 输出检索结果
        print("检索关键词：", response.request.query)
        print("检索来源：", response.source)
        print("实际论文数量：", response.count)
        print(f"检索耗时：{response.elapsed_seconds:.2f} 秒")

        for i, paper in enumerate(response.papers, start=1):

            print(f"\n第 {i} 篇论文")
            print("标题：", paper.title)
            print("作者：", ", ".join(paper.authors))
            print("日期：", paper.published.date())
            print("链接：", paper.url)

    except httpx.TimeoutException as e:
        print("请求超时：", e)

    except httpx.HTTPStatusError as e:
        print("HTTP 状态异常：", e.response.status_code)

    except httpx.RequestError as e:
        print("网络请求失败：", e)

    except ET.ParseError as e:
        print("XML 解析失败：", e)

    except ValidationError as e:
        print("数据校验失败：", e)

    except ValueError as e:
        print("业务数据异常：", e)


if __name__ == "__main__":
    main()
