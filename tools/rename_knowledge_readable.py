from __future__ import annotations

import re
import sys
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from memory_core.frontmatter import dump_markdown, parse_markdown
from memory_core.textutil import safe_filename

ROOT = Path(__file__).resolve().parents[1]
KNOWLEDGE = ROOT / "03-Knowledge"
TARGET = KNOWLEDGE / "桌面知识文档"
HASH_NAME = re.compile(r"^[a-z0-9-]+-[0-9a-f]{8}\.md$", re.I)


def main() -> int:
    TARGET.mkdir(parents=True, exist_ok=True)
    taken: set[str] = set()
    removed: list[Path] = []

    for path in sorted(KNOWLEDGE.glob("*.md")):
        name = path.name
        if name in {"2026-work-git-evidence.md", "engineering-knowledge-2026.md"}:
            continue
        if not (HASH_NAME.match(name) or name.startswith(("draft-", "note-", "agent", "ai-agent", "cursor-", "erp-", "v2-", "xx-")) or "index" in name):
            if path.parent == KNOWLEDGE and name not in {"2026-work-git-evidence.md", "engineering-knowledge-2026.md"}:
                pass  # still try migrate old short names

        try:
            note = parse_markdown(path.read_text(encoding="utf-8"))
        except ValueError:
            continue

        title = str(note.meta.get("title") or path.stem)
        base = safe_filename(title)
        dest = TARGET / f"{base}.md"
        counter = 2
        while dest.name in taken or (dest.exists() and dest.resolve() != path.resolve()):
            dest = TARGET / f"{base} ({counter}).md"
            counter += 1
        taken.add(dest.name)

        note.meta["title"] = title
        dest.write_text(dump_markdown(note.meta, note.body), encoding="utf-8")
        if path.resolve() != dest.resolve():
            removed.append(path)
        print(f"{name} -> 桌面知识文档/{dest.name}")

    for path in removed:
        path.unlink(missing_ok=True)

    index = KNOWLEDGE / "桌面知识文档-索引.md"
    if (KNOWLEDGE / "desktop-knowledge-index-f8a2b1c0.md").is_file():
        (KNOWLEDGE / "desktop-knowledge-index-f8a2b1c0.md").unlink(missing_ok=True)
    if index.is_file():
        pass
    else:
        old_index = None
        for p in KNOWLEDGE.glob("*索引*.md"):
            old_index = p
            break
        if old_index and old_index != index:
            content = old_index.read_text(encoding="utf-8")
            content = content.replace("03-Knowledge/*-{hash}.md", "03-Knowledge/桌面知识文档/*.md")
            index.write_text(content, encoding="utf-8")
            if old_index.name != index.name:
                old_index.unlink(missing_ok=True)

    print(f"\nDone. Files in {TARGET}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())