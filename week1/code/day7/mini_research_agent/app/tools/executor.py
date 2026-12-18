from app.models.tool import ToolCall
from app.models.task import TaskRecord
from app.models.response import SearchResponse

from app.tools.paper_search import search_papers

def execute_tool(
        tool_call: ToolCall,
        task: TaskRecord
) -> SearchResponse:

    task.start()

    try:
        # 根据工具名称执行对应的工具
        if tool_call.tool_name == "search_papers":
            result = search_papers(tool_call.arguments)
        else:
            raise ValueError("不支持的工具")

    except Exception as e:
        # 记录任务失败
        task.fail(str(e))

        # 将原始异常继续向上传播
        raise

    else:
        # 记录任务成功
        task.succeed()

    return result