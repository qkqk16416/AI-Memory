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