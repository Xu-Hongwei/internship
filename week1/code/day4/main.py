from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class ChatRequest(BaseModel):
    query: str

class ChatResponse(BaseModel):
    answer: str

@app.get("/")
async def root():
    print("Hello FastAPI")
    return {"message": "Hello FastAPI"}

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.get("/users/{user_id}")
async def get_user(user_id: int):
    return {"user_id": user_id}

@app.get("/search")
async def search(query: str, top_k: int = 5):
    return {
        "query": query,
        "top_k": top_k,
    }

@app.get("/users/{user_id}/messages")
async def get_messages(user_id: int, limit: int = 10):
    return {
        "user_id": user_id,
        "limit": limit,
    }


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    return ChatResponse(answer=request.query)

@app.post("/users/{user_id}/chat")
async def user_chat(
    user_id: int,
    request: ChatRequest,
    verbose: bool = False,
):
    return {
        "user_id": user_id,
        "query": request.query,
        "verbose": verbose,
    }