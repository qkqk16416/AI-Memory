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