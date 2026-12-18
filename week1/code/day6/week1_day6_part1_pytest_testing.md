# Week 1 · Day 6：测试与部署

## Part 1：pytest 自动化测试

> **今日主题**：pytest、FastAPI TestClient、Fixture、Mock 与异步测试  
> **学习目标**：为此前编写的 FastAPI AI Service 编写自动化测试，不再每次都靠 Swagger UI 手动验证。

---

## 一、Day 6 学习安排

此前已经完成 FastAPI、Pydantic、异步 Service、Logging、自定义异常和全局 Exception Handler。

今天分为三个部分：

| 部分 | 学习内容 | 实践目标 |
|---|---|---|
| Part 1 | pytest、TestClient、Fixture、Mock、异步测试 | 自动测试 FastAPI |
| Part 2 | Git 工作区、暂存区、提交、分支 | 管理项目版本 |
| Part 3 | Dockerfile、Image、Container、端口映射 | 容器化部署 AI Service |

本文聚焦 **Part 1：pytest 自动化测试**。

---

## 二、什么是自动化测试？

假设有一个求和函数：

```python
def add(a, b):
    return a + b
```

使用 `print()` 时，需要手动检查输出：

```python
print(add(2, 3))
# 输出：5
```

而自动化测试会主动判断结果：

```python
def test_add():
    result = add(2, 3)
    assert result == 5
```

`assert` 是 **Python 内置关键字**，条件为 `True` 时继续执行，条件为 `False` 时抛出 `AssertionError`。

```python
x = 10
assert x > 5
print("测试通过")
```

预期输出：

```text
测试通过
```

若改成 `assert x < 5`，则抛出 `AssertionError`，后面的 `print()` 不执行。

### pytest 相比普通 `assert` 的作用

- 自动发现、执行测试函数；
- 统计测试通过和失败的数量；
- 展示失败原因；
- 支持 Fixture、Mock 等测试能力。

---

## 三、安装 pytest 并运行第一个测试

在当前 Conda 环境执行：

```powershell
python -m pip install pytest httpx pytest-asyncio
```

| 库 | 用途 |
|---|---|
| `pytest` | 自动化测试框架 |
| `httpx` | HTTP 客户端；FastAPI TestClient 也使用它 |
| `pytest-asyncio` | 支持测试独立的 `async def` 函数 |

创建 `test_math.py`：

```python
def add(a, b):
    return a + b


def test_add():
    assert add(2, 3) == 5


def test_add_negative():
    assert add(-1, -2) == -3
```

执行：

```powershell
python -m pytest test_math.py -v
```

预期输出（省略部分环境信息）：

```text
test_math.py::test_add PASSED
test_math.py::test_add_negative PASSED

2 passed
```

**pytest 默认命名约定：**

- 测试文件通常叫 `test_xxx.py`；
- 测试函数通常叫 `test_xxx()`；
- `check_add()` 这样不以 `test_` 开头的函数，默认不会自动识别为测试。

---

## 四、为 FastAPI 项目准备测试目录

沿用 Day 5 的项目。建议复制到：

```text
E:\INTERNSHIP\week1\code\day6
```

目录结构：

```text
day6/
├── .env
├── config.py
├── main.py
├── models.py
├── services/
│   ├── __init__.py
│   ├── chat.py
│   └── errors.py
└── tests/
    └── test_api.py
```

**注意**：`main.py` 应当只有一套 `app = FastAPI()`，同一种 HTTP Method + 路径（例如 `POST /chat`）也只注册一次。避免此前遇到的重复路由问题。

---

## 五、FastAPI TestClient：无需启动 Uvicorn

过去测试接口需要：

```text
启动 Uvicorn → 打开 Swagger UI → 手动 Execute → 观察结果
```

使用 FastAPI 自带的 `TestClient`，可直接通过 Python 发起模拟的 HTTP 请求，**不需要运行 Uvicorn，也不需要绑定 8000/8001 端口**。

在 `tests/test_api.py` 中：

```python
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
```

逐行理解：

```python
client = TestClient(app)
```

创建一个针对当前 FastAPI 应用的测试客户端。

```python
response = client.get("/health")
```

模拟 `GET /health`。

```python
assert response.status_code == 200
assert response.json() == {"status": "ok"}
```

分别验证响应状态码和 JSON 内容。

在项目根目录运行：

```powershell
cd E:\INTERNSHIP\week1\code\day6
python -m pytest -v
```

预期输出：

```text
tests/test_api.py::test_health PASSED

1 passed
```

---

## 六、测试 POST /chat

假设我们已经实现：

```python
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

下面测试空白输入是否被拒绝：

```python
def test_chat_empty():
    response = client.post(
        "/chat",
        json={"query": "   "},
    )

    assert response.status_code == 400
    assert response.json() == {"detail": "query 不能为空"}
```

执行链路：

```text
Request Body: {"query": "   "}
        ↓
Pydantic 检查字段
        ↓
Endpoint 检查 strip() 后是否为空
        ↓
HTTPException(400)
        ↓
pytest assert 验证结果
```

以后若意外删除了输入校验，这个测试就能帮助发现回归问题。

---

## 七、Fixture：复用测试前的准备工作

如果每个测试都写 `client = TestClient(app)`，会产生重复代码。

使用 pytest Fixture 统一准备测试客户端：

```python
import pytest
from fastapi.testclient import TestClient
from main import app


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client
```

测试函数：

```python
def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
```

这里没有手动调用 `client()`。pytest 会识别 `test_health(client)` 所需的 Fixture，并自动注入对象。

```text
pytest 发现 test_health(client)
        ↓
查找 client Fixture
        ↓
创建 TestClient(app)
        ↓
yield test_client，提供给测试
        ↓
执行 test_health
        ↓
退出 with，清理资源
```

**`yield` 在这个 Fixture 中表示：提供测试资源，测试结束后恢复执行，以便完成清理。**

使用 `with TestClient(app)` 还能配合 FastAPI 应用的 lifespan 启动和关闭逻辑。

---

## 八、Mock：为什么 AI / Agent 项目特别需要它？

真实 LLM 调用可能需要联网、等待响应、消耗 Token，并且返回内容可能不稳定。如果 API 测试每次都访问真实模型，就会慢、贵且不稳定。

**Mock 的核心思想：测试时临时用可控的假实现替换外部依赖。**

正常执行：

```text
POST /chat → generate_answer() → 真实 LLM/API
```

Mock 测试：

```text
POST /chat → fake_generate_answer() → 固定测试回答
```

### 使用 pytest 的 `monkeypatch`

假设 `main.py` 中：

```python
from services.chat import generate_answer
```

测试代码：

```python
import main


def test_chat_success(client, monkeypatch):
    # 用假函数替换真实 LLM Service
    async def fake_generate_answer(query: str) -> str:
        return f"测试回复：{query}"

    monkeypatch.setattr(
        main,
        "generate_answer",
        fake_generate_answer,
    )

    response = client.post(
        "/chat",
        json={"query": "hello"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "answer": "测试回复：hello"
    }
```

重点：

```python
monkeypatch.setattr(main, "generate_answer", fake_generate_answer)
```

它将 `main` 模块里实际被 Endpoint 使用的 `generate_answer` 引用暂时替换掉；**通常应替换被测试代码查找依赖的位置**，而不只是它最早定义的位置。

测试结束后，`monkeypatch` 会自动撤销替换。

---

## 九、完整测试文件 `tests/test_api.py`

在已完成 Day 5 全局异常处理器的项目上运行以下测试：

```python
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
```

### 特别注意：第七个测试

```python
raise_server_exceptions=False
```

`TestClient` 默认会将服务端未处理的异常重新抛给测试程序，方便开发者看到问题。即使应用已注册 `Exception` 兜底处理器，测试时也可能遇到这种行为。

**当测试目标是检查 HTTP 500 响应时**，明确设置此参数，可以通过 `response.status_code` 和 `response.json()` 验证最终响应。

---

## 十、运行所有测试

在项目根目录执行：

```powershell
cd E:\INTERNSHIP\week1\code\day6
python -m pytest tests/ -v
```

如果项目代码与 Day 5 的示例保持一致，预期结果为：

```text
tests/test_api.py::test_health PASSED
tests/test_api.py::test_chat_success PASSED
tests/test_api.py::test_chat_empty PASSED
tests/test_api.py::test_chat_invalid PASSED
tests/test_api.py::test_chat_timeout PASSED
tests/test_api.py::test_chat_service_error PASSED
tests/test_api.py::test_chat_unknown_error PASSED

7 passed
```

这相当于一次性覆盖了正常请求、参数校验错误、业务输入错误和三类 Service 异常。

---

## 十一、异步函数怎么测试？

### 情况 A：测试 FastAPI HTTP Endpoint

可以直接写普通同步测试：

```python
def test_chat_success(client, monkeypatch):
    response = client.post("/chat", json={"query": "hello"})
    ...
```

虽然 Endpoint 是 `async def`，TestClient 会在内部处理异步执行。

### 情况 B：直接测试异步 Service

如果要直接测试 `generate_answer()`，使用 `pytest-asyncio`：

`tests/test_service.py`：

```python
import pytest
from services.chat import generate_answer


@pytest.mark.asyncio
async def test_generate_answer():
    answer = await generate_answer("hello")

    assert isinstance(answer, str)
    assert answer.endswith("hello")
```

在安装 `pytest-asyncio` 后可运行：

```powershell
python -m pytest tests/test_service.py -v
```

注意：这个例子直接调用了实际的模拟 Service，因此会受到 `DELAY_SECONDS` 配置的影响；当前模拟 Service 不会真的请求外部 LLM。

| 测试对象 | 常见测试写法 |
|---|---|
| FastAPI HTTP 接口 | `TestClient` + `def test_xxx()` |
| 独立的异步 Service | `@pytest.mark.asyncio` + `async def test_xxx()` |
| 调用外部 LLM 的接口 | `TestClient` + Mock / `monkeypatch` |

---

## 十二、单元测试与集成测试

**单元测试（Unit Test）** 通常针对某个函数或组件，例如：

```python
@pytest.mark.asyncio
async def test_generate_answer():
    answer = await generate_answer("hello")
    assert answer.endswith("hello")
```

**接口 / 集成测试（API / Integration Test）** 通过 HTTP 接口验证组件之间的协作，例如：

```python
def test_chat_empty(client):
    response = client.post("/chat", json={"query": " "})
    assert response.status_code == 400
```

它经过：

```text
TestClient
    ↓
FastAPI Router
    ↓
Pydantic Validation
    ↓
Endpoint
    ↓
HTTP Response
```

**使用 Mock 的 API 测试不会证明真实 LLM 服务一定可用。** 真实外部依赖还需要额外的集成测试或端到端测试。

---

## 十三、知识点速查表

| 知识点 | 作用 |
|---|---|
| `pytest` | 自动发现与运行测试 |
| `assert` | 断言结果符合预期 |
| `test_` | 默认测试命名约定 |
| `TestClient` | 不启动 Uvicorn 直接测试 FastAPI |
| `@pytest.fixture` | 准备与复用测试资源 |
| `yield`（Fixture） | 将资源交给测试，之后执行清理 |
| `monkeypatch` | 临时替换函数、变量或配置 |
| `@pytest.mark.asyncio` | 测试异步函数 |
| `raise_server_exceptions=False` | 让测试检查生成的 HTTP 500 响应 |
| Unit Test | 测试单个函数或组件 |
| Integration Test | 测试多个组件之间的协作 |

---

## 十四、动手练习清单

- [ ] 安装 `pytest`、`httpx`、`pytest-asyncio`。
- [ ] 创建并运行 `test_math.py`，观察 `PASSED`。
- [ ] 创建 `tests/test_api.py`，测试 `GET /health`。
- [ ] 为 `/chat` 增加 HTTP 200、400、422 测试。
- [ ] 使用 `monkeypatch` 模拟 LLM 超时与服务不可用。
- [ ] 运行全部 7 个 API 测试，检查是否通过。
- [ ] 使用 `@pytest.mark.asyncio` 编写一个异步 Service 测试。

### 自测问题

1. `assert` 和 `pytest` 各自负责什么？
2. 为什么 `TestClient` 不需要启动 Uvicorn？
3. `@pytest.fixture` 标注的 `client()` 为什么不需要在测试里手动调用？
4. 为什么要 Mock 真实 LLM 调用？
5. `monkeypatch.setattr(main, "generate_answer", fake_llm)` 为什么要替换 `main` 中的引用？
6. 为什么检查 HTTP 500 响应时会使用 `raise_server_exceptions=False`？
7. 测试 FastAPI 异步 Endpoint 时，为什么测试函数本身可以是普通的 `def`？

---

## 十五、本部分总结

本节的主线：

```text
手动 Swagger 测试
        ↓
pytest + assert 自动验证
        ↓
TestClient 模拟 HTTP 请求
        ↓
Fixture 复用测试对象
        ↓
Mock 替换真实 LLM 依赖
        ↓
pytest-asyncio 测试独立异步 Service
        ↓
构建可重复运行的 AI Service 测试体系
```

**特别重要：** `Fixture` 用来复用测试环境，`Mock` 用来隔离外部依赖。这两项能力在后续测试 RAG、Agent、工具调用时会经常使用。

**下一部分：Day 6 · Part 2 — Git 版本管理。**
