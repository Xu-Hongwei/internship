# Week 1 · Day 4：FastAPI Part 3

## HTTPException、异常处理与异步 Service 调用

> **学习目标**：掌握 FastAPI 中主动返回业务错误的方法，区分 `raise` 与 `return`，理解 400/404/422 状态码，并将 API Endpoint 与异步 Service 分离。

## 1. 为什么需要 `HTTPException`？

此前我们写过：

```python
@app.post("/chat")
async def chat(request: ChatRequest):
    return {"answer": request.query}
```

如果提交：

```json
{"query": "    "}
```

虽然 `query` 只有空格，但它仍然是一个 `str`，因此简单的 `query: str` 类型校验能够通过。业务上我们通常希望拒绝空白查询。这时就需要**业务校验**：

```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()


class ChatRequest(BaseModel):
    query: str


@app.post("/chat")
async def chat(request: ChatRequest):
    if not request.query.strip():
        raise HTTPException(
            status_code=400,
            detail="query 不能为空",
        )

    return {"answer": request.query}
```

正常输入：

```json
{"query": "hello"}
```

**预期状态码：200**，响应：

```json
{"answer": "hello"}
```

空白输入：

```json
{"query": "    "}
```

**预期状态码：400**，响应：

```json
{"detail": "query 不能为空"}
```

`strip()` 会去掉字符串首尾空白。如果剩下空字符串，则 `not request.query.strip()` 为 `True`。

## 2. `raise HTTPException(...)` 的作用

```python
raise HTTPException(status_code=400, detail="query 不能为空")
```

| 代码 | 含义 |
|---|---|
| `raise` | 抛出异常，中断当前函数的正常执行流程 |
| `HTTPException` | FastAPI 能处理并转换为 HTTP 错误响应的异常 |
| `status_code=400` | HTTP 响应状态码 |
| `detail="..."` | 返回给客户端的错误信息 |

`raise` 本身是 Python 语法，并非 FastAPI 独有：

```python
def divide(a, b):
    if b == 0:
        raise ValueError("除数不能为零")
    return a / b


try:
    print(divide(10, 0))
except ValueError as e:
    print(e)
```

输出：

```text
除数不能为零
```

## 3. `return` 和 `raise` 的区别

- `return`：函数**正常返回**结果。
- `raise`：函数**抛出异常**，不再继续正常执行后续语句。

```python
@app.post("/chat")
async def chat(request: ChatRequest):
    print("开始处理请求")

    if not request.query.strip():
        raise HTTPException(status_code=400, detail="query 不能为空")

    print("准备生成回答")
    return {"answer": request.query}
```

当输入 `{"query": " "}` 时，终端只打印：

```text
开始处理请求
```

客户端收到 **HTTP 400**；`准备生成回答` 不会打印。

特别注意不要写成：

```python
return HTTPException(status_code=400, detail="query 不能为空")  # 错误用法
```

这只是在正常返回一个异常对象，并没有通过 `raise` 触发 FastAPI 的异常响应处理。

## 4. 400、404、422 的区别

| 状态码 | 本节典型场景 | 谁处理 |
|---|---|---|
| **400 Bad Request** | `query` 类型合法，但是只有空白 | 业务代码主动 `raise HTTPException` |
| **404 Not Found** | 所请求的用户 ID 不存在 | 业务代码主动 `raise HTTPException` |
| **422 Unprocessable Entity** | 缺少 Pydantic 必填字段，或字段类型不符合要求 | FastAPI / Pydantic 自动校验后返回 |

这里是教学示例中的约定；真实 API 的业务错误状态码可以依据接口设计而有所不同。

### 404 示例

```python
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
```

请求：`GET /users/1001`

预期状态码：**200**，响应：

```json
{"user_id": 1001, "name": "Tom"}
```

请求：`GET /users/9999`

预期状态码：**404**，响应：

```json
{"detail": "用户不存在"}
```

### 422 示例

如果 `ChatRequest` 定义为：

```python
class ChatRequest(BaseModel):
    query: str
```

但客户端发送：

```json
{"abc": "hello"}
```

因为缺少必填的 `query` 字段，FastAPI 在进入 `chat()` 前就会返回 **HTTP 422**。

## 5. 为什么要引入异步 Service？

原先 `/chat` 的全部逻辑都写在 Endpoint 里：

```python
@app.post("/chat")
async def chat(request: ChatRequest):
    return {"answer": request.query}
```

真实 AI Service 可能还要调用 LLM、搜索接口、数据库或 RAG。为了把 **HTTP 层** 和 **业务逻辑层** 分开，可组织成：

```text
POST /chat
    ↓
FastAPI Endpoint（HTTP / 参数 / 错误）
    ↓
Chat Service（实际业务逻辑）
    ↓
LLM / 搜索 / 数据库
    ↓
Chat Service
    ↓
FastAPI HTTP Response
```

### 模拟异步 Service

```python
import asyncio


async def generate_answer(query: str) -> str:
    # 模拟远程 LLM API 的等待时间
    await asyncio.sleep(1)
    return f"模拟回复：{query}"
```

在普通 Python 脚本中测试：

```python
async def main():
    result = await generate_answer("hello")
    print(result)


asyncio.run(main())
```

输出（等待约一秒）：

```text
模拟回复：hello
```

但**在由 Uvicorn 运行的 FastAPI 模块中不要调用顶层 `asyncio.run()`**；Uvicorn 已经管理 Event Loop。这里只需要在 Endpoint 内写 `await`。

### Endpoint 调用 Service

```python
@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    query = request.query.strip()

    if not query:
        raise HTTPException(status_code=400, detail="query 不能为空")

    answer = await generate_answer(query)
    return ChatResponse(answer=answer)
```

异步调用链：

```text
Uvicorn / Event Loop
    ↓
async chat()
    ↓ await
async generate_answer()
    ↓ await
asyncio.sleep(1)
```

当前请求等待 `sleep()` 时，Event Loop 可以运行其他可执行的协程任务，但不会让当前 `chat()` 跳过等待而提前返回。

## 6. 完整可运行版本：`main.py`

目录：

```text
E:\INTERNSHIP\week1\code\day4\
├── main.py
└── test_client.py     # 可选
```

> 如果原来已经有 `POST /chat` 或 `GET /users/{user_id}`，请**替换旧定义**，避免在同一个 `app` 上重复注册完全相同的路由。

将以下内容保存到 `main.py`：

```python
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
```

在 PowerShell 中：

```powershell
cd E:\INTERNSHIP\week1\code\day4
python -m uvicorn main:app --reload
```

正常情况下终端会看到：

```text
INFO: Uvicorn running on http://127.0.0.1:8000
INFO: Application startup complete.
```

然后访问：

```text
http://127.0.0.1:8000/docs
```

## 7. Swagger UI 实验与预期结果

打开 `/docs` → 展开 `POST /chat` → **Try it out** → 输入 JSON → **Execute**。

### 实验 A：正常输入

```json
{"query": "hello"}
```

预期状态码：**200**。

```json
{"answer": "模拟回复：hello"}
```

### 实验 B：空白输入

```json
{"query": "   "}
```

预期状态码：**400**。

```json
{"detail": "query 不能为空"}
```

### 实验 C：缺少必填字段

```json
{"abc": "hello"}
```

预期状态码：**422**，响应包含缺少 `query` 字段的验证错误信息，例如：

```json
{
  "detail": [
    {
      "type": "missing",
      "loc": ["body", "query"],
      "msg": "Field required",
      "input": {"abc": "hello"}
    }
  ]
}
```

具体错误详情可能随 FastAPI / Pydantic 版本略有差异。

### 实验 D：不存在的用户

请求：

```text
GET /users/9999
```

预期状态码：**404**。

```json
{"detail": "用户不存在"}
```

## 8. 400 和 422 为何不同？

```text
POST /chat
    ↓
FastAPI + Pydantic 校验 ChatRequest
    ├── 缺少 query → HTTP 422，chat() 不执行
    └── 字段类型校验通过
           ↓
         执行 chat()
           ↓
         query.strip()
           ├── 空白 → raise HTTPException(400)
           └── 非空
                 ↓
               await generate_answer()
                 ↓
               HTTP 200
```

- **422**：输入不符合模型要求，通常在进入 Endpoint 前就返回。
- **400**：输入通过模型校验，但被本例的业务逻辑拒绝。

## 9. 代码分层的实际意义

当前：

```text
API Layer：chat()
Service Layer：generate_answer()
```

未来如果要调用真实 LLM API，可以主要替换 Service 的实现，而不必改动 `/chat` 的输入输出契约。随着项目增大，再把 `models.py`、`services/chat.py` 等拆成独立模块。

## 10. 练习：判断打印顺序

```python
async def generate_answer(query: str):
    print("Service 开始")
    await asyncio.sleep(1)
    print("Service 结束")
    return f"模拟回复：{query}"


@app.post("/chat")
async def chat(request: ChatRequest):
    print("Endpoint 开始")

    if not request.query.strip():
        raise HTTPException(status_code=400, detail="query 不能为空")

    answer = await generate_answer(request.query)
    print("Endpoint 结束")
    return {"answer": answer}
```

请求：`{"query": "hello"}`，预期终端打印顺序：

```text
Endpoint 开始
Service 开始
Service 结束
Endpoint 结束
```

请求：`{"query": " "}`，预期终端只打印：

```text
Endpoint 开始
```

并返回 HTTP 400。

## 11. 本节知识总结

| 概念 | 含义 |
|---|---|
| `raise` | 抛出异常，终止当前正常流程 |
| `return` | 正常返回结果 |
| `HTTPException` | FastAPI 中主动产生 HTTP 错误响应 |
| `400` | 本例中用于空白查询等业务无效输入 |
| `404` | 请求的资源不存在 |
| `422` | 请求数据不符合 Pydantic 模型要求 |
| `async Service` | 负责真正的业务逻辑 |
| `await generate_answer()` | Endpoint 等待异步 Service 的结果 |
| `response_model=ChatResponse` | 约束和文档化接口的响应结构 |

**Part 3 验收标准**：能在 Swagger UI 中分别得到 200、400、404、422，并理解 Endpoint 与 Service 的职责差异。

---

## 下一部分

**Day 4 Part 4：项目结构与代码拆分**

```text
mini_ai_service/
├── main.py
├── models.py
└── services/
    └── chat.py
```

把单文件示例逐步整理成可维护的 AI Service 项目。
