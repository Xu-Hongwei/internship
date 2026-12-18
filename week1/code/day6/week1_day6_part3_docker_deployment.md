# Week 1 · Day 6 · Part 3：Docker 容器化部署

> 学习目标：将前面编写的 FastAPI 服务打包为 Docker 镜像，使用容器运行，并从 Windows 宿主机访问 `/health`、`/chat` 接口。
>
> 学习环境：Windows、PowerShell、Docker Desktop（Linux Containers）、FastAPI。

## 本节知识地图

| 概念 | 用途 |
|---|---|
| Dockerfile | 描述如何构建应用镜像 |
| Image（镜像） | 包含运行环境、依赖与应用代码的模板 |
| Container（容器） | 由镜像创建的运行实例 |
| `docker build` | 构建镜像 |
| `docker run` | 创建并运行容器 |
| Port Mapping | 将宿主机端口转发到容器端口 |
| Environment Variables | 向容器注入运行时配置 |
| Volume | 将需要保留的数据与容器生命周期分离 |

---

## 一、为什么需要 Docker？

在 Windows 本机运行 FastAPI：

```powershell
cd E:\INTERNSHIP\week1\code\day6
python -m uvicorn main:app --reload --port 8001
```

这能正常启动，是因为本机已经安装了 Python、FastAPI、Uvicorn、Pydantic 等依赖。将代码部署到另一台 Linux 服务器时，对方机器可能缺少 Python 或依赖版本不一致，导致：

```text
ModuleNotFoundError: No module named 'fastapi'
```

Docker 的价值在于把**应用代码和运行所需环境**共同封装进镜像，减少不同机器之间的环境差异，使部署更加标准化、可复现。

```text
FastAPI 项目 + requirements.txt + Dockerfile
                    ↓ docker build
             Docker Image（镜像）
                    ↓ docker run
           Running Container（容器）
                    ↓
             对外提供 HTTP API
```

**注意**：这里使用的是 Linux 容器，并不是把整个 Windows 操作系统装进镜像；容器与传统的完整虚拟机不同。

## 二、Image、Container、Dockerfile 的区别

### 1. Docker Image（镜像）

镜像是一份用于运行程序的模板，例如 `mini-ai-service:1.0`，可以包含：

```text
mini-ai-service:1.0
├── Python 3.12
├── FastAPI / Uvicorn / Pydantic
├── main.py
├── models.py
├── config.py
└── services/
```

镜像本身并不意味着程序正在运行。

### 2. Docker Container（容器）

容器是镜像的运行实例。同一镜像可以创建多个彼此隔离的容器：

```text
Image mini-ai-service:1.0
├── Container A
├── Container B
└── Container C
```

便于记忆的类比是 `Class → Instance` 和 `Image → Container`，但二者底层机制并不完全一样。

### 3. Dockerfile

Dockerfile 是用于描述镜像构建步骤的文本文件。最基本的指令包括 `FROM`、`WORKDIR`、`COPY`、`RUN`、`EXPOSE`、`CMD`。

## 三、Windows 上准备 Docker 环境

建议使用 Docker Desktop 的 Linux 容器模式（通常基于 WSL 2 后端）。

官方安装文档：<https://docs.docker.com/desktop/setup/install/windows-install/>

打开 Docker Desktop 后，在 PowerShell 运行：

```powershell
docker --version
docker info
```

`docker --version` 可以验证 CLI 是否可用；`docker info` 能显示 Docker Server 信息通常说明客户端已经连接到 Docker Engine。

如果出现：

```text
Cannot connect to the Docker daemon
```

检查 Docker Desktop 是否启动、Docker Engine 是否正在运行。

当前服务使用 `asyncio.sleep()` 模拟 LLM 调用，不需要 GPU、CUDA 或 NVIDIA Container Toolkit。

## 四、整理 FastAPI 项目

继续使用：

```text
E:\INTERNSHIP\week1\code\day6
```

目标目录：

```text
day6/
├── .env
├── .gitignore
├── .dockerignore          # 新增
├── Dockerfile             # 新增
├── requirements.txt       # 新增
├── main.py
├── models.py
├── config.py
├── services/
│   ├── __init__.py
│   ├── chat.py
│   └── errors.py
└── tests/
    ├── test_api.py
    └── test_service.py
```

### 1. requirements.txt

新建 `requirements.txt`：

```text
fastapi
uvicorn
pydantic
python-dotenv
```

这是便于入门的最简列表。正式部署时应固定已经测试过的版本；不要直接从装有大量无关依赖的 Conda `base` 环境中生成完整的 `pip freeze` 列表。

### 2. .dockerignore

新建 `.dockerignore`：

```dockerignore
.git
.env
.env.*
!.env.example

__pycache__/
*.pyc

.venv/
venv/

.pytest_cache/
tests/

*.log
```

`.dockerignore` 用于避免把无关文件、测试缓存及本地敏感配置放进镜像构建上下文。

- `.gitignore`：告诉 Git 忽略哪些文件。
- `.dockerignore`：告诉 Docker 构建时忽略哪些文件。

两者不能互相代替。

## 五、编写完整 Dockerfile

在 `day6` 目录下创建不带扩展名的 **`Dockerfile`**：

```dockerfile
# 1. 基础镜像：Python 3.12 精简版
FROM python:3.12-slim

# 2. 容器内默认工作目录
WORKDIR /app

# 3. 先复制依赖清单，以利用构建缓存
COPY requirements.txt .

# 4. 构建镜像时安装 Python 依赖
RUN pip install --no-cache-dir -r requirements.txt

# 5. 复制项目代码（遵守 .dockerignore）
COPY . .

# 6. 声明容器内服务端口
EXPOSE 8000

# 7. 容器启动时运行 FastAPI
CMD ["python", "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 逐行解释

**`FROM python:3.12-slim`**：使用含有 Python 解释器的精简 Linux 基础镜像。

**`WORKDIR /app`**：设置容器内工作目录。它是 Linux 路径 `/app`，不同于本机 `E:\INTERNSHIP\...`。

**`COPY requirements.txt .`**：把依赖清单复制到容器当前目录 `/app`。

**`RUN pip install --no-cache-dir -r requirements.txt`**：在镜像构建阶段安装依赖。

**`COPY . .`**：复制构建上下文中未被 `.dockerignore` 排除的项目文件。

**`EXPOSE 8000`**：声明应用期望使用容器内 TCP 8000 端口；**不自动把端口发布到宿主机**。

**`CMD [...]`**：指定容器启动时执行的命令，相当于：

```bash
python -m uvicorn main:app --host 0.0.0.0 --port 8000
```

**为什么使用 `0.0.0.0`？** 容器内部的 `127.0.0.1` 只代表容器自身的回环接口；如果服务仅监听容器回环地址，宿主机通过端口映射通常无法访问。使用 `0.0.0.0` 才能监听容器内的所有网络接口。

**为什么先 `COPY requirements.txt` 再 `COPY . .`？** 依赖清单不变时，Docker 通常可以复用安装依赖的构建缓存层，加快代码迭代时的构建。

## 六、构建镜像：docker build

进入项目目录：

```powershell
cd E:\INTERNSHIP\week1\code\day6
```

执行：

```powershell
docker build -t mini-ai-service:1.0 .
```

| 参数 | 意义 |
|---|---|
| `docker build` | 构建镜像 |
| `-t` | 指定镜像名称与标签 |
| `mini-ai-service` | 镜像名称 |
| `1.0` | 镜像标签 |
| `.` | 当前目录作为构建上下文 |

成功时，输出中通常包含构建完成及镜像命名信息（具体格式随 Docker 版本变化）。

查看已构建的镜像：

```powershell
docker images
```

预期能看到：

```text
REPOSITORY        TAG
mini-ai-service   1.0
```

**到这里仅构建了 Image，FastAPI 服务尚未启动。**

## 七、启动容器：docker run

之前你在 Windows 上遇到过 8000 端口绑定问题，因此在宿主机上先使用 **8001**。如果本机 Uvicorn 已占用 8001，先关闭该服务。

```powershell
docker run --rm --name mini-ai-service -p 127.0.0.1:8001:8000 --env-file .env mini-ai-service:1.0
```

| 参数 | 含义 |
|---|---|
| `--rm` | 容器停止后自动删除容器 |
| `--name mini-ai-service` | 指定容器名称 |
| `-p 127.0.0.1:8001:8000` | 本机回环地址 8001 → 容器 8000 |
| `--env-file .env` | 向容器注入环境变量 |
| `mini-ai-service:1.0` | 要运行的镜像 |

### 端口映射的意义

```text
浏览器 / Windows：127.0.0.1:8001
                 ↓
       Docker Port Mapping
                 ↓
容器内部：0.0.0.0:8000（Uvicorn 监听）
```

这里发布的服务仅绑定本机回环地址，适合本地开发。容器内 Uvicorn 的 `0.0.0.0:8000` 是监听地址，不是浏览器直接访问的 URL。

启动成功后，终端通常会显示类似：

```text
INFO: Started server process [1]
INFO: Waiting for application startup.
INFO: Application startup complete.
INFO: Uvicorn running on http://0.0.0.0:8000
```

在浏览器中访问：<http://127.0.0.1:8001/docs>

## 八、测试容器内的 FastAPI

### 1. 健康检查 GET /health

浏览器访问：<http://127.0.0.1:8001/health>

预期响应：

```json
{
  "status": "ok"
}
```

也可在第二个 PowerShell 终端执行：

```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8001/health"
```

### 2. 聊天接口 POST /chat

```powershell
$body = @{
    query = "hello"
} | ConvertTo-Json

Invoke-RestMethod `
    -Uri "http://127.0.0.1:8001/chat" `
    -Method Post `
    -ContentType "application/json" `
    -Body $body
```

预期响应中的 `answer` 类似：

```text
模拟回复：hello
```

实际回复前缀取决于 `.env` 中的 `REPLY_PREFIX`。

## 九、Docker 中的环境变量怎么读取？

之前 `config.py` 使用了：

```python
import os
from pathlib import Path
from dotenv import load_dotenv

env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(env_path)

REPLY_PREFIX = os.getenv("REPLY_PREFIX", "模拟回复")
DELAY_SECONDS = float(os.getenv("DELAY_SECONDS", "1"))
```

虽然 `.dockerignore` 排除了 `.env`，但启动命令中的：

```powershell
--env-file .env
```

会把 `.env` 中的变量注入容器进程环境：

```text
Windows 上的 .env
       ↓ docker run --env-file
容器环境变量
       ↓ os.getenv(...)
Python Service 获取配置
```

因此容器内不必存有 `.env` 文件，仍然可以使用 `os.getenv()` 获取值。`load_dotenv()` 在找不到文件时通常不会报错，也不会默认覆盖已有的同名环境变量。

也可以直接使用 `-e`：

```powershell
docker run --rm -p 127.0.0.1:8001:8000 -e REPLY_PREFIX=容器回复 -e DELAY_SECONDS=0.5 mini-ai-service:1.0
```

> 安全提醒：环境变量并不是专门的安全密钥存储机制。拥有 Docker 管理权限的用户可能通过容器检查命令查看它们。正式部署应进一步使用专门的 Secret 管理方案。

## 十、Volume：数据持久化

容器的可写层通常随容器删除而删除。如果应用以后要保存会话历史、上传文件、索引等，应当把需要持久化的数据放到 Volume 或其他持久化存储中。

创建 Volume：

```powershell
docker volume create mini-ai-data
```

查看：

```powershell
docker volume ls
```

启动时挂载：

```powershell
docker run --rm --name mini-ai-service -p 127.0.0.1:8001:8000 -v mini-ai-data:/app/data mini-ai-service:1.0
```

```text
Docker Volume：mini-ai-data
            ↓
容器内目录：/app/data
```

应用写到 `/app/data` 的数据可以在容器删除后保留，供其他容器继续挂载。**当前示例代码并不会主动向 `/app/data` 写文件**，所以这里只是演示挂载方式。

## 十一、常用 Docker 命令

| 命令 | 作用 |
|---|---|
| `docker build -t 名称:标签 .` | 构建镜像 |
| `docker images` | 查看镜像 |
| `docker run ...` | 创建并运行容器 |
| `docker ps` | 查看运行中的容器 |
| `docker ps -a` | 查看所有容器 |
| `docker logs 容器名` | 查看日志 |
| `docker logs -f 容器名` | 持续跟踪日志 |
| `docker stop 容器名` | 停止容器 |
| `docker rm 容器名` | 删除已停止的容器 |
| `docker rmi 镜像名` | 删除镜像 |
| `docker volume ls` | 查看 Volume |

后台运行：

```powershell
docker run -d --name mini-ai-service -p 127.0.0.1:8001:8000 --env-file .env mini-ai-service:1.0
```

查看状态和日志：

```powershell
docker ps
docker logs -f mini-ai-service
```

在日志跟踪模式下，`Ctrl + C` 只是退出日志查看，不会停止后台容器。

停止容器：

```powershell
docker stop mini-ai-service
```

如果没有使用 `--rm`，停止后还可以执行：

```powershell
docker rm mini-ai-service
```

## 十二、从 Day 1 到 Day 6 的工程链路

```text
Python / Pydantic → 定义请求响应数据结构
FastAPI          → 实现 HTTP API
Service Layer    → 执行业务逻辑
Logging          → 记录运行和异常信息
Exception Handler → 统一 HTTP 错误响应
pytest           → 自动化测试
Git              → 保存代码历史与协作分支
Dockerfile       → 定义镜像构建流程
docker build     → 生成镜像
docker run       → 启动可访问的 AI Service
```

## 十三、本节实践清单

- [ ] 安装并启动 Docker Desktop，使用 `docker info` 验证连接。
- [ ] 在 `day6` 创建 `requirements.txt`、`.dockerignore`、`Dockerfile`。
- [ ] 执行 `docker build -t mini-ai-service:1.0 .`。
- [ ] 使用 `docker images` 确认生成镜像。
- [ ] 使用宿主机 `8001` 端口启动容器。
- [ ] 在浏览器中访问 `/health` 和 `/docs`。
- [ ] 通过 PowerShell 请求 `/chat`。
- [ ] 使用 `docker ps`、`docker logs` 查看运行状态。
- [ ] 停止容器，并说明 Image 与 Container 的区别。

## 十四、常见问题与排查

### Q1：为什么访问 `127.0.0.1:8000` 不通？

因为示例使用 `-p 127.0.0.1:8001:8000`，宿主机应该访问 **8001**，容器内部才是 **8000**。

### Q2：为什么 `EXPOSE 8000` 后还需要 `-p`？

`EXPOSE` 只是在镜像元数据中声明应用端口；`-p` 才会发布/映射端口到宿主机。

### Q3：为什么容器里的 `.env` 不存在，配置还能读到？

因为 `docker run --env-file .env` 在启动时向容器注入了环境变量，Python 通过 `os.getenv()` 读取。

### Q4：为什么启动提示端口占用？

宿主机的 8001 可能被之前的 Uvicorn 或其他容器占用。停止旧程序后重试，或换一个未占用的宿主机端口，例如 `-p 127.0.0.1:8002:8000`。

### Q5：修改 Python 代码后，容器会自动更新吗？

当前做法是构建时 `COPY` 代码进镜像，修改宿主机代码不会自动更改已经创建的镜像。需要重新 `docker build` 并基于新镜像重新运行容器。开发阶段可以进一步学习绑定挂载（bind mount）。

### Q6：容器停止后是不是 Image 也会删除？

不是。停止或删除容器通常不会删除已构建的镜像；镜像和容器是不同的对象。

---

## 十五、最终速记

```powershell
# 1. 构建镜像
docker build -t mini-ai-service:1.0 .

# 2. 使用环境配置启动容器（仅本机访问）
docker run --rm --name mini-ai-service -p 127.0.0.1:8001:8000 --env-file .env mini-ai-service:1.0

# 3. 查看运行容器（另一终端）
docker ps

# 4. 查看容器日志（另一终端）
docker logs mini-ai-service
```

**核心记忆**：`Dockerfile` 描述怎么构建；`Image` 是构建产物；`Container` 是运行实例；`-p` 做端口映射；`--env-file` 注入配置；`Volume` 用于持久化数据。

**下一步**：Week 1 · Day 7，将 FastAPI、配置、Logging、异常处理、pytest、Git 和 Docker 整合成完整的 `mini_ai_service` 并进行验收。

### 参考资料

- [Docker Desktop Windows 安装说明](https://docs.docker.com/desktop/setup/install/windows-install/)
- [Dockerfile 官方参考](https://docs.docker.com/reference/dockerfile/)
- [Docker 构建缓存](https://docs.docker.com/build/cache/)
- [Docker 端口发布](https://docs.docker.com/get-started/docker-concepts/running-containers/publishing-ports/)
- [Docker Volume](https://docs.docker.com/engine/storage/volumes/)
