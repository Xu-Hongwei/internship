# Week 1 · Day 1：Python 常见类型与基础知识

> 目标：先掌握后续 `typing`、`dataclass`、Pydantic、FastAPI、Tool Calling 和 Agent 状态管理中最常用的 Python 类型与基础概念。

---

## 1. Python 常见基础类型

Python 中最常见的基础类型：

```python
int
float
str
bool
None
```

---

## 2. `int`：整数

```python
age = 22
top_k = 5
epoch = 10
```

查看类型：

```python
print(type(top_k))
# <class 'int'>
```

常见运算：

```python
a = 10
b = 3

print(a + b)   # 13
print(a - b)   # 7
print(a * b)   # 30
print(a / b)   # 3.333...
print(a // b)  # 3
print(a % b)   # 1
print(a ** b)  # 1000
```

注意：

```python
10 / 2
```

结果是：

```python
5.0
```

`/` 会返回浮点数。

---

## 3. `float`：浮点数

```python
score = 0.95
learning_rate = 1e-5
temperature = 0.7
```

在 LLM / Agent 场景里常用于：

```text
temperature
score
probability
learning rate
threshold
```

浮点数存在精度问题：

```python
print(0.1 + 0.2)
# 0.30000000000000004
```

因此比较浮点数时，可以使用：

```python
import math

a = 0.1 + 0.2
b = 0.3

print(math.isclose(a, b))
```

---

## 4. `str`：字符串

字符串是 LLM / Agent 项目里最常见的数据类型之一。

例如：

```python
query = "DINOv3 image-text retrieval"
prompt = "Please summarize this paper."
tool_name = "search"
```

常见操作：

```python
query.lower()
query.upper()
query.strip()
query.split()
```

例如：

```python
text = "  hello world  "

print(text.strip())
# hello world
```

---

## 5. f-string

推荐使用 f-string 拼接字符串：

```python
name = "DINOv3"
year = 2026

text = f"Search {name} papers published in {year}"
print(text)
```

相比：

```python
text = "Search " + name + " papers published in " + str(year)
```

f-string 更简洁，也更适合日志和工程代码。

---

## 6. `bool`：布尔值

Python 中布尔值只有：

```python
True
False
```

例如：

```python
enable_search = True
use_cache = False
```

条件判断：

```python
if enable_search:
    print("开始搜索")
```

比较操作也会返回 `bool`：

```python
top_k = 10

print(top_k > 5)
# True
```

常见比较符：

```text
==
!=
>
<
>=
<=
```

---

## 7. `None`

`None` 表示：

```text
没有值
暂未指定
空状态
```

例如：

```python
year = None
```

在搜索任务中：

```text
year = 2026
→ 只搜索 2026 年

year = None
→ 不限制年份
```

推荐判断方式：

```python
if year is None:
    ...
```

而不是：

```python
if year == None:
    ...
```

---

## 8. `==` 和 `is`

### `==`

判断两个对象的值是否相等：

```python
a = [1, 2]
b = [1, 2]

print(a == b)
# True
```

### `is`

判断两个变量是否指向同一个对象：

```python
print(a is b)
# False
```

最常用规则：

```python
x is None
```

普通值比较通常使用：

```python
x == y
```

---

# 9. Python 常见容器类型

常用容器：

```python
list
tuple
dict
set
```

---

## 10. `list`：列表

```python
papers = [
    "CLIP",
    "SigLIP",
    "FLAIR",
]
```

特点：

```text
有顺序
可以修改
允许重复
```

访问：

```python
print(papers[0])
# CLIP
```

注意 Python 索引从 `0` 开始。

### 常用操作

添加：

```python
papers.append("BLIP")
```

长度：

```python
print(len(papers))
```

遍历：

```python
for paper in papers:
    print(paper)
```

---

## 11. List 切片

```python
numbers = [0, 1, 2, 3, 4, 5]

print(numbers[1:4])
# [1, 2, 3]
```

Python 切片通常是：

```text
左闭右开
[start:end)
```

即：

```python
numbers[1:4]
```

包含索引 `1`，但不包含索引 `4`。

---

## 12. `tuple`：元组

```python
image_size = (224, 224)
```

特点：

```text
有顺序
允许重复
通常不可修改
```

例如：

```python
image_size[0] = 512
```

会报错。

因此可以简单理解为：

```text
list
→ 可变序列

tuple
→ 不可变序列
```

固定尺寸、固定结构经常使用 tuple。

---

## 13. `dict`：字典

Agent / API / JSON 中非常重要。

```python
paper = {
    "title": "DINOv3",
    "year": 2026,
    "score": 0.95,
}
```

本质：

```text
key → value
```

访问：

```python
print(paper["title"])
```

新增：

```python
paper["source"] = "arxiv"
```

修改：

```python
paper["score"] = 0.98
```

---

## 14. `dict.get()`

直接访问：

```python
paper["authors"]
```

如果 key 不存在，会产生：

```text
KeyError
```

更安全的方式：

```python
paper.get("authors")
```

不存在时返回：

```python
None
```

也可以提供默认值：

```python
authors = paper.get("authors", [])
```

---

## 15. 为什么 Agent 中大量使用 `dict`

JSON 和 Python `dict` 非常接近。

例如 Tool Call：

```json
{
  "tool_name": "search",
  "arguments": {
    "query": "DINOv3",
    "top_k": 5
  }
}
```

在 Python 中很像：

```python
tool_call = {
    "tool_name": "search",
    "arguments": {
        "query": "DINOv3",
        "top_k": 5,
    },
}
```

因此后续：

```text
HTTP
JSON
FastAPI
Pydantic
Tool Calling
Agent
```

都会大量使用 `dict`。

---

## 16. `set`：集合

```python
tools = {
    "search",
    "calculator",
    "search",
}
```

最终只有：

```python
{
    "search",
    "calculator",
}
```

因为 set 不允许重复元素。

适合：

```text
去重
成员判断
集合运算
```

例如：

```python
if "search" in tools:
    print("支持搜索")
```

---

## 17. 四种容器对比

| 类型 | 有序 | 可修改 | 是否允许重复 | 典型用途 |
|---|---|---|---|---|
| `list` | 是 | 是 | 是 | 一组结果 |
| `tuple` | 是 | 否 | 是 | 固定结构 |
| `dict` | 是 | 是 | key 不重复 | JSON / 配置 / 参数 |
| `set` | 不强调 | 是 | 否 | 去重 |

当前最重要的是：

```text
list
dict
```

---

# 18. 嵌套数据结构

真实 AI 工程数据通常是嵌套的。

例如：

```python
results = [
    {
        "title": "Paper A",
        "score": 0.95,
    },
    {
        "title": "Paper B",
        "score": 0.91,
    },
]
```

结构：

```text
list
 │
 ├── dict
 │    ├── title
 │    └── score
 │
 └── dict
      ├── title
      └── score
```

这种数据结构后续可以进一步使用：

```text
TypedDict
dataclass
Pydantic
```

进行严格定义。

---

# 19. Python 是动态类型语言

Python 允许：

```python
x = 10
```

随后：

```python
x = "hello"
```

也就是说，变量不会永久绑定某种类型。

```python
x = 10
print(type(x))

x = "hello"
print(type(x))
```

分别得到：

```text
int
str
```

因此大型项目经常使用：

```text
typing
```

提高代码可读性和可维护性。

---

# 20. 类型转换

常见类型转换：

```python
int("123")
# 123
```

```python
str(123)
# "123"
```

```python
float("0.95")
# 0.95
```

```python
list("abc")
# ["a", "b", "c"]
```

但是：

```python
int("hello")
```

会产生：

```text
ValueError
```

所以：

> 类型转换能否成功，取决于原始数据是否符合目标类型要求。

---

# 21. 可变对象与不可变对象

## 不可变类型

常见：

```text
int
float
bool
str
tuple
```

例如：

```python
x = "hello"
x[0] = "H"
```

会报错。

---

## 可变类型

常见：

```text
list
dict
set
```

例如：

```python
numbers = [1, 2, 3]
numbers.append(4)
```

原对象会被修改。

---

## 22. 引用与共享对象

```python
a = [1, 2, 3]
b = a

b.append(4)

print(a)
# [1, 2, 3, 4]
```

原因：

```text
a ──┐
    ↓
 [1,2,3]
    ↑
b ──┘
```

`a` 和 `b` 指向的是同一个 list 对象。

这个概念后续会影响：

```text
Agent State
Message History
Configuration
Cache
```

---

# 23. Truthy / Falsy

Python 中很多值可以直接用于 `if`。

常见 Falsy：

```python
False
None
0
0.0
""
[]
{}
set()
```

例如：

```python
query = ""

if not query:
    print("query 为空")
```

注意：

```text
0
和
None
```

虽然都可以在条件判断中视为 False，但语义完全不同。

---

# 24. 函数基础

定义函数：

```python
def search(
    query,
    top_k=5,
):
    return ...
```

其中：

```text
query
→ 必填参数

top_k=5
→ 默认参数
```

调用：

```python
search("DINOv3")
```

或者：

```python
search(
    query="DINOv3",
    top_k=10,
)
```

工程代码中第二种写法通常更清晰。

---

# 25. Type Hint 基础

可以进一步写：

```python
def search(
    query: str,
    top_k: int = 5,
) -> list[str]:
    ...
```

含义：

```text
search
│
├── query
│     str
│
├── top_k
│     int
│     default = 5
│
└── return
      list[str]
```

重要：

```text
Type Hint
≠
运行时类型强制
```

例如：

```python
def add(a: int, b: int) -> int:
    return a + b

print(add("A", "B"))
# AB
```

Python 仍然可能正常执行。

---

# 26. `Any`

```python
from typing import Any
```

表示：

```text
任意类型
```

例如：

```python
arguments: dict[str, Any]
```

表示：

```text
key
→ str

value
→ 可以是任意类型
```

例如：

```python
arguments = {
    "query": "DINOv3",
    "top_k": 5,
    "include_code": True,
}
```

value 同时包含：

```text
str
int
bool
```

因此适合使用：

```python
dict[str, Any]
```

---

# 27. `Union`

旧写法：

```python
from typing import Union

value: Union[int, str]
```

表示：

```text
value 可以是 int
或者 str
```

Python 3.10+ 推荐：

```python
value: int | str
```

---

# 28. `Optional`

旧写法：

```python
from typing import Optional

year: Optional[int]
```

等价于：

```python
year: int | None
```

注意：

```text
Optional[int]
```

表示的是：

```text
int 或 None
```

不等于“这个参数一定可以省略”。

如果希望真正可以不传，通常还需要：

```python
year: int | None = None
```

---

# 29. 当前需要掌握的类型地图

```text
Python Types
│
├── 基础类型
│   ├── int
│   ├── float
│   ├── str
│   ├── bool
│   └── None
│
├── 容器
│   ├── list
│   ├── tuple
│   ├── dict
│   └── set
│
└── Type Hint
    ├── list[str]
    ├── dict[str, int]
    ├── int | None
    ├── int | str
    └── Any
```

现阶段暂时不需要深入：

```text
Generic
Protocol
TypeVar
ParamSpec
```

---

# 30. 与 LLM / Agent 的对应关系

这些基础类型以后会直接对应：

```text
query
→ str

top_k
→ int

temperature
→ float

enable_search
→ bool

year
→ int | None

messages
→ list[...]

tool arguments
→ dict[...]

ToolCall
→ Pydantic Model
```

后续学习链：

```text
Python 类型
   ↓
typing
   ↓
dataclass
   ↓
Pydantic
   ↓
JSON
   ↓
FastAPI
   ↓
Tool Calling
   ↓
Agent
```

---

# 31. 今日第一阶段总结

需要记住：

```text
基础类型：
int / float / str / bool / None

容器：
list / tuple / dict / set

类型标注：
list[str]
dict[str, Any]
int | None
int | str

重要概念：
动态类型
类型转换
可变 / 不可变
== / is
Truthy / Falsy
函数参数
Type Hint
```

接下来继续学习时，建议进入：

```text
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
