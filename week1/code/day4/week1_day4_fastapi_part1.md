# Week 1 · Day 4：FastAPI

## Part 1：第一个 FastAPI 服务（动手实践版）

> **学习目标**：从零启动一个 FastAPI 服务，实现 `GET /` 和 `GET /health`，并通过浏览器与 Swagger UI 验证请求和响应。
>
> **预计产出**：`day4_fastapi/main.py`，能够在本地访问 `http://127.0.0.1:8000/docs`。

---

## 1. FastAPI 在做什么？

昨天使用 `httpx` 调用 API 时，我们的 Python 程序是 **Client**：

```text
Python Client
    │ HTTP Request
    ▼
GitHub / Search API（Server）
    │ HTTP Response
    ▼
Python Client
```

今天我们反过来，让自己的 Python 程序成为 **Server**：

```text
浏览器 / httpx（Client）
    │ GET /health
    ▼
Uvicorn（接收 HTTP 请求）
    │
    ▼
FastAPI（找到对应的 Endpoint）
    │
    ▼
health()（执行业务代码）
    │ 返回 Python dict
    ▼
FastAPI（转换为 JSON Response）
    │
    ▼
浏览器 / httpx（Client）
```

- **FastAPI**：使用 Python 定义 API 路由、解析请求、生成响应的 Web 框架。
- **Uvicorn**：ASGI 服务器，负责运行 FastAPI 应用并处理网络连接。
- **Endpoint**：客户端能够访问的具体接口，比如 `GET /health`。

简单记：**Day 3 学怎么请求别人；Day 4 学怎么让别人请求我们。**

---

## 2. 创建项目与安装依赖

建议在 VS Code 中新建文件夹：

```text
day4_fastapi/
└── main.py
```

在 VS Code 终端进入该文件夹，然后执行：

```bash
python -m pip install fastapi uvicorn
```

**预期结果**：终端显示安装完成，或提示 `Requirement already satisfied`，且没有 `ERROR`。

**检查安装（可选）**：

```bash
python -c "import fastapi, uvicorn; print('FastAPI and Uvicorn ready')"
```

预期输出：

```text
FastAPI and Uvicorn ready
```

> 如果同时使用多个 Conda / Python 环境，务必确认安装依赖与运行服务使用的是**同一个 Python 环境**。

---

## 3. 写第一个 FastAPI 程序

在 `main.py` 中输入：

```python
from fastapi import FastAPI

# 创建 FastAPI 应用对象
app = FastAPI()


# 处理 GET / 请求
@app.get("/")
async def root():
    return {"message": "Hello FastAPI"}
```

这段代码包含三个核心知识点。

### 3.1 `app = FastAPI()`

```python
app = FastAPI()
```

创建应用对象，后续接口都会注册到这个 `app` 上：

```text
app
 ├── GET /
 ├── GET /health
 └── POST /chat（下一部分实现）
```

### 3.2 `@app.get("/")`

```python
@app.get("/")
async def root():
    ...
```

`@app.get("/")` 是一个**装饰器（Decorator）**，用于向 FastAPI 注册路由：

```text
HTTP GET /
    ↓
FastAPI 匹配路由
    ↓
执行 root()
```

`GET` 是 HTTP Method，`/` 是 Path。

### 3.3 `async def root()`

```python
async def root():
    return {"message": "Hello FastAPI"}
```

- `async def`：定义异步 Endpoint。后续如果需要 `await` 调用异步数据库、LLM API 或搜索 API，就可以直接使用。
- 这里没有 `await`，**代码仍然合法**；它不会仅因使用 `async def` 就变快。对于纯同步、没有异步 I/O 的逻辑，也可以用普通 `def`。
- `return` 返回的是 Python `dict`，**FastAPI 会将它序列化为 JSON Response**。

---

## 4. 启动 Web 服务

在包含 `main.py` 的目录中运行：

```bash
python -m uvicorn main:app --reload
```

正常情况下，你会看到类似输出（具体日志与端口显示可能稍有不同）：

```text
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Started server process [...]
INFO:     Application startup complete.
```

**不要关闭这个终端**；此时服务器正在运行，并等待客户端请求。

### 4.1 `main:app` 的含义

```text
main:app
 │   │
 │   └─ main.py 中的变量 app = FastAPI()
 └───── Python 模块 main（对应 main.py）
```

如果文件是 `server.py`，但应用对象仍叫 `app`，命令就应是：

```bash
python -m uvicorn server:app --reload
```

### 4.2 `--reload` 的作用

- 监听代码文件改动，适合本地开发。
- 保存 Python 文件后，开发服务器通常会自动重载。
- **生产部署一般不使用 `--reload`**。

### 4.3 `127.0.0.1:8000` 是什么？

```text
127.0.0.1  → 本机回环地址（localhost）
8000       → 服务监听的端口
```

浏览器访问：

```text
http://127.0.0.1:8000/
```

**预期响应 Body**：

```json
{
  "message": "Hello FastAPI"
}
```

HTTP 状态码通常是 `200 OK`。

---

## 5. 实现 `GET /health`

在同一个 `main.py` 后面追加：

```python
@app.get("/health")
async def health():
    return {"status": "ok"}
```

此时完整代码如下：

```python
from fastapi import FastAPI

app = FastAPI()


@app.get("/")
async def root():
    return {"message": "Hello FastAPI"}


@app.get("/health")
async def health():
    return {"status": "ok"}
```

保存文件后，浏览器访问：

```text
http://127.0.0.1:8000/health
```

**预期响应**：

```json
{
  "status": "ok"
}
```

**为什么要有 `/health`？**

它通常用于判断服务是否**正在运行并能正常响应 HTTP 请求**。这只是最基本的存活检查；不代表数据库、模型或外部 API 一定都可用。

---

## 6. 使用 Swagger UI 测试 API

FastAPI 默认提供交互式 API 文档。浏览器访问：

```text
http://127.0.0.1:8000/docs
```

**预期现象**：看到 Swagger UI，里面列出至少两个接口：

```text
GET /
GET /health
```

测试步骤：

1. 展开 `GET /health`。
2. 点击 **Try it out**。
3. 点击 **Execute**。
4. 查看 Response Code 和 Response Body。

**预期结果**：

```text
Response Code: 200
```

```json
{
  "status": "ok"
}
```

FastAPI 可以根据路由和类型声明自动生成 OpenAPI 规范；Swagger UI 根据 OpenAPI 展示并测试接口。后面加入 Pydantic 模型后，`/docs` 还会自动展示请求与响应 Schema。

---

## 7. 用 Python 客户端请求自己写的 API（可选巩固）

保持 Uvicorn 服务运行，在**另一个终端**新建或运行以下脚本：

```python
import asyncio
import httpx


async def main():
    async with httpx.AsyncClient() as client:
        response = await client.get(
            "http://127.0.0.1:8000/health"
        )

        print(response.status_code)
        print(response.json())


asyncio.run(main())
```

**预期输出**：

```text
200
{'status': 'ok'}
```

注意两种输出格式：

- 浏览器看到的是 JSON：`{"status":"ok"}`。
- Python `response.json()` 返回 Python `dict`，所以打印时显示 `{'status': 'ok'}`。

现在你已经将 Day 3 和 Day 4 连接起来：

```text
Python httpx（Client）
    ↓ HTTP GET /health
FastAPI（Server）
    ↓ return dict
JSON Response
    ↓ response.json()
Python dict
```

---

## 8. 常见问题排查

### 问题 A：`ModuleNotFoundError: No module named 'fastapi'`

**原因**：当前 Python 环境未安装 FastAPI，或 VS Code 选错了环境。

解决：

```bash
python -m pip install fastapi uvicorn
```

并检查 VS Code 右下角的 Python 解释器是否为预期环境。

### 问题 B：`Error loading ASGI app. Could not import module "main"`

**原因**：终端不在 `main.py` 所在目录，或者文件名写错。

检查目录：

```text
day4_fastapi/
└── main.py
```

然后在 `day4_fastapi/` 中运行：

```bash
python -m uvicorn main:app --reload
```

### 问题 C：`Attribute "app" not found in module "main"`

**原因**：文件中没有名为 `app` 的对象，或者变量名不同。

确认有：

```python
app = FastAPI()
```

### 问题 D：`Address already in use` / 端口被占用

**原因**：已有程序占用了 8000 端口。

可以先停止旧服务（终端按 `Ctrl + C`），或改用：

```bash
python -m uvicorn main:app --reload --port 8001
```

相应访问：

```text
http://127.0.0.1:8001/docs
```

### 问题 E：访问 `/health` 返回 404

检查：

- 是否保存了 `main.py`。
- 是否正确写了 `@app.get("/health")`。
- 是否启动的是当前文件对应的 FastAPI 应用。

### 问题 F：浏览器打不开 `127.0.0.1:8000`

确认 Uvicorn 终端没有退出，并显示正在监听的地址。如果服务运行在**远程服务器**，那么本地电脑的 `127.0.0.1` 并不是远程服务器；需要通过 SSH 端口转发或正确的网络访问方式连接。

---

## 9. 本节验收清单

- [ ] 已创建 `day4_fastapi/main.py`。
- [ ] 已安装 `fastapi` 和 `uvicorn`。
- [ ] 能解释 `app = FastAPI()`。
- [ ] 能解释 `@app.get("/")` 与 `async def root()`。
- [ ] 能运行 `python -m uvicorn main:app --reload`。
- [ ] 访问 `/` 得到 `{"message":"Hello FastAPI"}`。
- [ ] 访问 `/health` 得到 `{"status":"ok"}`。
- [ ] 打开 `/docs`，能通过 Swagger UI 执行 `/health`。
- [ ] 知道 FastAPI 会把返回的 `dict` 转成 JSON Response。

---

## 10. Part 1 知识速记

| 知识点 | 含义 |
|---|---|
| `FastAPI()` | 创建应用对象 |
| `@app.get("/health")` | 注册 GET 路由 |
| `async def` | 定义异步 Endpoint |
| `return {"status": "ok"}` | 返回 Python `dict`，框架转换为 JSON |
| `uvicorn main:app --reload` | 启动本地开发服务器 |
| `http://127.0.0.1:8000/docs` | Swagger UI 交互式文档 |
| `GET /health` | 最基础的服务存活检查 |

### 下一部分：Part 2

```text
Path Parameter
Query Parameter
Request Body
        ↓
Pydantic 自动校验
        ↓
POST /chat
```

目标是实现：

```http
POST /chat
```

输入：

```json
{"query": "hello"}
```

输出：

```json
{"answer": "hello"}
```
