# Week 1 · Day 2：异步编程 Part 4

## 真实 HTTP 异步调用、`async with` 与多层 `async / await`

> 本节目标：把前面学习的 `async / await`、Event Loop、`gather()` 真正迁移到 HTTP / API 场景中，并理解 `async with`、多层异步调用链以及资源管理。

---

# 1. 为什么用 `httpx`

Python 中常见 HTTP 库：

```text
requests
httpx
```

`requests` 常见写法：

```python
response = requests.get(url)
```

它主要是同步阻塞式的。

而 `httpx` 支持异步：

```python
async with httpx.AsyncClient() as client:
    response = await client.get(url)
```

适合：

```text
LLM API
Search API
GitHub API
Agent Tool
MCP HTTP Service
```

---

# 2. 安装

```bash
pip install httpx
```

---

# 3. 第一个异步 HTTP 请求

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

## 正常情况下输出

```text
200
```

其中：

```python
response.status_code
```

表示 HTTP 状态码。

```text
200
→ 请求成功
```

---

# 4. 这段代码中的三个异步关键词

```python
async def fetch():
    async with httpx.AsyncClient() as client:
        response = await client.get(url)
```

分别是：

```text
async def
→ 定义异步函数

async with
→ 异步管理资源的进入和退出

await
→ 等待具体异步操作完成
```

三者职责不同。

---

# 5. `async def`

```python
async def fetch():
    ...
```

表示：

```text
fetch
→ Coroutine Function
```

调用：

```python
fetch()
```

不会直接得到最终结果，而是得到：

```text
Coroutine Object
```

所以需要：

```python
await fetch()
```

或者：

```python
asyncio.run(fetch())
```

才能真正执行。

---

# 6. `async with`

```python
async with httpx.AsyncClient() as client:
    ...
```

`async with` 本身主要针对：

```text
资源进入
+
资源退出
```

也就是概念上的：

```text
await __aenter__()
...
await __aexit__()
```

它不是说：

> 代码块内部的所有代码都会自动异步。

代码块内部是否异步，要看里面的操作本身。

---

# 7. `async with` 的执行顺序

概念上可以理解成：

```python
client = await resource.__aenter__()

try:
    response = await client.get(url)
finally:
    await resource.__aexit__()
```

注意：

这只是帮助理解，并不是 `httpx` 的真实源码展开。

执行顺序严格是：

```text
等待进入资源完成
        ↓
得到 client
        ↓
执行代码块
        ↓
等待代码块结束
        ↓
等待资源退出完成
        ↓
继续后面的代码
```

所以：

```text
异步
≠
提前跳过
```

---

# 8. 异步不是“提前退出”

这是一个非常重要的理解。

例如：

```python
result = await get_data()

print(result)
```

不会发生：

```text
get_data 还没完成
↓
直接执行 print
```

真实逻辑是：

```text
调用 get_data
↓
需要等待
↓
当前 Coroutine 暂停
↓
Event Loop 去处理其他任务
↓
get_data 完成
↓
恢复当前 Coroutine
↓
result 得到结果
↓
继续执行 print
```

所以：

> `await` 不是“不等”，而是“当前协程自己等，但不让整个程序陪着一起干等”。

---

# 9. 当前协程暂停，不等于当前协程继续往下

需要明确：

```text
暂停当前协程
≠
跳过等待继续执行下面代码
```

而是：

```text
当前协程暂停
        ↓
其他协程可以运行
        ↓
等待条件满足
        ↓
恢复当前协程
        ↓
继续下一行
```

单个协程内部执行顺序依然严格保持。

---

# 10. 为什么 `async with` 通常不是主要性能来源

对于：

```python
async with httpx.AsyncClient() as client:
    response = await client.get(url)
```

真正耗时通常主要来自：

```text
DNS
TCP
TLS
服务器处理
网络传输
等待响应
```

即：

```python
await client.get(url)
```

而：

```python
async with ...
```

主要负责：

```text
连接资源管理
连接池
Socket 释放
异常时清理资源
```

所以：

```text
async with
→ 主要是工程正确性和资源管理

await HTTP Request
→ 主要承担真实异步 I/O

gather
→ 主要实现多个请求并发
```

---

# 11. 为什么仍然推荐 `async with`

虽然它通常不是性能核心，但它可以保证：

```text
创建 Client
↓
正常使用
↓
即使中途报错
↓
资源仍然正确关闭
```

类似：

```python
with open(...) as f:
```

重点是：

```text
安全
规范
避免资源泄漏
```

---

# 12. 手动管理 AsyncClient

不用 `async with` 也可以：

```python
import asyncio
import httpx


async def fetch():
    client = httpx.AsyncClient()

    response = await client.get(
        "https://httpbin.org/get"
    )

    print(response.status_code)

    await client.aclose()


asyncio.run(fetch())
```

## 输出

```text
200
```

但是必须自己：

```python
await client.aclose()
```

关闭资源。

相比之下：

```python
async with httpx.AsyncClient() as client:
    ...
```

更安全。

---

# 13. 读取 HTTP 返回内容

## `response.text`

```python
print(response.text)
```

得到字符串内容。

---

## `response.json()`

如果服务器返回 JSON：

```python
data = response.json()

print(type(data))
```

输出通常是：

```text
<class 'dict'>
```

例如：

```python
import asyncio
import httpx


async def fetch():
    async with httpx.AsyncClient() as client:
        response = await client.get(
            "https://httpbin.org/get"
        )

        data = response.json()

        print(type(data))
        print(data["url"])


asyncio.run(fetch())
```

## 输出大致为

```text
<class 'dict'>
https://httpbin.org/get
```

这里已经把：

```text
JSON
dict
async
HTTP
```

串起来了。

---

# 14. 为什么有时候会看到很多个 `async`

真实程序通常不是只有一个异步函数。

例如：

```python
async def request_api():
    ...


async def search():
    result = await request_api()
    return result


async def agent():
    result = await search()
    return result


async def main():
    result = await agent()
    return result
```

调用链：

```text
main
 ↓ await
agent
 ↓ await
search
 ↓ await
request_api
```

因此会自然出现很多：

```text
async def
```

---

# 15. 为什么外层函数也要 `async`

例如：

```python
async def get_data():
    return "data"
```

如果：

```python
def main():
    result = await get_data()
```

是不合法的。

因为普通：

```python
def
```

函数内部不能直接使用：

```python
await
```

所以要写：

```python
async def main():
    result = await get_data()
```

因此异步会沿调用链向上传播：

```text
底层异步操作
↓
上层要 await
↓
上层也需要 async def
↓
更上层又要 await
↓
继续传播
```

---

# 16. 为什么有时候会看到很多个 `await`

一个异步工作流可能包含多个等待点：

```python
async def get_paper():
    paper = await search_paper()

    pdf = await download_pdf(paper)

    text = await parse_pdf(pdf)

    result = await summarize(text)

    return result
```

这里四个 `await` 分别表示：

```text
await search_paper()
→ 等论文搜索结果

await download_pdf()
→ 等下载结果

await parse_pdf()
→ 等解析结果

await summarize()
→ 等 LLM 总结结果
```

每一个 `await` 都对应一个独立的异步等待点。

---

# 17. 一个协程可以暂停和恢复很多次

例如：

```python
async def workflow():
    print("Step 1")

    a = await task_a()

    print("Step 2")

    b = await task_b(a)

    print("Step 3")

    c = await task_c(b)

    return c
```

执行过程：

```text
执行 Step 1
↓
await A
↓
workflow 暂停
↓
A 完成
↓
workflow 恢复
↓
执行 Step 2
↓
await B
↓
再次暂停
↓
B 完成
↓
再次恢复
```

所以：

> 一个 Coroutine 可以暂停很多次，也可以恢复很多次。

---

# 18. `async def` 不一定必须有 `await`

下面代码合法：

```python
async def hello():
    return "hello"
```

但通常没有太大必要。

因为内部没有真正异步操作。

如果只是：

```python
def hello():
    return "hello"
```

通常更简单。

所以一般：

```text
函数内部确实有异步操作
↓
才值得使用 async def
```

---

# 19. 一个 `async` 不对应一个 `await`

它们不是一一对应关系。

例如：

```python
async def main():
    result = await asyncio.gather(
        task_a(),
        task_b(),
        task_c(),
    )
```

这里一个：

```python
await
```

等待：

```text
三个异步任务整体完成
```

因此：

```text
async 数量
≠
await 数量
```

---

# 20. 多层 Agent 异步结构

例如：

```text
main
│
└── agent
    │
    ├── search_tool
    │   └── HTTP Request
    │
    ├── github_tool
    │   └── HTTP Request
    │
    └── summarize
        └── LLM API
```

代码可能是：

```python
async def search_tool():
    ...


async def github_tool():
    ...


async def agent():
    results = await asyncio.gather(
        search_tool(),
        github_tool(),
    )

    return results


async def main():
    results = await agent()

    summary = await summarize(results)

    print(summary)
```

所以真实 Agent 项目中出现很多：

```text
async def
await
```

是正常现象。

---

# 21. 判断什么时候需要 `async def`

看到一个函数时，先问：

```text
这个函数内部是否需要 await 异步操作？
```

如果需要：

```python
await ...
```

那么通常：

```python
async def ...
```

---

# 22. 判断什么时候需要 `await`

如果调用的是：

```python
async def foo():
    ...
```

想拿到最终结果，通常需要：

```python
result = await foo()
```

否则：

```python
result = foo()
```

得到的是：

```text
Coroutine Object
```

而不是最终结果。

---

# 23. 最简单的记忆方式

```text
async def
= 我这个函数允许暂停

await
= 我现在暂停，等待一个异步结果

async with
= 我的资源进入和退出也允许异步等待

Event Loop
= 你暂停的时候，我安排其他任务执行
```

---

# 24. 最核心的一条调用链

```text
main
 ↓ await
agent
 ↓ await
tool
 ↓ await
HTTP API
```

于是：

```text
async main
↓
async agent
↓
async tool
↓
异步 HTTP
```

异步能力会沿着调用链逐层传播。

---

# 25. 本节核心结论

需要记住：

```text
1. async with 主要异步管理资源进入和退出。

2. async with 不会让代码块内部所有代码自动异步。

3. await 不会跳过当前操作，而是暂停当前 Coroutine。

4. 单个 Coroutine 内部执行顺序仍然严格保持。

5. 多个 async / await 的原因是异步调用链可能有很多层。

6. 函数内部需要 await 时，外层通常必须是 async def。

7. 调用 async def 想拿到结果时，通常需要 await。

8. async / await 不是一一对应关系。

9. 真正明显的性能收益通常来自异步 I/O 和并发组织，而不是 async with 本身。
```

---

# 26. 当前 Day 2 知识链

```text
async def
      ↓
Coroutine
      ↓
await
      ↓
Event Loop
      ↓
create_task
      ↓
gather
      ↓
Concurrency
      ↓
I/O Bound
      ↓
httpx AsyncClient
      ↓
async with
      ↓
真实 HTTP API
```

下一步：

```text
Day 2 综合练习
```

通过代码真正验证：

```text
协程
await
串行执行
gather 并发
Task
HTTP 请求
执行时间差异
```
