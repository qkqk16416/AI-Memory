# 个人长期记忆中心设计

日期：2026-12-30  
状态：已实现（第一版）  
仓库：`C:\memory\AI-Memory`  
远程：`https://github.com/qkqk16416/AI-Memory.git`

## 1. 目标

建立一个属于用户自己、独立于任何大模型的个人长期记忆中心。

成功标准：

- 记忆以本地 Markdown 保存，模型可以更换，记忆始终属于用户。
- 用户可用 Obsidian 查看、编辑、整理记忆。
- Cursor 可通过 MCP 搜索、读取、写入记忆。
- Python 可把收件箱中的原始记录提取、分类、去重后写入正式目录。
- GitHub 仓库用于跨设备同步、历史版本和备份。该仓库应按截图方案保持为私有仓库。

第一版接入的 AI 客户端只有 Cursor。其他客户端后续复用同一套 MCP。

## 2. 已确认约束

- 第一版一次做完整套：Obsidian + GitHub + MCP + Python。
- 记忆类型全部覆盖：身份偏好、项目、知识、对话结论、人物关系。
- 写入以自动为主：Cursor 经 MCP 写入；Python 再整理入库。用户在 Obsidian 中审阅修改。
- 落地方式为纯文件库：Markdown 是唯一真相源，检索使用文件名、标题、标签和正文关键词，不另建数据库或向量索引。

## 3. 架构

本仓库本身就是记忆库，也是 Obsidian 打开的库。

```text
用户（Obsidian 查看/修改）
        ↕
Markdown 记忆库  ←→  GitHub 私有仓库（同步、版本、备份）
        ↕
Python MCP 服务
        ↕
Cursor（读取、搜索、自动写入）

Python 整理脚本：收件箱 → 提取 → 分类 → 去重 → 写回 Markdown
```

职责划分：

| 部分 | 职责 |
|---|---|
| Markdown 记忆库 | 唯一真相源 |
| Obsidian | 用户查看、编辑、整理 |
| MCP | 给 Cursor 提供受权限约束的读写接口 |
| Python 整理脚本 | 提取、分类、去重、更新 |
| GitHub | 同步、版本、备份 |
| `AGENTS.md` | 告诉 AI 何时读、何时写、什么不该存 |

## 4. 目录结构

```text
AI-Memory/
  README.md
  AGENTS.md
  00-Inbox/
  01-Profile/
  02-Projects/
  03-Knowledge/
  04-Conversations/
  05-People/
  06-Archive/
    inbox/
  Templates/
  tools/
  docs/superpowers/specs/
```

目录含义：

- `00-Inbox/`：尚未分类的原始记录
- `01-Profile/`：身份、偏好、沟通习惯、价值观
- `02-Projects/`：项目、目标、进度、决策
- `03-Knowledge/`：知识、方法、经验
- `04-Conversations/`：和 AI 的重要对话结论
- `05-People/`：重要的人、关系和协作背景
- `06-Archive/`：过期或已合并的记忆
- `06-Archive/inbox/`：已处理的收件箱原文
- `Templates/`：各类笔记模板
- `tools/`：MCP 服务和 Python 整理脚本

代码与记忆正文分开存放。

## 5. 笔记格式

正式记忆使用 Markdown，文件名用英文短横线，标题和正文用中文。

```markdown
---
id: profile-communication-style
type: profile
title: 沟通偏好
tags: [偏好, 沟通]
updated: 2026-12-30
source: cursor
status: active
---

# 沟通偏好

- 先给结论，再补原因
- 用中文回复
```

字段约定：

| 字段 | 要求 |
|---|---|
| `id` | 必填，全局唯一，稳定不变 |
| `type` | 必填，取值：`profile` / `project` / `knowledge` / `conversation` / `person` / `inbox` |
| `title` | 必填 |
| `tags` | 必填，可为空列表 |
| `updated` | 必填，日期 `YYYY-MM-DD` |
| `source` | 必填，例如 `cursor` / `manual` / `python` |
| `status` | 必填，取值：`active` / `needs_review` / `archived` |

补充规则：

- 收件箱笔记的 `type` 为 `inbox`，`status` 可为 `active` 或 `needs_review`。
- 同一主题优先更新原笔记，不平行复制多份。
- 示例记忆固定为 `01-Profile/communication-style.md`，内容使用上面的沟通偏好笔记，便于验收。
- `write_inbox` 至少需要 `title` 和正文；未提供 `id` 时由服务生成；`type` 默认为 `inbox`。

`type` 与目录对应关系：

| type | 目录 |
|---|---|
| `inbox` | `00-Inbox/` |
| `profile` | `01-Profile/` |
| `project` | `02-Projects/` |
| `knowledge` | `03-Knowledge/` |
| `conversation` | `04-Conversations/` |
| `person` | `05-People/` |
| 任意已归档 | `06-Archive/` |

## 6. MCP 设计

用 Python 实现本地 MCP 服务，只操作本仓库内的 Markdown 文件。

| 工具 | 作用 |
|---|---|
| `search_memory` | 按关键词搜索文件名、标题、标签、正文 |
| `read_memory` | 按 `id` 或相对路径读取全文 |
| `list_memory` | 按分类列出记忆 |
| `write_inbox` | 把新信息写入 `00-Inbox/` |
| `upsert_memory` | 按 `id` 新建或更新正式记忆 |
| `archive_memory` | 把过期记忆移到 `06-Archive/` |

搜索规则：

- 对查询词做大小写不敏感匹配。
- 匹配范围：文件名、`title`、`tags`、正文。
- 返回 `id`、`title`、`type`、路径和简短摘要。
- 无结果时明确返回空列表，不编造记忆。

Cursor 默认流程：

1. 对话开始时，先按当前问题搜索相关记忆，再回答。
2. 出现值得长期保存的新信息时，优先 `write_inbox`。
3. 若已明确是某条已有记忆的更新，使用 `upsert_memory`。
4. 不把密码、密钥、验证码写入记忆库。

`AGENTS.md` 写明上述规则。第一版同时提供 Cursor 可用的 MCP 配置说明，配置指向本仓库的本地 MCP 服务。

## 7. Python 整理流程

`tools/` 包含 MCP 服务和收件箱整理脚本。整理脚本手动运行，第一版不做后台常驻服务。

处理步骤：

1. 扫描 `00-Inbox/` 中 `status` 不是 `archived` 的 Markdown。
2. 提取主题、类型、要点、来源、日期。
3. 按类型分到 `01-Profile` 至 `05-People`。
4. 用 `id`、标题、标签和关键词与已有正式笔记比对。
5. 同一主题则合并进原笔记，更新 `updated`。
6. 新主题则按模板新建正式笔记。
7. 处理完的收件箱文件移到 `06-Archive/inbox/`。

分类规则：

| 内容 | 去向 |
|---|---|
| 身份、偏好、习惯 | `01-Profile` |
| 项目、目标、进度、决策 | `02-Projects` |
| 方法、知识、经验 | `03-Knowledge` |
| 对话结论、约定 | `04-Conversations` |
| 人物、关系、协作背景 | `05-People` |
| 无法判断 | 留在收件箱，标记 `needs_review` |

去重规则：

- `id` 相同，视为同一条。
- 标题高度相似且 `type` 相同，视为同一条。标题比较前去掉空白和标点，再做包含或完全相等判断。
- 标签与关键词重叠很高时，合并进已有笔记，并保留来源。重叠判定：共同标签不少于 2 个，或标题关键词有交集且 `type` 相同。
- 合并时追加新要点，不删除原笔记中未被否定的内容。若新旧内容冲突，保留双方并标记 `needs_review`。

类型判定：优先使用收件箱笔记已有的 `type`；若仍为 `inbox`，再按标题、标签和正文关键词规则分类。

分类关键词：

| 类型 | 关键词 |
|---|---|
| `profile` | 我是、偏好、习惯、喜欢、不喜欢、沟通、价值观、身份 |
| `project` | 项目、目标、进度、决策、里程碑、截止日期、待办 |
| `knowledge` | 知识、方法、经验、笔记、学会、原理、步骤 |
| `conversation` | 对话、结论、约定、上次说、达成一致、备忘 |
| `person` | 同事、朋友、家人、合作、联系人、对方 |

若同时命中多个类型，按命中关键词数量最多的类型归类；数量相同则留在收件箱并标记 `needs_review`。

标题关键词定义：去掉空白和标点后，提取长度不少于 2 的连续汉字片段，或长度不少于 2 的英文/数字片段。

## 8. Obsidian 与 GitHub

Obsidian：

- 直接打开 `C:\memory\AI-Memory` 作为库。
- 仓库提供最小可用库配置，打开后可按目录浏览。
- 用户在 Obsidian 中修改后的笔记即为最终内容。

GitHub：

- 使用已有远程 `https://github.com/qkqk16416/AI-Memory.git`。
- `.gitignore` 必须排除：Python 虚拟环境、`__pycache__`、`.env`、Obsidian 工作区缓存、系统垃圾文件。
- 记忆正文和工具代码可以入库。
- 密钥、`.env`、本地隐私草稿不入库。
- 第一版不自动 `commit` / `push`，由用户决定何时同步。

必须忽略的 Obsidian 文件：

- `.obsidian/workspace.json`
- `.obsidian/workspace-mobile.json`
- `.obsidian/cache`

可保留的最小配置：

- `.obsidian/app.json`
- `.obsidian/appearance.json`
- `.obsidian/core-plugins.json`

## 9. 安全边界

- 不写入密码、API Key、验证码、身份证号、银行卡号。
- MCP 和整理脚本只能读写本仓库内约定目录中的 Markdown。
- 拒绝 `..`、绝对路径和仓库外路径。
- `tools/`、`docs/`、`.git/`、`.obsidian/` 不作为记忆写入目标。

## 10. 错误处理

- 找不到记忆：返回明确说明，不编造内容。
- 写入缺少必要字段：拒绝写入，并指出缺失字段。
- 收件箱无法分类：留在原地，标记 `needs_review`。
- 目标文件已存在：走更新或合并，不静默覆盖成另一篇无关笔记。
- 路径越界：拒绝操作并返回错误。

## 11. 测试与验收

实现时至少覆盖：

- 搜索能命中文件名、标题、标签、正文。
- 读取存在与不存在的记忆。
- 写入收件箱、按 `id` 更新正式记忆、归档。
- 路径越界被拒绝。
- 整理脚本能分类、合并重复主题、把无法判断的记录标为 `needs_review`。

第一版完成后应能做到：

1. Obsidian 能打开这个库，并看到分类目录和一篇示例记忆。
2. Cursor 能通过 MCP 搜索、读取、写入收件箱。
3. 运行 Python 整理脚本后，收件箱内容能进入对应分类，重复主题会合并。
4. 本地文件可提交到已有 GitHub 仓库。

## 12. 非目标

第一版不做这些事：

- 不接入 ChatGPT、Claude、Gemini、Codex。
- 不做向量数据库或独立搜索引擎。
- 不做自动 git push。
- 不做后台常驻整理服务。
- 不在记忆库中保存密钥或高敏感证件号码。
