import asyncio

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field


app = FastAPI()


class ChatRequest(BaseModel):
    query: str
    temperature: float = Field(default=0.7, ge=0, le=2)


class ChatResponse(BaseModel):
    answer: str


async def generate_answer(query: str) -> str:
    # 模拟异步 LLM API 请求
    await asyncio.sleep(1)
    return f"模拟回复：{query}"


@app.get("/health")
async def health():
    return {"status": "ok"}


users = {
    1001: "Tom",
    1002: "Jack",
}


@app.get("/users/{user_id}")
async def get_user(user_id: int):
    if user_id not in users:
        raise HTTPException(status_code=404, detail="用户不存在")

    return {
        "user_id": user_id,
        "name": users[user_id],
    }


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    # 先进行业务校验
    query = request.query.strip()
    if not query:
        raise HTTPException(status_code=400, detail="query 不能为空")

    # 再调用异步 Service
    answer = await generate_answer(query)
    return ChatResponse(answer=answer)