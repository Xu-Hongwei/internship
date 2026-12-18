# Week 1 · Day 2：异步编程第三部分

## 并发 vs 并行、线程 vs 协程、CPU Bound vs I/O Bound

> 本节目标：理解异步是否等于多线程、并发和并行的区别，以及为什么 `asyncio` 适合 API / 网络请求，却不适合模型训练和重计算任务。

---

# 1. 三个容易混淆的概念

需要区分：

```text
并发 Concurrency
并行 Parallelism
异步 Asynchronous
```

它们不是一回事。

---

# 2. 什么是并发 Concurrency？

并发的核心是：

> 多个任务在一段时间内交替推进。

例如：

```text
Task A：下载论文
Task B：调用 GitHub API
```

执行过程可能是：

```text
时间 →

A：执行 ── 等待网络 ────────── 继续执行
              ↓
B：           执行 ── 等待 ── 继续执行
```

也可以理解成：

```text
CPU：

A A A
      B B
          A
            B B
```

同一时刻可能只有一个任务真正执行，

但是：

```text
A、B 都在向前推进
```

这就是：

```text
Concurrency
并发
```

---

# 3. 什么是并行 Parallelism？

并行表示：

> 多个任务在同一时刻真正执行。

例如：

```text
CPU Core 1：
Task A ███████████████

CPU Core 2：
Task B ███████████████
```

两个任务真的同时计算。

这就是：

```text
Parallelism
并行
```

---

# 4. 并发 vs 并行

可以用一个简单类比：

```text
并发：
一个人同时处理多件事情

并行：
多个人同时处理多件事情
```

例如一个厨师：

```text
煮面
 ↓
等待水开
 ↓
趁等待时间切菜
 ↓
继续煮面
```

这是：

```text
并发
```

因为本质上还是一个厨师。

如果两个厨师：

```text
厨师 A：煮面
厨师 B：切菜
```

这才是：

```text
并行
```

---

# 5. `asyncio` 主要解决什么？

Python 的：

```python
asyncio
```

主要解决：

```text
Concurrency
并发
```

而不是：

```text
Parallelism
并行
```

典型结构：

```text
一个线程
一个 Event Loop
多个 Coroutine
```

示意：

```text
             Event Loop
                 │
       ┌─────────┼─────────┐
       ↓         ↓         ↓
 Coroutine A  Coroutine B  Coroutine C
```

Event Loop 在多个协程之间调度。

---

# 6. `asyncio` 是多线程吗？

通常不是。

例如：

```python
import asyncio


async def task_a():
    ...


async def task_b():
    ...


async def main():
    await asyncio.gather(
        task_a(),
        task_b(),
    )
```

通常依旧可以是：

```text
一个 Python 线程
```

只是这个线程不断切换：

```text
A 等待
 ↓
执行 B

B 等待
 ↓
执行 C

C 等待
 ↓
恢复 A
```

所以：

```text
asyncio
≠
自动创建多个线程
```

---

# 7. 为什么一个线程也能变快？

假设：

```text
Task A：API 请求，等待 3 秒
Task B：API 请求，等待 2 秒
```

同步执行：

```text
A：
请求
↓
等 3 秒
↓
完成

B：
请求
↓
等 2 秒
↓
完成
```

总耗时：

```text
3 + 2 = 5 秒
```

异步执行：

```text
A：
发送请求
↓
await
↓
等待网络

此时切换到 B：

B：
发送请求
↓
await
↓
等待网络
```

时间线类似：

```text
Task A ███████████████ 3s
Task B ██████████      2s
```

总耗时接近：

```text
3 秒
```

核心：

> Python 不是同时做了两份计算，而是把两个等待时间重叠起来了。

---

# 8. 异步真正节省的是什么？

不是：

```text
计算时间
```

而是：

```text
等待时间
```

这是理解 asyncio 的关键。

---

# 9. I/O Bound

典型 I/O Bound 任务：

```text
HTTP 请求
数据库查询
文件读写
网络下载
LLM API
搜索 API
MCP Server
```

例如：

```python
response = await client.get(url)
```

大部分时间都在：

```text
等待网络
等待服务器
等待响应
```

CPU 并不忙。

所以非常适合：

```python
asyncio
```

---

# 10. CPU Bound 为什么不适合 asyncio？

例如：

```python
def heavy_compute():
    result = 0

    for i in range(1_000_000_000):
        result += i

    return result
```

这个任务不是在等待网络，

而是在：

```text
CPU 一直计算
```

执行过程：

```text
CPU
████████████████████████████
```

没有等待点可以让 Event Loop 去做别的事情。

---

# 11. 把 CPU Bound 写成 `async def` 会更快吗？

不会。

例如：

```python
import asyncio


async def heavy_compute():
    result = 0

    for i in range(100_000_000):
        result += i

    return result


async def main():
    await asyncio.gather(
        heavy_compute(),
        heavy_compute(),
    )


asyncio.run(main())
```

看起来好像两个任务被 `gather()` 了，

但实际上：

```text
heavy_compute A
一直占用 CPU
↓
没有 await
↓
不会让出 Event Loop
```

所以执行效果仍然接近：

```text
A ███████████████
                 B ███████████████
```

并不会获得真正的并行加速。

---

# 12. 为什么 `await` 很重要？

Event Loop 切换任务的重要时机通常就是：

```python
await
```

例如：

```python
async def task():
    print("A")

    await asyncio.sleep(2)

    print("B")
```

执行到：

```python
await asyncio.sleep(2)
```

相当于告诉 Event Loop：

```text
“我现在要等，
暂时不需要 CPU，
你可以去执行其他任务。”
```

于是 Event Loop 才能切换。

---

# 13. 如果没有 `await`

例如：

```python
async def task():
    for i in range(1_000_000_000):
        ...
```

虽然写了：

```python
async def
```

但没有真正让出控制权的位置。

所以其他协程很难被执行。

再次说明：

> `async def` 本身不会自动让代码更快。

---

# 14. 一个常见错误：async 中使用 `time.sleep()`

错误示例：

```python
import asyncio
import time


async def task(name):
    print(f"{name} start")

    time.sleep(2)

    print(f"{name} end")


async def main():
    await asyncio.gather(
        task("A"),
        task("B"),
    )


asyncio.run(main())
```

## 预期输出

大致：

```text
A start
A end
B start
B end
```

总耗时接近：

```text
4 秒
```

---

# 15. 为什么 `time.sleep()` 会破坏异步？

因为：

```python
time.sleep(2)
```

属于：

```text
Blocking
阻塞操作
```

它会直接阻塞当前线程。

而 Event Loop 也运行在这个线程里。

于是：

```text
Event Loop
↓
一起被堵住
```

所以无法切换到 Task B。

---

# 16. 正确写法：`asyncio.sleep()`

```python
import asyncio


async def task(name):
    print(f"{name} start")

    await asyncio.sleep(2)

    print(f"{name} end")


async def main():
    await asyncio.gather(
        task("A"),
        task("B"),
    )


asyncio.run(main())
```

## 预期输出

```text
A start
B start
A end
B end
```

总耗时：

```text
≈ 2 秒
```

---

# 17. 重要结论

```text
async 函数
+
Blocking 函数
=
仍然可能阻塞 Event Loop
```

所以不能因为函数写成：

```python
async def
```

就认为内部所有代码都是异步的。

---

# 18. 网络请求也是一样

同步 HTTP：

```python
import requests

response = requests.get(url)
```

`requests.get()` 通常是阻塞的。

即使写：

```python
async def search():
    response = requests.get(url)
```

也不会自动变成异步。

---

# 19. 真正的异步 HTTP

例如使用：

```python
httpx
```

```python
import httpx


async def search():
    async with httpx.AsyncClient() as client:
        response = await client.get(
            "https://example.com"
        )

        return response.text
```

关键：

```python
await client.get(...)
```

HTTP 请求等待期间：

```text
当前 Coroutine
↓
让出 Event Loop
↓
其他 Task 可以执行
```

---

# 20. 同步 HTTP vs 异步 HTTP

## 同步

```python
import requests

response = requests.get(url)
```

流程：

```text
发送请求
↓
当前线程等待
↓
收到结果
```

---

## 异步

```python
response = await client.get(url)
```

流程：

```text
发送请求
↓
当前协程等待
↓
Event Loop 执行其他任务
↓
响应返回
↓
恢复当前协程
```

---

# 21. 为什么 LLM Agent 特别适合 async？

Agent 中常见：

```text
LLM API
Search API
GitHub API
Database
Vector Database
MCP
Remote Tool
```

绝大多数都属于：

```text
I/O Bound
```

例如：

```text
Agent

├── search_web()
│      ↓
│   等网络
│
├── search_github()
│      ↓
│   等网络
│
└── call_llm()
       ↓
    等模型服务
```

这类任务很适合：

```python
await asyncio.gather(...)
```

---

# 22. 本地模型推理属于什么？

如果本地 GPU 上执行：

```python
output = model(input)
```

主要属于：

```text
GPU Compute
```

即计算密集型。

改成：

```python
async def inference():
    output = model(input)
```

并不会让 GPU 推理自动更快。

这和网络 API 的异步等待是两类问题。

---

# 23. CPU Bound 更适合什么？

CPU 密集型任务通常更适合：

```text
多进程 Process
```

或者：

```text
NumPy
PyTorch
C / C++
GPU
```

简单记忆：

```text
I/O Bound
↓
asyncio / Thread

CPU Bound
↓
Process / GPU
```

---

# 24. Thread 是什么？

线程可以理解为：

> 一个进程内部的执行单元。

例如：

```text
Python Process
│
├── Thread 1
├── Thread 2
└── Thread 3
```

多个线程也可以处理 I/O Bound。

因为：

```text
Thread 1 等待
↓
Thread 2 可以执行
```

---

# 25. asyncio vs Thread

两者都可以解决 I/O 并发，但机制不同。

## Thread

```text
多个线程
↓
操作系统负责调度
```

## asyncio

```text
通常一个线程
↓
一个 Event Loop
↓
多个 Coroutine
↓
协作式切换
```

---

# 26. 为什么 Coroutine 通常更轻量？

线程通常需要：

```text
独立执行栈
操作系统调度
上下文切换
```

Coroutine：

```text
由 Event Loop 管理
```

通常更轻量。

例如有：

```text
1000 个网络连接
```

通常：

```text
1000 个 Coroutine
```

会比：

```text
1000 个线程
```

更合理。

---

# 27. 协作式调度

Coroutine 的切换是：

```text
Cooperative Scheduling
协作式调度
```

线程更像：

```text
操作系统：
“你暂停一下，让另一个线程执行。”
```

Coroutine 更像：

```text
Coroutine A：
“我现在 await，
暂时把控制权还给 Event Loop。”
```

---

# 28. 总结表

| 模型 | 是否通常多线程 | 适合任务 | 调度者 |
|---|---:|---|---|
| 同步 | 否 | 简单顺序任务 | 程序自身 |
| asyncio | 否 | I/O Bound | Event Loop |
| Thread | 是 | I/O Bound | OS |
| Process | 是 | CPU Bound | OS |
| GPU | 大规模并行 | 深度学习计算 | GPU |

---

# 29. Agent 场景怎么选？

## 调用 LLM API

```text
I/O Bound
```

适合：

```python
async / await
```

---

## 调用搜索 API

```text
I/O Bound
```

适合：

```python
async / await
```

---

## 查询数据库

```text
I/O Bound
```

适合：

```python
async / await
```

前提：

> 数据库客户端本身支持异步。

---

## 训练 Transformer

```text
Compute Bound
```

不靠：

```python
asyncio
```

加速。

而是靠：

```text
GPU
CUDA
Distributed Training
```

---

# 30. 一个非常重要的判断方法

以后看到一个任务，先问：

> 它大部分时间是在“算”，还是在“等”？

如果是：

```text
等
```

优先想到：

```text
asyncio
```

如果是：

```text
算
```

优先想到：

```text
多进程
GPU
CUDA
并行计算
```

---

# 31. 当前完整知识链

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
```

而：

```text
Parallelism
      ↓
Process / CPU / GPU
```

是另一条线。

---

# 32. 最容易犯的三个错误

## 错误 1

认为：

```text
async = 多线程
```

错误。

更准确：

```text
asyncio
通常是：
单线程 Event Loop + 多 Coroutine
```

---

## 错误 2

认为：

```python
async def
```

会自动让代码变快。

错误。

必须存在：

```text
适合异步的等待操作
```

---

## 错误 3

在 async 函数中调用阻塞函数：

```python
async def foo():
    time.sleep(5)
```

会导致：

```text
Block Event Loop
```

---

# 33. 本节最核心的四句话

```text
并发
= 多个任务交替推进

并行
= 多个任务同一时刻真正执行

asyncio
= 主要解决 I/O 并发

asyncio
≠ CPU 并行加速
```

---

# 34. 下一节

下一部分进入真正的 AI 工程场景：

```text
httpx
↓
真实 HTTP Request
↓
单请求
↓
多个 API 并发请求
↓
超时处理
↓
异常处理
```

目标：

> 把前面学习的 `async / await` 从 `asyncio.sleep()` 模拟实验，真正迁移到 HTTP / API 调用中。
