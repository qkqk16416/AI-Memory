from __future__ import annotations

from memory_core.constants import CLASSIFY_KEYWORDS, MEMORY_TYPES
from memory_core.frontmatter import MemoryNote


def classify_type(note: MemoryNote) -> str | None:
    explicit = note.type
    if explicit in MEMORY_TYPES and explicit != "inbox":
        return explicit

    haystack = f"{note.title}\n{note.body}\n{' '.join(map(str, note.meta.get('tags', [])))}"
    scores: dict[str, int] = {}
    for memory_type, keywords in CLASSIFY_KEYWORDS.items():
        scores[memory_type] = sum(1 for kw in keywords if kw in haystack)

    best_type = max(scores, key=scores.get)
    best_score = scores[best_type]
    if best_score == 0:
        return None

    tied = [t for t, s in scores.items() if s == best_score]
    if len(tied) > 1:
        return None
    return best_type