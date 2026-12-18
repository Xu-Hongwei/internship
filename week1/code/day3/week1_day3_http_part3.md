# Week 1 · Day 3：HTTP / REST API / JSON

## Part 3：Status Code + JSON 序列化 / 反序列化

> 本节目标：理解 HTTP Response 中的状态码，以及 Python 对象与 JSON 之间如何相互转换。

---

# 1. HTTP Response 的基本结构

一个 HTTP Response 大致包含：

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
  "title": "DINOv3",
  "year": 2026
}
```

可以理解为：

```text
Status Code
→ 告诉你请求处理得怎么样

Body
→ 告诉你服务器具体返回了什么
```

---

# 2. Status Code 是什么？

Status Code 是服务器返回给客户端的三位数字，用于描述这次请求的处理结果。

例如：

```text
200 → 成功
404 → 请求的资源不存在
```

---

# 3. 状态码的大分类

```text
2xx
→ 成功

4xx
→ 客户端请求存在问题

5xx
→ 服务端存在问题
```

---

# 4. 常见状态码

| Status Code | 含义 | 简单理解 |
|---|---|---|
| `200` | OK | 成功 |
| `400` | Bad Request | 请求有问题 |
| `404` | Not Found | 找不到资源 |
| `422` | Unprocessable Entity | 参数校验失败 |
| `500` | Internal Server Error | 服务器内部错误 |

## `200 OK`

表示：

> 请求成功，服务器正常返回结果。

```python
response = await client.get(url)

print(response.status_code)
```

正常输出：

```text
200
```

## `400 Bad Request`

通常表示：

> 客户端发送的请求本身存在问题。

例如接口要求：

```json
{
  "query": "DINOv3"
}
```

但你发送：

```json
{
  "abc": 123
}
```

服务器可能返回：

```text
400 Bad Request
```

## `404 Not Found`

表示：

> 请求的资源或接口不存在。

例如：

```text
GET /papers/999999
```

如果资源不存在，可能返回：

```text
404
```

## `422 Unprocessable Entity`

可以先理解为：

> 请求结构能被理解，但参数没有通过校验。

例如接口要求：

```text
top_k 必须是整数，并且 top_k >= 1
```

但你发送：

```json
{
  "top_k": "hello"
}
```

或者：

```json
{
  "top_k": -5
}
```

FastAPI + Pydantic 中经常会看到 `422`。

当前阶段可简单区分：

```text
400
→ 请求整体有问题

422
→ 请求能理解，但数据校验失败
```

## `500 Internal Server Error`

表示：

> 服务端在处理请求时发生内部错误。

例如服务器代码：

```python
def search():
    result = 1 / 0
```

如果异常没有被正确处理，服务器可能返回：

```text
500
```

所以可以先记：

```text
4xx
→ 通常是客户端请求问题

5xx
→ 通常是服务端问题
```

---

# 5. Python 判断请求是否成功

```python
response = await client.get(url)

if response.status_code == 200:
    print("请求成功")
else:
    print("请求失败")
```

如果状态码为 `200`，输出：

```text
请求成功
```

---

# 6. `raise_for_status()`

实际工程中常见：

```python
response.raise_for_status()
```

例如：

```python
response = await client.get(url)

response.raise_for_status()
```

作用：

> 如果服务器返回错误状态码，就抛出异常，而不是继续把错误响应当成成功结果处理。

---

# 7. JSON 是什么？

JSON：

```text
JavaScript Object Notation
```

可以理解为：

> 一种常见的数据交换格式。

例如：

```json
{
  "query": "DINOv3",
  "top_k": 5
}
```

---

# 8. 为什么 API 经常使用 JSON？

不同编程语言内部有不同的数据结构。

Python：

```python
data = {
    "query": "DINOv3",
    "top_k": 5,
}
```

这是：

```text
Python dict
```

网络传输需要一种通用的数据格式，因此 API 经常使用 JSON。

---

# 9. Python `dict` 和 JSON 不是一个东西

下面是 Python `dict`：

```python
data = {
    "query": "DINOv3",
    "top_k": 5,
}
```

验证：

```python
print(type(data))
```

输出：

```text
<class 'dict'>
```

而下面：

```python
json_text = '{"query": "DINOv3", "top_k": 5}'
```

是字符串：

```python
print(type(json_text))
```

输出：

```text
<class 'str'>
```

所以：

```text
Python dict
→ Python 内存中的对象

JSON
→ 用于存储 / 网络传输的数据格式
```

---

# 10. 什么是序列化 Serialize？

序列化：

```text
Serialize
```

表示：

> 把程序中的对象转换成适合存储或传输的格式。

例如：

```text
Python dict
↓
JSON string
```

---

# 11. `json.dumps()`

```python
import json


data = {
    "query": "DINOv3",
    "top_k": 5,
}

json_text = json.dumps(data)

print(json_text)
print(type(json_text))
```

输出：

```text
{"query": "DINOv3", "top_k": 5}
<class 'str'>
```

因此：

```python
json.dumps(data)
```

表示：

```text
Python object
↓
Serialize
↓
JSON string
```

---

# 12. 什么是反序列化 Deserialize？

反序列化：

```text
Deserialize
```

表示：

> 把 JSON 数据重新转换成程序可以直接使用的对象。

例如：

```text
JSON string
↓
Python dict
```

---

# 13. `json.loads()`

```python
import json


json_text = '{"query": "DINOv3", "top_k": 5}'

data = json.loads(json_text)

print(data)
print(type(data))
```

输出：

```text
{'query': 'DINOv3', 'top_k': 5}
<class 'dict'>
```

所以：

```python
json.loads()
```

表示：

```text
JSON string
↓
Deserialize
↓
Python object
```

---

# 14. 两个函数必须记住

```text
json.dumps()
Python → JSON string

json.loads()
JSON string → Python
```

---

# 15. Python 和 JSON 常见类型对应

| Python | JSON |
|---|---|
| `dict` | object |
| `list` | array |
| `str` | string |
| `int / float` | number |
| `True` | true |
| `False` | false |
| `None` | null |

例如：

Python：

```python
{
    "success": True,
    "result": None,
}
```

JSON：

```json
{
  "success": true,
  "result": null
}
```

---

# 16. JSON 通常使用双引号

规范 JSON：

```json
{
  "query": "DINOv3"
}
```

Python 可以写：

```python
{
    'query': 'DINOv3'
}
```

但后者是 Python 字典写法，不是规范 JSON 文本。

---

# 17. `response.json()` 是什么？

例如：

```python
response = await client.get(url)

data = response.json()
```

如果 Response Body 是 JSON，`response.json()` 会把它解析为 Python 对象。

通常：

```python
print(type(data))
```

输出：

```text
<class 'dict'>
```

概念上可以理解为：

```python
json.loads(response.text)
```

流程：

```text
HTTP Response Body
       ↓
JSON
       ↓
Deserialize
       ↓
Python dict
```

---

# 18. 一个完整 HTTP + JSON 示例

```python
import asyncio
import httpx


async def main():
    async with httpx.AsyncClient() as client:
        response = await client.get(
            "https://httpbin.org/get"
        )

        print(response.status_code)

        data = response.json()

        print(type(data))


asyncio.run(main())
```

正常情况下输出：

```text
200
<class 'dict'>
```

完整流程：

```text
Python Client
↓
HTTP Request
↓
Server
↓
HTTP Response
↓
JSON Body
↓
response.json()
↓
Python dict
```

---

# 19. POST 中的 `json=` 是什么？

例如：

```python
response = await client.post(
    url,
    json={
        "query": "DINOv3"
    },
)
```

你传入的是：

```text
Python dict
```

`httpx` 会帮助你：

```text
Python dict
↓
序列化成 JSON
↓
放进 HTTP Request Body
```

---

# 20. Request 和 Response 两边正好相反

发送请求：

```text
Python dict
↓
Serialize
↓
JSON
↓
HTTP Request
```

接收响应：

```text
HTTP Response
↓
JSON
↓
Deserialize
↓
Python dict
```

---

# 21. 和 Day 1 的 Pydantic 串起来

Day 1 学过：

```python
class ChatRequest(BaseModel):
    query: str
```

对象：

```python
request = ChatRequest(
    query="DINOv3"
)
```

执行：

```python
request.model_dump()
```

得到：

```python
{
    "query": "DINOv3"
}
```

所以可以形成：

```text
Pydantic Model
↓
Python dict
↓
JSON
↓
HTTP
```

---

# 22. Agent 中的完整链条

以后 Agent 调 Tool 时，经常会出现：

```text
LLM
↓
生成 Tool Arguments

{
  "query": "DINOv3",
  "top_k": 5
}

↓
Pydantic Validation
↓
Python dict
↓
JSON Serialize
↓
HTTP Request
↓
Search API
↓
HTTP Response
↓
JSON Deserialize
↓
Python dict
↓
Agent
```

---

# 23. 本节核心结论

```text
Status Code
→ 请求结果怎么样

JSON
→ 常用的数据交换格式

Serialize
→ Python object → JSON

Deserialize
→ JSON → Python object
```

必须记住：

```python
json.dumps()
```

表示：

```text
Python → JSON string
```

而：

```python
json.loads()
```

表示：

```text
JSON string → Python
```

---

# 24. 一个容易混淆的问题

下面两个东西看起来很像：

```python
data = {
    "query": "DINOv3"
}
```

和：

```python
data = '{"query": "DINOv3"}'
```

但它们分别是：

```text
第一个：
dict

第二个：
str
```

验证：

```python
print(type({
    "query": "DINOv3"
}))

print(type(
    '{"query": "DINOv3"}'
))
```

输出：

```text
<class 'dict'>
<class 'str'>
```

---

# 25. 小练习

## 题 1

```python
data = {
    "query": "DINOv3",
    "top_k": 5,
}
```

它是：

```text
A. JSON
B. Python dict
C. str
```

## 题 2

```python
json_text = json.dumps(data)
```

`json_text` 是：

```text
A. dict
B. list
C. str
```

## 题 3

```python
data = json.loads(
    '{"query": "DINOv3"}'
)
```

那么：

```python
type(data)
```

是什么？

## 题 4

服务器返回：

```text
404
```

应该理解成：

```text
A. 请求成功
B. 参数校验失败
C. 资源不存在
D. 服务器内部异常
```

## 题 5

服务器返回：

```text
500
```

问题更可能发生在：

```text
Client
还是
Server？
```

## 题 6

下面代码：

```python
response = await client.get(url)

data = response.json()
```

请用一句话解释：

```python
response.json()
```

到底做了什么。

---

# 26. 下一部分

下一节：

```text
Part 4
真实调用公开 API
↓
解析 JSON
↓
封装 async 函数
↓
封装 API Client
```

目标：

```python
async def search(query: str) -> dict:
    ...
```

也就是把前面学习的 HTTP、JSON 和 `async / await` 真正串起来。
