# Week 1 · Day 3：HTTP / REST API / JSON

## Part 1：HTTP Request / Response 到底是什么

> 本节目标：理解 HTTP 中 Client、Server、Request、Response、API、URL 的基本关系，并能读懂最基础的 HTTP 调用代码。

---

# 1. HTTP 到底是什么？

当你在浏览器输入：

```text
https://example.com
```

最简化的过程可以理解为：

```text
你的电脑
Client
   │
   │ HTTP Request
   ↓
服务器
Server
   │
   │ HTTP Response
   ↓
你的电脑
```

HTTP：

```text
HyperText Transfer Protocol
超文本传输协议
```

当前阶段可以简单理解为：

> HTTP 是客户端和服务器之间传递请求与响应时遵守的一套通信规则。

也可以记成：

```text
HTTP
=
Client 和 Server 的通信协议
```

---

# 2. 什么是 Client？

Client 就是：

> 主动发送请求的一方。

例如：

```text
浏览器
Python 程序
手机 App
Agent
Postman
curl
```

都可以是 Client。

例如：

```text
Agent
  ↓
Search API
```

这里：

```text
Agent = Client
Search API = Server
```

---

# 3. 什么是 Server？

Server 就是：

> 接收请求、处理请求并返回结果的一方。

例如：

```text
GitHub API
LLM API
天气 API
搜索 API
```

这些服务背后都有服务器。

例如：

```text
Python 程序
    ↓
“帮我搜索 DINOv3”
    ↓
Search Server
    ↓
处理请求
    ↓
返回搜索结果
```

---

# 4. Request 和 Response

这是 HTTP 中最重要的一对概念。

## Request

```text
Request
=
客户端发给服务器的请求
```

例如：

```text
“给我 id=123 的论文信息”
```

## Response

```text
Response
=
服务器处理后返回给客户端的结果
```

例如：

```json
{
  "id": 123,
  "title": "DINOv3 ..."
}
```

完整流程：

```text
Client
  │
  │ Request
  ↓
Server
  │
  │ Response
  ↓
Client
```

---

# 5. API 又是什么？

API：

```text
Application Programming Interface
应用程序编程接口
```

简单理解：

> API 是程序之间进行交互的接口。

例如服务器规定：

```text
GET /papers/123
```

表示：

```text
“如果想获取 123 号论文，就请求这个接口。”
```

这就是服务器对外提供的一个 API。

---

# 6. HTTP 和 API 的关系

HTTP 和 API 不是一个东西。

可以这样理解：

```text
API
=
服务器提供的“功能接口”

HTTP
=
客户端和接口交流时使用的“通信规则”
```

类比：

```text
API = 餐厅菜单
HTTP = 点餐时双方遵守的交流规则
```

---

# 7. 一个 API 请求的完整流程

假设要搜索：

```text
DINOv3 retrieval
```

Python 程序可能发送：

```text
GET /search?query=DINOv3%20retrieval
```

流程：

```text
Python Client
      │
      │ HTTP Request
      ↓
Search Server
      │
      │ 读取 query
      │ 搜索数据
      ↓
生成结果
      │
      │ HTTP Response
      ↓
Python Client
```

返回内容可能是：

```json
{
  "query": "DINOv3 retrieval",
  "results": [
    {
      "title": "Paper A"
    },
    {
      "title": "Paper B"
    }
  ]
}
```

---

# 8. 一个 HTTP Request 里面有什么？

一个 HTTP Request 大致包含：

```text
HTTP Request
│
├── Method
│
├── URL
│
├── Headers
│
├── Query Parameters
│
└── Body
```

例如：

```text
POST https://api.example.com/chat
```

可能带 Headers：

```text
Authorization: Bearer xxx
Content-Type: application/json
```

Body：

```json
{
  "query": "介绍一下 DINOv3"
}
```

---

# 9. 一个 HTTP Response 里面有什么？

服务器返回的 Response 大致包含：

```text
HTTP Response
│
├── Status Code
├── Headers
└── Body
```

例如：

```text
Status Code:
200
```

Body：

```json
{
  "answer": "DINOv3 is ..."
}
```

---

# 10. Request 和 Response 是一对

以后看到 API 调用，可以自动联想到：

```text
Request
           Server
Client ─────────────→
       ←─────────────
          Response
```

比如：

```python
response = await client.get(url)
```

其中：

```python
client.get(url)
```

表示：

```text
发送 HTTP Request
```

而：

```python
response
```

表示：

```text
HTTP Response
```

---

# 11. 重新理解异步 HTTP 代码

```python
import asyncio
import httpx


async def fetch():
    async with httpx.AsyncClient() as client:
        response = await client.get(
            "https://httpbin.org/get"
        )

        print(response.status_code)


asyncio.run(fetch())
```

正常情况下输出：

```text
200
```

其中：

```text
client
→ HTTP Client

client.get(...)
→ 发送 GET HTTP Request

await
→ 等待服务器返回 HTTP Response

response
→ HTTP Response

response.status_code
→ HTTP Response 的状态码
```

所以：

```python
response = await client.get(url)
```

可以翻译成：

> 使用 HTTP Client 向 URL 发送 GET Request，异步等待 Server 返回 Response，然后把 Response 保存到 `response`。

---

# 12. URL 是什么？

URL：

```text
Uniform Resource Locator
统一资源定位符
```

可以简单理解为：

> 网络资源的地址。

例如：

```text
https://api.example.com/search
```

可以拆成：

```text
https://
→ 协议

api.example.com
→ Host / 主机

/search
→ Path / 路径
```

---

# 13. 更复杂的 URL

例如：

```text
https://api.example.com/search?query=dino&top_k=5
```

拆开：

```text
https
│
├── api.example.com
│
├── /search
│
└── ?query=dino&top_k=5
```

其中：

```text
/search
→ Path

query=dino
top_k=5
→ Query Parameters
```

---

# 14. 为什么 Agent 必须懂 HTTP？

以后 Agent 中大量模块都会涉及：

```text
Agent
│
├── LLM API
│
├── Search API
│
├── GitHub API
│
├── Database API
│
└── MCP Server
```

底层很多时候都是：

```text
HTTP Request
↓
等待
↓
HTTP Response
↓
JSON
```

例如：

```text
用户：
“帮我查一下最新 DINOv3 论文”
```

Agent：

```text
LLM 判断需要 Search Tool
        ↓
调用 search()
        ↓
HTTP Request
        ↓
Search API
        ↓
HTTP Response
        ↓
JSON
        ↓
Agent
        ↓
LLM 总结
```

---

# 15. 本节核心概念

```text
Client
→ 发请求的一方

Server
→ 接收请求并处理的一方

Request
→ Client 发给 Server

Response
→ Server 返回给 Client

HTTP
→ Request / Response 通信所遵守的协议

API
→ Server 对外提供的程序接口
```

---

# 16. 小练习

## 题 1

```python
response = await client.get(
    "https://api.example.com/papers"
)
```

回答：

```text
client 是什么？

client.get(...) 在做什么？

response 是什么？

await 在这里起什么作用？
```

## 题 2

```text
https://api.example.com/search?query=dino&top_k=5
```

指出：

```text
协议：

Host：

Path：

Query Parameters：
```

## 题 3

假设 Agent 调用天气 API：

```text
Agent
↓
Weather API
↓
返回天气数据
```

回答：

```text
Client 是谁？

Server 是谁？

Request 是什么？

Response 是什么？
```

---

# 17. 下一部分

下一节：

```text
Part 2
GET / POST
Headers
Body
Query Parameters
Path Parameters
```

目标：

> 看懂一个 HTTP Request 的完整结构，并知道不同参数应该放在哪里。
