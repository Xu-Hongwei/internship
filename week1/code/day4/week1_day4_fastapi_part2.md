# Week 1 · Day 4：FastAPI Part 2

## Path Parameter、Query Parameter、Request Body 与 Pydantic

> **学习目标**：掌握 FastAPI 如何解析 URL 路径参数、查询参数与请求体；使用 Pydantic 定义请求和响应模型；独立实现并测试 `POST /chat`。
>
> **前置知识**：Day 1 的 `BaseModel` / `Field`、Day 2 的 `async def`、Day 3 的 GET / POST、HTTP Request / Response、JSON 与状态码。

---

## 一、继续使用 Part 1 的项目

目录保持为：

```text
E:\INTERNSHIP\week1\code\day4\
├── main.py           # FastAPI 服务端
└── test_client.py    # 可选：用 httpx 调用接口
```

在 `day4` 目录中运行：

```powershell
cd E:\INTERNSHIP\week1\code\day4
python -m uvicorn main:app --reload
```

正常启动时，终端会出现类似：

```text
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete.
```

然后可访问：

- 服务根路径：`http://127.0.0.1:8000/`
- Swagger UI：`http://127.0.0.1:8000/docs`

**注意**：不要在 `main.py` 最后添加 `asyncio.run(...)`。Uvicorn 会管理事件循环，并在收到请求时调用异步 Endpoint。

---

## 二、Path Parameter：路径参数

假设客户端请求：

```http
GET /users/1001
```

其中 `1001` 表示用户 ID。

在 `main.py` 中添加：

```python
@app.get("/users/{user_id}")
async def get_user(user_id: int):
    return {"user_id": user_id}
```

这里：

- `@app.get("/users/{user_id}")` 注册路由；`{user_id}` 表示路径中的动态部分。
- `user_id: int` 告诉 FastAPI 要把收到的参数解析为整数。
- 返回的 Python 字典由 FastAPI 序列化为 JSON 响应。

访问：

```text
http://127.0.0.1:8000/users/1001
```

**预期 JSON 响应**：

```json
{
  "user_id": 1001
}
```

如果请求：

```text
http://127.0.0.1:8000/users/abc
```

因为 `abc` 无法解析为 `int`，FastAPI 默认返回 **HTTP 422**，响应体中会说明参数校验错误。

> **记忆**：Path Parameter 通常回答“我要访问哪个具体资源？”例如 `/users/1001`、`/papers/123`。

---

## 三、Query Parameter：查询参数

希望实现：

```http
GET /search?query=dino&top_k=3
```

添加：

```python
@app.get("/search")
async def search(query: str, top_k: int = 5):
    return {
        "query": query,
        "top_k": top_k,
    }
```

### FastAPI 如何判断参数来自哪里？

路由路径是 `/search`，没有 `{query}` 或 `{top_k}`；`query`、`top_k` 都是基础类型参数，因此默认按 **Query Parameter** 处理。

这里：

```python
query: str
```

没有默认值，所以 `query` **必填**。

而：

```python
top_k: int = 5
```

有默认值，所以 `top_k` **可选**，缺省时取 `5`。

访问：

```text
http://127.0.0.1:8000/search?query=dino&top_k=3
```

**预期 JSON 响应**：

```json
{
  "query": "dino",
  "top_k": 3
}
```

访问（省略 `top_k`）：

```text
http://127.0.0.1:8000/search?query=dino
```

**预期 JSON 响应**：

```json
{
  "query": "dino",
  "top_k": 5
}
```

如果访问 `/search` 而不传必需的 `query`，FastAPI 默认返回 **HTTP 422**。

> **记忆**：Query Parameter 通常回答“怎么搜索、筛选、分页或排序？”例如 `?year=2026&page=2`。

---

## 四、Path 和 Query 结合

例如：

```http
GET /users/1001/messages?limit=3
```

添加：

```python
@app.get("/users/{user_id}/messages")
async def get_messages(user_id: int, limit: int = 10):
    return {
        "user_id": user_id,
        "limit": limit,
    }
```

其中：

```text
user_id  → Path Parameter（路由中有 {user_id}）
limit    → Query Parameter（基础类型，不在路由路径中）
```

访问 `http://127.0.0.1:8000/users/1001/messages?limit=3`，**预期响应**：

```json
{
  "user_id": 1001,
  "limit": 3
}
```

---

## 五、Request Body：请求体

前面 GET 示例中的参数主要放在 URL 中。现在希望客户端用 POST 提交一条消息：

```http
POST /chat
Content-Type: application/json
```

Body：

```json
{
  "query": "hello"
}
```

`Request Body` 是请求携带的业务数据。对于 JSON 请求，FastAPI 可以通过 **Pydantic `BaseModel`** 自动解析并校验。

先定义请求模型：

```python
from pydantic import BaseModel


class ChatRequest(BaseModel):
    query: str
```

再定义路由：

```python
@app.post("/chat")
async def chat(request: ChatRequest):
    return {"answer": request.query}
```

### 为什么 `request.query` 可以直接使用？

FastAPI 收到 JSON 后，会用 Pydantic 创建 `ChatRequest` 对象；因此 `request` 不再是原始 JSON 字符串，而是经过解析和校验的 Python 对象。

概念流程：

```text
客户端 JSON Body
  {"query": "hello"}
        ↓
FastAPI 解析 HTTP Request
        ↓
Pydantic 校验并创建 ChatRequest(query="hello")
        ↓
调用 chat(request)
        ↓
读取 request.query
        ↓
返回 {"answer": "hello"}
        ↓
FastAPI 序列化成 JSON Response
```

通过 Swagger UI 的 `POST /chat` → **Try it out** → 输入：

```json
{
  "query": "hello"
}
```

点击 **Execute**，**预期响应码**为 `200`，响应为：

```json
{
  "answer": "hello"
}
```

如果发送：

```json
{
  "abc": "hello"
}
```

缺少必填字段 `query`，会得到 **HTTP 422**，而且 `chat()` 的函数体不会正常执行。

---

## 六、Response Model：响应模型

不仅输入需要校验，输出也应该有明确的数据结构。

定义响应模型：

```python
class ChatResponse(BaseModel):
    answer: str
```

路由改为：

```python
@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    return ChatResponse(answer=request.query)
```

理解：

- `request: ChatRequest`：描述并校验 **输入 Request Body**。
- `response_model=ChatResponse`：声明并校验/序列化 **输出 Response**，也用于生成接口文档。
- `-> ChatResponse`：Python 返回类型注解，便于阅读、IDE 提示和静态检查；它本身不执行运行时校验。

对应 API 契约：

```text
Request  → {"query": str}
Response → {"answer": str}
```

这也是为什么 FastAPI 可以自动生成 OpenAPI Schema 和 `/docs` 文档。

---

## 七、Field：约束输入参数

结合 Day 1 的 Pydantic `Field`，给聊天请求添加可选的 `temperature`：

```python
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    query: str
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
```

含义：

```text
default=0.7 → 默认值 0.7
ge=0.0     → 必须 >= 0.0
le=2.0     → 必须 <= 2.0
```

合法 Body：

```json
{
  "query": "介绍一下 DINOv3",
  "temperature": 0.5
}
```

也可以省略 `temperature`：

```json
{
  "query": "hello"
}
```

此时 `request.temperature` 为 `0.7`。

但如果发送：

```json
{
  "query": "hello",
  "temperature": -100
}
```

参数不满足范围限制，FastAPI 默认返回 **422**。

> **说明**：本节的 `/chat` 只是回显 `query`，还没有接入真正的 LLM，所以 `temperature` 在当前版本中只用于演示参数校验，并不会影响返回的答案。

---

## 八、综合：在一个接口中使用三种参数

```python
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
```

示例请求：

```http
POST /users/1001/chat?verbose=true
Content-Type: application/json
```

Body：

```json
{
  "query": "hello"
}
```

**预期 JSON 响应**：

```json
{
  "user_id": 1001,
  "query": "hello",
  "verbose": true
}
```

FastAPI 的推断：

| 参数 | 来源 | 判断依据 |
|---|---|---|
| `user_id: int` | Path | 在路由字符串 `{user_id}` 中出现 |
| `request: ChatRequest` | Body | Pydantic 模型参数 |
| `verbose: bool = False` | Query | 基础类型且不在 Path 中 |

---

## 九、可直接运行的 `main.py` 完整代码

下面的版本包含 Part 1 的 `/`、`/health`，以及 Part 2 的所有接口。将其保存为 `E:\INTERNSHIP\week1\code\day4\main.py`：

```python
from fastapi import FastAPI
from pydantic import BaseModel, Field


app = FastAPI()


# 请求体模型
class ChatRequest(BaseModel):
    query: str
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)


# 响应体模型
class ChatResponse(BaseModel):
    answer: str


@app.get("/")
async def root():
    return {"message": "Hello FastAPI"}


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/users/{user_id}")
async def get_user(user_id: int):
    return {"user_id": user_id}


@app.get("/search")
async def search(query: str, top_k: int = 5):
    return {"query": query, "top_k": top_k}


@app.get("/users/{user_id}/messages")
async def get_messages(user_id: int, limit: int = 10):
    return {"user_id": user_id, "limit": limit}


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
```

### 启动

在 PowerShell 终端 1：

```powershell
cd E:\INTERNSHIP\week1\code\day4
python -m uvicorn main:app --reload
```

出现 `Application startup complete.` 后，打开：

```text
http://127.0.0.1:8000/docs
```

### 验证清单

| 操作 | 测试内容 | 预期结果 |
|---|---|---|
| 浏览器访问 | `GET /health` | `200`，`{"status":"ok"}` |
| 浏览器访问 | `GET /users/1001` | `200`，`{"user_id":1001}` |
| 浏览器访问 | `GET /users/abc` | `422`，路径参数校验失败 |
| 浏览器访问 | `GET /search?query=dino&top_k=3` | `200`，返回 `query` 和 `top_k=3` |
| Swagger | `POST /chat`，Body `{"query":"hello"}` | `200`，`{"answer":"hello"}` |
| Swagger | `POST /chat`，Body `{"abc":"hello"}` | `422`，缺少 `query` |
| Swagger | `POST /chat`，`temperature=-100` | `422`，范围校验失败 |

---

## 十、可选练习：用 `httpx` 从第二个终端调用 `/chat`

FastAPI Server 继续运行。创建同目录下的 `test_client.py`：

```python
import asyncio
import httpx


async def main():
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://127.0.0.1:8000/chat",
            json={"query": "hello", "temperature": 0.5},
        )
        print(response.status_code)
        print(response.json())


asyncio.run(main())
```

在 **第二个 PowerShell 终端**运行：

```powershell
cd E:\INTERNSHIP\week1\code\day4
python test_client.py
```

**预期输出**：

```text
200
{'answer': 'hello'}
```

注意两点：

1. `main.py` 是 **Server**，由 Uvicorn 启动；不在文件里写 `asyncio.run()`。
2. `test_client.py` 是独立的 **Client 脚本**，自己通过 `asyncio.run(main())` 启动异步调用，这是合理的。

调用链：

```text
test_client.py （Client）
       ↓ POST /chat
main.py / Uvicorn （Server）
       ↓ Pydantic 校验
chat(request)
       ↓ 返回 ChatResponse
HTTP JSON Response
       ↓
test_client.py 打印响应
```

---

## 十一、常见报错与排查

### 1. `Could not import module "main"`

通常是 PowerShell 当前目录不是 `main.py` 所在目录。

```powershell
cd E:\INTERNSHIP\week1\code\day4
python -m uvicorn main:app --reload
```

### 2. `RuntimeError: asyncio.run() cannot be called from a running event loop`

如果是 FastAPI 启动时出现，检查 `main.py` 是否写了：

```python
asyncio.run(root())
```

**删除这一行**。Uvicorn 已有事件循环。

### 3. `/chat` 在浏览器地址栏访问得到 `405 Method Not Allowed`

浏览器地址栏默认发送 `GET`，但 `/chat` 注册的是 `POST`。请使用 `/docs` 的 **Try it out** 或 `httpx.post()`。

### 4. 收到 `422`

说明输入不符合接口参数或 Pydantic 模型的要求。重点检查：

- 路径参数有没有传错类型；
- Query 必填项有没有缺失；
- Body 是否为 JSON；
- `query` 字段是否存在；
- `temperature` 是否在允许范围内。

---

## 十二、Part 2 总结

最重要的推断规则：

```text
函数参数出现在 URL Path 中
→ Path Parameter

Pydantic BaseModel 参数
→ Request Body

基础类型参数，且不在 Path 中
→ 通常是 Query Parameter
```

从请求到响应的完整流程：

```text
Client
   ↓ HTTP Request
FastAPI
   ↓ 解析 Path / Query / Body
Pydantic Validation
   ↓ 成功后调用
Endpoint Function
   ↓ 返回 Python 对象
Response Model / JSON 序列化
   ↓
HTTP Response
   ↓
Client
```

**本节验收标准**：可以运行 FastAPI、在 `/docs` 测试 GET / POST、解释 422 的原因，并使用第二个终端发起 `/chat` 请求。

下一部分：**Day 4 Part 3 —— `HTTPException`、异常响应与异步 Service 调用**。
