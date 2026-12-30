from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

import yaml

from memory_core.constants import MEMORY_STATUSES, MEMORY_TYPES

FRONT_MATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n?", re.DOTALL)


@dataclass
class MemoryNote:
    meta: dict[str, Any]
    body: str
    path: str | None = None

    @property
    def id(self) -> str:
        return str(self.meta.get("id", ""))

    @property
    def title(self) -> str:
        return str(self.meta.get("title", ""))

    @property
    def type(self) -> str:
        return str(self.meta.get("type", ""))

    @property
    def status(self) -> str:
        return str(self.meta.get("status", "active"))


def parse_markdown(text: str, path: str | None = None) -> MemoryNote:
    match = FRONT_MATTER_RE.match(text)
    if not match:
        raise ValueError("Missing YAML front matter")
    meta = yaml.safe_load(match.group(1)) or {}
    body = text[match.end() :]
    if not isinstance(meta, dict):
        raise ValueError("Front matter must be a mapping")
    return MemoryNote(meta=meta, body=body, path=path)


def dump_markdown(meta: dict[str, Any], body: str) -> str:
    header = yaml.safe_dump(meta, allow_unicode=True, sort_keys=False).strip()
    normalized_body = body if body.startswith("\n") or not body else "\n" + body
    if not normalized_body.endswith("\n"):
        normalized_body += "\n"
    return f"---\n{header}\n---{normalized_body}"


def validate_meta(meta: dict[str, Any], *, require_all: bool = True) -> list[str]:
    required = ("id", "type", "title", "tags", "updated", "source", "status")
    missing: list[str] = []
    for key in required:
        if key not in meta or meta[key] in (None, ""):
            if require_all:
                missing.append(key)
    if not missing and meta.get("type") not in MEMORY_TYPES:
        missing.append("type")
    if not missing and meta.get("status") not in MEMORY_STATUSES:
        missing.append("status")
    if not missing and not isinstance(meta.get("tags"), list):
        missing.append("tags")
    return missing