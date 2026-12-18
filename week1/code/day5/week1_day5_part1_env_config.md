# Week 1 · Day 5 — Part 1：环境变量与配置管理

> 学习目标：把昨天的 FastAPI 示例升级为**配置与业务逻辑分离**的 AI Service。掌握环境变量、`.env`、`python-dotenv`、`config.py` 和 `.gitignore` 的基本用法。

## 一、为什么要学习配置管理？

Day 4 的聊天服务把业务参数写死在源码里：

```python
import asyncio

async def generate_answer(query: str) -> str:
    await asyncio.sleep(1)
    return f"模拟回复：{query}"
```

真实 LLM / Agent 项目往往还有 `API_KEY`、`MODEL_NAME`、`BASE_URL`、`TIMEOUT` 等配置。如果全部硬编码在源码里，会遇到：

- API Key 容易被错误提交到 Git 仓库；
- 切换模型或不同运行环境时要修改代码；
- 配置分散在多个文件里，维护困难。

因此要区分：

```text
配置数据（.env）
    ↓
配置管理（config.py）
    ↓
业务逻辑（services/chat.py）
    ↓
HTTP 接口（main.py）
```

## 二、环境变量（Environment Variable）是什么？

环境变量是操作系统传递给进程的**名称—值**配置。Python 使用 `os.getenv()` 读取：

```python
import os

model_name = os.getenv("MODEL_NAME", "default-model")
print(model_name)
```

当 `MODEL_NAME` 未设置时，输出：

```text
default-model
```

语法：

```python
os.getenv("变量名", "默认值")
```

**注意：环境变量通常按字符串读取。**

```python
import os

timeout = os.getenv("TIMEOUT_SECONDS", "30")
print(timeout)
print(type(timeout))
```

在未设置该环境变量时，输出：

```text
30
<class 'str'>
```

如果后续需要数值，要显式转换：

```python
timeout = int(os.getenv("TIMEOUT_SECONDS", "30"))
```

## 三、什么是 `.env` 文件？

`.env` 文件让我们在本地集中写配置，而不必每次运行程序手工设置环境变量。

示例 `.env`：

```dotenv
REPLY_PREFIX=模拟回复
DELAY_SECONDS=1
LLM_API_KEY=
```

与 Python 函数传参和字典不同，`.env` 使用的是如下配置格式：

```text
变量名=变量值
```

它不是 Python 代码。即使写 `DELAY_SECONDS=1`，读取后仍然需要按目标类型转换。

### `.env` 会被 `os.getenv()` 自动读取吗？

**不会。** `os.getenv()` 读取的是**当前进程环境**，不会主动解析 `.env`。本地项目可以使用 `python-dotenv`：

```powershell
python -m pip install python-dotenv
```

```python
import os
from dotenv import load_dotenv

load_dotenv()                  # 从 .env 加载配置到当前进程环境
print(os.getenv("REPLY_PREFIX"))
```

如果 `.env` 包含 `REPLY_PREFIX=模拟回复`，预期输出：

```text
模拟回复
```

执行流程：

```text
.env → load_dotenv() → 进程环境 → os.getenv() → Python 变量
```

`load_dotenv()` 默认**不会覆盖**进程中已存在的同名环境变量。

## 四、为什么需要 `config.py`？

如果所有文件都直接调用 `os.getenv()`，配置读取逻辑会重复。因此用 `config.py` 负责**统一加载、转换与管理**配置：

```text
.env
  ↓
config.py
  ├── main.py
  └── services/chat.py
```

## 五、动手实践：升级 Day 4 项目

在 Windows 的 VS Code / PowerShell 中，将昨天的项目复制到新的 Day 5 目录：

```text
E:\INTERNSHIP\week1\code\day5\
```

目标项目结构：

```text
day5/
├── .env
├── .gitignore
├── config.py
├── main.py
├── models.py
├── test_client.py
└── services/
    ├── __init__.py
    └── chat.py
```

### 第 1 步：创建 `.env`

```dotenv
REPLY_PREFIX=模拟回复
DELAY_SECONDS=1
LLM_API_KEY=
```

此阶段仍使用模拟 LLM Service，暂时不需要真实密钥。

### 第 2 步：创建 `config.py`

```python
import os
from pathlib import Path

from dotenv import load_dotenv

# 找到 config.py 同级目录中的 .env
ENV_PATH = Path(__file__).resolve().parent / ".env"
load_dotenv(ENV_PATH)

# 将外部配置统一转换为程序需要的类型
REPLY_PREFIX = os.getenv("REPLY_PREFIX", "模拟回复")
DELAY_SECONDS = float(os.getenv("DELAY_SECONDS", "1"))
LLM_API_KEY = os.getenv("LLM_API_KEY") or None
```

理解三处：

1. `Path(__file__).resolve().parent`：当前 `config.py` 的所在文件夹，避免依赖启动命令所在目录。
2. `float(os.getenv(...))`：环境变量是字符串，但 `asyncio.sleep()` 需要数值。
3. `os.getenv("LLM_API_KEY") or None`：不存在或为空字符串时转换为 `None`。

> 小提示：如果 `DELAY_SECONDS` 填入非数值文本，例如 `abc`，`float(...)` 会抛出 `ValueError`。后续可以用 Pydantic Settings 进行更完整的配置验证。

### 第 3 步：修改 `services/chat.py`

```python
import asyncio

from config import REPLY_PREFIX, DELAY_SECONDS


async def generate_answer(query: str) -> str:
    # 模拟 LLM 网络调用；时间从配置读取
    await asyncio.sleep(DELAY_SECONDS)
    return f"{REPLY_PREFIX}：{query}"
```

**与昨天相比，Service 不再写死延迟与回复前缀。**

### 第 4 步：确认 `models.py`

```python
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    query: str
    temperature: float = Field(default=0.7, ge=0, le=2)


class ChatResponse(BaseModel):
    answer: str
```

### 第 5 步：确认 `main.py`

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
        raise HTTPException(
            status_code=400,
            detail="query 不能为空",
        )

    answer = await generate_answer(query)
    return ChatResponse(answer=answer)
```

注意职责分工：

| 文件 | 负责什么 |
|---|---|
| `.env` | 写配置值 |
| `config.py` | 读取配置、转换类型 |
| `models.py` | 定义请求和响应数据模型 |
| `services/chat.py` | 根据配置执行业务逻辑 |
| `main.py` | 处理 HTTP 请求、校验和响应 |

### 第 6 步：可选客户端 `test_client.py`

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

保持第一个终端运行服务，再在第二个终端执行客户端文件。

## 六、运行和验证

打开 PowerShell：

```powershell
cd E:\INTERNSHIP\week1\code\day5
python -m uvicorn main:app --reload
```

若启动正常，终端会出现类似信息：

```text
INFO: Uvicorn running on http://127.0.0.1:8000
INFO: Application startup complete.
```

浏览器打开：<http://127.0.0.1:8000/docs>，找到 **POST /chat**，点击 **Try it out**，输入：

```json
{"query": "hello"}
```

预期约 1 秒后响应：

```json
{"answer": "模拟回复：hello"}
```

状态码：`200 OK`。

现在将 `.env` 修改为：

```dotenv
REPLY_PREFIX=AI助手回复
DELAY_SECONDS=2
LLM_API_KEY=
```

**手动停止并重启** Uvicorn：仅修改 `.env` 不一定触发 `--reload` 自动重启，而本例配置值在模块导入时读取。

重新发送相同请求，预期约 2 秒后返回：

```json
{"answer": "AI助手回复：hello"}
```

这里没有修改 `main.py` 或 `services/chat.py`，只改了配置文件。

也可以在另一个终端执行：

```powershell
python test_client.py
```

使用初始 `.env` 时预期输出：

```text
200
{'answer': '模拟回复：hello'}
```

## 七、安全问题：`.env` 和 `.gitignore`

不要把包含真实 API Key 的 `.env` 提交到公开仓库。在项目根目录创建 `.gitignore`：

```gitignore
.env
.env.*
!.env.example

__pycache__/
.venv/
```

额外创建不包含真实凭据的 `.env.example`，供其他开发者参考：

```dotenv
REPLY_PREFIX=模拟回复
DELAY_SECONDS=1
LLM_API_KEY=
```

**重要：** `.gitignore` 不能让已被 Git 跟踪的文件自动停止跟踪。如果 `.env` 已被提交过，先从索引取消跟踪：

```powershell
git rm --cached .env
```

再提交变更。若密钥已泄露，应及时撤销或轮换密钥。

## 八、Part 1 核心总结

| 概念 | 用途 | 关键写法 |
|---|---|---|
| 环境变量 | 在代码外提供配置 | `MODEL_NAME=...` |
| `os.getenv()` | 读取进程环境变量 | `os.getenv("KEY", "default")` |
| `.env` | 集中保存本地开发配置 | `DELAY_SECONDS=1` |
| `load_dotenv()` | 将 `.env` 加载进环境 | `load_dotenv(path)` |
| `config.py` | 统一加载与转换配置 | `float(os.getenv(...))` |
| `Path(__file__)` | 找到当前模块所在目录 | `Path(__file__).resolve().parent` |
| `.gitignore` | 排除不应提交的文件 | `.env` |

完整调用关系：

```text
.env
 ↓
config.py（加载、转换）
 ↓
services/chat.py（执行业务）
 ↑
main.py（通过 await 调用 Service）
 ↑
POST /chat（客户端请求）
```

## 九、动手练习（附预期结果）

### 练习 1：修改回复前缀

将 `.env` 中的 `REPLY_PREFIX` 改成 `HelloAgent`，重启服务，再提交 `{"query": "hello"}`。

预期：

```json
{"answer": "HelloAgent：hello"}
```

### 练习 2：修改延迟

将 `DELAY_SECONDS` 改为 `0.5`，重启后发请求。

预期：服务端模拟等待时间约 0.5 秒（实际总响应时间还会有少量框架与网络开销）。

### 练习 3：验证默认值

删除 `.env` 中的 `REPLY_PREFIX` 行，确保操作系统也没有同名环境变量，再重启服务。

预期：使用 `config.py` 的默认值 `模拟回复`。

### 思考题

为什么：

```python
DELAY_SECONDS = float(os.getenv("DELAY_SECONDS", "1"))
```

不能直接替换成：

```python
DELAY_SECONDS = os.getenv("DELAY_SECONDS", "1")
```

**答案：** `os.getenv()` 读取到的是字符串，例如 `"1"`；`asyncio.sleep()` 需要数值类型，因此要转为 `float`。

---

**下一部分：Day 5 · Part 2 — Python Logging**：`logger.info()`、`logger.warning()`、`logger.error()`、`logger.exception()`，以及如何记录 LLM 调用耗时与失败原因。
