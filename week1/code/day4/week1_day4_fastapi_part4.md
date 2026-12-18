# Week 1 · Day 4：FastAPI

## Part 4：项目结构与代码拆分（API Layer + Service Layer）

> **学习目标**：将 FastAPI 单文件程序拆分成 API 层、数据模型层和业务服务层，理解 Python 跨文件导入，并完成可运行的 `POST /chat` 服务及客户端测试。

---

## 1. 为什么要拆分代码？

前三部分我们已经实现：

- Part 1：FastAPI、Uvicorn、`GET /health`
- Part 2：Path / Query / Body、Pydantic、`POST /chat`
- Part 3：`HTTPException`、业务校验、异步 Service

此前所有内容都放在 `main.py`：

```text
day4/
└── main.py
    ├── FastAPI 应用
    ├── Pydantic 数据模型
    ├── API 接口
    ├── 业务逻辑
    └── 异常处理
```

对于简单练习没有问题，但随着 LLM 调用、RAG 检索、数据库操作和 Agent Tool 增多，单文件会难以维护。

我们的目标是按职责划分代码：

```text
API Layer     → 处理 HTTP 请求与响应
Models        → 定义数据结构与校验规则
Service Layer → 实现业务逻辑
```

---

## 2. 目标项目结构

当前目录：`E:\INTERNSHIP\week1\code\day4`。

将代码整理成：

```text
day4/
├── main.py               # FastAPI 应用、路由
├── models.py             # Pydantic 请求和响应模型
├── test_client.py        # HTTP 客户端测试
└── services/
    ├── __init__.py       # 包初始化文件（可为空）
    └── chat.py           # 聊天业务逻辑
```

| 文件 | 主要职责 |
|---|---|
| `main.py` | 注册路由，解析请求，校验业务条件，组织响应 |
| `models.py` | 定义输入、输出数据结构及其校验规则 |
| `services/chat.py` | 独立执行聊天业务逻辑 |
| `services/__init__.py` | 明确 `services` 的 Python 包结构 |
| `test_client.py` | 作为 Client 发送 HTTP 请求并查看响应 |

---

## 3. 第一步：创建 `models.py`

将原本写在 `main.py` 中的 Pydantic 模型移动到 `models.py`。

**`models.py`**

```python
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    query: str
    temperature: float = Field(
        default=0.7,
        ge=0.0,
        le=2.0,
    )


class ChatResponse(BaseModel):
    answer: str
```

`ChatRequest` 描述请求 Body，例如：

```json
{
  "query": "hello",
  "temperature": 0.5
}
```

`ChatResponse` 描述成功响应的数据，例如：

```json
{
  "answer": "模拟回复：hello"
}
```

### 如何在其他文件使用这些类？

```python
from models import ChatRequest, ChatResponse
```

含义：从当前可导入的 `models.py` 模块中，导入 `ChatRequest` 和 `ChatResponse` 两个类。

```text
models.py
   ├── ChatRequest
   └── ChatResponse
          ↓ import
        main.py
```

**注意**：只是移动类的定义位置，没有改变 Pydantic 的数据解析和校验能力。

---

## 4. 第二步：创建 `services/chat.py`

业务逻辑不必直接依赖 HTTP 请求对象。我们把模拟 LLM 调用的函数放到 Service 层。

**`services/chat.py`**

```python
import asyncio


async def generate_answer(query: str) -> str:
    # 模拟远程 LLM API 的网络等待
    await asyncio.sleep(1)

    return f"模拟回复：{query}"
```

这个函数只关心：

```text
query: str
    ↓
业务逻辑
    ↓
answer: str
```

如果调用：

```python
answer = await generate_answer("hello")
print(answer)
```

在异步函数内执行、且等待完成后，预期输出：

```text
模拟回复：hello
```

这里没有写 `@app.post(...)`，因为 Service 层负责业务逻辑，而不是接收 HTTP 请求。

---

## 5. 第三步：理解 `__init__.py`

文件结构：

```text
services/
├── __init__.py
└── chat.py
```

当前练习中，`__init__.py` 可以完全为空。

它使 `services` 具有明确的 Python 包结构，因此可以在 `main.py` 中这样导入：

```python
from services.chat import generate_answer
```

拆解：

```text
services      → 包（目录）
chat          → 模块（chat.py）
generate_answer → 模块中的函数
```

现代 Python 的部分包结构可以没有 `__init__.py`，但在当前项目中保留它更清晰。

---

## 6. 第四步：重写 `main.py`

此时 `main.py` 主要负责 HTTP 接口与业务调度。

**`main.py`**

```python
from fastapi import FastAPI, HTTPException

from models import ChatRequest, ChatResponse
from services.chat import generate_answer


app = FastAPI()


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    # 输入业务校验：去掉首尾空格
    query = request.query.strip()

    if not query:
        raise HTTPException(
            status_code=400,
            detail="query 不能为空",
        )

    # 调用异步 Service
    answer = await generate_answer(query)

    return ChatResponse(answer=answer)
```

关键代码：

```python
from models import ChatRequest, ChatResponse
from services.chat import generate_answer
```

表示 `main.py` 不再重复定义这些对象，只负责引用它们。

另外：

```python
answer = await generate_answer(query)
```

这里必须 `await`，因为 `generate_answer()` 是异步函数；`await` 会等待它返回最终的字符串。

### 执行链条

```text
Client
   ↓ POST /chat
main.py / API Layer
   ↓ Pydantic ChatRequest 校验
   ↓ 业务校验（空白 query？）
   ↓ await generate_answer(query)
services/chat.py / Service Layer
   ↓ 返回 answer 字符串
main.py
   ↓ 创建 ChatResponse
   ↓ FastAPI 序列化成 JSON
Client
```

---

## 7. 第五步：启动服务器

在 PowerShell 中执行：

```powershell
cd E:\INTERNSHIP\week1\code\day4
python -m uvicorn main:app --reload
```

正常情况下，终端会出现类似：

```text
INFO: Uvicorn running on http://127.0.0.1:8000
INFO: Application startup complete.
```

**为什么命令仍然是 `main:app`？** 因为 `app = FastAPI()` 仍定义在 `main.py` 中。我们只是把模型和业务函数移动到了其他文件。

不要在 `main.py` 中额外调用 `asyncio.run(chat(...))`；Uvicorn 已经负责事件循环和 HTTP 请求调度。

---

## 8. 第六步：使用 Swagger UI 测试

保持 Uvicorn 运行，然后在浏览器打开：

```text
http://127.0.0.1:8000/docs
```

找到 `POST /chat`，点击 **Try it out → Execute**。

### 实验 A：合法输入

Request Body：

```json
{
  "query": "hello",
  "temperature": 0.5
}
```

预期状态码：`200 OK`。

预期 Response Body：

```json
{
  "answer": "模拟回复：hello"
}
```

由于 `generate_answer()` 中有 `await asyncio.sleep(1)`，响应大约在 1 秒后返回。

### 实验 B：业务校验失败

Request Body：

```json
{
  "query": "   "
}
```

`query.strip()` 得到空字符串，业务层主动抛出 `HTTPException`。

预期状态码：`400 Bad Request`。

预期 Response Body：

```json
{
  "detail": "query 不能为空"
}
```

### 实验 C：Pydantic 校验失败

Request Body：

```json
{
  "temperature": 0.5
}
```

因为缺少 `ChatRequest` 必填字段 `query`，FastAPI 通常会在调用 `chat()` 前返回 `422`，响应包含字段缺失的错误详情。

### 三种情况对照

| 测试 | 校验阶段 | 预期状态码 | 是否调用 Service |
|---|---|---|---|
| `{"query": "hello"}` | 通过 | `200` | 是 |
| `{"query": "   "}` | 业务校验失败 | `400` | 否 |
| `{"temperature": 0.5}` | Pydantic 校验失败 | `422` | 否 |

---

## 9. 第七步：编写 `test_client.py`

新建或修改 `test_client.py`：

```python
import asyncio

import httpx


async def main():
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://127.0.0.1:8000/chat",
            json={
                "query": "hello",
                "temperature": 0.5,
            },
        )

        print(response.status_code)
        print(response.json())


if __name__ == "__main__":
    asyncio.run(main())
```

保留**第一个终端**中的 Uvicorn 服务，然后在**第二个终端**运行：

```powershell
cd E:\INTERNSHIP\week1\code\day4
python test_client.py
```

预期输出：

```text
200
{'answer': '模拟回复：hello'}
```

其中：

- `client.post(..., json={...})`：客户端将 Python 字典作为 JSON 请求体发送；
- `POST /chat`：匹配服务端 `@app.post("/chat")`；
- `request: ChatRequest`：FastAPI / Pydantic 解析并校验请求体；
- `await generate_answer(query)`：调用 Service；
- `ChatResponse(answer=answer)`：生成经过模型约束的响应；
- `response.json()`：客户端把 JSON 响应解析成 Python 字典。

### `if __name__ == "__main__":` 是什么？

```python
if __name__ == "__main__":
    asyncio.run(main())
```

含义：只有在直接执行该脚本时，才调用 `main()`。如果这个文件被其他模块导入，就不会自动启动客户端请求。

---

## 10. 与之前的单文件代码相比

| 项目 | 原来 | 拆分后 |
|---|---|---|
| 路由 | `main.py` | `main.py` |
| Pydantic 模型 | `main.py` | `models.py` |
| 业务函数 | `main.py` | `services/chat.py` |
| 客户端测试 | `test_client.py` | `test_client.py` |
| 启动方式 | `uvicorn main:app` | 不变 |
| HTTP 接口 | `/chat` | 不变 |

**关键理解**：客户端只关心接口的 Method、Path、输入和输出，不关心服务端如何组织 Python 文件。

这体现了**接口与实现分离**。

---

## 11. 常见导入错误排查

### 错误 A：`No module named 'models'`

首先检查当前目录是否是：

```text
E:\INTERNSHIP\week1\code\day4
```

并确保 `models.py` 与 `main.py` 同级。

### 错误 B：`No module named 'services'`

检查结构：

```text
services/
├── __init__.py
└── chat.py
```

并确保导入写成：

```python
from services.chat import generate_answer
```

而不是：

```python
from chat import generate_answer
```

### 错误 C：`Could not import module "main"`

检查启动 Uvicorn 的目录以及 `main.py` 是否存在。当前项目推荐先进入 `day4` 目录，再运行：

```powershell
python -m uvicorn main:app --reload
```

---

## 12. 选做练习：扩展一个 Service 函数

在 `services/chat.py` 中增加：

```python
async def count_words(query: str) -> int:
    return len(query.split())
```

在 `main.py` 中导入：

```python
from services.chat import generate_answer, count_words
```

新增接口：

```python
@app.post("/count")
async def count(request: ChatRequest):
    result = await count_words(request.query)
    return {"count": result}
```

通过 Swagger UI 发送：

```json
{
  "query": "hello fastapi world"
}
```

预期响应：

```json
{
  "count": 3
}
```

> 提示：这里的 `count_words()` 实际没有异步 I/O。这个例子只是练习跨模块导入与异步调用；在真实项目中，这种简单同步计算通常直接使用 `def` 即可。

---

## 13. 本节核心知识总结

整个请求流程：

```text
test_client.py
        ↓ HTTP POST /chat
main.py
        ↓ ChatRequest / Pydantic Validation
        ↓ await generate_answer(query)
services/chat.py
        ↓ 返回 str
main.py
        ↓ ChatResponse
        ↓ JSON 序列化
        ↓ HTTP Response
test_client.py
```

三层职责：

```text
Models
→ 定义数据结构与验证规则

API Layer
→ 对外提供 HTTP 接口

Service Layer
→ 实现具体业务逻辑
```

### 完成标准

- [ ] 能创建 `models.py`、`services/chat.py` 和 `services/__init__.py`；
- [ ] 能解释 `from services.chat import generate_answer`；
- [ ] 能通过 Uvicorn 启动拆分后的项目；
- [ ] 能在 Swagger UI 测试 200、400、422 三种结果；
- [ ] 能通过 `test_client.py` 使用 HTTP 调用 `POST /chat`；
- [ ] 能说明为什么拆分代码后客户端调用方式不用变化。

---

## 下一天：Day 5

接下来学习：

```text
.env / 环境变量
Configuration
logging
try / except
自定义异常
API Error Handling
```

目标：在现有 FastAPI 项目基础上，增加规范的配置、日志与异常处理机制。
