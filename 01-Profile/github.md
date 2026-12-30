---
id: inbox-30027b6c5e8f
type: profile
title: GitHub 同步策略
tags:
- 同步
- GitHub
updated: '2026-12-30'
source: cursor
status: active
---
用户要求：远程仓库每天固定时间自动 commit + push。

时间：每晚 22:00（本机系统时区）。

实现：Windows 计划任务 AI-Memory-GitHub-Sync 运行 tools/sync_github.ps1；仅在有变更时提交。
