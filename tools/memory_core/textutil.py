from __future__ import annotations

import re
import unicodedata
from datetime import date

PUNCT_RE = re.compile(r"[\s\W_]+", re.UNICODE)
HAN_RE = re.compile(r"[\u4e00-\u9fff]{2,}")
TOKEN_RE = re.compile(r"[A-Za-z0-9]{2,}")


def today_str() -> str:
    return date.today().isoformat()


def normalize_title(title: str) -> str:
    return PUNCT_RE.sub("", title).lower()


def title_keywords(title: str) -> set[str]:
    cleaned = PUNCT_RE.sub(" ", title)
    keywords = set(HAN_RE.findall(cleaned))
    keywords.update(m.lower() for m in TOKEN_RE.findall(cleaned))
    return {k for k in keywords if len(k) >= 2}


INVALID_FILENAME_RE = re.compile(r'[<>:"/\\|?*]')
DRAFT_H1_RE = re.compile(r"^H1\s+(.+)$", re.MULTILINE)


def pick_note_filename(title: str, directory: Path, *, skip: Path | None = None) -> str:
    """Return a unique `{name}.md` basename under directory (readable title)."""
    base = safe_filename(title)
    candidate = directory / f"{base}.md"
    if not candidate.exists() or (skip and candidate.resolve() == skip.resolve()):
        return f"{base}.md"
    index = 2
    while True:
        name = f"{base} ({index}).md"
        path = directory / name
        if not path.exists() or (skip and path.resolve() == skip.resolve()):
            return name
        index += 1


def safe_filename(title: str, *, max_len: int = 72) -> str:
    """Human-readable file name (keeps Chinese); safe on Windows."""
    name = INVALID_FILENAME_RE.sub("-", title)
    name = name.replace(":", "：").strip().strip(".")
    name = re.sub(r"\s+", " ", name)
    if len(name) > max_len:
        name = name[:max_len].rstrip()
    return name or "未命名"


def draft_title_from_body(body: str, fallback: str) -> str:
    match = DRAFT_H1_RE.search(body)
    if match:
        return match.group(1).strip()
    return fallback


def slugify(text: str, fallback: str = "memory") -> str:
    ascii_part = re.sub(r"[^a-zA-Z0-9]+", "-", unicodedata.normalize("NFKD", text))
    ascii_part = ascii_part.strip("-").lower()
    if ascii_part:
        return ascii_part[:80]
    han = "".join(HAN_RE.findall(text))[:40]
    if han:
        return f"note-{han}"
    return fallback


def summarize(text: str, limit: int = 160) -> str:
    flat = re.sub(r"\s+", " ", text).strip()
    if len(flat) <= limit:
        return flat
    return flat[: limit - 1] + "…"


def contains_sensitive(text: str) -> bool:
    lowered = text.lower()
    from memory_core.constants import SENSITIVE_PATTERNS

    return any(p in lowered for p in SENSITIVE_PATTERNS)