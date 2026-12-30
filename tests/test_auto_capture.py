from __future__ import annotations

import json
from pathlib import Path

from memory_core.auto_capture import distill_candidates, extract_candidates, is_durable_text, run_auto_capture
from memory_core.store import MemoryStore


def test_is_durable_text_filters_noise() -> None:
    assert is_durable_text("我想要自动收纳记忆，不要每次提醒我写进记忆库")
    assert not is_durable_text("好的")
    assert not is_durable_text("你看看 mcp 连上了吗")


def test_distill_candidates_builds_body() -> None:
    from memory_core.auto_capture import CaptureCandidate

    title, body, tags = distill_candidates(
        [CaptureCandidate("user", "我希望记忆库自动收纳和蒸馏，不必每次提醒", 1)]
    )
    assert title.startswith("自动捕获")
    assert "自动收纳" in body
    assert "auto_capture" in tags


def test_run_auto_capture_from_transcript(tmp_path: Path, memory_root: Path) -> None:
    transcript = tmp_path / "chat.jsonl"
    row = {
        "role": "user",
        "message": {
            "content": [
                {
                    "type": "text",
                    "text": "<user_query>我希望长期偏好自动写入记忆库，不要每次提醒</user_query>",
                }
            ]
        },
    }
    transcript.write_text(json.dumps(row, ensure_ascii=False) + "\n", encoding="utf-8")

    result = run_auto_capture(
        {
            "hook_event_name": "stop",
            "status": "completed",
            "conversation_id": "conv-test",
            "generation_id": "gen-1",
            "transcript_path": str(transcript),
        },
        root=memory_root,
    )
    assert result["ok"] is True
    assert "inbox" in result

    store = MemoryStore(memory_root)
    hits = store.search_memory("不要每次提醒")
    assert hits