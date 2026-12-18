# Week 1 · Day 5 · Part 3：Python 异常处理与 LLM API 错误处理

> 学习主题：`try / except / else / finally`、`raise`、自定义异常、异常传播、Logging 与 FastAPI 的异常映射。  
> 前置知识：Python 类和继承、`async/await`、FastAPI、Pydantic、Logging。

## 一、学习目标

完成本部分后，应当能够：

1. 解释 Python 捕获和传播异常的过程。
2. 区分 `return`、`raise`、`except`、`finally` 的作用。
3. 通过继承 `Exception` 定义业务异常类。
4. 使用 `raise ... from e` 保留底层错误的因果链。
5. 将 Service 层异常映射为合理的 HTTP 响应，并记录日志。
6. 解释**当 Service 抛出 `ValueError`，而 main.py 中没有匹配的 `except` 时发生什么**。

---

## 二、为什么 AI Service 需要异常处理？

一个 AI 服务可能包含：

```text
客户端请求 → FastAPI Endpoint → LLM Service → LLM API / 网络
                                     ↓
                                超时 / 连接失败 / 参数错误
```

我们希望一次上游调用失败时：

- 保留足够的日志用于排错；
- 向客户端返回恰当的 HTTP 状态码；
- 避免把内部敏感错误信息暴露给客户端；
- 不影响正常处理其他请求。

以下都是异常处理要解决的问题，而不只是防止 Python 程序退出。

## 三、基础：`try / except`

```python
try:
    print("步骤1")
    result = 10 / 0
    print("步骤2")
except ZeroDivisionError:
    print("捕获除零异常")

print("步骤3")
```

输出：

```text
步骤1
捕获除零异常
步骤3
```

执行到 `10 / 0` 时，Python 抛出 `ZeroDivisionError`。`try` 中剩下的 `步骤2` 不会执行，而是跳到匹配的 `except`；处理完成后，继续执行 `步骤3`。

### 3.1 `except ... as e`

```python
try:
    int("abc")
except ValueError as e:
    print(type(e).__name__)
    print(str(e))
```

输出（常见 Python 版本）：

```text
ValueError
invalid literal for int() with base 10: 'abc'
```

- `ValueError`：要捕获的异常类型；
- `as e`：将本次异常对象绑定到局部变量 `e`；
- `str(e)`：得到异常携带的描述信息。

### 3.2 多个 `except`：先具体，后宽泛

```python
try:
    ...
except TimeoutError:
    print("请求超时")
except ValueError:
    print("输入错误")
except Exception:
    print("其他未预期错误")
```

Python 按顺序检查处理分支，执行第一个匹配的 `except`。`Exception` 是很多普通异常的父类，因此通常要放在最后。

## 四、完整结构：`try / except / else / finally`

```python
try:
    result = 10 / 2
except ZeroDivisionError:
    print("计算失败")
else:
    print("计算成功：", result)
finally:
    print("本次计算结束")
```

输出：

```text
计算成功： 5.0
本次计算结束
```

| 语法 | 作用 |
|---|---|
| `try` | 运行可能发生异常的代码 |
| `except` | 发生匹配异常时执行 |
| `else` | `try` 没有抛出异常时执行 |
| `finally` | 正常执行、捕获异常、`return` 等情形下通常都会执行，常用于资源清理 |

注：`finally` 并非能应对进程被强制终止等所有情况。

## 五、`raise`、`return` 和 `logger.exception()` 的区别

```python
return {"answer": "hello"}         # 正常结束并返回结果
raise ValueError("参数不合法")        # 抛出异常，终止当前正常执行路径
```

`logger.exception()` **只负责记录异常堆栈**，不会自动再次抛出异常。

```python
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

try:
    10 / 0
except ZeroDivisionError:
    logger.exception("计算失败")  # 记录 Traceback
    print("异常已被处理")
```

如果想在记录后让上层继续处理，需显式再次 `raise`：

```python
try:
    10 / 0
except ZeroDivisionError:
    logger.exception("计算失败")
    raise  # 重新抛出当前异常
```

## 六、自定义异常：利用 Python 类的继承

我们之前学过：

```python
class Dog(Animal):
    pass
```

自定义异常与普通类采用相同的继承语法：

```python
class LLMServiceError(Exception):
    """LLM 服务相关错误的基类。"""
    pass


class LLMTimeoutError(LLMServiceError):
    """LLM 调用超时。"""
    pass
```

继承关系：

```text
Exception
  └── LLMServiceError
        └── LLMTimeoutError
```

测试：

```python
try:
    raise LLMTimeoutError("模型响应超时")
except LLMServiceError as e:
    print("捕获成功：", e)
```

输出：

```text
捕获成功： 模型响应超时
```

**为什么能捕获？** `LLMTimeoutError` 是 `LLMServiceError` 的子类，`except LLMServiceError` 同时匹配它的子类实例。因此要先写更具体的 `except LLMTimeoutError`，再写 `except LLMServiceError`。

## 七、`raise ... from e`：将底层错误转换为业务错误

```python
try:
    raise TimeoutError("网络读取超时")
except TimeoutError as e:
    raise LLMTimeoutError("模型响应超时") from e
```

含义：

```text
底层 TimeoutError
      ↓ 是新异常的原因
业务 LLMTimeoutError
```

这样既不要求 API 层知道每个 HTTP 客户端库的内部异常，又能通过 Traceback 追溯根因。

## 八、实践：在 FastAPI 中模拟 LLM 调用失败

建议继续使用项目目录：

```text
E:\INTERNSHIP\week1\code\day5
```

文件结构：

```text
day5/
├── .env
├── config.py
├── main.py
├── models.py
├── test_client.py
└── services/
    ├── __init__.py
    ├── chat.py
    └── errors.py          # 新增
```

### 8.1 `services/errors.py`：业务异常定义

```python
class LLMServiceError(Exception):
    """模型服务错误基类。"""
    pass


class LLMTimeoutError(LLMServiceError):
    """模型响应超时。"""
    pass
```

### 8.2 `services/chat.py`：模拟底层错误并转换

```python
import asyncio
import logging

from config import REPLY_PREFIX, DELAY_SECONDS
from services.errors import LLMServiceError, LLMTimeoutError

logger = logging.getLogger(__name__)


async def generate_answer(query: str) -> str:
    logger.info("开始调用 LLM Service")

    try:
        # 仅用于学习：模拟底层超时
        if query == "timeout-demo":
            raise TimeoutError("模拟底层网络超时")

        # 仅用于学习：模拟连接失败
        if query == "error-demo":
            raise ConnectionError("模拟模型服务连接失败")

        await asyncio.sleep(DELAY_SECONDS)
        answer = f"{REPLY_PREFIX}：{query}"
        logger.info("LLM 调用成功")
        return answer

    except TimeoutError as e:
        logger.exception("LLM 调用超时")
        raise LLMTimeoutError("模型响应超时") from e

    except ConnectionError as e:
        logger.exception("LLM 连接失败")
        raise LLMServiceError("模型服务暂时不可用") from e
```

### 8.3 `main.py`：将业务异常转换成 HTTP 错误

```python
import logging

from fastapi import FastAPI, HTTPException

from config import LOG_LEVEL
from models import ChatRequest, ChatResponse
from services.chat import generate_answer
from services.errors import LLMServiceError, LLMTimeoutError

logging.basicConfig(
    level=LOG_LEVEL,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)
app = FastAPI()


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    query = request.query.strip()

    if not query:
        raise HTTPException(status_code=400, detail="query 不能为空")

    try:
        answer = await generate_answer(query)

    except LLMTimeoutError:
        logger.warning("请求失败：模型响应超时")
        raise HTTPException(status_code=504, detail="模型响应超时，请稍后重试")

    except LLMServiceError:
        logger.warning("请求失败：模型服务不可用")
        raise HTTPException(status_code=503, detail="模型服务暂时不可用")

    return ChatResponse(answer=answer)
```

说明：`models.py` 使用 Day 4 的 `ChatRequest`、`ChatResponse`，`config.py` 使用 Day 5 Part 1 的配置（`REPLY_PREFIX`、`DELAY_SECONDS`、`LOG_LEVEL`）。如需单独创建，可使用：

```python
# models.py
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    query: str
    temperature: float = Field(default=0.7, ge=0, le=2)


class ChatResponse(BaseModel):
    answer: str
```

```python
# config.py
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env")

REPLY_PREFIX = os.getenv("REPLY_PREFIX", "模拟回复")
DELAY_SECONDS = float(os.getenv("DELAY_SECONDS", "1"))
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
```

```dotenv
# .env（示例）
REPLY_PREFIX=模拟回复
DELAY_SECONDS=1
LOG_LEVEL=INFO
```

### 8.4 启动与预期响应

安装依赖（如果尚未安装）：

```powershell
python -m pip install fastapi uvicorn python-dotenv pydantic httpx
```

在 Day 5 目录运行：

```powershell
python -m uvicorn main:app --reload --port 8001
```

打开 Swagger UI：<http://127.0.0.1:8001/docs>，测试 `POST /chat`：

**A. 正常请求**

```json
{"query":"hello"}
```

HTTP `200`：

```json
{"answer":"模拟回复：hello"}
```

**B. 模拟超时**

```json
{"query":"timeout-demo"}
```

HTTP `504`：

```json
{"detail":"模型响应超时，请稍后重试"}
```

**C. 模拟服务不可用**

```json
{"query":"error-demo"}
```

HTTP `503`：

```json
{"detail":"模型服务暂时不可用"}
```

这些测试关键字只是为了教学，不应作为真实系统的故障注入机制。

---

## 九、重点答疑：Service 抛出 `ValueError`，main.py 没有对应的 `except` 会怎样？

这是本次学习过程中提出的重要问题。

### 9.1 具体示例

假设 Service：

```python
async def generate_answer(query: str) -> str:
    if query == "value-error-demo":
        raise ValueError("模型内部参数错误")
    return f"模拟回复：{query}"
```

而 `main.py` 只有：

```python
try:
    answer = await generate_answer(request.query)
except LLMTimeoutError:
    raise HTTPException(status_code=504, detail="模型超时")
except LLMServiceError:
    raise HTTPException(status_code=503, detail="模型服务不可用")
```

当 Service 抛出 `ValueError` 时：

1. `generate_answer()` 不再正常返回。
2. `await generate_answer(...)` 处接收到异常。
3. Python 检查 `except LLMTimeoutError`，**不匹配**。
4. 检查 `except LLMServiceError`，**仍不匹配**。
5. 异常继续沿调用链向上寻找处理者。
6. 如果没有额外注册匹配的 FastAPI 异常处理器，FastAPI/Starlette 将其当作未处理的服务器异常，通常返回 HTTP **500 Internal Server Error**；服务端日志中会出现 Traceback。

```text
services/chat.py
  raise ValueError(...)
           ↓
main.py  await generate_answer(...)
           ↓
except LLMTimeoutError？否
except LLMServiceError？否
           ↓
FastAPI / Starlette 异常处理机制
           ↓
HTTP 500（未配置额外处理器的典型情况）
```

默认非调试模式中，客户端通常看到文本 `Internal Server Error`，不是包含内部异常详情的 JSON；实际响应格式可能受调试设置和自定义异常处理器影响。该请求失败通常**不会使整个 Uvicorn 服务进程退出**。

### 9.2 三种处理方案

**方案 A：API 层针对明确的 ValueError 单独捕获**

```python
except ValueError:
    logger.exception("请求参数相关错误")
    raise HTTPException(status_code=400, detail="请求参数不合法")
```

仅当错误真正由**客户端输入不合法**引起，才适合映射到 400。如果是服务端内部参数配置错误，不应该把责任归给客户端。

**方案 B：Service 转换为业务异常（适合已知的业务问题）**

```python
async def generate_answer(query: str) -> str:
    try:
        # 假定这里是底层模型服务的调用
        raise ValueError("上游模型参数错误")
    except ValueError as e:
        raise LLMServiceError("模型服务调用失败") from e
```

`main.py` 原有的 `except LLMServiceError` 就能捕获。但**不能不分原因地把所有 ValueError 都转换为 503**：只有真正属于暂时性上游故障的错误才适合 503，程序自身 Bug 应按内部错误处理。

**方案 C：在具体异常之后增加兜底处理**

```python
try:
    answer = await generate_answer(query)
except LLMTimeoutError:
    raise HTTPException(status_code=504, detail="模型超时")
except LLMServiceError:
    raise HTTPException(status_code=503, detail="模型服务不可用")
except Exception:
    logger.exception("未预期的服务端错误")
    raise HTTPException(status_code=500, detail="服务器内部错误")
```

它会捕获普通 `ValueError`、`TypeError` 等 `Exception` 子类；但是不要无条件吞掉异常，也不要把敏感的内部堆栈信息直接发给客户端。

### 9.3 异常继承关系与匹配对照

| Service 抛出 | main.py 中有 | 最终结果（示例） |
|---|---|---|
| `LLMTimeoutError` | `except LLMTimeoutError` | HTTP 504 |
| `LLMServiceError` | `except LLMServiceError` | HTTP 503 |
| `ValueError` | 只有前两个分支 | 未处理时通常 HTTP 500 |
| `ValueError` | `except ValueError` | 按该分支决定响应 |
| `ValueError` | `except Exception` | 按兜底分支决定响应 |

**核心规律：异常不是按文件名匹配，也不会自动转换类型，而是沿调用链寻找类型匹配的异常处理器。**

---

## 十、真实 HTTPX 请求的异常类型

```python
import httpx
from services.errors import LLMServiceError, LLMTimeoutError


async def call_model_api(url: str, payload: dict) -> dict:
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(url, json=payload)
            response.raise_for_status()
            return response.json()

    except httpx.TimeoutException as e:
        raise LLMTimeoutError("模型请求超时") from e

    except httpx.HTTPStatusError as e:
        raise LLMServiceError(
            f"上游模型接口返回 HTTP {e.response.status_code}"
        ) from e

    except httpx.RequestError as e:
        raise LLMServiceError("模型网络请求失败") from e
```

| HTTPX 异常 | 典型原因 |
|---|---|
| `httpx.TimeoutException` | 连接、读取、写入或等待连接池超时 |
| `httpx.ConnectError` | 建立连接失败（属于 `RequestError` 类别） |
| `httpx.HTTPStatusError` | 调用 `raise_for_status()` 后发现 4xx/5xx |
| `httpx.RequestError` | 发送请求过程中的其他网络/协议错误 |

由于 `httpx.TimeoutException` 也是 `httpx.RequestError` 的子类，**应在宽泛的 `except httpx.RequestError` 之前捕获超时**。

这段是错误处理结构示例，不是能直接调用任何 LLM 提供商的完整 SDK 代码。实际调用仍需正确的 API URL、认证、请求 Schema 和响应解析，且不要将密钥与敏感信息写入日志。

## 十一、常见错误与工程建议

1. **不要静默吞掉错误**：`except Exception: pass` 会让排错困难。
2. **不要在出错时伪装成功**：除非系统有明确的降级策略。
3. **不要把所有异常映射成 400**：400 主要表示客户端请求有问题；上游超时、服务不可用通常属于服务器/网关侧问题。
4. **不要把 `str(e)` 无条件返回给客户端**：可能泄露内部地址、请求、配置等信息。
5. **只在知道如何处理时捕获具体异常**；对未预期错误保留足够日志。
6. **Service 层优先表达业务错误，HTTP 状态码由 API 层决定**，便于未来复用 Service。
7. 注意异常的继承顺序：`LLMTimeoutError` 要放在 `LLMServiceError` 前面。

## 十二、知识总结

| 概念 | 一句话理解 |
|---|---|
| `try` | 执行可能出错的代码 |
| `except` | 捕获匹配的异常 |
| `else` | 没发生异常时执行 |
| `finally` | 通常用于无论成功失败都需要进行的清理 |
| `raise` | 主动抛出异常 |
| `except ... as e` | 获取本次异常对象 |
| 自定义异常类 | 通过继承 `Exception` 描述业务错误 |
| `raise ... from e` | 保留底层错误和新异常之间的因果链 |
| `logger.exception()` | 记录错误堆栈，不自动重新抛异常 |
| `HTTPException` | 告诉 FastAPI 返回指定 HTTP 错误 |
| 未匹配异常 | 继续向上层传播；FastAPI 中通常导致当前请求返回 500 |

### 一张图记住完整流程

```text
HTTP Request
      ↓
FastAPI Endpoint（main.py）
      ↓ await
Service（services/chat.py）
      ↓
底层网络 / 参数错误
      ↓
匹配的 except 是否存在？
      ├─ 是 → 记录日志 → 转为业务异常 → API 层处理 → HTTP 错误
      └─ 否 → 向调用者继续传播 → 若最终无人处理 → HTTP 500
```

## 十三、自测题

1. `try` 中发生异常后，后面的语句还会执行吗？
2. `logger.exception()` 是否等于 `raise`？
3. 为什么 `except LLMTimeoutError` 要放在 `except LLMServiceError` 前面？
4. `raise LLMTimeoutError(...) from e` 中的 `from e` 有什么作用？
5. Service 抛出 `ValueError`，但 Endpoint 只捕获 `LLMTimeoutError` 和 `LLMServiceError`，最终通常返回什么？
6. 一个内部配置错误导致的 `ValueError`，应该不应该无条件映射为 HTTP 400？
7. 为什么 Service 层不应处处直接抛 `HTTPException`？

<details>
<summary>参考答案</summary>

1. 当前 `try` 代码块剩余语句不会执行，转而寻找匹配的 `except`。
2. 不是；前者记录日志，后者改变控制流、抛出异常。
3. 因为 `LLMTimeoutError` 是 `LLMServiceError` 的子类，父类分支写在前面会先匹配。
4. 显式建立新异常和原异常的因果关系，便于追踪根因。
5. 如果没有其他匹配的异常处理器，通常是 HTTP 500。
6. 不应该；内部错误属于服务端责任。
7. 让 Service 与具体 Web 框架解耦，API 层统一决定外部 HTTP 语义。

</details>

---

**后续 Part 4：FastAPI 全局异常处理器**。下一步可以通过 `@app.exception_handler(...)` 减少每个 Endpoint 中重复的 `try / except`，并统一错误响应格式。
