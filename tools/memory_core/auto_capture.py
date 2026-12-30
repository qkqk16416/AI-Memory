from __future__ import annotations

import json
import re
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

from memory_core.paths import repo_root
from memory_core.store import MemoryStore
from memory_core.textutil import contains_sensitive, today_str

USER_QUERY_RE = re.compile(r"<user_query>\s*(.*?)\s*</user_query>", re.DOTALL | re.IGNORECASE)
NOISE_USER_RE = re.compile(
    r"^(好的|可以|继续|开始吧|看看|搜索|搜寻|重启|谢谢|嗯|行|没问题|都你来|帮我操作)[。！!?\s]*$",
    re.IGNORECASE,
)
IMAGE_BLOCK_RE = re.compile(r"<image_files>.*?</image_files>", re.DOTALL | re.IGNORECASE)
SYSTEM_BLOCK_RE = re.compile(
    r"<(timestamp|message_address|system_reminder|git_status|user_info)>.*?</\1>",
    re.DOTALL | re.IGNORECASE,
)

DURABLE_MARKERS = (
    "我喜欢",
    "我不喜欢",
    "偏好",
    "习惯",
    "我是",
    "我决定",
    "决定用",
    "不要",
    "一定要",
    "以后都",
    "长期",
    "项目",
    "目标",
    "进度",
    "原则",
    "价值观",
    "记住",
    "默认",
    "总是",
    "从不",
    "需要自动",
    "自动收纳",
    "蒸馏",
)

SKIP_TOPIC_MARKERS = (
    "记到记忆库",
    "记到我的记忆",
    "write_inbox",
    "search_memory",
    "mcp 是否",
    "重启 cursor",
)


@dataclass
class CaptureCandidate:
    role: str
    text: str
    line_no: int


def _clean_message_text(raw: str) -> str:
    text = IMAGE_BLOCK_RE.sub("", raw)
    text = SYSTEM_BLOCK_RE.sub("", text)
    match = USER_QUERY_RE.search(text)
    if match:
        text = match.group(1)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def _parse_transcript_lines(path: Path) -> list[tuple[int, dict[str, Any]]]:
    rows: list[tuple[int, dict[str, Any]]] = []
    with path.open(encoding="utf-8") as handle:
        for line_no, line in enumerate(handle, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                rows.append((line_no, json.loads(line)))
            except json.JSONDecodeError:
                continue
    return rows


def _message_text(row: dict[str, Any]) -> str:
    message = row.get("message", {})
    content = message.get("content", [])
    chunks: list[str] = []
    if isinstance(content, list):
        for part in content:
            if not isinstance(part, dict):
                continue
            if part.get("type") == "text" and part.get("text"):
                chunks.append(str(part["text"]))
    elif isinstance(content, str):
        chunks.append(content)
    return _clean_message_text("\n".join(chunks))


def is_durable_text(text: str) -> bool:
    if len(text) < 12:
        return False
    if NOISE_USER_RE.match(text):
        return False
    if contains_sensitive(text):
        return False
    if any(marker in text for marker in SKIP_TOPIC_MARKERS):
        return False
    if "?" in text or "？" in text:
        # Questions are usually requests, unless they also contain durable preferences.
        if not any(marker in text for marker in DURABLE_MARKERS):
            return False
    return any(marker in text for marker in DURABLE_MARKERS)


def distill_candidates(candidates: list[CaptureCandidate]) -> tuple[str, str, list[str]] | None:
    if not candidates:
        return None

    bullets: list[str] = []
    for item in candidates:
        sentence = item.text.strip(" \n-")
        if not sentence:
            continue
        if len(sentence) > 180:
            sentence = sentence[:177] + "..."
        prefix = "用户" if item.role == "user" else "助手结论"
        bullets.append(f"- **{prefix}**：{sentence}")

    if not bullets:
        return None

    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    title = f"自动捕获 {now}"
    tags = ["auto_capture"]
    if any("项目" in c.text or "AI Memory" in c.text for c in candidates):
        tags.append("项目")
    if any("偏好" in c.text or "习惯" in c.text for c in candidates):
        tags.append("偏好")

    body_lines = [
        "# 自动捕获（蒸馏）",
        "",
        *bullets,
        "",
        "说明：由 Cursor 全局 hook 从对话 transcript 自动提取，已过滤问答噪音和敏感信息。",
        "",
    ]
    body = "\n".join(body_lines)
    return title, body, tags


def extract_candidates(path: Path, *, start_line: int = 0) -> tuple[list[CaptureCandidate], int]:
    candidates: list[CaptureCandidate] = []
    last_line = start_line
    for line_no, row in _parse_transcript_lines(path):
        last_line = line_no
        if line_no <= start_line:
            continue
        role = row.get("role")
        if role not in {"user", "assistant"}:
            continue
        text = _message_text(row)
        if not text:
            continue
        if role == "user":
            if is_durable_text(text):
                candidates.append(CaptureCandidate(role="user", text=text, line_no=line_no))
        else:
            # Keep only short, conclusion-like assistant text tied to durable user input.
            if len(text) <= 280 and any(marker in text for marker in ("决定", "方案", "默认", "偏好", "结论", "建议")):
                candidates.append(CaptureCandidate(role="assistant", text=text, line_no=line_no))
    return candidates, last_line


def _state_path(root: Path) -> Path:
    return root / "tools" / ".auto_capture_state.json"


def _load_state(root: Path) -> dict[str, Any]:
    path = _state_path(root)
    if not path.is_file():
        return {"conversations": {}}
    return json.loads(path.read_text(encoding="utf-8"))


def _save_state(root: Path, state: dict[str, Any]) -> None:
    path = _state_path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def run_auto_capture(payload: dict[str, Any], *, root: Path | None = None) -> dict[str, Any]:
    root = (root or repo_root()).resolve()
    event = payload.get("hook_event_name") or payload.get("event") or ""

    if event == "stop" and payload.get("status") not in {None, "completed"}:
        return {"ok": True, "skipped": "stop not completed"}

    transcript_path = payload.get("transcript_path") or payload.get("CURSOR_TRANSCRIPT_PATH")
    conversation_id = str(payload.get("conversation_id") or payload.get("session_id") or "unknown")
    generation_id = str(payload.get("generation_id") or "")

    if not transcript_path:
        return {"ok": True, "skipped": "no transcript_path"}

    path = Path(transcript_path)
    if not path.is_file():
        return {"ok": True, "skipped": "transcript missing"}

    state = _load_state(root)
    conversations = state.setdefault("conversations", {})
    entry = conversations.setdefault(conversation_id, {"line_offset": 0, "last_generation_id": ""})

    # Avoid double capture for the same generation on both stop and sessionEnd.
    if generation_id and entry.get("last_generation_id") == generation_id and event == "stop":
        return {"ok": True, "skipped": "already captured generation"}

    start_line = int(entry.get("line_offset", 0))
    candidates, last_line = extract_candidates(path, start_line=start_line)
    distilled = distill_candidates(candidates)
    if distilled is None:
        entry["line_offset"] = last_line
        if generation_id:
            entry["last_generation_id"] = generation_id
        _save_state(root, state)
        return {"ok": True, "skipped": "no durable content"}

    title, body, tags = distilled
    roots = payload.get("workspace_roots") or []
    if roots:
        body = body + f"\n**工作区**：{', '.join(str(r) for r in roots)}\n"
    store = MemoryStore(root)
    written = store.write_inbox(title, body, tags=tags, source="auto_capture")
    processed = store.process_inbox()

    entry["line_offset"] = last_line
    if generation_id:
        entry["last_generation_id"] = generation_id
    entry["updated"] = today_str()
    _save_state(root, state)

    return {
        "ok": True,
        "event": event,
        "inbox": written,
        "processed": processed,
        "candidates": len(candidates),
    }