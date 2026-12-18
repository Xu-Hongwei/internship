# Week 1 · Day 5 · Part 2：Python Logging 日志系统

> 学习目标：理解 Logging 相比 `print()` 的优势、日志级别、`basicConfig()` 与 `getLogger(__name__)` 的分工；将日志集成到 Day 5 FastAPI 项目，并理解 Logger 名称如何对应 Python 模块。

## 1. 为什么使用 Logging，而不是一直用 `print()`？

简单调试可以用：

```python
print("开始生成回答")
print("生成结束")
```

但真实 LLM / RAG / Agent 服务有多个步骤（接收请求 → 检索 → 调用工具 → 调用 LLM → 返回响应）。需要知道 **发生时间、严重程度、所在模块以及错误堆栈**。Python 内置的 `logging` 模块就用于处理这类问题，无需安装。

| 对比 | `print()` | `logging` |
|---|---|---|
| 输出文字 | ✓ | ✓ |
| 按严重程度过滤 | 需要自己实现 | 内置 |
| 附加时间、模块名 | 手动拼接 | 内置格式字段 |
| 打印异常堆栈 | 手动处理 | `logger.exception()` |
| 输出到文件等位置 | 自行处理 | 通过 Handler 实现 |

## 2. 五种常用日志级别

| 级别 | 数值 | 典型用途 |
|---|---:|---|
| `DEBUG` | 10 | 详细调试信息，例如中间步骤、张量形状 |
| `INFO` | 20 | 正常运行过程，例如请求进入、模型调用成功 |
| `WARNING` | 30 | 潜在问题，例如检索结果为空、请求参数可疑 |
| `ERROR` | 40 | 某项操作失败，例如上游 API 调用失败 |
| `CRITICAL` | 50 | 严重故障，例如核心服务不可用 |

当阈值是 `INFO` 时：`DEBUG` 会被过滤，其余四个级别可以输出。

### 最小示例：`logging_demo.py`

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

logger = logging.getLogger(__name__)

logger.debug("调试信息")
logger.info("程序启动")
logger.warning("API 调用较慢")
logger.error("API 调用失败")
logger.critical("核心服务不可用")
```

执行：

```powershell
python logging_demo.py
```

预期输出（日期时间只作示例；`DEBUG` 不显示）：

```text
2026-11-19 14:20:01 | INFO | __main__ | 程序启动
2026-11-19 14:20:01 | WARNING | __main__ | API 调用较慢
2026-11-19 14:20:01 | ERROR | __main__ | API 调用失败
2026-11-19 14:20:01 | CRITICAL | __main__ | 核心服务不可用
```

将 `level=logging.INFO` 改为 `logging.DEBUG`，五条日志都会显示。

## 3. `logging.basicConfig(...)` 的作用

```python
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
```

这是**函数调用**，`level=` 和 `format=` 都是**关键字参数**。`basicConfig()` 主要配置 **Root Logger（根 Logger）** 的默认 Handler 和日志级别、格式。

| 格式字段 | 含义 |
|---|---|
| `%(asctime)s` | 日志时间 |
| `%(levelname)s` | 日志级别 |
| `%(name)s` | Logger 名称 |
| `%(message)s` | 日志消息 |
| `%(filename)s` | 源文件名 |
| `%(lineno)d` | 记录日志的源代码行号 |

**注意：** `basicConfig()` 默认仅在 Root Logger 尚无 Handler 时配置；如果其他框架或库已经安装了 Handler，之后调用可能不生效。Uvicorn 本身也具有日志配置，不能保证所有 Uvicorn 日志都会变成我们指定的格式。大型项目应使用统一的专门日志配置，而不是在每个模块调用 `basicConfig()`。

## 4. `logging.getLogger(__name__)` 是什么？

```python
logger = logging.getLogger(__name__)
```

它获取一个**按名称识别的 Logger**。`__name__` 是 Python 模块中的内置特殊变量，其值取决于**模块如何被运行或导入**。

例如项目：

```text
day5/
├── main.py
├── config.py
└── services/
    ├── __init__.py
    └── chat.py
```

当使用 `python -m uvicorn main:app --reload --port 8001` 启动时：

| 所在文件 | 通常的 `__name__` | Logger 名称 |
|---|---|---|
| `main.py` | `main` | `main` |
| `services/chat.py` | `services.chat` | `services.chat` |
| `config.py` | `config` | `config` |

因此两处代码：

```python
# main.py
logger = logging.getLogger(__name__)
logger.info("收到聊天请求")
```

```python
# services/chat.py
logger = logging.getLogger(__name__)
logger.info("开始生成回答")
```

会分别生成名称为 `main` 和 `services.chat` 的日志。

**关键理解：不是“logger 写在哪，系统就自动把哪个文件名写进日志”，而是传给 `getLogger()` 的名称决定日志所属 Logger。** 使用 `__name__` 才会让名称自动对应 Python 模块。

反例：

```python
# 即使写在 services/chat.py，日志名仍然是 custom_agent
logger = logging.getLogger("custom_agent")
logger.info("开始生成回答")
```

### 为什么有时叫 `__main__`？

直接执行 `python main.py` 时，这个脚本中的 `__name__ == "__main__"`；通过 `uvicorn main:app` **导入**时，`__name__` 通常是 `"main"`。这不是 Logger 出错，而是 Python 的模块运行规则。

## 5. 为什么只在 `main.py` 写一次 `basicConfig()`？

**配置日志**与**记录日志**是两个不同职责：

- `logging.basicConfig(...)`：统一设定日志怎么输出。
- `logging.getLogger(__name__)`：每个模块取到自己的具名 Logger。
- `logger.info(...)` / `logger.warning(...)` 等：实际输出日志记录。

典型的日志传播流程：

```text
main.py: logger.info(...)
          │
          ├── main Logger ──────────┐
          │                          │
chat.py: logger.info(...)            │
          │                          ▼
          └── services.chat Logger → Root Logger → Handler → 终端
```

默认情况下，具名 Logger 会把日志向父 Logger 传播，因此能够复用根 Logger 的 Handler 与格式。

如果 `main.py` 和 `chat.py` 都调用：

```python
logging.basicConfig(level=logging.INFO)   # main.py
logging.basicConfig(level=logging.DEBUG)  # chat.py
```

第二次调用**一般不会覆盖第一次的配置**，更不是让两个文件分别使用不同级别。这会使项目配置难以维护。因此我们在应用启动入口集中配置，在业务模块只写 `getLogger(__name__)`。

> 更严谨地说，`basicConfig()` 不是“自动对每个文件生效”，而是配置根日志处理；模块 Logger 通过默认日志传播机制共用这些处理器。模块自身也可以单独设置级别，例如 `logging.getLogger("services.chat").setLevel(logging.DEBUG)`。

## 6. 工程实践：将 Logging 加入 Day 5 FastAPI 项目

工作目录：

```text
E:\INTERNSHIP\week1\code\day5\
```

目录：

```text
day5/
├── .env
├── config.py
├── main.py
├── models.py
├── test_client.py
└── services/
    ├── __init__.py
    └── chat.py
```

### 6.1 `.env`

```dotenv
REPLY_PREFIX=模拟回复
DELAY_SECONDS=1
LLM_API_KEY=
LOG_LEVEL=INFO
```

### 6.2 `config.py`

```python
import os
from pathlib import Path
from dotenv import load_dotenv

# 无论从哪个工作目录启动，都定位到当前项目的 .env
env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(env_path)

REPLY_PREFIX = os.getenv("REPLY_PREFIX", "模拟回复")
DELAY_SECONDS = float(os.getenv("DELAY_SECONDS", "1"))
LLM_API_KEY = os.getenv("LLM_API_KEY") or None
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
```

解释：`os.getenv()` 返回字符串或 `None`；`float()` 用于把等待时间转成数字；`upper()` 把日志级别统一成大写。环境变量通常在进程启动时加载，更改 `.env` 后建议手动重启服务。

### 6.3 `models.py`

```python
from pydantic import BaseModel, Field

class ChatRequest(BaseModel):
    query: str
    temperature: float = Field(default=0.7, ge=0, le=2)

class ChatResponse(BaseModel):
    answer: str
```

### 6.4 `services/chat.py`

```python
import asyncio
import logging

from config import REPLY_PREFIX, DELAY_SECONDS

# 业务模块只获取 Logger，不重复配置 basicConfig
logger = logging.getLogger(__name__)

async def generate_answer(query: str) -> str:
    logger.info("开始生成回答")

    # 模拟异步 LLM API 调用
    await asyncio.sleep(DELAY_SECONDS)

    answer = f"{REPLY_PREFIX}：{query}"
    logger.info("回答生成完成")
    return answer
```

### 6.5 `main.py`

```python
import logging
from fastapi import FastAPI, HTTPException

from config import LOG_LEVEL
from models import ChatRequest, ChatResponse
from services.chat import generate_answer

# 启动入口集中配置日志
logging.basicConfig(
    level=LOG_LEVEL,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)

app = FastAPI()

@app.get("/health")
async def health():
    logger.info("健康检查请求")
    return {"status": "ok"}

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    # 只记录长度，不把可能敏感的用户输入直接写入日志
    logger.info("收到聊天请求，query长度=%d", len(request.query))
    query = request.query.strip()

    if not query:
        logger.warning("用户提交了空白 query")
        raise HTTPException(status_code=400, detail="query 不能为空")

    answer = await generate_answer(query)
    logger.info("聊天请求处理成功")
    return ChatResponse(answer=answer)
```

**为什么使用 `%d`？**

```python
logger.info("收到聊天请求，query长度=%d", len(request.query))
```

这是 Logging 的延迟格式化参数写法。当级别不需要输出时，能够避免通常由 f-string 提前执行的字符串插值。`%d` 对应整数，`%s` 对应字符串。

### 6.6 启动并测试

此前 8000 端口曾出现 `WinError 10013`，练习时可以尝试改用 8001：

```powershell
cd E:\INTERNSHIP\week1\code\day5
python -m uvicorn main:app --reload --port 8001
```

浏览器访问：`http://127.0.0.1:8001/docs`，对 `POST /chat` 提交：

```json
{"query": "hello"}
```

预期 HTTP 响应（200）：

```json
{"answer": "模拟回复：hello"}
```

预期业务日志（时间仅示例；Uvicorn 也可能输出自己的日志）：

```text
2026-11-19 14:20:01 | INFO | main | 收到聊天请求，query长度=5
2026-11-19 14:20:01 | INFO | services.chat | 开始生成回答
2026-11-19 14:20:02 | INFO | services.chat | 回答生成完成
2026-11-19 14:20:02 | INFO | main | 聊天请求处理成功
```

**异常输入实验：**

```json
{"query": "   "}
```

预期 HTTP 400：

```json
{"detail": "query 不能为空"}
```

预期业务日志：

```text
INFO | main | 收到聊天请求，query长度=3
WARNING | main | 用户提交了空白 query
```

由于 `raise HTTPException(...)` 会中断当前正常流程，所以不会进入 `generate_answer()`，也就没有 `services.chat` 的日志。

## 7. `logger.error()` 和 `logger.exception()` 的区别

**错误信息：**

```python
logger.error("LLM API 调用失败")
```

**在异常处理代码块中记录错误及完整 Traceback：**

```python
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

try:
    result = 10 / 0
except ZeroDivisionError:
    logger.exception("计算过程发生错误")
```

预期输出包含（文件路径和行号因环境而异）：

```text
ERROR:__main__:计算过程发生错误
Traceback (most recent call last):
  ...
ZeroDivisionError: division by zero
```

`logger.exception()` 会把当前异常的 Traceback 写入日志，但**不会自动重新抛出异常**，也不会自动让 API 返回 500。如果要继续向上传递错误，需要再使用 `raise`。

## 8. 在 Agent / LLM 服务中该记录什么？

推荐记录：请求是否进入、Tool / LLM 调用是否成功、耗时、Token 用量、重试次数、异常类型等。

```python
logger.info("LLM latency=%.2f seconds", latency)
logger.info("Token usage=%d", token_usage)
logger.warning("检索结果为空")
```

**不要在日志中直接输出：** API Key、Authorization Header、完整敏感用户输入、个人隐私或机密检索结果。

## 9. 今日追问专门复盘

### 问题一：Logger 写在哪个文件，日志位置就是那个文件吗？

**答：不完全是。** 日志的 Logger 名称由 `getLogger()` 的参数决定。推荐传入 `__name__`，这样可对应模块名；若传自定义字符串，则日志显示自定义名称。实际的源文件路径、行号可以通过 `%(filename)s`、`%(lineno)d` 等格式字段单独显示。

### 问题二：为什么只有 `main.py` 有 `logging.basicConfig(...)`？

**答：它配置的是默认根日志处理体系，不需要每个文件都配置。** 各模块通过 `getLogger(__name__)` 获取自身 Logger，并利用默认的日志传播机制复用集中配置。实际应用的日志初始化应放在合适的启动阶段；若框架已设置日志 Handler，`basicConfig()` 可能不生效。

### 问题三：`logger.info()` 与 `logging.info()` 一样吗？

都能记录日志，但 `logging.info()` 是根 Logger 的快捷方式；`logger.info()` 使用你获取的具名 Logger，更适合多模块工程项目。

## 10. 动手练习与自测

- [ ] 把 `.env` 中的 `LOG_LEVEL=INFO` 改成 `LOG_LEVEL=WARNING`，重启服务，确认业务 INFO 日志不再输出。
- [ ] 向 `/chat` 发送空白字符串，确认出现 WARNING 日志和 HTTP 400。
- [ ] 在 `logging_demo.py` 中触发一次 `ZeroDivisionError` 并用 `logger.exception()` 记录堆栈。
- [ ] 修改日志格式，加入 `%(filename)s:%(lineno)d`，查看日志的真实代码位置。

**自测：**

1. `level=logging.INFO` 时，`logger.debug()` 为什么不输出？
2. 为什么 `main.py` 和 `services/chat.py` 能输出相同格式的日志？
3. `__name__` 为什么有时是 `main`，有时是 `__main__`？
4. 修改 `.env` 中 `LOG_LEVEL` 后为什么需要重启服务？
5. `logger.exception()` 和 `raise` 的作用有什么不同？

**参考要点：** ① 低于日志阈值；② Logger 默认向上传播并共用根 Handler；③ 被导入或直接运行的区别；④ 配置在进程启动时加载；⑤ 前者记录异常，后者抛出或重新抛出异常。

---

## 本节结论

```text
basicConfig()           → 集中配置“怎么输出日志”
getLogger(__name__)     → 获取当前模块的具名 Logger
logger.info()/warning() → 记录具体运行事件
logger.exception()      → 在 except 中记录错误堆栈
```

下一部分：**Day 5 · Part 3：`try / except`、自定义异常与 LLM API 调用失败处理**。
