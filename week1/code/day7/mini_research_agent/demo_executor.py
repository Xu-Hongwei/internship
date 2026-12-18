import httpx
import xml.etree.ElementTree as ET

from pydantic import ValidationError
from app.models.tool import ToolCall
from app.models.task import TaskRecord
from app.tools.executor import execute_tool


def main() -> None:

    # 模拟LLM输出
    llm_output = """{
        "tool_name": "search_papers",
        "arguments": {
            "query": "Spatial Reasoning",
            "top_k": 3,
            "sort_by": "submittedDate"
        }
    }"""

    # 校验工具调用参数
    try:
        tool_call = ToolCall.model_validate_json(llm_output)

    except ValidationError as e:
        print("工具参数校验失败： ", e)
        return

    # 创建任务记录
    task = TaskRecord(
        task_name=tool_call.tool_name
    )

    # 执行工具
    try:
        response = execute_tool(tool_call, task)

        print("检索关键词： ", response.request.query)
        print("论文数量： ", response.count)

        for i, paper in enumerate(response.papers, start=1):
            print(f"\n第 {i} 篇论文")
            print("标题： ", paper.title)
            print("连接： ", paper.url)

    except httpx.TimeoutException as e:
        print("请求超时： ", e)

    except httpx.HTTPStatusError as e:
        print("Http 状态异常： ", e)

    except httpx.RequestError as e:
        print("网络请求失败： ", e)

    except ET.ParseError as e:
        print("XML 解析失败：", e)

    except ValidationError as e:
        print("论文数据校验失败：", e)

    except ValueError as e:
        print("业务数据异常：", e)

    finally:
        # 无论成功还是失败，都查看任务记录
        print("\n========== 任务记录 ==========")
        print("任务 ID：", task.task_id)
        print("任务名称：", task.task_name)
        print("任务状态：", task.status)
        print("开始时间：", task.started_at)
        print("结束时间：", task.finished_at)
        print("执行耗时：", task.elapsed_seconds)
        print("错误信息：", task.error_message)


if __name__ == "__main__":
    main()
