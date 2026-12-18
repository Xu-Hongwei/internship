# Week 1 · Day 6 · Part 1：pytest 自动化测试与答疑整合笔记

> **整合内容**：原 Part 1（pytest、TestClient、Fixture、Mock、异步测试）＋ 今天追问的 Python 语法与异常传播机制。  
> **学习路径**：`assert` → `TestClient` → `with / yield` → `monkeypatch` → `raise / try / return` → 测试 500 响应。  
> **目标**：不仅会运行七个测试，还能解释每行代码在什么时候执行、由谁负责返回 HTTP 状态码，以及异常如何传递。

## 阅读导航

| 学习模块 | 重点解决的问题 |
|---|---|
| pytest 与 TestClient | 测试如何判断接口正确？200 谁决定？ |
| Fixture、`with`、`yield` | 测试资源如何创建、交给测试函数并自动清理？ |
| Mock、`monkeypatch` | 假函数在哪里定义？为什么可以代替真实 LLM？ |
| 异常与响应 | `raise`、`assert`、`return`、`try` 怎么区别？ |
| HTTP 500 测试 | 什么叫重新抛出异常？为什么设置 `raise_server_exceptions=False`？ |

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

### 补充答疑 ①：为什么 `GET /health` 没有设置状态码，也能断言 200？

假设 `main.py` 定义的是：

```python
@app.get("/health")
async def health():
    return {"status": "ok"}
```

当 Endpoint **正常执行**，并且没有指定 `status_code` 时，FastAPI 默认使用 **HTTP 200 OK**。它负责把字典转换成 HTTP 响应：

```text
TestClient.get("/health")
      ↓
FastAPI 调用 health()
      ↓
return {"status": "ok"}
      ↓
HTTP 200 + JSON Body
```

所以：

```python
assert response.status_code == 200
assert response.json() == {"status": "ok"}
```

这两行**只是验证**，不会设置状态码。如果需要显式指定创建成功的 `201`，可以写：

```python
@app.post("/users", status_code=201)
async def create_user():
    return {"message": "created"}
```

| 场景 | 状态码来自哪里 |
|---|---|
| 正常 `return`、未显式设置状态码 | FastAPI 默认 200 |
| 路由 `status_code=201` | 开发者指定 201 |
| `raise HTTPException(400)` | FastAPI 内置 HTTPException 处理逻辑 |
| 缺少 Pydantic 必填字段 | FastAPI 请求校验，通常 422 |
| LLM 超时 → 全局 Handler | 我们的 `JSONResponse(status_code=504)` |
| 未处理的内部异常 | 默认或自定义的 500 错误处理机制 |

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

### 补充答疑 ②：`with` 和 `yield` 分别在做什么？

`with` 用于**管理上下文/资源生命周期**；`yield` 用于**交出一个值并暂停函数，随后可以恢复执行**。两者不是同一种语法。

#### A. 普通 `with`：资源进入与退出

```python
with open("example.txt", "w", encoding="utf-8") as f:
    f.write("hello")

print("文件已关闭")
```

预期输出：

```text
文件已关闭
```

这里打开文件、执行写入、离开 `with` 时关闭文件。上下文管理协议一般使用 `__enter__()` / `__exit__()`；即使 `with` 内部抛出异常，也会执行适当的退出清理。

#### B. 普通 `yield`：暂停与继续

```python
def numbers():
    print("开始")
    yield 1
    print("继续")
    yield 2

it = numbers()       # 只创建生成器，函数体尚未开始
print(next(it))      # 执行到第一个 yield
print(next(it))      # 从暂停位置继续
```

预期输出：

```text
开始
1
继续
2
```

#### C. 结合 pytest Fixture：执行顺序

```python
@pytest.fixture
def client():
    print("① 准备资源")
    with TestClient(main.app) as test_client:
        print("② 进入客户端上下文")
        yield test_client
        print("④ 测试结束，恢复 Fixture")
    print("⑤ 客户端上下文已退出")


def test_health(client):
    print("③ 执行测试")
    assert client.get("/health").status_code == 200
```

使用 `python -m pytest tests/test_api.py -s` 可观察核心顺序（省略 pytest 其他输出）：

```text
① 准备资源
② 进入客户端上下文
③ 执行测试
④ 测试结束，恢复 Fixture
⑤ 客户端上下文已退出
```

**关键区别**：pytest 负责驱动 `yield` Fixture 的准备/清理过程；`with` 负责 TestClient 自己的上下文进入与退出。`with TestClient(app)` 也能在测试上下文期间运行 FastAPI 的 lifespan 启动/关闭逻辑。

| 语法 | 主要含义 |
|---|---|
| `with ... as ...:` | 进入上下文，离开时管理资源退出 |
| `async with ...` | 支持异步的 `__aenter__` / `__aexit__` |
| `yield value` | 产生值并暂停生成器，后续可继续 |
| `@pytest.fixture` + `yield` | 先准备和交付资源，再做 teardown |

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

### 补充答疑 ③：`monkeypatch.setattr(...)` 到底替换了什么？假函数在哪里定义？

测试代码中**已经在函数内部定义**了假函数：

```python
def test_chat_success(client, monkeypatch):
    async def fake_llm(query: str) -> str:
        return f"测试回复：{query}"  # 这里就是假函数的定义

    monkeypatch.setattr(main, "generate_answer", fake_llm)
```

`monkeypatch.setattr()` 三个参数的含义：

| 参数 | 含义 |
|---|---|
| `main` | 需要修改属性的模块对象 |
| `"generate_answer"` | 要替换的属性名称（字符串） |
| `fake_llm` | 新的函数对象，不带 `()` |

它的效果近似于在测试期间执行：

```python
main.generate_answer = fake_llm
```

但 pytest 的 `monkeypatch` 会在测试结束后**自动恢复原始属性**。

特别注意：

```python
fake_llm       # 函数对象：用于替换
fake_llm()     # 调用函数：此处并不是我们想传给 setattr 的内容
```

#### 为什么 patch `main.generate_answer`，不直接 patch `services.chat.generate_answer`？

如果 `main.py` 写了：

```python
from services.chat import generate_answer
```

那么 Endpoint 中的 `generate_answer(query)` 查找的是当前 `main` 模块绑定的名称；在测试中应 patch **实际使用依赖的位置**：

```python
monkeypatch.setattr(main, "generate_answer", fake_llm)
```

如果代码改成：

```python
import services.chat
answer = await services.chat.generate_answer(query)
```

那么 patch 的位置也要对应调整。这个原则通常叫：**patch where it is looked up**。

#### 为什么假函数也写成 `async def`？

因为 Endpoint 写的是：

```python
answer = await generate_answer(query)
```

被替换的假函数必须提供可以被 `await` 的结果。这里用 `async def fake_llm(...)` 最直接；普通 `def` 若直接返回字符串，就不能被 `await`。

#### 谁决定 HTTP 状态码？

假函数一般只负责制造场景：

```python
async def fake_llm(query):
    return "测试成功"             # 正常返回：FastAPI 通常给 200

async def fake_timeout(query):
    raise LLMTimeoutError("超时")  # 异常由全局 Handler 转成 504
```

**Mock 不负责定义 200/504。** HTTP 状态码来自 Endpoint / FastAPI / 异常处理器；`assert` 再检查状态码是否符合预期。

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

### 补充答疑 ④：`raise`、`assert`、`return`、`try` 的区别

| 关键字 | 核心职责 | 在我们的项目中的用途 |
|---|---|---|
| `return value` | 正常结束当前函数并返回值 | `return ChatResponse(answer=answer)` |
| `raise Error(...)` | 主动抛出异常，中断正常流程 | `raise LLMTimeoutError(...)`、`raise HTTPException(...)` |
| `assert condition` | 条件为假时抛出 `AssertionError` | pytest 判断状态码是否正确 |
| `try: ... except ...` | 尝试执行并拦截匹配异常 | Endpoint 处理 LLM 超时等业务异常 |

```python
def divide(a, b):
    if b == 0:
        raise ValueError("除数不能为零")  # 异常路径
    return a / b                     # 正常路径

try:
    result = divide(10, 0)
except ValueError as e:
    print("捕获异常：", e)

assert divide(10, 2) == 5.0
print("测试完成")
```

预期输出：

```text
捕获异常： 除数不能为零
测试完成
```

`assert` 近似于 `if not condition: raise AssertionError(...)`，但 Python 的 `-O` 优化模式可能移除断言，因此**不要用 `assert` 代替真实的用户输入校验**。

#### `raise` 与 `return` 不会接着往下执行

```python
def example(x):
    if x < 0:
        raise ValueError("x 不能为负数")
    return x * 2
```

`example(3)` 返回 `6`；`example(-1)` 抛出 `ValueError`，不会走到 `return`。

#### `try / except` 的顺序

```python
try:
    answer = await generate_answer(query)
except LLMTimeoutError:
    raise HTTPException(status_code=504, detail="模型超时")
except LLMServiceError:
    raise HTTPException(status_code=503, detail="模型不可用")
return ChatResponse(answer=answer)
```

这是放在 `async def chat(...)` 内的示意代码。

- Service **正常返回**：跳过 `except`，执行最后的 `return`。
- 抛 `LLMTimeoutError`：进入第一个 `except`，随后抛出 HTTP 504，不再执行最后的 `return`。
- 抛 `LLMServiceError`：进入第二个 `except`，返回 HTTP 503。
- 抛 `ValueError`：两个 `except` 都不匹配，异常继续向上层传播；通常转为 HTTP 500。
- 如果 `LLMTimeoutError` 继承自 `LLMServiceError`，应当**先捕获子类，再捕获父类**。

#### 输入为空也会进入 try 吗？

**不会**。例如：

```python
query = request.query.strip()
if not query:
    raise HTTPException(status_code=400, detail="query 不能为空")

try:
    answer = await generate_answer(query)
except LLMTimeoutError:
    ...
```

若请求 `{"query": "   "}`，`strip()` 得到空字符串 `""`，`if not query` 成立，直接 `raise HTTPException(400)`，**后面的 `try` 根本不会执行**。如果请求缺少 `query` 字段，Pydantic 在进入 Endpoint 前就通常返回 422。

---

### 补充答疑 ⑤：什么是“重新抛出异常”？为什么第七个测试要关掉它？

#### A. Python 的“重新抛出”（re-raise）

```python
def service():
    raise ValueError("发生错误")


def endpoint():
    try:
        service()
    except ValueError:
        print("局部记录异常")
        raise  # 把当前异常继续向外抛，不是重新执行 service()


try:
    endpoint()
except ValueError:
    print("外层收到异常")
```

预期输出：

```text
局部记录异常
外层收到异常
```

**重新抛出 ≠ 重试**：`raise` 不会再次调用 LLM；真正的 Retry 需要另外写调用循环和重试策略。

`raise NewError(...) from e` 则可以把底层异常转换为新的业务异常，并显式保留原因：

```python
try:
    raise TimeoutError("底层网络超时")
except TimeoutError as e:
    raise LLMTimeoutError("模型请求超时") from e
```

#### B. `TestClient` 默认发生什么？

我们的全局兜底 Handler：

```python
@app.exception_handler(Exception)
async def handle_unknown_error(request, exc):
    return JSONResponse(
        status_code=500,
        content={"detail": "服务器内部错误"},
    )
```

当模拟 `ValueError` 时，Starlette 的 500 错误处理机制能够**生成 HTTP 500 响应，同时把原始异常向外抛出**，用于向服务器或测试环境暴露错误。`TestClient` 默认 `raise_server_exceptions=True`，测试侧可能直接收到原始 `ValueError`，于是 `response = client.post(...)` 无法正常赋值。

设置：

```python
with TestClient(main.app, raise_server_exceptions=False) as client:
    response = client.post("/chat", json={"query": "hello"})

assert response.status_code == 500
assert response.json() == {"detail": "服务器内部错误"}
```

就可以**让 TestClient 不向测试函数重新抛出未处理的服务器异常**，而是检查生成的 HTTP 500 响应。

| 比较 | `True`（默认） | `False` |
|---|---|---|
| Service 是否可能抛出 `ValueError` | 是 | 是 |
| 服务端是否可以生成 HTTP 500 | 是 | 是 |
| TestClient 是否把异常抛到测试函数 | 是（默认） | 否 |
| 是否适合断言 500 的状态码与响应体 | 通常不方便 | 是 |

这个配置只改变**测试客户端对异常的处理行为**，不代表服务端没有异常，也不会让错误变成 200。注意我们的 500 Handler 自定义返回了 JSON；没有这个 Handler 时，默认 500 响应可能是纯文本，不能假设 `response.json()` 一定成功。

#### C. 为什么 503 / 504 的测试通常不必设置 `False`？

`LLMTimeoutError` / `LLMServiceError` 已经被**专门注册的业务 Exception Handler** 正常转成 504 / 503 响应，与作为未处理服务器错误兜底的 `Exception` Handler 情况不同，所以普通 `TestClient` 通常能直接检查这些响应。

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

---

## 十六、把所有疑问串成一条完整测试链路

假设我们运行：

```python
def test_chat_timeout(client, monkeypatch):
    async def fake_llm(query: str) -> str:
        raise LLMTimeoutError("模拟超时")

    monkeypatch.setattr(main, "generate_answer", fake_llm)
    response = client.post("/chat", json={"query": "hello"})
    assert response.status_code == 504
```

顺序如下：

```text
pytest 发现 test_chat_timeout(client, monkeypatch)
        ↓
pytest 运行 Fixture，进入 with TestClient(main.app)
        ↓
yield 把 TestClient 对象提供给测试函数
        ↓
test_chat_timeout 内部定义 async 假函数 fake_llm
        ↓
monkeypatch 把 main.generate_answer 临时替换为 fake_llm
        ↓
client.post("/chat") 模拟 HTTP POST
        ↓
FastAPI 请求模型校验成功
        ↓
Endpoint 执行 await generate_answer("hello")
        ↓
实际运行 fake_llm → raise LLMTimeoutError
        ↓
FastAPI 全局 LLMTimeoutError Handler 返回 JSONResponse(504)
        ↓
response.status_code == 504 → assert 通过
        ↓
pytest 恢复 monkeypatch，Fixture 从 yield 后继续
        ↓
退出 TestClient 的 with 上下文，完成清理
```

**一句话记忆：Fixture 管测试资源，Mock 管外部依赖，`raise` 制造错误场景，FastAPI 管 HTTP 响应，`assert` 管验证结果。**

### 简短自测（先自己回答）

1. `client.get("/health")` 返回 200 是 `assert` 赋予的吗？
2. `yield test_client` 之后，Fixture 是永远不执行了吗？
3. `monkeypatch.setattr(main, "generate_answer", fake_llm)` 为什么第三个参数不能写 `fake_llm()`？
4. 如果 `fake_llm()` 抛出 `LLMTimeoutError`，谁负责生成 HTTP 504？
5. `raise ValueError` 没有局部 `except` 匹配时，异常往哪里去？
6. “重新抛出异常”会不会自动再次调用 `generate_answer()`？
7. `raise_server_exceptions=False` 会不会让服务器不再发生错误？
8. 输入 `{"query": "   "}` 时，`await generate_answer(query)` 会执行吗？

<details>
<summary>参考答案</summary>

1. 不是；FastAPI 正常响应默认 200，`assert` 仅验证。
2. 不是；测试结束后 pytest 会恢复 Fixture，执行 `yield` 后的清理。
3. 需要传函数对象，而不是现在就调用函数得到的返回值。
4. 我们注册的 `LLMTimeoutError` 全局 Handler。
5. 继续沿调用链传播，最终可能由全局 500 处理器处理。
6. 不会；那是重试（Retry），需另行实现。
7. 不会；仅改变 TestClient 是否把服务端异常再抛给测试函数。
8. 不会；`strip()` 后为空字符串，提前 `raise HTTPException(400)`。

</details>

---

## 十七、复习建议

按以下顺序独立实现一次测试：

1. `test_health`：验证默认 HTTP 200。
2. `test_chat_empty`：理解 `raise HTTPException(400)`。
3. `test_chat_success`：练习异步假函数与 `monkeypatch`。
4. `test_chat_timeout`：理解 `raise` 如何触发全局 Handler。
5. `test_chat_unknown_error`：理解 HTTP 500 与 `raise_server_exceptions=False`。
6. 给 Fixture 增加 `print()` 并运行 `pytest -s`，观察 `with / yield` 的前后执行顺序。

完整执行命令：

```powershell
cd E:\INTERNSHIP\week1\code\day6
python -m pytest tests/ -v
```

> **注意**：示例中的 `7 passed` 为代码与此前 Day 5 项目实现保持一致时的**预期结果**，不是本文件已经替你在本机运行测试的证明。

