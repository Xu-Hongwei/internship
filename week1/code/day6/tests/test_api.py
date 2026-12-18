import pytest
import main

from fastapi.testclient import TestClient
from services.errors import LLMServiceError, LLMTimeoutError


# 每个测试前准备客户端
@pytest.fixture
def client():
    with TestClient(main.app) as test_client:
        yield test_client


# 1. 健康检查

def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


# 2. 正常聊天：Mock LLM

def test_chat_success(client, monkeypatch):
    async def fake_llm(query: str) -> str:
        return f"测试回复：{query}"

    monkeypatch.setattr(main, "generate_answer", fake_llm)

    response = client.post(
        "/chat",
        json={"query": "hello"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "answer": "测试回复：hello"
    }


# 3. 空白输入 → 400

def test_chat_empty(client):
    response = client.post(
        "/chat",
        json={"query": "   "},
    )

    assert response.status_code == 400


# 4. 缺少必填字段 → 422

def test_chat_invalid(client):
    response = client.post(
        "/chat",
        json={"temperature": 0.5},
    )

    assert response.status_code == 422


# 5. LLM 超时 → 504

def test_chat_timeout(client, monkeypatch):
    async def fake_llm(query: str) -> str:
        raise LLMTimeoutError("模拟超时")

    monkeypatch.setattr(main, "generate_answer", fake_llm)

    response = client.post(
        "/chat",
        json={"query": "hello"},
    )

    assert response.status_code == 504


# 6. 模型服务不可用 → 503

def test_chat_service_error(client, monkeypatch):
    async def fake_llm(query: str) -> str:
        raise LLMServiceError("模拟服务失败")

    monkeypatch.setattr(main, "generate_answer", fake_llm)

    response = client.post(
        "/chat",
        json={"query": "hello"},
    )

    assert response.status_code == 503


# 7. 未知错误 → 500

def test_chat_unknown_error(monkeypatch):
    async def fake_llm(query: str) -> str:
        raise ValueError("模拟内部错误")

    monkeypatch.setattr(main, "generate_answer", fake_llm)

    # 不让 TestClient 把服务端异常直接抛给测试函数
    with TestClient(
        main.app,
        raise_server_exceptions=False,
    ) as client:
        response = client.post(
            "/chat",
            json={"query": "hello"},
        )

    assert response.status_code == 500
    assert response.json() == {
        "detail": "服务器内部错误"
    }