
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.models.request import SearchRequest


class ToolCall(BaseModel):

    model_config = ConfigDict(extra="forbid")

    # 工具名称
    tool_name: Literal["search_papers"] = Field(
        description="需要调用的工具名称"
    )

    # 工具调用参数
    arguments: SearchRequest = Field(
        description="论文检索工具的输入参数"
    )
