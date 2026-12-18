# Week 1 · Day 3：HTTP / REST API / JSON

## Part 2：GET / POST、Headers、Body、Query Parameters、Path Parameters

> 本节目标：看懂一个 HTTP Request 的完整结构，并知道不同信息应该放在哪里。

---

# 1. 先看一个完整请求

假设我们要搜索论文：

```http
GET https://api.example.com/search?query=dino&top_k=5
```

这个请求至少可以拆成：

```text
Method：
GET

URL：
https://api.example.com/search?query=dino&top_k=5

Path：
/search

Query Parameters：
query=dino
top_k=5
```

---

# 2. Method 是什么？

HTTP Method 表示：

> 你想让服务器“做什么”。

最常见的是：

```text
GET
POST
PUT
PATCH
DELETE
```

当前阶段先重点掌握：

```text
GET
POST
```

---

# 3. GET 是什么？

GET 通常表示：

> 获取资源 / 查询数据。

例如：

```http
GET /papers/123
```

意思：

```text
获取 id=123 的论文
```

又比如：

```http
GET /search?query=dino
```

意思：

```text
搜索 dino
```

---

# 4. GET 的特点

通常：

```text
GET
→ 获取数据
→ 参数经常放在 URL 中
→ 通常不靠 Body 传主要参数
```

例如：

```text
https://api.example.com/search?query=dino&top_k=5
```

这里：

```text
query=dino
top_k=5
```

都在 URL 中。

---

# 5. Python 怎么发 GET 请求？

用 `httpx`：

```python
import asyncio
import httpx


async def main():
    async with httpx.AsyncClient() as client:
        response = await client.get(
            "https://httpbin.org/get"
        )

        print(response.status_code)


asyncio.run(main())
```

## 正常情况下输出

```text
200
```

---

# 6. GET 带 Query Parameters

不推荐手动拼：

```python
url = "https://example.com/search?query=dino&top_k=5"
```

更推荐：

```python
params = {
    "query": "dino",
    "top_k": 5,
}

response = await client.get(
    "https://example.com/search",
    params=params,
)
```

`httpx` 会自动帮你构造类似：

```text
https://example.com/search?query=dino&top_k=5
```

---

# 7. 什么是 Query Parameters？

Query Parameters 就是：

> URL 后面 `?` 之后携带的参数。

例如：

```text
/search?query=dino&top_k=5
```

其中：

```text
?
→ 开始 Query Parameters

query=dino
→ 一个参数

&
→ 分隔参数

top_k=5
→ 第二个参数
```

---

# 8. Query Parameters 适合放什么？

通常是：

```text
搜索条件
过滤条件
分页
排序
数量限制
```

例如：

```text
/search?query=dino&top_k=5

/users?page=2&page_size=20

/papers?year=2026&sort=citations
```

---

# 9. Path Parameter 又是什么？

看：

```http
GET /papers/123
```

这里：

```text
123
```

不是 Query Parameter。

它是：

```text
Path Parameter
```

因为它直接属于 URL 路径的一部分。

可以理解为：

```text
/papers/{paper_id}
```

实际请求：

```text
/papers/123
```

所以：

```text
paper_id = 123
```

---

# 10. Path Parameter vs Query Parameter

这是很重要的区别。

## Path Parameter

通常表示：

> “我要操作哪个具体资源？”

例如：

```text
/users/1001
/papers/123
/orders/888
```

## Query Parameter

通常表示：

> “我要怎么筛选、查询这个资源？”

例如：

```text
/papers?year=2026
/papers?keyword=dino
/papers?page=2
```

---

# 11. 一个简单对比

```text
GET /papers/123
```

意思：

```text
我要 123 号论文
```

这里：

```text
123
→ Path Parameter
```

而：

```text
GET /papers?year=2026&top_k=10
```

意思：

```text
我要查论文
但只要 2026 年
最多 10 篇
```

这里：

```text
year
top_k
→ Query Parameters
```

---

# 12. POST 是什么？

POST 通常表示：

> 向服务器提交数据，让服务器执行某个操作或者创建资源。

例如：

```http
POST /chat
```

你要提交：

```json
{
  "query": "介绍一下 DINOv3"
}
```

服务器处理后返回：

```json
{
  "answer": "DINOv3 ..."
}
```

---

# 13. GET 和 POST 最直观的区别

当前阶段可以先这样记：

```text
GET
→ 我要“拿东西”

POST
→ 我要“提交东西”
```

真实 HTTP 语义更细，但当前阶段这样理解足够。

---

# 14. POST 的数据放在哪里？

常见是在：

```text
Request Body
```

例如：

```http
POST /chat
```

Body：

```json
{
  "query": "DINOv3",
  "temperature": 0.7
}
```

---

# 15. Body 是什么？

Body 可以理解为：

> HTTP 请求真正携带的数据主体。

例如：

```json
{
  "query": "DINOv3",
  "top_k": 5
}
```

特别适合：

```text
复杂数据
大量数据
嵌套 JSON
创建资源
聊天请求
模型输入
```

---

# 16. Python 如何发 POST？

例如：

```python
import asyncio
import httpx


async def main():
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "https://httpbin.org/post",
            json={
                "query": "DINOv3",
                "top_k": 5,
            },
        )

        print(response.status_code)


asyncio.run(main())
```

## 正常情况下输出

```text
200
```

---

# 17. `json=` 是什么意思？

这里：

```python
json={
    "query": "DINOv3",
    "top_k": 5,
}
```

传进去的是 Python：

```python
dict
```

`httpx` 会帮助你把它转换成 JSON，再作为 HTTP Body 发送。

也就是：

```text
Python dict
      ↓
JSON
      ↓
HTTP Request Body
```

这个转换会在 Part 3 继续详细学习。

---

# 18. Header 是什么？

Header 可以理解为：

> Request / Response 的“附加说明信息”。

它通常不是主要业务数据，而是描述这个请求。

例如：

```text
Content-Type: application/json
Authorization: Bearer xxx
User-Agent: ...
```

---

# 19. `Content-Type`

例如：

```text
Content-Type: application/json
```

意思：

> 我这次发送的 Body 是 JSON 格式。

例如：

```text
Header:
Content-Type: application/json

Body:
{
  "query": "DINOv3"
}
```

---

# 20. `Authorization`

调用很多 API 时都会遇到：

```text
Authorization: Bearer xxx
```

这个 Header 通常用于：

```text
身份认证
```

例如：

```python
headers = {
    "Authorization": "Bearer YOUR_API_KEY"
}
```

请求：

```python
response = await client.get(
    url,
    headers=headers,
)
```

---

# 21. 为什么 API Key 不推荐放 Query Parameter？

例如：

```text
/search?api_key=abc123
```

很多情况下不推荐。

因为 URL 更容易出现在：

```text
浏览器历史
服务器日志
代理日志
监控系统
```

敏感凭证通常更适合放：

```text
Authorization Header
```

例如：

```text
Authorization: Bearer abc123
```

---

# 22. 一个完整 POST 请求示例

假设调用 LLM：

```http
POST /chat
```

Headers：

```text
Authorization: Bearer abc123
Content-Type: application/json
```

Body：

```json
{
  "model": "example-model",
  "messages": [
    {
      "role": "user",
      "content": "介绍一下 DINOv3"
    }
  ]
}
```

可以理解成：

```text
POST
→ 我要提交任务

/chat
→ 我要访问 chat 接口

Authorization
→ 我的身份凭证

Content-Type
→ 我的 Body 是 JSON

Body
→ 真正要发送的数据
```

---

# 23. Python 版本

```python
import httpx


async def call_chat():
    headers = {
        "Authorization": "Bearer abc123"
    }

    body = {
        "model": "example-model",
        "messages": [
            {
                "role": "user",
                "content": "介绍一下 DINOv3",
            }
        ],
    }

    async with httpx.AsyncClient() as client:
        response = await client.post(
            "https://api.example.com/chat",
            headers=headers,
            json=body,
        )

        return response
```

这个结构已经很接近真实的 LLM API Client。

---

# 24. 一个 Request 的完整结构

以后看到 HTTP Request，可以按这个模板拆：

```text
HTTP Request
│
├── Method
│   └── GET / POST / ...
│
├── URL
│   ├── Protocol
│   ├── Host
│   ├── Path
│   └── Query Parameters
│
├── Headers
│   ├── Authorization
│   ├── Content-Type
│   └── ...
│
└── Body
    └── JSON / Form / File / ...
```

---

# 25. 哪些东西放哪里？

一个简单判断：

```text
指定具体资源
→ Path Parameter

搜索 / 筛选 / 分页
→ Query Parameter

认证 / 数据格式 / 元信息
→ Header

真正要提交的数据
→ Body
```

这个判断方法非常实用。

---

# 26. Agent 示例

假设 Agent 搜索论文：

```python
response = await client.get(
    "https://api.example.com/search",
    params={
        "query": "DINOv3",
        "top_k": 5,
    },
)
```

这里：

```text
GET
→ 获取搜索结果

/search
→ API Path

query / top_k
→ Query Parameters
```

如果 Agent 调 LLM：

```python
response = await client.post(
    "https://api.example.com/chat",
    headers={
        "Authorization": "Bearer xxx"
    },
    json={
        "query": "介绍一下 DINOv3"
    },
)
```

这里：

```text
POST
→ 提交聊天任务

Authorization
→ Header

query
→ Body 中的数据
```

---

# 27. 本节最核心的对照

| 概念 | 作用 | 示例 |
|---|---|---|
| Method | 想做什么 | `GET`、`POST` |
| Path | 访问哪个接口/资源 | `/papers/123` |
| Path Parameter | 指定具体资源 | `123` |
| Query Parameter | 查询/筛选条件 | `?year=2026` |
| Header | 请求附加信息 | `Authorization` |
| Body | 真正提交的数据 | JSON |

---

# 28. GET vs POST

当前阶段可以记：

```text
GET
→ 获取 / 查询数据
→ 参数经常放 Query Parameters

POST
→ 提交 / 创建 / 执行操作
→ 数据经常放 Body
```

但要注意：

> HTTP 并不是规定 GET 绝对不能有 Body、POST 绝对不能有 Query Parameter。

真实 API 设计中仍然可能组合使用。

当前学习的是最常见、最规范的使用方式。

---

# 29. 小练习

看下面请求：

```python
response = await client.post(
    "https://api.example.com/users/1001/messages",
    params={
        "language": "zh"
    },
    headers={
        "Authorization": "Bearer abc"
    },
    json={
        "content": "你好"
    },
)
```

请判断：

```text
Method：

Host：

Path：

Path Parameter：

Query Parameter：

Header：

Body：
```

再回答：

> `language="zh"` 为什么更适合放 Query Parameter，而 `"content": "你好"` 更适合放 Body？

---

# 30. 下一部分

下一节：

```text
Part 3
Status Code
JSON
序列化 / 反序列化
```

目标：

> 理解 HTTP Response 的状态码，以及 Python `dict` 和 JSON 字符串之间到底如何转换。
