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