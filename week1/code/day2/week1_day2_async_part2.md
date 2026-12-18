# Week 1 · Day 2：async / await 与 Python 异步编程（第二部分）

> 本节目标：理解如何真正并发执行多个异步任务，掌握 `asyncio.create_task()`、`asyncio.gather()`，并区分“顺序异步”和“并发异步”。

---

# 1. 本节核心问题

上一节已经学习：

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

但只有一个任务时，并不会体现并发。

这一节重点解决：

```text
如何同时创建多个异步任务？

如何统一等待多个任务完成？

为什么有些任务必须顺序执行？
```

重点工具：

```python
asyncio.create_task()
asyncio.gather()
```

---

# 2. 一个“看似异步，其实仍然串行”的例子

```python
import asyncio
import time


async def task(name, seconds):
    print(f"{name} 开始")
    await asyncio.sleep(seconds)
    print(f"{name} 结束")


async def main():
    start = time.time()

    await task("Task A", 2)
    await task("Task B", 2)
    await task("Task C", 2)

    print(f"总耗时：{time.time() - start:.2f} 秒")


asyncio.run(main())
```

## 预期输出

```text
Task A 开始
Task A 结束
Task B 开始
Task B 结束
Task C 开始
Task C 结束
总耗时：6.00 秒
```

为什么？

因为代码：

```python
await task("Task A", 2)
await task("Task B", 2)
await task("Task C", 2)
```

执行逻辑是：

```text
先等待 A 完成
      ↓
再开始 B
      ↓
再等待 B 完成
      ↓
再开始 C
```

所以仍然是串行。

---

# 3. 为什么 `async` 不等于自动并发？

关键在于：

```python
await task("Task A", 2)
```

当前 `main()` 会等待 A 完成之后，才继续执行下一行。

虽然 A 内部：

```python
await asyncio.sleep(2)
```

会把控制权交还给 Event Loop，

但此时：

```text
Task B
Task C
```

还没有被创建。

所以 Event Loop 没有其他任务可以切换。

因此：

> `async` 只是让函数具备异步能力，不代表代码天然并发。

---

# 4. `asyncio.create_task()`

要让多个任务真正同时进入 Event Loop，需要：

```python
asyncio.create_task()
```

示例：

```python
import asyncio
import time


async def task(name, seconds):
    print(f"{name} 开始")
    await asyncio.sleep(seconds)
    print(f"{name} 结束")


async def main():
    start = time.time()

    task_a = asyncio.create_task(task("Task A", 2))
    task_b = asyncio.create_task(task("Task B", 2))
    task_c = asyncio.create_task(task("Task C", 2))

    await task_a
    await task_b
    await task_c

    print(f"总耗时：{time.time() - start:.2f} 秒")


asyncio.run(main())
```

## 预期输出

```text
Task A 开始
Task B 开始
Task C 开始
Task A 结束
Task B 结束
Task C 结束
总耗时：2.00 秒
```

实际时间可能略高于 2 秒，例如：

```text
2.01 秒
2.02 秒
```

这是正常调度开销。

---

# 5. 为什么这次只需要约 2 秒？

因为三个 Task 都已经交给 Event Loop：

```text
Event Loop
   │
   ├── Task A
   ├── Task B
   └── Task C
```

执行过程：

```text
Task A
↓
开始
↓
await sleep(2)
↓
挂起

Task B
↓
开始
↓
await sleep(2)
↓
挂起

Task C
↓
开始
↓
await sleep(2)
↓
挂起
```

三个等待时间发生重叠：

```text
Task A ██████████
Task B ██████████
Task C ██████████

时间：
0           2
```

所以总耗时接近：

```text
max(2, 2, 2)
= 2 秒
```

而不是：

```text
2 + 2 + 2
= 6 秒
```

---

# 6. Coroutine 和 Task 的区别

假设：

```python
async def task():
    ...
```

调用：

```python
coro = task()
```

此时得到：

```text
Coroutine Object
```

只是一个协程对象。

还没有被正式调度。

而：

```python
t = asyncio.create_task(task())
```

会：

```text
Coroutine
    ↓
包装成 Task
    ↓
交给 Event Loop
    ↓
等待调度执行
```

因此：

```text
Coroutine
= 可以运行的异步代码对象

Task
= 已经交给 Event Loop 管理的异步任务
```

完整关系：

```text
async def
   ↓
Coroutine Function
   ↓
调用
   ↓
Coroutine Object
   ↓
create_task()
   ↓
Task
   ↓
Event Loop
```

---

# 7. 为什么 `create_task()` 后还要 `await`？

例如：

```python
task_a = asyncio.create_task(search())
```

这里只是：

```text
把任务交给 Event Loop
```

如果你还想：

```text
知道任务什么时候结束
获取任务的 return 结果
```

就需要：

```python
result = await task_a
```

所以：

```text
create_task()
→ 启动 / 调度任务

await task
→ 等待 Task 完成并获取结果
```

---

# 8. Task 也可以返回结果

```python
import asyncio


async def search(name):
    await asyncio.sleep(1)
    return f"{name} result"


async def main():
    task_a = asyncio.create_task(
        search("Google")
    )

    result = await task_a

    print(result)


asyncio.run(main())
```

## 输出

```text
Google result
```

所以：

```python
await task_a
```

不仅是等待，还可以拿到：

```python
return ...
```

的结果。

---

# 9. 多个 Task 获取结果

```python
import asyncio


async def search(name):
    await asyncio.sleep(1)
    return f"{name} result"


async def main():
    task_a = asyncio.create_task(search("Google"))
    task_b = asyncio.create_task(search("GitHub"))
    task_c = asyncio.create_task(search("Arxiv"))

    result_a = await task_a
    result_b = await task_b
    result_c = await task_c

    print(result_a)
    print(result_b)
    print(result_c)


asyncio.run(main())
```

## 输出

```text
Google result
GitHub result
Arxiv result
```

总耗时大约：

```text
1 秒
```

因为三个任务已经提前并发启动。

---

# 10. `asyncio.gather()`

如果任务很多：

```python
task_a = asyncio.create_task(...)
task_b = asyncio.create_task(...)
task_c = asyncio.create_task(...)

result_a = await task_a
result_b = await task_b
result_c = await task_c
```

代码会比较繁琐。

所以可以使用：

```python
asyncio.gather()
```

它的作用：

> 并发运行多个协程 / Task，并统一等待它们全部完成。

---

# 11. 第一个 `gather()` 示例

```python
import asyncio
import time


async def task(name, seconds):
    print(f"{name} 开始")

    await asyncio.sleep(seconds)

    print(f"{name} 结束")

    return f"{name} result"


async def main():
    start = time.time()

    results = await asyncio.gather(
        task("Task A", 2),
        task("Task B", 2),
        task("Task C", 2),
    )

    print(results)

    print(f"总耗时：{time.time() - start:.2f} 秒")


asyncio.run(main())
```

## 预期输出

```text
Task A 开始
Task B 开始
Task C 开始

Task A 结束
Task B 结束
Task C 结束

['Task A result', 'Task B result', 'Task C result']

总耗时：2.00 秒
```

---

# 12. `gather()` 做了什么？

这段代码：

```python
results = await asyncio.gather(
    task("Task A", 2),
    task("Task B", 2),
    task("Task C", 2),
)
```

可以理解成：

```text
多个 Coroutine
      ↓
统一调度
      ↓
并发运行
      ↓
等待全部结束
      ↓
收集 return
      ↓
返回结果列表
```

---

# 13. `gather()` 返回结果的顺序

例如：

```python
import asyncio


async def task(name, seconds):
    await asyncio.sleep(seconds)
    return name


async def main():
    results = await asyncio.gather(
        task("A", 3),
        task("B", 1),
        task("C", 2),
    )

    print(results)


asyncio.run(main())
```

任务实际完成顺序：

```text
B
C
A
```

因为：

```text
B → 1 秒
C → 2 秒
A → 3 秒
```

但最终输出：

```text
['A', 'B', 'C']
```

原因：

> `gather()` 的结果顺序按照传入顺序，而不是完成顺序。

即：

```text
输入：

A
B
C

↓

输出：

result_A
result_B
result_C
```

---

# 14. 串行 vs 并发

## 串行版本

```python
import asyncio
import time


async def request(name, seconds):
    await asyncio.sleep(seconds)
    return name


async def main():
    start = time.time()

    a = await request("A", 2)
    b = await request("B", 3)
    c = await request("C", 1)

    print(a, b, c)
    print(f"{time.time() - start:.2f}")


asyncio.run(main())
```

## 输出

```text
A B C
6.00
```

因为：

```text
2 + 3 + 1
= 6 秒
```

---

## 并发版本

```python
import asyncio
import time


async def request(name, seconds):
    await asyncio.sleep(seconds)
    return name


async def main():
    start = time.time()

    results = await asyncio.gather(
        request("A", 2),
        request("B", 3),
        request("C", 1),
    )

    print(results)
    print(f"{time.time() - start:.2f}")


asyncio.run(main())
```

## 输出

```text
['A', 'B', 'C']
3.00
```

因为：

```text
max(2, 3, 1)
= 3 秒
```

---

# 15. `create_task()` 和 `gather()` 的区别

## `create_task()`

作用：

> 单独创建并调度一个 Task。

```python
task = asyncio.create_task(
    search()
)
```

后面可以：

```python
result = await task
```

适合：

```text
希望提前启动任务
希望保留 Task 对象
希望单独管理任务状态
```

---

## `gather()`

作用：

> 一次并发运行一批协程 / Task，并统一收集结果。

```python
results = await asyncio.gather(
    search_google(),
    search_github(),
    search_arxiv(),
)
```

适合：

```text
多个任务互相独立
需要等待所有任务
需要统一获取结果
```

---

# 16. `create_task()` 和 `gather()` 可以一起用

```python
task_a = asyncio.create_task(search_google())
task_b = asyncio.create_task(search_github())

results = await asyncio.gather(
    task_a,
    task_b,
)
```

执行逻辑：

```text
create_task()
↓
提前创建 Task

gather()
↓
统一等待 Task 完成
```

对于简单场景：

```python
results = await asyncio.gather(
    search_google(),
    search_github(),
)
```

通常已经足够。

---

# 17. Agent 多 Tool 场景

```python
import asyncio


async def search_paper():
    print("开始搜索论文")
    await asyncio.sleep(2)
    return "Paper Results"


async def search_github():
    print("开始搜索 GitHub")
    await asyncio.sleep(3)
    return "GitHub Results"


async def query_database():
    print("开始查询数据库")
    await asyncio.sleep(1)
    return "Database Results"


async def agent():
    results = await asyncio.gather(
        search_paper(),
        search_github(),
        query_database(),
    )

    print(results)


asyncio.run(agent())
```

## 输出大致是

```text
开始搜索论文
开始搜索 GitHub
开始查询数据库

['Paper Results', 'GitHub Results', 'Database Results']
```

总耗时约：

```text
3 秒
```

而不是：

```text
2 + 3 + 1 = 6 秒
```

---

# 18. Agent 中的并发结构

```text
User Query
    ↓
Agent 判断需要多个工具
    ↓
┌──────────────┬──────────────┬──────────────┐
↓              ↓              ↓
Paper Search   GitHub Search  Web Search
2s             3s             2s
└──────────────┴──────────────┴──────────────┘
                    ↓
             gather results
                    ↓
                   LLM
                    ↓
                Final Answer
```

对应：

```python
results = await asyncio.gather(
    paper_search(),
    github_search(),
    web_search(),
)
```

---

# 19. 不是所有任务都适合并发

假设存在依赖关系：

```text
搜索论文
   ↓
得到 paper_id
   ↓
下载 PDF
   ↓
解析 PDF
   ↓
总结
```

关系：

```text
A → B → C → D
```

这时候不能简单：

```python
await asyncio.gather(
    search_paper(),
    download_pdf(...),
    parse_pdf(...),
)
```

因为：

```text
download_pdf
需要 search_paper 的结果

parse_pdf
需要 download_pdf 的结果
```

---

# 20. 有依赖关系时，还需要 `await` 吗？

需要。

这一点非常重要：

> `await` 的作用不是“让任务并发”，而是“等待异步操作完成并获取结果”。

例如：

```python
paper = await search_paper()
pdf = await download_pdf(paper)
text = await parse_pdf(pdf)
result = await summarize(text)
```

执行关系：

```text
await search_paper()
      ↓
拿到 paper
      ↓
await download_pdf(paper)
      ↓
拿到 pdf
      ↓
await parse_pdf(pdf)
      ↓
拿到 text
      ↓
await summarize(text)
```

这叫：

```text
顺序异步
```

---

# 21. 为什么顺序执行还需要 `await`？

假设：

```python
async def search_paper():
    return "paper_001"
```

如果直接：

```python
paper = search_paper()

print(paper)
```

输出类似：

```text
<coroutine object search_paper at 0x...>
```

而不是：

```text
paper_001
```

因为：

```python
search_paper()
```

只是创建 Coroutine。

真正要拿到结果，需要：

```python
paper = await search_paper()
```

此时：

```text
search_paper()
   ↓
执行
   ↓
等待完成
   ↓
return "paper_001"
   ↓
paper = "paper_001"
```

---

# 22. `await` 的准确含义

可以把：

```python
paper = await search_paper()
```

理解成：

> 执行这个异步操作，当前协程暂时等待它完成；完成之后，把返回值赋给 `paper`。

所以：

```text
await
= 等待异步结果
+ 获取 return 值
```

而不是：

```text
await
= 并发
```

---

# 23. 连续 `await` vs `gather()`

## 连续 `await`

```python
a = await task_a()
b = await task_b()
c = await task_c()
```

通常表示：

```text
A
↓
完成
↓
B
↓
完成
↓
C
```

即：

```text
顺序异步
```

---

## `gather()`

```python
a, b, c = await asyncio.gather(
    task_a(),
    task_b(),
    task_c(),
)
```

通常表示：

```text
A ───────┐
B ───────┼─ 并发
C ───────┘
```

即：

```text
并发异步
```

---

# 24. 核心区别

```text
await
≠ 串行

await
≠ 并发
```

更准确：

```text
await
= 等待一个异步结果
```

而：

```text
连续 await
→ 通常形成顺序执行

create_task / gather
→ 可以形成并发执行
```

---

# 25. 普通同步函数不需要 `await`

例如：

```python
def parse_text(text):
    return text.upper()
```

调用：

```python
result = parse_text("hello")

print(result)
```

输出：

```text
HELLO
```

因为它不是：

```python
async def
```

所以不需要：

```python
await
```

---

# 26. 同步与异步函数混合

真实项目里很常见：

```python
paper = await search_paper()      # 异步 API
pdf = await download_pdf(paper)   # 异步网络下载
text = parse_pdf(pdf)             # 普通同步函数
result = await summarize(text)    # 异步 LLM API
```

规则：

```text
async function
→ 通常 await

普通 function
→ 直接调用
```

---

# 27. 什么任务适合 `gather()`？

任务之间没有依赖：

```text
Task A 不依赖 Task B
Task B 不依赖 Task C
Task C 不依赖 Task A
```

例如：

```text
Search Google
Search GitHub
Search Arxiv
```

这种：

```text
✅ 适合并发
```

---

# 28. 什么任务必须顺序执行？

例如：

```text
搜索论文
   ↓
得到论文 ID
   ↓
下载 PDF
   ↓
解析 PDF
   ↓
总结
```

这是：

```text
A → B → C → D
```

所以应该：

```python
paper = await search_paper()
pdf = await download_pdf(paper)
text = await parse_pdf(pdf)
result = await summarize(text)
```

---

# 29. Agent 中更真实的执行结构

真正 Agent 通常不是：

```text
所有 Tool 全部 gather()
```

而是：

```text
Planner
   ↓
分析依赖关系
   ↓

第一批独立任务：

A   B   C
└───┼───┘
    ↓

等待完成

    ↓

第二批依赖结果：

D   E
└───┘

    ↓

Final Answer
```

这种结构以后会进入：

```text
Agent Workflow
DAG
LangGraph
Planner
Tool Scheduler
```

---

# 30. 本节必须掌握的 9 个问题

你应该能够解释：

```text
1. 为什么 async 不等于自动并发？

2. 为什么连续 await 仍然可能是串行？

3. create_task() 做了什么？

4. Coroutine 和 Task 有什么区别？

5. gather() 做了什么？

6. gather() 为什么可以减少 I/O 等待时间？

7. gather() 的返回结果顺序是什么？

8. 什么任务适合并发？

9. 什么任务必须顺序执行？
```

---

# 31. 最核心知识图

```text
async def
   ↓
Coroutine
   ↓
create_task()
   ↓
Task
   ↓
Event Loop
   ↓
┌────────┬────────┬────────┐
↓        ↓        ↓
Task A   Task B   Task C
│        │        │
await    await    await
│        │        │
└────────┼────────┘
         ↓
       gather
         ↓
      results
```

其中：

```text
await
→ 等待异步结果，并在等待期间让出控制权

create_task
→ 把 Coroutine 交给 Event Loop 调度

gather
→ 并发运行多个协程 / Task，并统一获取结果
```

---

# 32. 一句话总结

```text
async
→ 声明异步函数

await
→ 等异步结果

连续 await
→ 顺序异步

create_task / gather
→ 并发异步
```

下一节建议继续：

```text
并发 vs 并行
        ↓
asyncio 是否等于多线程？
        ↓
为什么 CPU Bound 不适合 asyncio？
        ↓
真实 HTTP API 异步调用
```
