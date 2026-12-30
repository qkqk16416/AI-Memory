# 全局记忆库配置说明

目标：**任意 Cursor 工作区**都能读取 `C:\memory\AI-Memory`，并在会话结束后自动归纳写入。

## 用户级（已配置）

| 文件 | 作用 |
|------|------|
| `%USERPROFILE%\.cursor\mcp.json` | MCP `ai-memory` 服务 |
| `%USERPROFILE%\.cursor\hooks.json` | 全局 `stop` / `sessionEnd` → `auto_capture_hook.py` |
| `%USERPROFILE%\.cursor\rules\ai-memory-global.mdc` | 任意对话：先 `search_memory`，静默 `write_inbox` |

本仓库内 `.cursor/hooks.json` 已置空，避免与全局 Hook 重复执行。

## 生效方式

修改 `%USERPROFILE%\.cursor\` 下文件后 **重启 Cursor**。可在 **Hooks** 输出通道确认全局 hook 是否执行。

## 局限

- 归纳按规则蒸馏，非整段聊天存档；敏感信息会被拒绝写入。
- 电脑在 hook 触发时休眠/关机可能漏一次；次日对话仍可由对话内 `write_inbox` 补充。