from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    query: str
    temperature: float = Field(default=0.7, ge=0, le=2)


class ChatResponse(BaseModel):
    answer: str