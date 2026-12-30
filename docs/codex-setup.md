# 在 Codex 中使用 AI Memory

Codex CLI / 桌面端与 Cursor **共用**记忆库目录 `C:\memory\AI-Memory`，通过同一 MCP 服务读写。

## 1. 环境（一次）

```powershell
cd C:\memory\AI-Memory
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
```

## 2. 全局 MCP（推荐）

编辑 `%USERPROFILE%\.codex\config.toml`，增加：

```toml
[mcp_servers.ai_memory]
command = 'C:\\memory\\AI-Memory\\.venv\\Scripts\\python.exe'
args = ['C:\\memory\\AI-Memory\\tools\\memory_mcp_server.py']
startup_timeout_sec = 30
```

或使用 CLI：

```powershell
codex mcp add ai_memory -- C:\memory\AI-Memory\.venv\Scripts\python.exe C:\memory\AI-Memory\tools\memory_mcp_server.py
```

验证：

```powershell
codex mcp list
```

## 3. 行为规则

在 `%USERPROFILE%\.codex\AGENTS.md` 中已写入「先搜后记」的简要说明；详细规则见本仓库 `AGENTS.md`。

## 4. 与 Cursor 的差异

| 能力 | Cursor | Codex |
|------|--------|-------|
| MCP 读写记忆库 | 是 | 是（配置后） |
| 全局 `hooks.json` 自动蒸馏 transcript | 是 | **否**（需仍在 Cursor 聊天或手动 `write_inbox` / 跑脚本） |
| Obsidian / Git 同步 | 同目录 | 同目录 |

在 Codex 中的新结论可经 MCP `write_inbox` 写入；每晚 22:00 Git 同步脚本仍作用在记忆库文件夹上。

## 5. 项目级（可选）

在任意 trusted 项目下可放 `.codex/config.toml`，重复上述 `[mcp_servers.ai_memory]` 块（仅该项目启用）。