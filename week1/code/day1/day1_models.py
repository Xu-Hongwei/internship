from typing import Any
from pydantic import BaseModel, Field

class ChatRequest(BaseModel):
    query: str 

class ChatResponse(BaseModel):
    answer: str

class ToolCall(BaseModel):
    tool_name: str
    arguments: dict[str, Any]

request = ChatRequest(query="aaa")

response = ChatResponse(answer="bbb")

tool_call = ToolCall(
    tool_name="search",
    arguments={
        "query": "Dinov3",
        "topK": 5,
    },
)

print(request)
print(response)
print(tool_call)
print(tool_call.model_dump())

class SearchPaperRequest(BaseModel):
    query: str
    topK: int = Field(
        default=5,
        ge=1,
        le=20,
    )
    year: int|None

request = SearchPaperRequest(query="dinov3", topK=100, year=2026)
print(request)
print(request.model_dump())
print(request.model_dump_json())