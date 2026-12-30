from __future__ import annotations

from pathlib import Path

from memory_core.store import MemoryStore


def test_process_inbox_classifies_profile(memory_root: Path) -> None:
    store = MemoryStore(memory_root)
    store.write_inbox("我的沟通习惯", "我的沟通偏好是先说结论，再补细节。")
    result = store.process_inbox()
    assert result["processed"]
    assert list((memory_root / "00-Inbox").glob("*.md")) == []


def test_process_inbox_merges_duplicate_topic(memory_root: Path) -> None:
    store = MemoryStore(memory_root)
    store.write_inbox("沟通偏好补充", "补充一条：技术讨论里多用列表。")
    result = store.process_inbox()
    merged = [item for item in result["processed"] if item["action"] == "merged"]
    assert merged
    formal = store.read_memory(memory_id="profile-communication-style")
    assert "列表" in formal["content"]