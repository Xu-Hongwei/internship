# Week 1 · Day 1：第二阶段学习计划（含示例输出）

> 当前状态：Python 基础类型与基础语法已经完成一轮学习。接下来进入与 AI 工程、LLM API、Tool Calling 和 Agent 更相关的 Python 用法。

---

## 1. 第二阶段总体路线

```text
Python 基础类型 ✅
      ↓
list / dict 常用操作
      ↓
函数参数
      ↓
*args / **kwargs
      ↓
列表 / 字典推导式
      ↓
typing
      ↓
dataclass
      ↓
Pydantic
```

这一阶段的原则是：

> 不追求把 Python 语法全部学完，只掌握后续 Agent / LLM 工程中最常用、最实用的部分。

后续代码示例统一采用：

```text
知识点
↓
代码示例
↓
预期输出
↓
结果解释
```

---

# 2. `list` 常用操作

## 2.1 `append()`

作用：

> 向列表末尾添加一个元素。

### 示例

```python
papers = ["CLIP", "DINOv3"]

papers.append("BLIP")

print(papers)
```

### 输出

```text
['CLIP', 'DINOv3', 'BLIP']
```

### 解释

执行前：

```text
['CLIP', 'DINOv3']
```

执行：

```python
papers.append("BLIP")
```

执行后：

```text
['CLIP', 'DINOv3', 'BLIP']
```

`append()` 会直接修改原来的 list。

---

## 2.2 `append()` 的返回值

### 示例

```python
papers = ["CLIP"]

result = papers.append("DINOv3")

print(result)
print(papers)
```

### 输出

```text
None
['CLIP', 'DINOv3']
```

### 解释

`append()`：

```text
修改原列表
但本身返回 None
```

因此不要写：

```python
papers = papers.append("DINOv3")
```

否则 `papers` 会变成：

```python
None
```

---

## 2.3 `extend()`

作用：

> 一次向列表末尾添加多个元素。

### 示例

```python
papers = ["CLIP"]

papers.extend(["DINOv3", "BLIP"])

print(papers)
```

### 输出

```text
['CLIP', 'DINOv3', 'BLIP']
```

### `append()` 和 `extend()` 的区别

```python
papers = ["CLIP"]

papers.append(["DINOv3", "BLIP"])

print(papers)
```

输出：

```text
['CLIP', ['DINOv3', 'BLIP']]
```

因为：

```text
append()
→ 把整个对象作为一个元素添加
```

而：

```python
papers = ["CLIP"]

papers.extend(["DINOv3", "BLIP"])

print(papers)
```

输出：

```text
['CLIP', 'DINOv3', 'BLIP']
```

因为：

```text
extend()
→ 把另一个可迭代对象中的元素逐个加入
```

---

## 2.4 `pop()`

作用：

> 删除并返回指定位置的元素。

### 示例

```python
papers = ["CLIP", "DINOv3", "BLIP"]

result = papers.pop()

print(result)
print(papers)
```

### 输出

```text
BLIP
['CLIP', 'DINOv3']
```

默认：

```python
pop()
```

删除最后一个元素。

---

### 指定位置

```python
papers = ["CLIP", "DINOv3", "BLIP"]

result = papers.pop(0)

print(result)
print(papers)
```

输出：

```text
CLIP
['DINOv3', 'BLIP']
```

---

## 2.5 `in`

作用：

> 判断某个元素是否存在。

### 示例

```python
papers = ["CLIP", "DINOv3", "BLIP"]

print("CLIP" in papers)
print("SigLIP" in papers)
```

### 输出

```text
True
False
```

---

## 2.6 `enumerate()`

作用：

> 遍历 list 时，同时获得索引和值。

### 示例

```python
papers = ["CLIP", "DINOv3", "BLIP"]

for index, paper in enumerate(papers):
    print(index, paper)
```

### 输出

```text
0 CLIP
1 DINOv3
2 BLIP
```

如果希望从 `1` 开始：

```python
papers = ["CLIP", "DINOv3", "BLIP"]

for index, paper in enumerate(papers, start=1):
    print(index, paper)
```

输出：

```text
1 CLIP
2 DINOv3
3 BLIP
```

---

## 2.7 `zip()`

作用：

> 将多个可迭代对象按位置配对。

### 示例

```python
names = ["CLIP", "DINOv3", "BLIP"]
scores = [0.95, 0.92, 0.90]

for name, score in zip(names, scores):
    print(name, score)
```

### 输出

```text
CLIP 0.95
DINOv3 0.92
BLIP 0.9
```

可以理解成：

```text
CLIP   ↔ 0.95
DINOv3 ↔ 0.92
BLIP   ↔ 0.90
```

---

# 3. `dict` 常用操作

## 3.1 直接访问

```python
paper = {
    "title": "DINOv3",
    "score": 0.95,
}

print(paper["title"])
```

### 输出

```text
DINOv3
```

如果访问不存在的 key：

```python
print(paper["year"])
```

会产生：

```text
KeyError
```

---

## 3.2 `get()`

作用：

> 安全地获取某个 key 的值。

### 示例

```python
paper = {
    "title": "DINOv3",
    "score": 0.95,
}

print(paper.get("title"))
print(paper.get("year"))
```

### 输出

```text
DINOv3
None
```

如果 key 不存在，`get()` 默认返回：

```python
None
```

---

### 设置默认值

```python
paper = {
    "title": "DINOv3",
}

authors = paper.get("authors", [])

print(authors)
```

输出：

```text
[]
```

---

## 3.3 `items()`

作用：

> 同时遍历 key 和 value。

### 示例

```python
paper = {
    "title": "DINOv3",
    "score": 0.95,
}

for key, value in paper.items():
    print(key, value)
```

### 输出

```text
title DINOv3
score 0.95
```

---

## 3.4 `keys()`

```python
paper = {
    "title": "DINOv3",
    "score": 0.95,
}

print(list(paper.keys()))
```

### 输出

```text
['title', 'score']
```

---

## 3.5 `values()`

```python
paper = {
    "title": "DINOv3",
    "score": 0.95,
}

print(list(paper.values()))
```

### 输出

```text
['DINOv3', 0.95]
```

---

## 3.6 `dict` 在 Agent 中的用途

以后常见：

```python
tool_call = {
    "tool_name": "search",
    "arguments": {
        "query": "DINOv3",
        "top_k": 5,
    },
}
```

访问：

```python
print(tool_call["tool_name"])
print(tool_call["arguments"]["query"])
```

输出：

```text
search
DINOv3
```

常见应用场景：

```text
JSON
HTTP Response
Tool Arguments
Tool Result
Configuration
Agent State
```

---

# 4. 函数参数

## 4.1 位置参数

```python
def search(query, top_k):
    print(query)
    print(top_k)


search("DINOv3", 10)
```

### 输出

```text
DINOv3
10
```

这里：

```text
第 1 个参数
→ query

第 2 个参数
→ top_k
```

顺序很重要。

---

## 4.2 关键字参数

```python
def search(query, top_k):
    print(query)
    print(top_k)


search(
    top_k=10,
    query="DINOv3",
)
```

### 输出

```text
DINOv3
10
```

因为明确写出了参数名，所以顺序可以改变。

工程代码里通常更清晰。

---

## 4.3 默认参数

```python
def search(
    query,
    top_k=5,
):
    print(query)
    print(top_k)


search("DINOv3")
```

### 输出

```text
DINOv3
5
```

如果主动传入：

```python
search("DINOv3", 10)
```

输出：

```text
DINOv3
10
```

所以：

```text
top_k=5
→ 默认值

传入新值
→ 覆盖默认值
```

---

## 4.4 返回值

```python
def add(a, b):
    return a + b


result = add(3, 5)

print(result)
```

### 输出

```text
8
```

`return` 会把结果返回给调用者。

---

# 5. `*args`

## 5.1 基本用法

```python
def func(*args):
    print(args)


func(1, 2, 3)
```

### 输出

```text
(1, 2, 3)
```

因此：

```text
*args
→ 接收多个位置参数
→ 最终保存为 tuple
```

---

## 5.2 遍历 `args`

```python
def func(*args):
    for item in args:
        print(item)


func("CLIP", "DINOv3", "BLIP")
```

### 输出

```text
CLIP
DINOv3
BLIP
```

---

# 6. `**kwargs`

## 6.1 基本用法

```python
def func(**kwargs):
    print(kwargs)


func(
    query="DINOv3",
    top_k=5,
)
```

### 输出

```text
{'query': 'DINOv3', 'top_k': 5}
```

因此：

```text
**kwargs
→ 接收多个关键字参数
→ 最终保存为 dict
```

---

## 6.2 遍历 `kwargs`

```python
def func(**kwargs):
    for key, value in kwargs.items():
        print(key, value)


func(
    query="DINOv3",
    top_k=5,
)
```

### 输出

```text
query DINOv3
top_k 5
```

这与：

```text
Tool Arguments
API 参数
配置参数
模型参数
```

关系非常紧密。

---

# 7. 列表推导式

## 7.1 普通写法

```python
papers = [
    {"title": "CLIP"},
    {"title": "DINOv3"},
    {"title": "BLIP"},
]

results = []

for paper in papers:
    results.append(paper["title"])

print(results)
```

### 输出

```text
['CLIP', 'DINOv3', 'BLIP']
```

---

## 7.2 列表推导式写法

```python
papers = [
    {"title": "CLIP"},
    {"title": "DINOv3"},
    {"title": "BLIP"},
]

results = [
    paper["title"]
    for paper in papers
]

print(results)
```

### 输出

```text
['CLIP', 'DINOv3', 'BLIP']
```

本质上和前面的 `for` 循环逻辑一致。

---

## 7.3 带条件的列表推导式

```python
scores = [0.95, 0.60, 0.92, 0.50]

high_scores = [
    score
    for score in scores
    if score > 0.9
]

print(high_scores)
```

### 输出

```text
[0.95, 0.92]
```

---

# 8. 字典推导式

```python
names = ["CLIP", "DINOv3", "BLIP"]

lengths = {
    name: len(name)
    for name in names
}

print(lengths)
```

### 输出

```text
{'CLIP': 4, 'DINOv3': 6, 'BLIP': 4}
```

结构：

```text
key
→ name

value
→ len(name)
```

---

# 9. 正式进入 Day 1 核心：`typing`

完成前面的 Python 工程基础后，进入：

```text
typing
   ↓
dataclass
   ↓
Pydantic
```

---

## 9.1 基础 Type Hint

```python
def search(
    query: str,
    top_k: int = 5,
) -> list[str]:
    return [query] * top_k


result = search(
    query="DINOv3",
    top_k=3,
)

print(result)
```

### 输出

```text
['DINOv3', 'DINOv3', 'DINOv3']
```

函数签名表示：

```text
query
→ str

top_k
→ int
→ 默认 5

return
→ list[str]
```

---

## 9.2 Type Hint 不等于运行时强制检查

```python
def add(a: int, b: int) -> int:
    return a + b


result = add("A", "B")

print(result)
```

### 输出

```text
AB
```

说明：

```text
Type Hint
→ 告诉开发者“这里期望是什么类型”

但
→ Python 默认不会强制检查
```

---

## 9.3 `int | None`

```python
def search(
    query: str,
    year: int | None = None,
):
    print(query)
    print(year)


search("DINOv3")
```

### 输出

```text
DINOv3
None
```

调用：

```python
search("DINOv3", 2026)
```

输出：

```text
DINOv3
2026
```

表示：

```text
year
→ 可以是 int
→ 也可以是 None
```

---

# 10. `dataclass`

## 10.1 基础写法

```python
from dataclasses import dataclass


@dataclass
class SearchRequest:
    query: str
    top_k: int = 5
    year: int | None = None


request = SearchRequest(
    query="DINOv3",
    top_k=10,
    year=2026,
)

print(request)
```

### 输出

```text
SearchRequest(query='DINOv3', top_k=10, year=2026)
```

访问字段：

```python
print(request.query)
print(request.top_k)
print(request.year)
```

输出：

```text
DINOv3
10
2026
```

---

## 10.2 `dataclass` 做了什么

它会自动帮助生成：

```text
__init__()
__repr__()
__eq__()
```

所以不用自己写：

```python
class SearchRequest:
    def __init__(self, query, top_k, year):
        self.query = query
        self.top_k = top_k
        self.year = year
```

---

## 10.3 `dataclass` 不会严格验证类型

```python
from dataclasses import dataclass


@dataclass
class SearchRequest:
    query: str
    top_k: int


request = SearchRequest(
    query=123,
    top_k="hello",
)

print(request)
```

### 输出

```text
SearchRequest(query=123, top_k='hello')
```

通常不会因为类型不匹配而自动报错。

因此：

```text
dataclass
→ 适合描述 Python 数据对象

但
→ 不负责强大的运行时 Validation
```

---

# 11. Pydantic

## 11.1 基础模型

```python
from pydantic import BaseModel


class ChatRequest(BaseModel):
    query: str


request = ChatRequest(
    query="DINOv3"
)

print(request)
```

### 输出

```text
query='DINOv3'
```

---

## 11.2 `model_dump()`

```python
print(request.model_dump())
```

### 输出

```text
{'query': 'DINOv3'}
```

作用：

```text
Pydantic Model
↓
Python dict
```

---

## 11.3 `model_dump_json()`

```python
print(request.model_dump_json())
```

### 输出

```text
{"query":"DINOv3"}
```

作用：

```text
Pydantic Model
↓
JSON 字符串
```

---

## 11.4 使用 `Field`

```python
from pydantic import BaseModel, Field


class SearchRequest(BaseModel):
    query: str
    top_k: int = Field(
        default=5,
        ge=1,
        le=20,
    )


request = SearchRequest(
    query="DINOv3",
    top_k=10,
)

print(request)
```

### 输出

```text
query='DINOv3' top_k=10
```

这里：

```text
ge=1
→ greater than or equal
→ >= 1

le=20
→ less than or equal
→ <= 20
```

---

## 11.5 非法输入

```python
request = SearchRequest(
    query="DINOv3",
    top_k=100,
)
```

### 结果

不会正常创建对象，而是产生：

```text
ValidationError
```

原因：

```text
100 > 20
```

这就是 Pydantic 和普通 dataclass 的核心差异之一。

---

# 12. ToolCall 示例

```python
from typing import Any

from pydantic import BaseModel


class ToolCall(BaseModel):
    tool_name: str
    arguments: dict[str, Any]


tool_call = ToolCall(
    tool_name="search",
    arguments={
        "query": "DINOv3",
        "top_k": 5,
    },
)

print(tool_call)
```

### 输出

```text
tool_name='search' arguments={'query': 'DINOv3', 'top_k': 5}
```

转换成 dict：

```python
print(tool_call.model_dump())
```

输出：

```text
{
    'tool_name': 'search',
    'arguments': {
        'query': 'DINOv3',
        'top_k': 5
    }
}
```

---

# 13. 三者区别

```text
typing
→ 描述类型

dataclass
→ 描述 Python 数据对象

Pydantic
→ 描述数据 + 运行时验证 + 序列化
```

对比：

| 能力 | typing | dataclass | Pydantic |
|---|---|---|---|
| 类型说明 | ✅ | ✅ | ✅ |
| 创建结构化对象 | ❌ | ✅ | ✅ |
| 运行时验证 | ❌ | ❌ | ✅ |
| 转 dict | ❌ | 需额外处理 | ✅ |
| 转 JSON | ❌ | 需额外处理 | ✅ |
| API 输入验证 | ❌ | 不适合 | ✅ |
| Tool Schema | 辅助 | 少 | 很常用 |

---

# 14. Day 1 最终知识链

```text
Python 基础类型
      ↓
list / dict
      ↓
函数参数
      ↓
*args / **kwargs
      ↓
推导式
      ↓
typing
      ↓
dataclass
      ↓
Pydantic
      ↓
JSON Schema
      ↓
FastAPI
      ↓
Tool Calling
      ↓
Agent
```

---

# 15. Day 1 最终代码目标

最终需要能够自己写：

```python
from typing import Any

from pydantic import BaseModel


class ChatRequest(BaseModel):
    query: str


class ChatResponse(BaseModel):
    answer: str


class ToolCall(BaseModel):
    tool_name: str
    arguments: dict[str, Any]
```

并理解：

```text
ChatRequest
→ API / Agent 输入

ChatResponse
→ API 输出

ToolCall
→ Agent 调用工具时的数据结构
```

---

# 16. 推荐继续学习顺序

```text
1. list 常用操作

2. dict 常用操作

3. 函数参数

4. *args / **kwargs

5. 列表 / 字典推导式

6. typing

7. dataclass

8. Pydantic

9. ToolCall 小练习
```

今天的最终重点仍然是：

```text
typing
dataclass
Pydantic
```

前面的 Python 内容只作为必要铺垫，不做过度扩展。
