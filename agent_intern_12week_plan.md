# LLM 与 Agent 算法实习 12 周学习路线

## 1. 总体目标

目标岗位：

- 大模型算法实习生
- Agent 算法实习生
- LLM 应用算法实习生
- RAG / Retrieval 算法实习生

整体学习主线：

```text
深度学习基础
    ↓
LLM 原理
    ↓
LLM 微调 / Post-training
    ↓
Retrieval / RAG
    ↓
Tool Calling
    ↓
Agent Workflow
    ↓
MCP
    ↓
Agent Evaluation
    ↓
DPO / GRPO / Agentic RL
```

重点不是简单调用 LangChain 或 LLM API，而是形成完整能力链：

```text
模型原理
+
检索算法
+
Agent 系统
+
评测体系
+
模型训练
```

---

# 2. 12 周总体路线

| 周次 | 学习主题 | 核心产出 |
|---|---|---|
| Week 1 | Python / AI 工程基础 | 规范 Python AI 项目 |
| Week 2 | LLM 原理 I | 手写 Transformer 核心模块 |
| Week 3 | LLM 原理 II + 推理 | KV Cache / Sampling 实验 |
| Week 4 | SFT / LoRA | 微调一个开源 LLM |
| Week 5 | Retrieval / RAG | Hybrid Retrieval |
| Week 6 | Reranker + RAG Evaluation | 完整可评测 RAG |
| Week 7 | Agent 原理 | 手写 Tool-Calling Agent |
| Week 8 | Agent Framework | LangGraph / Agents SDK 项目 |
| Week 9 | MCP + Agent Evaluation | MCP Server + Agent Benchmark |
| Week 10 | 核心 Agent 项目 | Research Agent |
| Week 11 | DPO / GRPO / Agentic RL | 小型后训练实验 |
| Week 12 | 面试 + 简历 | 可正式投递版本 |

最终知识结构：

```text
                         LLM / Agent Algorithm
                                  │
            ┌─────────────────────┴─────────────────────┐
            │                                           │
        LLM Core                                    Agent
            │                                           │
 Tokenizer / Transformer                     RAG / Retrieval
 Attention / RoPE                            Function Calling
 KV Cache / Inference                        Tool Use
 SFT / LoRA                                  Planning
 DPO / GRPO                                  Memory
            │                                MCP
            │                                Evaluation
            └───────────────────┬───────────────────────┘
                                │
                         Agentic Training
```

---

# 3. Week 1：Python 与 AI 工程基础

## 学习内容

重点补科研代码中相对容易忽略的工程能力：

```text
Python typing
dataclass
Pydantic

async / await
异步任务
并发

HTTP / REST API
JSON

FastAPI

Git
Docker

pytest
logging

.env
configuration
```

尤其要掌握：

```python
async def search(...):
    ...

async def call_llm(...):
    ...
```

Agent 中经常存在：

```text
LLM
 ├─ Search API
 ├─ Database
 ├─ MCP
 └─ 多 Tool 并发调用
```

---

## 本周代码任务

建立一个规范项目：

```text
mini_ai_service/
│
├── app/
│   ├── api.py
│   ├── config.py
│   ├── models.py
│   └── services/
│
├── tests/
│
├── requirements.txt
├── Dockerfile
└── README.md
```

提供接口：

```http
POST /chat
```

输入：

```json
{
  "query": "hello"
}
```

输出：

```json
{
  "answer": "hello"
}
```

---

## 过关标准

能够熟练理解：

```text
async / await
Pydantic
FastAPI
HTTP Request
JSON Schema
Exception Handling
Logging
```

---

# 4. Week 2：LLM 原理 I

推荐主线：

> Stanford CS336

重点理解完整语言模型：

```text
Text
 ↓
Tokenizer
 ↓
Token ID
 ↓
Embedding
 ↓
Transformer Block
 │
 ├─ RMSNorm
 ├─ Q / K / V
 ├─ RoPE
 ├─ Causal Attention
 ├─ SwiGLU
 └─ Residual
 ↓
LM Head
 ↓
Next Token Prediction
```

核心 Attention：

\[
Q=XW_Q
\]

\[
K=XW_K
\]

\[
V=XW_V
\]

\[
A=
\operatorname{softmax}
\left(
\frac{QK^\top}{\sqrt d}+M
\right)
\]

其中：

\[
M
\]

为 Causal Mask。

---

## 重点理解

### CLIP Text Encoder

```text
Bidirectional Attention
```

一个 Token 可以看到完整上下文。

### Causal LLM

```text
Token t
只能看到
Token <= t
```

---

## 本周代码任务

手写：

```text
RMSNorm
RoPE
CausalSelfAttention
SwiGLU
TransformerBlock
LanguageModel
```

不需要训练大型模型。

可以训练：

```text
10M ~ 50M Parameters
```

只要能够在小文本数据集上成功训练即可。

---

## 面试问题

必须能够解释：

```text
为什么 Attention 要除 sqrt(d)？

为什么需要 Causal Mask？

RoPE 如何表达位置信息？

RMSNorm 和 LayerNorm 有什么区别？

SwiGLU 是什么？

为什么 Transformer 需要 Residual？
```

---

# 5. Week 3：LLM 推理

## 学习内容

```text
Prefill
Decode

KV Cache

Greedy Search
Temperature
Top-K
Top-P

Beam Search

FlashAttention

Continuous Batching
```

---

## KV Cache

没有 KV Cache：

```text
Token 1
Token 2
Token 3
Token 4

生成 Token 4 时
重新计算：

K1
K2
K3
```

有 KV Cache：

```text
K1 V1
K2 V2
K3 V3
 ↓
Cache

只需要计算：

K4
V4
```

---

## 实验任务

比较：

```text
普通 Autoregressive Decoding

vs

KV Cache Decoding
```

统计：

```text
Latency
Tokens/s
VRAM
```

---

## 面试问题

```text
Prefill 和 Decode 有什么区别？

KV Cache 为什么可以加速？

KV Cache 为什么占显存？

FlashAttention 为什么更快？

Temperature 有什么作用？

Top-K 和 Top-P 有什么区别？
```

---

# 6. Week 4：SFT + LoRA

## 学习工具

```text
Transformers
Datasets
PEFT
TRL
Accelerate
vLLM
```

---

## 学习内容

```text
LoRA
QLoRA

SFT

Chat Template

Instruction Dataset

Packing

Gradient Accumulation

Gradient Checkpointing

Quantization
```

---

## LoRA 原理

原始参数：

\[
W
\]

增加低秩更新：

\[
W'=W+\Delta W
\]

其中：

\[
\Delta W=BA
\]

并且：

\[
A\in \mathbb R^{r\times d}
\]

\[
B\in \mathbb R^{d\times r}
\]

满足：

\[
r\ll d
\]

---

## 本周实验

```text
Base LLM
   ↓
Instruction Dataset
   ↓
LoRA
   ↓
SFT
   ↓
Evaluation
```

推荐使用：

```text
Qwen 3B / 7B
或其他 3B~8B 模型
```

---

## 面试问题

```text
LoRA 为什么有效？

LoRA 通常插在哪里？

LoRA 和 Full Fine-tuning 有什么区别？

QLoRA 是什么？

SFT 的 Loss 是什么？

Chat Template 有什么作用？

Gradient Accumulation 为什么有用？
```

---

# 7. Week 5：Retrieval / RAG

不要第一时间用 LangChain。

自己实现：

```text
Documents
    ↓
Parsing
    ↓
Chunking
    ↓
Index
 ┌──┴────────┐
 ↓           ↓
BM25     Embedding
 ↓           ↓
 └─────┬─────┘
       ↓
 Hybrid Retrieval
       ↓
     Top-K
```

---

## 学习内容

```text
BM25

Dense Retrieval

Embedding Model

Cosine Similarity

Chunking

Vector Database

Hybrid Retrieval
```

---

## 重点理解

Dense Retrieval：

```text
Query
 ↓
Embedding
 ↓
Similarity
 ↓
Top-K Documents
```

和图文检索的基本逻辑非常接近：

```text
Query Embedding
        ↓
Similarity
        ↓
Candidate Retrieval
```

---

# 8. Week 6：Reranker + RAG Evaluation

完整流程：

```text
Query
 ↓
Hybrid Retrieval
 ↓
Top-50
 ↓
Reranker
 ↓
Top-5
 ↓
LLM
 ↓
Answer
```

---

## 学习内容

```text
Bi-Encoder

Cross-Encoder

Reranker

Recall@K

MRR

NDCG

Answer Accuracy

Faithfulness

Citation Correctness
```

---

## Benchmark

构建约：

```text
100 Questions
```

格式：

```json
{
  "query": "...",
  "ground_truth_document": "...",
  "ground_truth_answer": "..."
}
```

比较：

```text
BM25

Dense Retrieval

Hybrid Retrieval

Hybrid + Reranker
```

---

## 实验表

| Method | Recall@5 | MRR | NDCG |
|---|---:|---:|---:|
| BM25 | | | |
| Dense | | | |
| Hybrid | | | |
| Hybrid + Reranker | | | |

目标是从：

```text
RAG Demo
```

升级为：

```text
Retrieval Algorithm Project
```

---

# 9. Week 7：手写 Tool-Calling Agent

这一周非常关键。

暂时不要使用 LangGraph。

先自己实现：

```text
User
 ↓
LLM
 ↓
Decision
 ↓
Tool Call
 ↓
Tool Result
 ↓
LLM
 ↓
...
 ↓
Final Answer
```

---

## 核心 Agent Loop

```python
while True:
    response = llm(messages, tools)

    if response.tool_calls:
        for call in response.tool_calls:
            result = execute(call)
            messages.append(result)
    else:
        return response
```

---

## 实现三个 Tool

```text
calculator()

search()

get_paper()
```

---

## 重点理解

```text
Tool Schema 是什么？

模型如何选择 Tool？

Tool Arguments 如何生成？

Tool Result 如何加入 Context？

什么时候结束 Agent Loop？

Tool 调用失败如何处理？

如何限制无限循环？
```

---

# 10. Week 8：Agent Framework

这时再学习框架。

推荐：

```text
LangGraph

OpenAI Agents SDK
```

不用同时学很多框架。

---

## LangGraph 核心

```text
State

Node

Edge

Conditional Edge

Routing

Checkpoint

Persistence

Memory
```

---

## Agent Workflow

```text
START
  ↓
Planner
  ↓
是否需要 Search？
 ├─ Yes
 │    ↓
 │  Search
 │    ↓
 │ Reflect
 │    ↓
 └── Planner
       ↓
     Answer
       ↓
      END
```

---

## Multi-Agent 两种典型结构

### Manager 模式

```text
              Manager
             /   |   \
            /    |    \
       Agent A Agent B Agent C
```

Manager 一直保持控制。

---

### Handoff 模式

```text
Agent A
   ↓
Handoff
   ↓
Agent B
   ↓
Handoff
   ↓
Agent C
```

控制权转移给下一个 Agent。

---

# 11. Week 9：MCP + Agent Evaluation

## MCP

学习：

```text
MCP Client

MCP Server

Tools

Resources

Prompts

Transport
```

架构：

```text
Agent
  │
MCP Client
  │
  ├──────── MCP Server A
  │           ├─ Tool
  │           ├─ Resource
  │           └─ Prompt
  │
  └──────── MCP Server B
```

---

## 自己实现 MCP Server

建议实现：

```text
Research MCP Server
```

提供：

```text
search_paper

get_paper_metadata

search_github

read_paper_section
```

---

# 12. Agent Evaluation

Agent 不能只评价：

```text
看起来能运行
```

需要建立指标：

```text
Task Success Rate

Tool Selection Accuracy

Tool Argument Accuracy

Average Steps

Token Cost

Latency

Failure Type
```

---

## Failure Analysis

例如：

```text
100 Tasks
 ↓
Agent Rollout
 ↓
76 Success
24 Failure
```

错误分析：

```text
8 Retrieval Error

6 Tool Selection Error

4 Tool Argument Error

3 Planning Error

3 Hallucination
```

这部分非常适合算法岗位。

---

# 13. Week 10：核心项目 Research Agent

建议核心项目：

# AI Research Agent

不要做普通：

```text
Customer Service Agent
```

而做：

```text
AI Research Agent
```

---

## 系统架构

```text
                   User Query
                       │
                       ↓
                    Planner
                       │
        ┌──────────────┼──────────────┐
        ↓              ↓              ↓
   Paper Search    GitHub Search   Web Search
        │              │              │
        └──────────────┼──────────────┘
                       ↓
                 Paper Retriever
                       ↓
                PDF / Text Parser
                       ↓
                 Evidence Store
                       ↓
              ┌────────┴────────┐
              ↓                 ↓
        Method Analyzer     Code Analyzer
              │                 │
              └────────┬────────┘
                       ↓
                    Compare
                       ↓
                  Final Report
                       ↓
                   Citation
```

---

## 示例任务

输入：

```text
分析 DINOv3 用于 image-text retrieval 的最新方法
```

Agent 自动执行：

```text
搜索论文
↓
筛选论文
↓
寻找源码
↓
读取方法
↓
提取 Backbone
↓
提取 Dataset
↓
提取 Loss
↓
比较方法
↓
输出报告
```

---

## 项目需要具备

```text
Tool Calling

RAG

Reranker

Planner

MCP

Memory

Tracing

Citation

Benchmark

Agent Evaluation
```

---

# 14. Week 11：DPO / GRPO / Agentic RL

开始进入：

```text
Agent Engineer
```

和：

```text
Agent Algorithm Engineer
```

之间的差异。

---

## 学习路线

```text
Pretrained LM
     ↓
SFT
     ↓
Preference Dataset
     ↓
DPO
     ↓
RL
     ↓
GRPO
```

---

## DPO

损失：

\[
\mathcal L_{\text{DPO}}
=
-\log\sigma
\left[
\beta
\left(
\log\frac{\pi_\theta(y_w|x)}
{\pi_{\rm ref}(y_w|x)}
-
\log\frac{\pi_\theta(y_l|x)}
{\pi_{\rm ref}(y_l|x)}
\right)
\right]
\]

学习：

```text
Chosen

Rejected

Reference Model

Policy Model

Preference Optimization
```

---

## RL

重点理解：

```text
PPO

GRPO

Reward Model

RLVR

Agentic RL
```

---

## Agentic RL

流程：

```text
Task
 ↓
Agent
 ↓
Thought
 ↓
Tool Call
 ↓
Observation
 ↓
Thought
 ↓
Tool Call
 ↓
Observation
 ↓
Final Answer
 ↓
Reward
 ↓
GRPO / PPO
 ↓
Update Model
```

---

## 小实验

```text
Tool-use Dataset
       ↓
Base Model
       ↓
SFT
       ↓
Tool Calling Evaluation
       ↓
GRPO
       ↓
Evaluation
```

比较：

| Model | Task Success | Tool Acc | Argument Acc |
|---|---:|---:|---:|
| Base | | | |
| SFT | | | |
| SFT + GRPO | | | |

即使 GRPO 没有提升，也需要分析：

```text
Reward 是否设计合理？

Rollout 是否充分？

SFT Policy 是否已经过强？

Reward 是否存在 Shortcut？

Tool Execution 是否产生噪声？
```

---

# 15. Week 12：面试准备

Week 12 不再大规模学习新内容。

重点：

```text
Algorithm

LLM

RAG

Agent

Project

System Design
```

---

## 每日安排

| 时间 | 内容 |
|---|---|
| 1 h | LeetCode |
| 1 h | LLM 八股 |
| 1 h | Agent / RAG |
| 1 h | 项目复盘 |
| 1~2 h | 项目优化 / 简历 |

---

# 16. 算法题计划

目标：

```text
80 ~ 120 道高质量题
```

不追求数量。

重点覆盖：

```text
Array

Hash Table

Linked List

Stack

Queue

Heap

Binary Search

Tree

DFS

BFS

Backtracking

Dynamic Programming

Greedy

Graph

Topological Sort
```

---

## 刷题节奏

```text
Week 1~4
2 题 / 天

Week 5~8
1 题 / 天

Week 9~12
高频题复习
+
模拟面试
```

---

# 17. 最终项目组合

最终简历不建议写：

```text
LangChain Chatbot

RAG Chatbot

Multi-Agent Chatbot
```

建议形成三个完整项目。

---

## Project 1：LLM Post-training

内容：

```text
LoRA

SFT

Instruction Dataset

Evaluation

Inference
```

---

## Project 2：Retrieval / RAG

内容：

```text
BM25

Dense Retrieval

Hybrid Retrieval

Reranker

Benchmark

Ablation Study
```

---

## Project 3：AI Research Agent

内容：

```text
Tool Calling

RAG

MCP

Agent Workflow

Planner

Tracing

Citation

Benchmark

Agent Evaluation

SFT / GRPO
```

第三个作为核心项目。

---

# 18. 推荐资料

## 第一优先级

### Stanford CS336

用途：

```text
Tokenizer

Transformer

LLM Training

Inference

GPU

Alignment

Reasoning RL
```

官网：

```text
https://cs336.stanford.edu/
```

---

### Hugging Face Agents Course

用途：

```text
Agent Fundamentals

Tool Use

Agent Framework

Agentic RAG

Evaluation
```

官网：

```text
https://huggingface.co/learn/agents-course/
```

---

### Anthropic - Building Effective Agents

用途：

```text
Agent Architecture

Workflow

Tool Use

Agent Design Principles
```

官网：

```text
https://www.anthropic.com/engineering/building-effective-agents
```

---

### Hugging Face TRL

用途：

```text
SFT

DPO

Reward Model

GRPO
```

官网：

```text
https://huggingface.co/docs/trl/
```

---

### OpenAI Agents SDK

用途：

```text
Agents

Tools

Handoff

Tracing

Orchestration
```

官网：

```text
https://openai.github.io/openai-agents-python/
```

---

### Hugging Face MCP Course

用途：

```text
MCP Client

MCP Server

Tools

Resources

Workflow
```

官网：

```text
https://huggingface.co/learn/mcp-course/
```

---

# 19. 推荐时间分配

假设：

```text
20 h / week
```

建议：

| 内容 | 每周时间 |
|---|---:|
| LLM / Agent 原理 | 5 h |
| Coding / Project | 8 h |
| 技术文章 / Paper | 2 h |
| LeetCode | 3 h |
| 面试总结 | 2 h |

整体原则：

```text
学习 : Coding
≈
4 : 6
```

不要长期停留在看课阶段。

---

# 20. 学习内容权重

建议：

```text
传统机器学习              5%

LLM 原理                 20%

LLM Post-training        15%

Retrieval / RAG          15%

Agent                    20%

项目开发                  15%

算法题 / 面试             10%
```

不推荐重新按照：

```text
机器学习
 ↓
CNN
 ↓
RNN
 ↓
Transformer
 ↓
LLM
```

从头学习。

当前更重要的是补齐：

```text
LLM
↓
RAG
↓
Agent
↓
Evaluation
↓
Post-training
```

---

# 21. 最终能力目标

完成 12 周以后，应能够独立解释并实现：

## LLM

```text
Transformer

RoPE

RMSNorm

KV Cache

Sampling

LoRA

SFT

DPO

GRPO
```

## Retrieval

```text
BM25

Embedding

Dense Retrieval

Hybrid Retrieval

Reranker

Recall@K

MRR

NDCG
```

## Agent

```text
Function Calling

Tool Calling

Agent Loop

Planning

Memory

Workflow

Multi-Agent

MCP
```

## Evaluation

```text
Task Success Rate

Tool Accuracy

Argument Accuracy

Latency

Cost

Trajectory Analysis

Failure Analysis
```

## Engineering

```text
Python

PyTorch

FastAPI

Async

Docker

Git

Logging

Testing
```

---

# 22. 最终目标状态

希望 12 周后从：

```text
会做深度学习科研
```

转变为：

```text
理解 LLM 原理

会训练 LLM

会做 Retrieval / RAG

会构建 Agent

会设计 Agent Evaluation

会做 Agent 后训练

能完整实现并解释一个 Agent Algorithm Project
```

最终可以重点投递：

```text
大模型算法实习生

Agent 算法实习生

LLM 应用算法实习生

RAG / Retrieval 算法实习生
```