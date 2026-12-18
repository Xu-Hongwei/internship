# Week 1 · Day 2：async / await 与 Python 异步编程（第一部分）

> 本节目标：理解 Python 异步编程的核心概念，包括同步 / 异步、Blocking、I/O Bound、`async def`、Coroutine、`asyncio.run()`、Event Loop 和 `await`。

---

# 1. 今天的学习路线

```text
1. 同步 vs 异步
        ↓
2. async def
        ↓
3. Coroutine 协程
        ↓
4. await
        ↓
5. Event Loop
        ↓
6. asyncio.run()
        ↓
7. asyncio.create_task()
        ↓
8. asyncio.gather()
        ↓
9. 并发 vs 并行
        ↓
10. Agent 多 Tool 并发实验
```

当前这一部分先完成：

```text
同步 vs 异步
async def
Coroutine
await
Event Loop
asyncio.run()
```

---

# 2. 为什么 Agent 特别需要异步？

未来一个 Agent 可能同时执行：

```text
Agent
 │
 ├── Search API
 ├── GitHub API
 ├── Database
 └── LLM API
```

假设耗时分别为：

```text
Search API     2 秒
GitHub API     3 秒
Database       1 秒
LLM API        4 秒
```

如果串行执行，总耗时大约：

```text
2 + 3 + 1 + 4 = 10 秒
```

如果这些任务能够并发等待，理论上总耗时更接近：

```text
max(2, 3, 1, 4) = 4 秒
```

核心原因：

> 这些任务的大量时间不是 CPU 在计算，而是在等待网络、数据库或远程服务返回结果。

---

# 3. 什么是同步？

```python
import time

def task(name, seconds):
    print(f"{name} 开始")
    time.sleep(seconds)
    print(f"{name} 结束")

task("Task A", 2)
task("Task B", 2)
```

## 预期输出

```text
Task A 开始
（等待约 2 秒）
Task A 结束
Task B 开始
（等待约 2 秒）
Task B 结束
```

总耗时大约：

```text
4 秒
```

同步执行的特点：

> 前一个任务没有结束，后一个任务不会开始。

---

# 4. Blocking

执行：

```python
time.sleep(2)
```

并不是 CPU 连续计算 2 秒，而是当前线程被阻塞。

```text
当前线程
   ↓
被阻塞
   ↓
不能继续执行其他 Python 代码
```

这种行为叫：

```text
Blocking
阻塞
```

---

# 5. I/O Bound

常见 AI 工程 I/O：

```text
调用 LLM API
调用搜索 API
访问 GitHub
访问数据库
读取网络资源
调用 MCP Server
```

它们通常包含大量等待，因此称为：

```text
I/O Bound
I/O 密集型任务
```

其中：

```text
I/O = Input / Output
```

---

# 6. CPU Bound 和 I/O Bound

| 类型 | 主要耗时 | 典型任务 |
|---|---|---|
| CPU Bound | 计算 | 模型训练、矩阵计算 |
| I/O Bound | 等待 | HTTP、数据库、LLM API |

`asyncio` 最适合处理：

```text
I/O Bound
```

---

# 7. 异步的核心思想

同步：

```text
Task A
│
├── 工作
├── 等待
└── 完成
        ↓
Task B
```

异步：

```text
Task A
│
├── 工作
└── 等待 ──────────────┐
                       │
此时切换到 Task B      │
                       │
Task B                 │
├── 工作               │
└── 等待 ────────┐     │
                 ↓     ↓
             谁准备好就继续
```

核心：

> 一个任务在等待时，程序可以切换去处理其他任务。

---

# 8. `async def`

普通函数：

```python
def hello():
    print("hello")
```

异步函数：

```python
async def hello():
    print("hello")
```

---

# 9. 普通函数调用

```python
def hello():
    print("hello")

result = hello()
print(result)
```

## 输出

```text
hello
None
```

因为函数立即执行，而且没有 `return`，所以返回 `None`。

---

# 10. 调用 `async def`

```python
async def hello():
    print("hello")

result = hello()
print(result)
```

## 输出大致类似

```text
<coroutine object hello at 0x...>
```

程序结束时还可能出现：

```text
RuntimeWarning: coroutine 'hello' was never awaited
```

原因：

```python
hello()
```

此时没有真正执行函数体，而是创建了：

```text
Coroutine Object
协程对象
```

---

# 11. Coroutine

```python
async def hello():
    print("hello")
```

这里：

```text
hello
```

是：

```text
Coroutine Function
协程函数
```

调用：

```python
hello()
```

得到：

```text
Coroutine Object
协程对象
```

关系：

```text
async def hello()
        ↓
定义协程函数

hello()
        ↓
创建协程对象
```

可以暂时理解为：

> 一个未来可以被异步调度执行的任务对象。

---

# 12. `asyncio.run()`

```python
import asyncio

async def hello():
    print("hello")

asyncio.run(hello())
```

## 输出

```text
hello
```

执行关系：

```text
hello()
   ↓
Coroutine Object
   ↓
asyncio.run(...)
   ↓
Event Loop
   ↓
真正执行
```

---

# 13. Event Loop

`Event Loop` 可以暂时理解为：

> 异步任务调度器。

它持续判断：

```text
有没有任务可以运行？
        ↓
运行任务
        ↓
任务遇到等待了吗？
        ↓
是
        ↓
暂时挂起它
        ↓
执行其他任务
        ↓
等待完成了吗？
        ↓
恢复之前的任务
```

结构：

```text
           Event Loop
               │
       ┌───────┼───────┐
       ↓       ↓       ↓
     Task A  Task B  Task C
```

---

# 14. `await`

```python
import asyncio

async def task():
    print("开始")

    await asyncio.sleep(2)

    print("结束")

asyncio.run(task())
```

## 输出

```text
开始
（等待约 2 秒）
结束
```

---

# 15. `time.sleep()` vs `asyncio.sleep()`

同步：

```python
time.sleep(2)
```

含义：

```text
我要等 2 秒
并且当前线程也不要做其他事情
```

异步：

```python
await asyncio.sleep(2)
```

含义：

```text
我要等 2 秒
但当前协程暂时不需要 CPU
Event Loop 可以先执行其他任务
```

---

# 16. `await` 更准确的理解

不要只把：

```python
await something()
```

理解成“停在这里等”。

更准确的理解是：

> 当前协程暂时让出控制权，等异步操作完成之后，再回来继续执行。

流程：

```text
Task A
 ↓
执行
 ↓
await
 ↓
当前任务需要等待
 ↓
控制权交回 Event Loop
 ↓
Event Loop 调度其他任务
 ↓
A 等待完成
 ↓
Event Loop 恢复 A
```

---

# 17. 完整示例

```python
import asyncio

async def download():
    print("开始下载")

    await asyncio.sleep(2)

    print("下载完成")

asyncio.run(download())
```

## 输出

```text
开始下载
（等待约 2 秒）
下载完成
```

内部逻辑：

```text
download()
   ↓
开始下载
   ↓
await asyncio.sleep(2)
   ↓
暂时挂起 download
   ↓
控制权返回 Event Loop
   ↓
等待结束
   ↓
恢复 download
   ↓
下载完成
```

---

# 18. 为什么现在还没有加速？

因为当前只有一个任务：

```python
asyncio.run(download())
```

当它遇到：

```python
await asyncio.sleep(2)
```

Event Loop 会发现没有其他任务可执行。

因此：

> 使用 `async` 并不等于自动并发。

真正的并发需要：

```text
多个异步任务
+
Event Loop 调度
```

---

# 19. 当前知识链

```text
async def
   ↓
Coroutine
   ↓
asyncio.run()
   ↓
Event Loop
   ↓
await
```

下一步要解决：

```text
如何同时创建多个异步任务？
```

也就是：

```python
asyncio.create_task()
```

以及：

```python
asyncio.gather()
```

---

# 20. 当前必须记住的 5 句话

```text
1. async def
   用来定义协程函数。

2. 调用 async 函数
   得到 Coroutine Object，
   不代表已经执行。

3. asyncio.run()
   启动事件循环并执行协程。

4. await
   当前协程等待时主动让出控制权。

5. asyncio
   主要适合 I/O Bound 的并发任务。
```

---

# 21. 最核心流程

```text
async def
   ↓
Coroutine
   ↓
Event Loop
   ↓
执行
   ↓
遇到 await
   ↓
暂时挂起
   ↓
执行其他任务
   ↓
等待完成
   ↓
恢复执行
```

---

# 22. 与 Agent 的关系

Agent 常见任务：

```text
Search API
GitHub API
Database
LLM API
MCP Tool
```

这些大量属于：

```text
I/O Bound
```

所以异步编程可以让 Agent：

```text
一个 Tool 等待网络时
        ↓
同时处理其他 Tool
        ↓
减少整体等待时间
```

这也是后续：

```text
Tool Calling
Multi-Tool Execution
MCP
Agent Workflow
```

的重要工程基础。

---

# 23. 下一节

下一部分进入：

```text
asyncio.create_task()
        ↓
asyncio.gather()
        ↓
多个协程并发执行
        ↓
串行 vs 并发耗时对比
```

这一节学完后，才能真正理解：

> Python 如何让多个 I/O 任务在等待阶段交错执行。
