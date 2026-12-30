---
id: inbox-87f0ca922200
type: profile
title: 记忆库自动化偏好
tags:
- 偏好
- 自动化
updated: '2026-12-30'
source: cursor
status: active
---
用户希望：对话过程中自动收纳、蒸馏、过滤记忆，不需要每次说「记到记忆库」。

实现方式：Cursor 静默 write_inbox 规则 + stop/sessionEnd hook 从 transcript 自动蒸馏并 process_inbox。
