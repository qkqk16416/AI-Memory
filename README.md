# AI Memory

个人长期记忆中心：Markdown 文件库 + Obsidian + GitHub + Cursor MCP + Python 整理脚本。

## 快速开始

### 1. Obsidian

用 Obsidian 打开本仓库根目录 `AI-Memory`。示例记忆在 `01-Profile/communication-style.md`。

### 2. Python 环境

```powershell
cd C:\memory\AI-Memory
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 3. 整理收件箱

```powershell
python tools\process_inbox.py
```

### 4. Cursor MCP

在项目或用户级 MCP 配置中加入（路径按你的机器调整）：

```json
{
  "mcpServers": {
    "ai-memory": {
      "command": "C:\\memory\\AI-Memory\\.venv\\Scripts\\python.exe",
      "args": ["C:\\memory\\AI-Memory\\tools\\memory_mcp_server.py"]
    }
  }
}
```

配置完成后重启 Cursor。MCP 提供：

- `search_memory`
- `read_memory`
- `list_memory`
- `write_inbox`
- `upsert_memory`
- `archive_memory`

AI 读写规则见 [AGENTS.md](AGENTS.md)。

### 5. 自动收纳（无需每次提醒）

已启用两层自动捕获：

1. **对话规则**（`.cursor/rules/memory-auto.mdc`）：助手在对话中静默 `write_inbox`
2. **Cursor Hooks**（`.cursor/hooks.json`）：每轮 `stop` / 会话 `sessionEnd` 时从 transcript 蒸馏 → 收件箱 → 自动 `process_inbox`

**全局模式（推荐）**：已在用户目录配置 Hook + Rule，任意工作区均可读写记忆库。详见 [docs/global-memory-setup.md](docs/global-memory-setup.md)。**Codex** 配置见 [docs/codex-setup.md](docs/codex-setup.md)。

修改 hooks 后若未生效，请 **重启 Cursor**，并在 **Hooks** 输出通道查看是否执行成功。

### 6. 每晚 22:00 自动同步 GitHub

Windows 计划任务 **AI-Memory-GitHub-Sync** 会执行 `tools/sync_github.ps1`：

- 有变更才 `commit` + `push`
- 日志：`tools/.sync_github.log`（已 gitignore）

手动立即同步：

```powershell
powershell -ExecutionPolicy Bypass -File tools\sync_github.ps1
```

重装计划任务（管理员 PowerShell 可选）：

```powershell
schtasks /Create /F /TN "AI-Memory-GitHub-Sync" /TR "powershell.exe -ExecutionPolicy Bypass -File C:\memory\AI-Memory\tools\sync_github.ps1" /SC DAILY /ST 22:00 /RL LIMITED
```

## 目录

| 目录 | 用途 |
|------|------|
| `00-Inbox/` | 待整理原始记录 |
| `01-Profile/` | 身份与偏好 |
| `02-Projects/` | 项目与决策 |
| `03-Knowledge/` | 知识与经验 |
| `04-Conversations/` | 对话结论 |
| `05-People/` | 人物与关系 |
| `06-Archive/` | 归档 |

## 测试

```powershell
pytest
```

## 设计文档

见 [docs/superpowers/specs/2026-12-30-personal-ai-memory-design.md](docs/superpowers/specs/2026-12-30-personal-ai-memory-design.md)。

## 补录今年工作内容

推荐流程：

1. 把项目总结 / 周报 / 导出笔记放进 `00-Inbox/imports/`（见该目录 README）
2. `python tools/import_work_dump.py` → `python tools/process_inbox.py`
3. 在 Obsidian 里审阅 `02-Projects`、`03-Knowledge`，手动改标题和合并重复项

也可以直接把长文贴给 Cursor，让我按项目拆分写入记忆库（适合还没有整理成文件的材料）。