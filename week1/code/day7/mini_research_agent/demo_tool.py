
import json

from pydantic import ValidationError

from app.models.request import SearchRequest
from app.models.tool import ToolCall


# 1. 定义模拟论文检索工具
def search_papers(request: SearchRequest) -> str:
    return (
        f"模拟检索：{request.query}，"
        f"返回 {request.top_k} 篇论文"
    )


# 2. 根据工具名称执行对应函数
def execute_tool(tool_call: ToolCall) -> str:

    if tool_call.tool_name == "search_papers":
        return search_papers(tool_call.arguments)

    raise ValueError("不支持的工具")


# 3. 模拟 LLM 生成的工具调用数据
llm_output = """
{
    "tool_name": "search_papers",
    "arguments": {
        "query": "  Spatial    Reasoning  ",
        "top_k": "5"
    }
}
"""


# 4. 解析、校验并执行工具
try:
    tool_call = ToolCall.model_validate_json(llm_output)

    print("校验成功：")
    print(tool_call.model_dump_json(indent=4))

    result = execute_tool(tool_call)

    print("\n执行结果：")
    print(result)

except ValidationError as e:
    print("参数校验失败：")

    for error in e.errors():
        print(error["loc"], error["msg"])


# 5. 查看论文检索工具的参数规范
print("\n工具参数 JSON Schema：")

schema = SearchRequest.model_json_schema()

print(json.dumps(
    schema,
    indent=4,
    ensure_ascii=False
))
