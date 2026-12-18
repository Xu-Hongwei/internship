# Week 1：Python 与 AI 工程基础

## 1. 本周目标

Week 1 的核心目标是：

> 补齐 LLM / Agent 实习中真正会用到的 Python 工程能力，并完成一个规范的 `mini_ai_service` 项目。

本周重点覆盖：

- Python `typing`
- `dataclass`
- Pydantic
- `async / await`
- `asyncio`
- HTTP / REST API
- JSON
- FastAPI
- Exception Handling
- Logging
- `.env`
- Configuration
- pytest
- Git
- Docker

最终目标不是“学会几个语法”，而是能够独立搭建一个可运行、可测试、可部署的 AI Service。

---

## 2. Week 1 总体安排

| 天数 | 学习主题 | 重点内容 | 当天产出 |
|---|---|---|---|
| Day 1 | Python 类型与数据模型 | `typing`、`dataclass`、Pydantic | 定义 `ChatRequest`、`ChatResponse`、`ToolCall` |
| Day 2 | 异步编程 | `async`、`await`、`asyncio`、并发任务 | 模拟并发调用多个 Tool / API |
| Day 3 | HTTP / REST API | HTTP 请求、JSON、状态码、请求/响应结构 | 调用一个公开 API，并封装成 Python Client |
| Day 4 | FastAPI | Router、Request / Response、Pydantic 集成 | 实现 `POST /chat` |
| Day 5 | AI 工程化 | Exception、Logging、`.env`、Configuration | 完善配置、日志、异常处理 |
| Day 6 | 测试与部署 | pytest、Git、Docker | 编写测试 + Dockerfile |
| Day 7 | 综合项目 | 整合前 6 天内容 | 完整 `mini_ai_service` |

---

# 3. Day 1：Typing + Dataclass + Pydantic

## 学习内容

重点掌握：

```text
typing
dataclass
Pydantic BaseModel
Field
Optional / Union
list / dict 类型
model_dump()
model_dump_json()
ValidationError
```

需要理解三者的区别：

```text
typing
= 描述类型

dataclass
= 描述 Python 数据对象

Pydantic
= 描述 + 验证外部数据
```

### 示例

```python
from pydantic import BaseModel


class ChatRequest(BaseModel):
    query: str


class ChatResponse(BaseModel):
    answer: str
```

进一步定义 Tool Call：

```python
from typing import Any

from pydantic import BaseModel


class ToolCall(BaseModel):
    tool_name: str
    arguments: dict[str, Any]
```

示例：

```python
tool_call = ToolCall(
    tool_name="search",
    arguments={
        "query": "DINOv3 retrieval",
        "top_k": 5,
    },
)

print(tool_call.model_dump())
print(tool_call.model_dump_json())
```

## 当天任务

创建：

```text
week1/
└── day1_models.py
```

实现：

```text
ChatRequest
ChatResponse
ToolCall
```

并主动测试错误输入，观察 Pydantic 的校验行为。

---

# 4. Day 2：async / await 与异步编程

这是 Week 1 最重要的内容之一。

## 学习内容

```text
同步 vs 异步

async def
await

Coroutine
Task
Event Loop

asyncio.run()
asyncio.create_task()
asyncio.gather()

并发 vs 并行
```

## 核心实验

比较：

```text
串行调用 3 个 API

vs

并发调用 3 个 API
```

示例：

```python
results = await asyncio.gather(
    search_google(),
    search_github(),
    search_paper(),
)
```

理解为什么 Agent 经常需要异步：

```text
Agent
 ├── Search API
 ├── Database
 ├── GitHub
 ├── LLM API
 └── MCP
```

这些任务很多时候都属于 I/O Bound，非常适合并发执行。

## 当天任务

实现：

```text
async_search()
async_call_llm()
async_tool_a()
async_tool_b()
```

然后分别测试：

```text
串行执行时间
并发执行时间
```

---

# 5. Day 3：HTTP / REST API / JSON

## 学习内容

理解一次 API 调用的基本流程：

```text
Client
   ↓
HTTP Request
   ↓
Server
   ↓
JSON
   ↓
HTTP Response
```

掌握：

```text
GET
POST

Header
Body
Query Parameters

Status Code

200
400
404
422
500

JSON serialize
JSON deserialize
```

Python 中重点使用：

```text
requests
httpx
```

尤其关注 `httpx` 的异步能力：

```python
import httpx


async with httpx.AsyncClient() as client:
    response = await client.get(url)
```

## 当天任务

选择一个公开 API：

```text
Python
   ↓
发送 HTTP Request
   ↓
获得 JSON
   ↓
解析数据
   ↓
封装为函数 / Client
```

目标结构：

```python
async def search(query: str) -> dict:
    ...
```

---

# 6. Day 4：FastAPI

正式开始搭建 AI Service。

## 学习内容

```text
FastAPI()

@app.get
@app.post

Path Parameter
Query Parameter
Request Body

Pydantic Request
Pydantic Response

HTTPException

async endpoint
```

## 核心接口

实现：

```http
POST /chat
```

输入：

```json
{
  "query": "hello"
}
```

输出：

```json
{
  "answer": "hello"
}
```

示例：

```python
from fastapi import FastAPI
from pydantic import BaseModel


app = FastAPI()


class ChatRequest(BaseModel):
    query: str


class ChatResponse(BaseModel):
    answer: str


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    return ChatResponse(answer=request.query)
```

## 当天任务

完成：

```text
POST /chat
GET /health
```

并通过 Swagger UI 测试接口。

---

# 7. Day 5：配置、日志与异常处理

这一部分重点解决：

> 如何把“能跑的科研代码”变成“可维护的工程代码”。

## 学习内容

```text
.env
环境变量

config.py

logging

try / except

自定义 Exception

API Error Handling
```

项目逐渐调整为：

```text
mini_ai_service/
│
├── app/
│   ├── api.py
│   ├── config.py
│   ├── models.py
│   └── services/
```

### 日志示例

```python
try:
    result = await call_llm()
except TimeoutError:
    logger.exception("LLM request timeout")
```

避免大量使用：

```python
print("error")
```

## 当天任务

实现：

```text
环境变量读取
API Key 配置
日志系统
统一异常处理
```

---

# 8. Day 6：pytest + Git + Docker

## 8.1 pytest

学习：

```text
test function
assert
fixture
mock
async test
FastAPI TestClient
```

示例：

```python
def test_chat():
    response = client.post(
        "/chat",
        json={"query": "hello"},
    )

    assert response.status_code == 200
```

需要至少测试：

```text
正常请求
非法参数
空 query
服务异常
```

---

## 8.2 Git

至少熟悉：

```bash
git init
git add
git commit
git branch
git switch
git merge
git pull
git push
```

理解：

```text
working tree
staging area
commit
branch
remote
```

同时准备：

```text
.gitignore
```

不要提交：

```text
.env
__pycache__/
.venv/
IDE 配置
日志文件
```

---

## 8.3 Docker

理解：

```text
Image
Container
Dockerfile
Port Mapping
Volume
Environment Variable
```

最终能够执行：

```bash
docker build -t mini-ai-service .
docker run -p 8000:8000 mini-ai-service
```

---

# 9. Day 7：综合项目 Mini AI Service

## 最终项目结构

```text
mini_ai_service/
│
├── app/
│   ├── __init__.py
│   ├── api.py
│   ├── config.py
│   ├── models.py
│   │
│   └── services/
│       ├── __init__.py
│       ├── chat.py
│       └── search.py
│
├── tests/
│   └── test_api.py
│
├── .env
├── .gitignore
├── requirements.txt
├── Dockerfile
└── README.md
```

## 最终流程

```text
User
 │
 ↓
POST /chat
 │
 ↓
FastAPI
 │
 ↓
Pydantic Validation
 │
 ↓
Chat Service
 │
 ├── async Search
 │
 └── async LLM
 │
 ↓
ChatResponse
 │
 ↓
JSON
```

---

# 10. Week 1 最终验收

本周结束后，需要能够独立解释：

```text
async / await

Pydantic

FastAPI

HTTP Request

JSON Schema

Exception Handling

Logging
```

同时需要具备以下实际能力：

1. 能从零搭建一个 FastAPI 项目。
2. 能使用 Pydantic 定义 Request、Response 和 Tool 参数 Schema。
3. 能使用 `async / await` 编写异步函数。
4. 能使用 `asyncio.gather()` 并发执行多个 I/O 任务。
5. 能调用 HTTP API 并解析 JSON。
6. 能正确组织配置、环境变量、日志与异常处理。
7. 能使用 pytest 对 API 进行基础测试。
8. 能使用 Git 管理项目。
9. 能通过 Docker 运行项目。

---

# 11. 时间安排建议

建议每天投入约：

```text
2 ~ 3 小时
```

Day 1 ~ Day 6：

```text
约 1 h
学习 / 理解

+

约 1 ~ 2 h
Coding / 实验
```

Day 7：

```text
不学习大量新知识

重点：

整合
重构
测试
README
复盘
```

总体仍坚持：

```text
学习 : Coding
≈
4 : 6
```

---

# 12. Week 1 与后续路线的关系

```text
Week 1
Python / Async / API / FastAPI
          ↓
Week 5
Retrieval / RAG
          ↓
Week 7
Tool Calling Agent
          ↓
Week 8
Agent Workflow
          ↓
Week 9
MCP
```

Week 1 看起来偏工程，但后续：

```text
LLM API
Tool Calling
Agent Loop
RAG Service
MCP Client
MCP Server
Agent Evaluation
```

都会直接建立在这些能力之上。

因此 Week 1 的目标不是单独“学习 Python”，而是提前建立后续 LLM / Agent 项目所需要的工程基础。
