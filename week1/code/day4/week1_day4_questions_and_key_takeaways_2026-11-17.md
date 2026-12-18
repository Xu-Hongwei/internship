# Week 1 · Day 4：今日提问与知识点复盘

> 日期：2026-11-17  
> 主题：FastAPI、Pydantic、Python 类与继承、HTTP 请求与响应、异常处理、异步 Service、项目结构  
> 本文整理今天学习过程中的**实际疑问与解答**，用于复习；Part 1–4 的完整逐步教程可参看对应笔记。

## 一、今日学习主线

```text
先跑通 FastAPI
    ↓
理解请求参数与 Pydantic 模型
    ↓
回顾 Python class / instance / inheritance
    ↓
区分请求模型与响应模型
    ↓
使用 httpx 调用自己编写的 API
    ↓
学习 HTTPException 与状态码
    ↓
抽离 async Service
    ↓
拆分 main.py / models.py / services/chat.py
```

今天最重要的认识是：**HTTP API 是对外契约，Pydantic 负责数据解析与验证，Endpoint 负责 HTTP，Service 负责业务实现。**

---

## 二、今天提出的问题及解答

### Q1. `async def chat(request: ChatRequest)`：我们的输入格式在哪里定义？

原始代码：

```python
class ChatRequest(BaseModel):
    query: str

@app.post("/chat")
async def chat(request: ChatRequest):
    return {"answer": request.query}
```

**答案：**在 `ChatRequest` 中定义。`request: ChatRequest` 是函数参数的类型声明；FastAPI 识别到 `ChatRequest` 是 Pydantic 模型后，默认从 HTTP **Request Body** 中读取相应 JSON，并将其验证、解析成对象。

客户端发送：

```json
{"query": "hello"}
```

服务端收到的 `request` 可以近似理解成：

```python
request = ChatRequest(query="hello")
print(request.query)  # hello
```

区分三件事：

- `ChatRequest`：类 / 数据模型。
- `request`：`chat()` 的形参，运行时是经过验证的模型实例。
- `request.query`：实例的 `query` 字段。

如果发送 `{"abc": "hello"}`，缺少必填字段 `query`，FastAPI 通常返回 **422**，不会进入 `chat()` 函数体。

### Q2. `class ChatRequest(BaseModel): query: str` 涉及哪些 Python 类知识？

**答案：**涉及类、实例、继承、类型注解和属性访问。

```python
class Student:
    def __init__(self, name: str, age: int):
        self.name = name
        self.age = age

    def introduce(self):
        return f"{self.name} is {self.age} years old"

student = Student("Tom", 20)
print(student.name)         # Tom
print(student.introduce())  # Tom is 20 years old
```

| 概念 | 示例 | 含义 |
|---|---|---|
| 类 | `class Student:` | 对象的模板 |
| 实例化 | `Student("Tom", 20)` | 创建一个对象 |
| 实例 | `student` | 类创建出的具体对象 |
| 初始化 | `__init__(...)` | 创建对象时初始化属性 |
| `self` | `self.name` | 当前实例本身 |
| 属性 | `student.name` | 访问实例数据 |
| 方法 | `student.introduce()` | 调用实例行为 |
| 继承 | `class ChatRequest(BaseModel):` | 子类使用/扩展父类功能 |
| 类型注解 | `query: str` | 声明字段应是字符串 |

Pydantic 的写法：

```python
from pydantic import BaseModel

class ChatRequest(BaseModel):
    query: str

request = ChatRequest(query="hello")
print(request.query)       # hello
print(request.model_dump())  # {'query': 'hello'}
```

**为什么这里不写 `__init__`？**因为 `BaseModel` 已提供模型初始化和数据校验机制。`query: str` 在此处会被 Pydantic 识别为**模型字段**，不是将字符串赋值给 `query`。

补充区别：

```python
class A:
    name = "Tom"         # 定义并赋值类属性

class B(BaseModel):
    query: str           # 声明必填模型字段，无默认值
    top_k: int = 5      # 声明有默认值的模型字段
```

### Q3. 返回字典，和 `response_model=ChatResponse` + `return ChatResponse(...)` 一样吗？

比较三种写法：

```python
class ChatResponse(BaseModel):
    answer: str

# A：直接返回字典
@app.post("/chat")
async def chat_a(request: ChatRequest):
    return {"answer": request.query}

# B：声明响应模型，仍返回字典
@app.post("/chat-b", response_model=ChatResponse)
async def chat_b(request: ChatRequest):
    return {"answer": request.query}

# C：声明响应模型，返回 Pydantic 实例
@app.post("/chat-c", response_model=ChatResponse)
async def chat_c(request: ChatRequest) -> ChatResponse:
    return ChatResponse(answer=request.query)
```

> 上例使用不同路径以避免在实际项目中重复注册同一路由。

三者对 `{"query":"hello"}` 都可以得到：

```json
{"answer": "hello"}
```

但机制不同：

- `return {"answer": ...}`：函数返回的是 Python `dict`。
- `return ChatResponse(...)`：返回的是 Pydantic 模型实例。
- `response_model=ChatResponse`：明确要求 FastAPI 按 `ChatResponse` 进行**响应校验、序列化、字段过滤**和 API 文档生成。
- `-> ChatResponse`：是 **Python 返回类型注解**；它本身不会让 Python 运行时自动检查类型。FastAPI 在没有显式 `response_model` 时也可能利用返回类型注解推断响应模型，但显式写出来通常更清晰。

例如当响应模型只有 `answer` 时，返回字典中多出来的普通字段通常会被响应模型过滤：

```python
@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    return {"answer": request.query, "debug": "internal"}
# HTTP 响应中仅保留 answer
```

**结论：**正式 API 推荐显式 `response_model`，至于内部使用 `dict` 还是模型实例，则根据项目风格决定。

### Q4. 截图里的 `httpx.AsyncClient().post()` 哪一步用到了刚刚写的 `/chat`？

服务端：

```python
@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    return ChatResponse(answer=request.query)
```

客户端：

```python
import asyncio
import httpx

async def main():
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://127.0.0.1:8000/chat",
            json={"query": "hello"},
        )
        print(response.status_code)
        print(response.json())

if __name__ == "__main__":
    asyncio.run(main())
```

预期输出：

```text
200
{'answer': 'hello'}
```

对应关系：

| 客户端 | 服务端 |
|---|---|
| `client.post(...)` | `@app.post(...)` |
| URL 中的 `/chat` | 路由 `"/chat"` |
| `json={"query":"hello"}` | `request: ChatRequest` |
| `response.status_code` | HTTP 状态码 |
| `response.json()` | FastAPI 序列化后的 JSON 响应 |

**关键区别：**HTTP 网络上传输的是 JSON 等数据，不是把客户端 Python 对象直接“传给”服务端。服务端 Pydantic 再把收到的数据解析为 `ChatRequest` 实例。

### Q5. 为什么日志显示 `POST /chat 200 OK`，没有出现预期的 422？

此前测试时，终端中多次出现 `POST /chat ... 200 OK`。这只能说明**那些请求被成功处理**，不能证明错误输入验证失效。

真正测试 422，要保证 `ChatRequest` 仍然要求 `query`：

```python
class ChatRequest(BaseModel):
    query: str
```

并发送缺少 `query` 的 Body：

```json
{"abc": "hello"}
```

预期结果：**422 Unprocessable Entity**。此时参数校验在函数执行前失败，`chat()` 中的 `print()` 不执行。

相对地，发送 `{"query": "hello"}` 应正常得到 **200**。

另外：Swagger UI 中的 `HTTPValidationError`、`ValidationError` 是接口文档显示的**错误响应 Schema**，并不表示刚才已经发生错误。

### Q6. `detail="query 不能为空"` 是字典赋值吗？为什么不是 `"detail": ...`？

**不是字典赋值。**这是函数/构造器调用中的**关键字参数**：

```python
raise HTTPException(
    status_code=400,
    detail="query 不能为空",
)
```

与字典写法比较：

```python
# 关键字参数：使用 =
HTTPException(detail="query 不能为空")

# 字典键值对：使用 :
data = {"detail": "query 不能为空"}

# 对象属性：使用 .
print(exception.detail)
```

为何 HTTP 响应又长这样？

```json
{"detail": "query 不能为空"}
```

因为 FastAPI **捕获异常后构造 JSON 响应**；不是 Python 自动把 `=` 改成了 `:`。

也可以通过字典解包传参：

```python
params = {"status_code": 400, "detail": "query 不能为空"}
raise HTTPException(**params)
```

这与 Day 1 的 `**kwargs` 相联系。

### Q7. `raise HTTPException(...)` 和 `return` 有什么区别？

```python
@app.post("/chat")
async def chat(request: ChatRequest):
    print("开始处理")

    if not request.query.strip():
        raise HTTPException(status_code=400, detail="query 不能为空")

    print("准备返回")
    return {"answer": request.query}
```

- `return`：函数**正常结束**，交还结果。
- `raise`：**抛出异常**，中断当前正常执行路径，由 FastAPI 的异常处理机制转换成 HTTP 错误响应。
- `return HTTPException(...)` **不是**正确的抛异常方式，它只是将异常对象作为普通返回值。

若输入 `{"query":"   "}`，终端只打印“开始处理”，随后返回 **400**，不会执行“准备返回”。

### Q8. 400、404、422 如何区分？

| 状态码 | 本次实验中的含义 | 示例 |
|---|---|---|
| `200` | 请求处理成功 | `{"query":"hello"}` |
| `400` | 输入字段合法，但不符合业务规则 | query 只有空格 |
| `404` | 请求的资源不存在 | `GET /users/9999`，该用户不存在 |
| `422` | FastAPI/Pydantic 请求参数验证失败 | 请求缺少 `query` |
| `500` | 服务器内部发生错误 | 返回结果违反响应模型等未处理错误 |

注意：这是当前示例采用的状态码约定。真实系统中，`400` 和 `422` 的边界可能因 API 规范而异。

### Q9. 为什么要写 `async def generate_answer()`，并在路由里 `await`？

```python
import asyncio

async def generate_answer(query: str) -> str:
    await asyncio.sleep(1)  # 模拟调用 LLM 的 I/O 等待
    return f"模拟回复：{query}"

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    answer = await generate_answer(request.query)
    return ChatResponse(answer=answer)
```

调用链：

```text
FastAPI / Uvicorn 管理事件循环
    ↓
async chat(...)
    ↓ await
async generate_answer(...)
    ↓ await
等待网络 I/O（示例用 asyncio.sleep 模拟）
    ↓
返回 answer
```

`await` 是等待异步操作产生结果；等待期间事件循环**可以**调度其他任务。不能把它理解成“跳过当前函数且永远不回来”。

**之前遇到的错误：**

```text
RuntimeError: asyncio.run() cannot be called from a running event loop
```

原因：在已运行的事件循环内调用了 `asyncio.run(...)`。启动 Uvicorn 后，FastAPI 路由里应 `await` 异步函数；不要在 `main.py` 顶层写 `asyncio.run(root())`。

### Q10. `main.py` 为什么要拆分？`from services.chat import ...` 是什么意思？

今天最终采用的结构：

```text
day4/
├── main.py              # FastAPI app / Endpoint
├── models.py            # ChatRequest / ChatResponse
├── test_client.py       # httpx 客户端
└── services/
    ├── __init__.py      # 包初始化（此处可为空）
    └── chat.py          # generate_answer()
```

在 `main.py` 中：

```python
from models import ChatRequest, ChatResponse
from services.chat import generate_answer
```

意味着：

- `from models import ...`：从 `models.py` 导入数据模型。
- `from services.chat import ...`：从 `services` 包中的 `chat.py` 模块导入函数。
- `__init__.py`：常用于明确标识/初始化包；在现代 Python 中并非所有包结构都强制要求它，但当前工程中建议保留。

分层职责：

```text
Models：定义字段和验证规则
    ↑
API Layer：负责 HTTP 入站 / 出站、业务错误响应
    ↓
Service Layer：实现生成答案等业务流程
```

**拆文件并不改变 API URL 和 JSON 契约**；客户端依然调用 `POST /chat`。

### Q11. `@app.post("/chat")` 为什么可以把请求绑定到函数？

这是 **Python 装饰器（decorator）**。对开发者而言，它向 FastAPI 注册“当收到 POST /chat 时，调用这个处理函数”。

```python
@app.post("/chat")
async def chat(request: ChatRequest):
    ...
```

可以把装饰器语法近似理解成：

```python
chat = app.post("/chat")(chat)
```

**定义路由时不会立即执行 `chat()`**；只有收到匹配请求并完成必要校验时才执行。

### Q12. Path、Query、Body 参数分别怎么判断？

```python
@app.get("/users/{user_id}")
async def get_user(user_id: int, limit: int = 10):
    return {"user_id": user_id, "limit": limit}
```

请求：`GET /users/1001?limit=3`

- `user_id`：出现在 `{user_id}` → **Path Parameter**。
- `limit`：基础类型且没有出现在路由 Path 中 → 默认是 **Query Parameter**。
- `request: ChatRequest`：Pydantic 模型参数 → 默认从 **Request Body** 解析。

浏览器地址栏直接访问 `POST /chat` 通常使用了 GET 方法，会得到 **405 Method Not Allowed**；需要 Swagger UI 或 httpx 发送 POST。

---

## 三、今日可以运行的最小完整项目

在 `E:\INTERNSHIP\week1\code\day4` 下建立下面四个文件（`services/__init__.py` 为空）。

**1）`models.py`**

```python
from pydantic import BaseModel, Field

class ChatRequest(BaseModel):
    query: str
    temperature: float = Field(default=0.7, ge=0, le=2)

class ChatResponse(BaseModel):
    answer: str
```

**2）`services/chat.py`**

```python
import asyncio

async def generate_answer(query: str) -> str:
    await asyncio.sleep(1)
    return f"模拟回复：{query}"
```

**3）`main.py`**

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
    query = request.query.strip()
    if not query:
        raise HTTPException(status_code=400, detail="query 不能为空")

    answer = await generate_answer(query)
    return ChatResponse(answer=answer)
```

**4）`test_client.py`**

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

if __name__ == "__main__":
    asyncio.run(main())
```

**第一个终端启动服务：**

```powershell
cd E:\INTERNSHIP\week1\code\day4
python -m uvicorn main:app --reload
```

**第二个终端测试：**

```powershell
cd E:\INTERNSHIP\week1\code\day4
python test_client.py
```

预期输出（约 1 秒后）：

```text
200
{'answer': '模拟回复：hello'}
```

Swagger UI 地址：`http://127.0.0.1:8000/docs`

---

## 四、今日排错记录

| 现象 | 原因 / 检查点 | 处理方式 |
|---|---|---|
| `Could not import module "main"` | 当前目录不是 `main.py` 所在目录，或导入时出错 | 进入 `day4` 再运行 `python -m uvicorn main:app --reload`，查看 traceback |
| `asyncio.run() cannot be called from a running event loop` | 在已有事件循环内再次使用 `asyncio.run()` | 删除 FastAPI 服务中的手动入口调用，在路由里 `await` |
| `/chat` 浏览器直接打开报 405 | 浏览器地址栏通常发送 GET，路由只支持 POST | 用 Swagger `/docs` 的 Execute 或 `httpx.post()` |
| 错误输入却得到 200 | 请求可能仍满足模型要求，或路由/代码没有改对 | 检查实际发送的 JSON、模型字段和服务器重载 |
| Swagger 出现 `HTTPValidationError` | 这是文档中的可能响应模型 | 只有实际请求返回 422 才代表校验失败 |
| `No module named 'services'` | 目录、文件名、工作目录或导入路径不符 | 检查 `services/chat.py`、`__init__.py` 和启动目录 |

---

## 五、十个核心易混淆点：速查表

| 容易混淆的写法 | 正确理解 |
|---|---|
| `class ChatRequest(BaseModel)` | 创建继承 Pydantic `BaseModel` 的类 |
| `query: str` | 声明必填模型字段，不是给字段赋值 |
| `request: ChatRequest` | 函数参数类型，FastAPI 根据其解析 JSON Body |
| `request.query` | 读取实例属性，不是字典索引 |
| `response_model=ChatResponse` | FastAPI 响应模型设置 |
| `-> ChatResponse` | Python 返回类型注解（FastAPI 也可能据此推断模型） |
| `detail="..."` | 函数的关键字参数 |
| `{"detail": "..."}` | 字典 / JSON 对象的键值对 |
| `raise HTTPException(...)` | 抛异常，交由 FastAPI 生成错误响应 |
| `await generate_answer(...)` | 在异步路由里等待 Service 返回结果 |

---

## 六、复习自测（先自己回答）

1. `ChatRequest` 是类还是实例？`request` 又是什么？
2. 为什么 `query: str` 不需要自己写 `__init__`？
3. `request.query` 和 `request["query"]` 有什么区别？
4. `response_model=ChatResponse` 与 `-> ChatResponse` 谁负责什么？
5. 为什么 `detail="错误"` 使用 `=`，而 JSON 响应使用 `:`？
6. 给 `/chat` 发送 `{"abc":"hi"}`，为什么是 422？
7. 给 `/chat` 发送 `{"query":"   "}`，为什么是 400？
8. `return HTTPException(...)` 为什么不等于抛异常？
9. 为什么 `main.py` 中调用 Service 时使用 `await`，但不使用 `asyncio.run()`？
10. 将 `generate_answer` 移到 `services/chat.py` 后，客户端 URL 要变化吗？为什么？

<details>
<summary>参考答案</summary>

1. `ChatRequest` 是类；`request` 是函数形参，实际调用时为该类实例。
2. `BaseModel` 提供初始化和校验机制。
3. 前者访问对象属性；后者访问映射字典的键，普通 Pydantic 模型不按字典方式直接索引。
4. 前者显式配置 FastAPI 响应校验/序列化；后者是 Python 返回类型标注，FastAPI 也可能用于推断。
5. `=` 是关键字传参；`:` 是字典/JSON 的键值分隔符。
6. 模型要求的 `query` 缺失，参数验证失败。
7. 字符串字段类型正确，但被业务校验拒绝。
8. `return` 只是返回对象；`raise` 才启动异常传播和框架处理。
9. Uvicorn 已管理事件循环；在其中 `await` 异步协程。
10. 不需要；外部 HTTP 路由/契约未改变，变的是内部实现组织。

</details>

---

## 七、下一步学习衔接

Day 4 已经形成了最小的三层架构：

```text
Client (httpx)
    ↓ HTTP
API (FastAPI Endpoint)
    ↓ Python 调用
Service (generate_answer)
    ↑
Models (Pydantic 输入/输出约束)
```

**Day 5** 可在此基础上加入：环境变量与 `.env`、配置管理、`logging`、异常分类与处理，为以后接入真实 LLM API 做准备。
