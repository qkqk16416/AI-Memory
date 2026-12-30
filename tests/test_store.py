from __future__ import annotations

from pathlib import Path

import pytest

from memory_core.store import MemoryStore


def test_search_memory_hits_title(memory_root: Path) -> None:
    store = MemoryStore(memory_root)
    hits = store.search_memory("沟通")
    assert any(h["id"] == "profile-communication-style" for h in hits)


def test_read_memory_by_id(memory_root: Path) -> None:
    store = MemoryStore(memory_root)
    result = store.read_memory(memory_id="profile-communication-style")
    assert result["found"] is True
    assert "沟通偏好" in result["content"]


def test_write_inbox(memory_root: Path) -> None:
    store = MemoryStore(memory_root)
    result = store.write_inbox("项目进展", "今天完成了记忆库 MCP 的第一版。")
    assert result["ok"] is True
    path = memory_root / result["path"]
    assert path.is_file()


def test_upsert_memory_creates(memory_root: Path) -> None:
    store = MemoryStore(memory_root)
    meta = {
        "id": "project-ai-memory",
        "type": "project",
        "title": "个人记忆库",
        "tags": ["项目"],
        "updated": "2026-12-30",
        "source": "pytest",
        "status": "active",
    }
    result = store.upsert_memory(meta, "\n# 个人记忆库\n\n进行中。\n")
    assert result["created"] is True


def test_path_traversal_rejected(memory_root: Path) -> None:
    store = MemoryStore(memory_root)
    with pytest.raises(ValueError, match="traversal"):
        store.read_memory(rel_path="../README.md")


def test_sensitive_content_rejected(memory_root: Path) -> None:
    store = MemoryStore(memory_root)
    with pytest.raises(ValueError, match="sensitive"):
        store.write_inbox("bad", "my api_key = sk-abc")