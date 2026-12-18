# Week 1 · Day 5 · Part 4：FastAPI 全局异常处理器

> 主题：`@app.exception_handler()`、业务异常与 HTTP 响应映射、局部 `except` 的优先级、重复路由问题  
> 基于 Day 5 已有项目，运行环境：Python + FastAPI + Uvicorn

## 一、学习目标

学完本部分，你应能：

1. 理解全局异常处理器的注册方式与触发时机。
2. 使用 `Request`、异常对象 `exc` 和 `JSONResponse` 返回统一错误响应。
3. 将 Service 层自定义异常映射到 HTTP 503、504，将未预期错误映射到 500。
4. 区分局部 `try / except` 和全局 Handler 的执行顺序。
5. 排查同一应用中重复定义路由导致的异常处理“似乎未生效”。

---

## 二、为什么需要全局异常处理器？

之前每个 Endpoint 都要写类似的代码：

```python
@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    try:
        answer = await generate_answer(request.query)
    except LLMTimeoutError:
        raise HTTPException(status_code=504, detail="模型响应超时")
    except LLMServiceError:
        raise HTTPException(status_code=503, detail="模型服务暂时不可用")
    return ChatResponse(answer=answer)
```

当 `/chat`、`/summarize`、`/agent/run` 等接口都调用 LLM 时，这种处理会大量重复。

使用全局异常处理器后，Endpoint 主要负责**请求校验与调用 Service**，而异常响应集中管理：

```text
HTTP 请求
  ↓
FastAPI Endpoint（/chat）
  ↓ await
Service（generate_answer）
  ↓ raise 业务异常
全局 Exception Handler
  ↓
HTTP JSON 响应（503 / 504 / 500）
```

---

## 三、核心语法：`@app.exception_handler()`

```python
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

app = FastAPI()

@app.exception_handler(LLMTimeoutError)
async def handle_llm_timeout(request: Request, exc: LLMTimeoutError):
    return JSONResponse(
        status_code=504,
        content={"detail": "模型响应超时，请稍后重试"},
    )
```

### 3.1 `@app.exception_handler(LLMTimeoutError)`

这是**异常处理器注册装饰器**：请求处理时如果 `LLMTimeoutError` 没有被内部代码处理，框架会使用对应的 Handler。

它和 `@app.post("/chat")` 的作用不一样：

| 装饰器 | 作用 |
|---|---|
| `@app.post("/chat")` | 将函数注册为 HTTP 路由处理函数 |
| `@app.exception_handler(LLMTimeoutError)` | 将函数注册为指定异常类型的处理器 |

### 3.2 `request: Request` 与 `request: ChatRequest`

这两个名字都叫 `request`，但**类型不同**：

| 写法 | 对象类型 | 用途 |
|---|---|---|
| `request: Request` | FastAPI/Starlette 的 HTTP Request 对象 | 获取请求方法、路径、Header 等信息 |
| `request: ChatRequest` | 你定义的 Pydantic 实例 | 读取经过校验的 JSON Body 字段 |

例如，`Request` 可访问：

```python
request.method    # "POST"
request.url.path  # "/chat"
```

### 3.3 `exc: LLMTimeoutError`

`exc` 是传给处理器的**异常对象**，类似此前的 `except LLMTimeoutError as e` 中的 `e`。

### 3.4 `JSONResponse` 与 `HTTPException`

- `raise HTTPException(...)`：在 Endpoint 中**抛出 HTTP 异常**，交给框架处理。
- `return JSONResponse(...)`：在异常 Handler 中**直接返回 HTTP 响应**。

例如：

```python
return JSONResponse(
    status_code=504,
    content={"detail": "模型响应超时，请稍后重试"},
)
```

客户端看到的状态码为 `504`，响应 Body 为：

```json
{"detail": "模型响应超时，请稍后重试"}
```

---

## 四、完整工程实践

继续使用原来的 Day 5 目录：

```text
E:\INTERNSHIP\week1\code\day5\
├── .env
├── config.py
├── main.py
├── models.py
└── services/
    ├── __init__.py
    ├── chat.py
    └── errors.py
```

这里沿用 Part 1、Part 2 已经建立的 `.env`、`config.py`、`models.py`。

### 4.1 `services/errors.py`：定义业务异常

```python
class LLMServiceError(Exception):
    """LLM 服务异常基类。"""
    pass


class LLMTimeoutError(LLMServiceError):
    """LLM 请求超时。"""
    pass
```

继承结构：

```text
Exception
├── LLMServiceError
│   └── LLMTimeoutError
└── ValueError
```

所以 `LLMTimeoutError` 也是 `LLMServiceError`，但 `ValueError` 不是。

### 4.2 `services/chat.py`：模拟业务层错误

```python
import asyncio
import logging

from config import REPLY_PREFIX, DELAY_SECONDS
from services.errors import LLMServiceError, LLMTimeoutError

logger = logging.getLogger(__name__)


async def generate_answer(query: str) -> str:
    logger.info("开始调用 LLM Service")

    try:
        # 以下条件仅用于测试异常处理流程
        if query == "timeout-demo":
            raise TimeoutError("模拟底层超时")

        if query == "error-demo":
            raise ConnectionError("模拟模型连接失败")

        if query == "value-error-demo":
            raise ValueError("模拟内部参数错误")

        await asyncio.sleep(DELAY_SECONDS)
        return f"{REPLY_PREFIX}：{query}"

    except TimeoutError as e:
        logger.exception("LLM 调用超时")
        raise LLMTimeoutError("模型响应超时") from e

    except ConnectionError as e:
        logger.exception("LLM 连接失败")
        raise LLMServiceError("模型服务不可用") from e
```

这里**故意不捕获 `ValueError`**，以观察未预期异常如何传播到全局处理器。

### 4.3 `main.py`：注册全局处理器及路由

**将之前重复的 `/chat`、`/health` 删除，每个方法 + 路径只保留一个路由。**

```python
import logging

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

from config import LOG_LEVEL
from models import ChatRequest, ChatResponse
from services.chat import generate_answer
from services.errors import LLMServiceError, LLMTimeoutError


# 全局日志配置（本练习集中执行一次）
logging.basicConfig(
    level=LOG_LEVEL,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)

# 只创建一个 FastAPI 应用实例
app = FastAPI()


@app.exception_handler(LLMTimeoutError)
async def handle_llm_timeout(request: Request, exc: LLMTimeoutError):
    logger.warning("模型响应超时：%s", request.url.path)
    return JSONResponse(
        status_code=504,
        content={"detail": "模型响应超时，请稍后重试"},
    )


@app.exception_handler(LLMServiceError)
async def handle_llm_error(request: Request, exc: LLMServiceError):
    logger.warning("模型服务异常：%s", request.url.path)
    return JSONResponse(
        status_code=503,
        content={"detail": "模型服务暂时不可用"},
    )


@app.exception_handler(Exception)
async def handle_unknown_error(request: Request, exc: Exception):
    logger.error(
        "未预期错误：%s",
        request.url.path,
        exc_info=(type(exc), exc, exc.__traceback__),
    )
    return JSONResponse(
        status_code=500,
        content={"detail": "服务器内部错误"},
    )


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    query = request.query.strip()

    if not query:
        raise HTTPException(
            status_code=400,
            detail="query 不能为空",
        )

    # 不再为每一种业务异常重复写 try / except
    answer = await generate_answer(query)
    return ChatResponse(answer=answer)
```

**说明：** `logging.basicConfig()` 是用于教学的简化配置。Uvicorn 可能已有自己的 Logging Handler；生产项目通常会使用专门的日志配置。

### 4.4 `models.py` 与 `config.py`（检查已有代码）

`models.py` 应包含：

```python
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    query: str
    temperature: float = Field(default=0.7, ge=0, le=2)


class ChatResponse(BaseModel):
    answer: str
```

`config.py` 应包含相当于如下的配置：

```python
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env")

REPLY_PREFIX = os.getenv("REPLY_PREFIX", "模拟回复")
DELAY_SECONDS = float(os.getenv("DELAY_SECONDS", "1"))
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
```

`.env` 例如：

```dotenv
REPLY_PREFIX=模拟回复
DELAY_SECONDS=1
LOG_LEVEL=INFO
```

---

## 五、运行和六组实验

在 PowerShell 中执行：

```powershell
cd E:\INTERNSHIP\week1\code\day5
python -m uvicorn main:app --reload --port 8001
```

> 沿用之前可尝试的 8001 端口。若仍有端口权限问题，请换用未被占用、未被系统保留的端口。

打开 Swagger UI：<http://127.0.0.1:8001/docs>，对 `POST /chat` 分别发送：

| 场景 | Request Body | 预期 HTTP 状态 | 响应要点 |
|---|---|---|---|
| 正常请求 | `{"query":"hello"}` | 200 | `{"answer":"模拟回复：hello"}` |
| 空白输入 | `{"query":"   "}` | 400 | `{"detail":"query 不能为空"}` |
| 缺少字段 | `{"temperature":0.7}` | 422 | Pydantic 校验详情，包括缺少 `query` |
| 模型超时 | `{"query":"timeout-demo"}` | 504 | `{"detail":"模型响应超时，请稍后重试"}` |
| 模型服务异常 | `{"query":"error-demo"}` | 503 | `{"detail":"模型服务暂时不可用"}` |
| 未预期错误 | `{"query":"value-error-demo"}` | 500 | `{"detail":"服务器内部错误"}` |

正常请求的回复前缀取决于你当前 `.env` 中的 `REPLY_PREFIX`。

**注意：** 即使 `Exception` 的兜底处理器生成了 HTTP 500，Uvicorn 仍可能在控制台打印该异常的 Traceback；这是框架记录未预期异常的正常行为。Swagger 的自动文档也不一定自动列出你所有自定义的 503/504 响应，需要通过 `responses=` 额外声明才会完整展示。

---

## 六、重点答疑：局部 `except` 与全局 Handler 谁先执行？

**局部 `except` 有机会先处理当前函数调用产生的异常。**

### 情况 A：Endpoint 没有捕获

```python
@app.post("/chat")
async def chat(request: ChatRequest):
    return {"answer": await generate_answer(request.query)}
```

如果 Service 抛出 `LLMTimeoutError`：

```text
Service 抛出 LLMTimeoutError
       ↓
Endpoint 没有捕获
       ↓
全局 handle_llm_timeout()
       ↓
HTTP 504
```

### 情况 B：Endpoint 捕获后直接返回

```python
try:
    answer = await generate_answer(query)
except LLMTimeoutError:
    return {"answer": "降级回复"}
```

异常被局部处理，**全局处理器不会运行**。未额外设置状态码时，这里返回 HTTP 200。

### 情况 C：Endpoint 捕获后转换为 HTTPException

```python
try:
    answer = await generate_answer(query)
except LLMTimeoutError:
    raise HTTPException(status_code=504, detail="模型超时")
```

`LLMTimeoutError` 已经被局部捕获，后续抛出的是**另一个异常** `HTTPException`，会交给 FastAPI 内置的 HTTP 异常处理机制，而不是你注册的 `LLMTimeoutError` Handler。

### 情况 D：Endpoint 捕获后使用 `raise` 重新抛出

```python
try:
    answer = await generate_answer(query)
except LLMTimeoutError:
    logger.warning("Endpoint 检测到模型超时")
    raise
```

`raise`（不带参数）会重新抛出当前异常，随后由全局 `LLMTimeoutError` Handler 接管。

| Endpoint 中的行为 | 全局 `LLMTimeoutError` Handler 是否执行？ |
|---|---|
| 不捕获异常 | 是 |
| 捕获后 `return` | 否 |
| 捕获后 `raise HTTPException(...)` | 否；交给 HTTPException 的处理机制 |
| 捕获后直接 `raise` | 是 |

---

## 七、你遇到的真实问题：重复定义 `/chat` 路由

你先前在同一个 `main.py` 中写了两次：

```python
@app.post("/chat")
async def chat(request: ChatRequest):
    # 第一个：没有 try/except
    answer = await generate_answer(request.query)
    return {"answer": answer}


@app.post("/chat")
async def chat(request: ChatRequest):
    # 第二个：有 try/except
    try:
        answer = await generate_answer(request.query)
    except LLMTimeoutError:
        logger.warning("请求失败：模型响应超时")
        raise HTTPException(status_code=504, detail="模型超时")
    return {"answer": answer}
```

与此同时，你还注册了：

```python
@app.exception_handler(LLMTimeoutError)
async def handle_llm_timeout(request: Request, exc: LLMTimeoutError):
    logger.warning("模型响应超时aaa：%s", request.url.path)
    return JSONResponse(status_code=504, content={"detail": "模型超时"})
```

请求时只看到了：

```text
WARNING | main | 模型响应超时aaa：/chat
```

### 7.1 原因不是“全局 Handler 优先级更高”

**原因是两个相同 HTTP 方法、相同路径的路由重复注册。** 在普通 Starlette/FastAPI 路由匹配下，先注册的匹配路由通常先处理请求；因此第一个 `/chat` 被执行，第二个 `/chat` 的局部 `except` 没有机会运行。

```text
POST /chat
    ↓
第一个已注册的 /chat
    ↓
调用 generate_answer()
    ↓
抛出 LLMTimeoutError
    ↓
第一个 /chat 没有 except
    ↓
全局 Handler
    ↓
输出「模型响应超时aaa」
```

Python 层面两个 `async def chat` 的同名定义还会让**后面的 `chat` 名称覆盖前面的名称绑定**，但不表示 FastAPI 会取消之前注册的路由；路由表中可以同时保留两个 Endpoint 对象。

### 7.2 如何排查？

可临时在两个处理函数各加一条日志：

```python
logger.info("执行第一个 chat")
logger.info("执行第二个 chat")
```

访问 `/chat`，就能确认实际进入了哪个函数。还可以查看已注册路由：

```python
for route in app.routes:
    print(getattr(route, "path", None), getattr(route, "methods", None))
```

### 7.3 正确修改原则

- `app = FastAPI()` 在这份单应用项目中只保留**一次**。
- `POST /chat` 只注册**一次**，`GET /health` 也只注册**一次**。
- 如果本节目的是验证全局 Handler，就删除 Endpoint 中针对同类业务异常的重复 `try / except`。
- 不要依靠同路径、同方法重复注册来“覆盖”旧接口；应直接修改原函数。

> 你最初贴出的代码还重复执行了 `app = FastAPI()`。若在同一模块中再次赋值 `app = FastAPI()`，会生成新的应用对象，使前面注册在旧对象上的路由/异常处理器不属于最终的新应用；这一点与“同一个 app 上重复路由注册”是两个不同问题。

---

## 八、常见错误与边界情况

### 8.1 `HTTPException`、422 和通用 Exception 处理器的关系

- `HTTPException`：FastAPI 已有内置处理器，通常直接返回指定 HTTP 状态及 `detail`。
- Pydantic 请求校验失败：FastAPI 使用 `RequestValidationError` 处理器，通常返回 422。
- `ValueError` 等未处理普通异常：可由注册到 `Exception` 的兜底处理器返回 500。

全局 `@app.exception_handler(Exception)` **不意味着一定覆盖**已有的 HTTPException / RequestValidationError 处理器。

### 8.2 `response_model` 是否影响错误响应？

```python
@app.post("/chat", response_model=ChatResponse)
```

`response_model` 用于正常路由响应的数据校验与序列化；由异常 Handler 直接构造的 `JSONResponse` 不会被强行转换为 `ChatResponse`。

### 8.3 为什么注册了 500 Handler，终端仍显示报错？

Starlette 的服务端错误处理中间件可能在生成 500 响应后继续向外抛出异常，供服务器或测试环境记录。因此看到 Traceback 不一定表示 Handler 失效。关键要检查客户端实际获得的状态码和响应体。

### 8.4 实际生产环境不要把所有错误都当成 503

- 输入错误：通常使用 400 或 422。
- 上游依赖暂不可用：可能使用 503。
- 上游依赖超时：网关式接口中常使用 504。
- 代码缺陷、意外 `ValueError`：通常应保留为 500 并记录详细日志。

异常转换应根据**错误语义**决定，而不是只根据异常名称机械映射。

---

## 九、最终知识点对照表

| 概念 | 含义 |
|---|---|
| `@app.exception_handler(MyError)` | 全局注册指定异常的处理器 |
| `request: Request` | 整个 HTTP 请求对象 |
| `exc: MyError` | 被捕获的异常实例 |
| `return JSONResponse(...)` | 生成指定状态码和 JSON Body |
| 局部 `except` | 在当前调用链中先行捕获异常 |
| `raise`（不带参数） | 重新抛出当前异常 |
| 自定义业务异常 | 让 Service 不直接依赖 HTTP 错误类型 |
| `Exception` 兜底 Handler | 将未预期异常转换为统一的 500 响应 |
| 重复路由 | 相同方法与路径重复注册，容易导致意外匹配 |
| 重复 `app = FastAPI()` | 创建新应用对象，旧应用注册内容不会自动转移 |

---

## 十、自测题（附参考答案）

**1. 为什么全局 Handler 使 `/chat` 不再需要逐个写 `except LLMTimeoutError`？**  
因为异常可从 Service 经 Endpoint 向上传播，由统一注册的 Handler 接管并返回 HTTP 响应。

**2. `LLMTimeoutError` 同时也是 `LLMServiceError`，为什么最终进入超时 Handler？**  
因为 FastAPI/Starlette 按异常类型及其继承关系寻找匹配处理器，优先使用更具体的异常类型处理器。

**3. Endpoint 捕获 `LLMTimeoutError` 后 `return {"answer": "fallback"}`，全局 Handler 运行吗？**  
不运行，因为异常已在局部处理完成。

**4. Endpoint 捕获后写 `raise HTTPException(status_code=504)`，运行哪个 Handler？**  
原始异常被捕获，之后处理的是 HTTPException，通常由 FastAPI 的内置 HTTP 异常处理器响应。

**5. `ValueError` 没有任何局部 `except`，最终会怎样？**  
异常继续传播；有 `Exception` 兜底 Handler 时由它生成 500 响应，否则默认也通常是 500。

**6. 为什么你只看到日志“模型响应超时aaa：/chat”，没有看到第二个 `/chat` 的 `except` 日志？**  
因为你重复注册了相同的 POST `/chat`，实际处理的是先注册的第一个 Endpoint；并不是全局 Handler 抢先于第二个 Endpoint 的局部 `except`。

**7. 如果在同一个文件再次写 `app = FastAPI()`，会发生什么？**  
产生一个新的应用对象；先前注册在旧 app 上的内容不会自动转移。

---

## 十一、本部分一句话总结

**Service 负责抛出有业务含义的异常；Endpoint 负责请求处理；全局 Exception Handler 负责将未被局部处理的异常统一转换为 HTTP 响应。路由匹配发生在异常处理之前，因此重复路由注册可能造成看似异常处理“优先级不对”的假象。**
