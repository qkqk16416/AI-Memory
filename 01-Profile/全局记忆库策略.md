---
id: inbox-41d84b4b9ad4
type: profile
title: 全局记忆库策略
tags:
- 全局
- 策略
updated: '2026-12-30'
source: cursor
status: active
---
用户要求：任意 Cursor 工作区都要能读取记忆库，且聊天内容自动归纳入库。

已实现：%USERPROFILE%\.cursor\hooks.json + rules\ai-memory-global.mdc；记忆库固定在 C:\memory\AI-Memory；MCP user-ai-memory。
