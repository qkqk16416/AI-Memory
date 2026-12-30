from __future__ import annotations

from memory_core.frontmatter import MemoryNote
from memory_core.textutil import normalize_title, title_keywords


def titles_similar(a: str, b: str) -> bool:
    na, nb = normalize_title(a), normalize_title(b)
    if not na or not nb:
        return False
    return na == nb or na in nb or nb in na


def tags_overlap(a: list, b: list) -> bool:
    sa = {str(x) for x in a}
    sb = {str(x) for x in b}
    return len(sa & sb) >= 2


def keyword_overlap(a: str, b: str) -> bool:
    return bool(title_keywords(a) & title_keywords(b))


def should_merge(existing: MemoryNote, incoming: MemoryNote) -> bool:
    if existing.id and incoming.id and existing.id == incoming.id:
        return True
    if existing.type != incoming.type:
        return False
    if titles_similar(existing.title, incoming.title):
        return True
    if tags_overlap(existing.meta.get("tags", []), incoming.meta.get("tags", [])):
        return True
    if keyword_overlap(existing.title, incoming.title):
        return True
    return False


def merge_bodies(existing_body: str, incoming_body: str) -> str:
    existing_body = existing_body.strip()
    incoming_body = incoming_body.strip()
    if not incoming_body:
        return existing_body + "\n"
    if incoming_body in existing_body:
        return existing_body + "\n"
    block = f"\n\n## 合并自收件箱 ({incoming_body.splitlines()[0][:40]})\n\n{incoming_body}\n"
    return existing_body + block