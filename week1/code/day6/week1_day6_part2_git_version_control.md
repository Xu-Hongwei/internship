# Week 1 · Day 6 · Part 2：Git 版本管理与分支协作

> **学习目标**：理解 Git 的工作区、暂存区和本地仓库；掌握 `init → add → commit → branch/switch → merge → push/pull` 的基本工作流；能够在已有的 FastAPI 项目中完成版本管理。

## 1. Git 与 GitHub 的区别

| 对比 | Git | GitHub |
|---|---|---|
| 本质 | 分布式版本控制工具 | 代码托管和协作平台 |
| 主要职责 | 记录变更、创建提交、切换分支和合并 | 托管远程仓库、Pull Request、代码审查 |
| 是否需要网络 | 本地操作不需要 | 远程同步通常需要 |
| 常用操作 | `git add`、`git commit`、`git branch` | 通过 Git 使用 `push`、`pull`，或在网站操作 PR |

以下命令在本地即可完成：

```powershell
git init
git add .
git commit -m "Initial commit"
```

只有要与 GitHub 等远程仓库同步时，才需要配置远程地址并执行 `push` 或 `pull`。

## 2. Git 的三个核心区域

```text
Working Directory（工作区）
    │  编辑器里真实修改的文件
    ↓ git add
Staging Area（暂存区 / Index）
    │  下一次提交准备包含的文件内容
    ↓ git commit
Local Repository（本地仓库）
    │  保留提交历史，数据存放在 .git/ 中
    ↓ git push
Remote Repository（远程仓库，例如 GitHub）
```

**重点**：

- `git add`：把当前选定的变更加入暂存区，**并没有创建 Commit**。
- `git commit`：基于暂存区创建本地提交，**并不会自动上传 GitHub**。
- `git push`：将本地提交推送到远程仓库（需要权限、远程配置）。
- `git status`：检查当前有哪些未跟踪、已修改或已暂存的文件。

## 3. 在 FastAPI 项目中初始化仓库

我们的示例目录：

```text
E:\INTERNSHIP\week1\code\day6\
├── .env
├── config.py
├── main.py
├── models.py
├── services/
│   ├── __init__.py
│   ├── chat.py
│   └── errors.py
└── tests/
    ├── test_api.py
    └── test_service.py
```

### 第一步：先检查仓库归属

```powershell
cd E:\INTERNSHIP\week1\code\day6
git rev-parse --show-toplevel
```

若已经是 Git 仓库的一部分，会显示仓库的**根目录**。若显示：

```text
fatal: not a git repository
```

说明当前目录不属于已有仓库，可以执行：

```powershell
git init -b main
```

预期（示意）：

```text
Initialized empty Git repository in E:/INTERNSHIP/week1/code/day6/.git/
```

这会创建 `.git/`，其中保存 Git 管理信息。**不要手动修改或删除 `.git/`。**

> 注意：如果 `day6` 已经位于 `E:\INTERNSHIP` 等上层 Git 仓库内，就不要直接在其中重复 `git init`；先确认希望在哪一级目录管理项目，避免意外产生嵌套仓库。

## 4. `.gitignore`：保护敏感配置

Day 5 学过的 `.env` 可能包含密钥，因此创建 `.gitignore`：

```gitignore
# 本地配置和密钥
.env
.env.*
!.env.example

# Python 缓存
__pycache__/
*.pyc

# 虚拟环境
.venv/
venv/

# pytest
.pytest_cache/
.coverage

# 日志
*.log
logs/

# IDE
.vscode/
.idea/
```

检查忽略是否生效：

```powershell
git status
git check-ignore -v .env
```

如果 `.env` **之前已经被 Git 跟踪**，`.gitignore` 不会自动取消跟踪，可在确认文件保留本地的前提下执行：

```powershell
git rm --cached .env
```

并提交这次变更。如果真实密钥曾经泄露，应及时**吊销和轮换**，而不只是删除文件。

可以提交一份不含密钥的 `.env.example`，让其他开发者知道项目需要哪些环境变量。

## 5. `git status → add → commit`：保存第一个版本

### 5.1 查看未跟踪文件

```powershell
git status
```

可能显示：

```text
On branch main
No commits yet

Untracked files:
    .gitignore
    config.py
    main.py
    models.py
    services/
    tests/
```

`Untracked files` 指 Git 目前还未跟踪的文件。

### 5.2 加入暂存区

```powershell
git add .
git status
```

可能变成：

```text
Changes to be committed:
    new file: .gitignore
    new file: config.py
    new file: main.py
    ...
```

此时只是暂存，尚未提交。

### 5.3 创建 Commit

```powershell
git commit -m "Initial FastAPI service with tests"
```

如果 Git 首次提示无法确定用户身份，可以只为当前仓库配置：

```powershell
git config user.name "Your Name"
git config user.email "your@email.com"
```

示例提交结果：

```text
[main (root-commit) a1b2c3d] Initial FastAPI service with tests
 8 files changed, ...
```

其中 `a1b2c3d` 是**示例**缩写 Commit ID；实际值不同。

### 5.4 Commit 究竟保存了什么？

可以理解为一个带有唯一标识的项目快照：

```text
Commit A：main.py(v1) + config.py(v1) + chat.py(v1)
       ↓ 修改部分文件，add，commit
Commit B：main.py(v2) + config.py(v1) + chat.py(v2)
```

**提交的是暂存区中的内容，不是所有尚未保存/尚未暂存的改动。**

## 6. 通过 `git diff` 查看代码修改

假设在 `main.py` 中增加：

```python
@app.get("/version")
async def version():
    return {"version": "0.1.0"}
```

查看状态和未暂存差异：

```powershell
git status
git diff
```

示例差异：

```diff
+@app.get("/version")
+async def version():
+    return {"version": "0.1.0"}
```

`+` 表示增加，`-` 表示删除。继续：

```powershell
git add main.py
git diff --staged
git commit -m "Add version endpoint"
git log --oneline
```

提交历史可能为：

```text
b2c3d4e Add version endpoint
a1b2c3d Initial FastAPI service with tests
```

**对比**：

| 命令 | 查看内容 |
|---|---|
| `git diff` | 工作区与暂存区之间尚未暂存的改动 |
| `git diff --staged` | 暂存区与最新提交之间的改动 |
| `git log --oneline` | 简洁的提交历史 |

## 7. Branch：为什么需要分支？

当 `main` 是稳定版本，准备开发 Agent 新功能时，可以用分支隔离实验：

```text
A ── B ── C ── D      main
      \
       E ── F         feature/agent
```

两个分支可以分别产生提交，**不会自动把变更同步给对方**。

### 7.1 创建并切换分支

```powershell
git switch -c feature/agent
git branch
```

预期：

```text
* feature/agent
  main
```

`*` 代表当前分支。

### 7.2 在分支中做新提交

创建 `README.md`：

```markdown
# FastAPI AI Service

当前包含 FastAPI、Pydantic、Logging、异常处理和 pytest 测试。

## Agent 功能

计划增加 Agent Service。
```

提交：

```powershell
git add README.md
git commit -m "Add Agent development plan"
```

### 7.3 切换回 main

```powershell
git switch main
```

如果 `README.md` 是仅在 `feature/agent` 中新增并提交的，且 `main` 没有此文件，它会在当前工作区消失。**文件不是被永久删除，而是当前分支对应的版本没有它。**

再次执行：

```powershell
git switch feature/agent
```

文件会重新出现。

> 切分支前，先通过 `git status` 检查未提交修改。未提交改动有时会阻止切换，或被一起带到另一个分支。

## 8. Merge：把功能分支合并进 main

先切换到**接收变更的分支**：

```powershell
git switch main
git merge feature/agent
```

含义是把 `feature/agent` 的历史和改动**合并进当前的 `main`**。

对于刚才的简单练习，通常是 Fast-forward 合并；合并后 `main` 中也会出现 `README.md`。

如果两个分支在同一位置进行了不能自动兼容的修改，可能出现 **Merge Conflict（合并冲突）**，需要手工解决并完成合并。

## 9. GitHub 远程仓库：`origin`、`push`、`pull`

如果已经在 GitHub 创建了仓库，可以添加远程地址（把占位符换成真实地址）：

```powershell
git remote add origin https://github.com/你的用户名/你的仓库名.git
git remote -v
```

`origin` 是常用的**远程仓库别名**，不是特殊的 GitHub 关键字。

首次推送本地 `main`：

```powershell
git push -u origin main
```

其中 `-u` 建立上游跟踪关系，之后在符合配置的情况下通常可以直接使用：

```powershell
git push
```

更新本地分支：

```powershell
git pull
```

一般可理解为：

```text
git fetch：获取远程数据和引用
    ↓
merge / rebase：将远程更新整合到当前分支
```

具体整合策略由命令参数和 Git 配置决定。

## 10. 补充答疑：为什么 `git clone` 后不需要 `git init`？

之前遇到过：从别人仓库 `git clone` 下来后，没有执行 `git init`，VS Code 就已经识别了 Git 仓库。

这是正常现象，因为：

```powershell
git clone https://github.com/xxx/project.git
```

会完成下载仓库数据、创建本地 Git 仓库、配置远程地址（通常为 `origin`）及检出默认分支等操作。

因此克隆后可以直接检查：

```powershell
git status
git branch -a
git remote -v
```

能否直接推送到原仓库取决于你的远程写入权限；被邀请成为具有写权限的协作者时可以推送允许的分支。

## 11. 常用 Git 命令速查

| 命令 | 作用 |
|---|---|
| `git init -b main` | 初始化新仓库及初始分支 |
| `git clone URL` | 克隆远程仓库 |
| `git status` | 查看工作区及暂存区状态 |
| `git add 文件` | 暂存指定变更 |
| `git add .` | 暂存当前目录范围内的相关变更 |
| `git commit -m "..."` | 提交暂存内容到本地仓库 |
| `git diff` | 查看未暂存改动 |
| `git diff --staged` | 查看已暂存改动 |
| `git log --oneline` | 简洁查看提交历史 |
| `git branch` | 查看本地分支 |
| `git switch main` | 切换到 main |
| `git switch -c feature/agent` | 创建并切换新分支 |
| `git merge feature/agent` | 将该分支合并进当前分支 |
| `git remote -v` | 查看远程仓库配置 |
| `git push` | 推送本地提交 |
| `git pull` | 获取并整合远程更新 |

## 12. Day 6 · Part 2 实战清单

- [ ] 进入 `day6`，使用 `git rev-parse --show-toplevel` 检查仓库归属。
- [ ] 若尚无仓库，执行 `git init -b main`。
- [ ] 创建 `.gitignore`，确保 `.env` 未被意外提交。
- [ ] 执行 `git add` 和 `git commit`，创建首个版本。
- [ ] 修改 `main.py`，使用 `git diff`、`git diff --staged` 检查改动并提交。
- [ ] 使用 `git switch -c feature/agent` 创建功能分支。
- [ ] 在功能分支中创建、提交 `README.md`。
- [ ] 切回 `main`，使用 `git merge feature/agent` 完成合并。
- [ ] 用 `git log --oneline` 检查最终提交历史。

## 13. 最终总结

**主线 A：版本保存与远程同步**

```text
修改文件 → git add → git commit → git push
 工作区     暂存区     本地仓库       远程仓库
```

**主线 B：实验隔离与合并**

```text
main（稳定）
   ↓ git switch -c feature/agent
feature/agent（开发并提交）
   ↓ git switch main
main
   ↓ git merge feature/agent
main（整合新功能）
```

后续 Agent 项目可以使用清晰的分支命名，例如：

```text
main
feature/rag
feature/tool-calling
feature/agent-memory
experiment/prompt-v2
```

**本节要真正掌握的工作流：`git add → git commit → git switch → git merge`。**

---

**下一部分：Week 1 · Day 6 · Part 3 — Docker 容器化部署**。将当前 FastAPI 项目封装成可以在不同环境中运行的镜像与容器。
