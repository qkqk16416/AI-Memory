from __future__ import annotations

MEMORY_TYPES = frozenset(
    {"profile", "project", "knowledge", "conversation", "person", "inbox"}
)
MEMORY_STATUSES = frozenset({"active", "needs_review", "archived"})

TYPE_TO_DIR: dict[str, str] = {
    "inbox": "00-Inbox",
    "profile": "01-Profile",
    "project": "02-Projects",
    "knowledge": "03-Knowledge",
    "conversation": "04-Conversations",
    "person": "05-People",
}

LIST_CATEGORIES: dict[str, str] = {
    "inbox": "00-Inbox",
    "profile": "01-Profile",
    "projects": "02-Projects",
    "knowledge": "03-Knowledge",
    "conversations": "04-Conversations",
    "people": "05-People",
    "archive": "06-Archive",
}

WRITE_ALLOWED_PREFIXES = tuple(TYPE_TO_DIR.values()) + ("06-Archive",)

BLOCKED_WRITE_PARTS = {".git", "tools", "docs", ".obsidian", "Templates"}

CLASSIFY_KEYWORDS: dict[str, tuple[str, ...]] = {
    "profile": ("我是", "偏好", "习惯", "喜欢", "不喜欢", "沟通", "价值观", "身份", "自动"),
    "project": ("项目", "目标", "进度", "决策", "里程碑", "截止日期", "待办"),
    "knowledge": ("知识", "方法", "经验", "笔记", "学会", "原理", "步骤"),
    "conversation": ("对话", "结论", "约定", "上次说", "达成一致", "备忘"),
    "person": ("同事", "朋友", "家人", "合作", "联系人", "对方"),
}

SENSITIVE_PATTERNS = (
    "password",
    "api_key",
    "apikey",
    "secret",
    "验证码",
    "身份证号",
    "银行卡",
)