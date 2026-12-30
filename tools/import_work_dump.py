from __future__ import annotations

import argparse
import re
import sys
import uuid
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from memory_core.store import MemoryStore
from memory_core.textutil import slugify, today_str

SECTION_RE = re.compile(r"^##\s+(.+)$", re.MULTILINE)


def split_sections(text: str) -> list[tuple[str, str]]:
    matches = list(SECTION_RE.finditer(text))
    if not matches:
        return [("工作记录", text.strip())]

    sections: list[tuple[str, str]] = []
    if matches[0].start() > 0:
        head = text[: matches[0].start()].strip()
        if head:
            sections.append(("概要", head))

    for index, match in enumerate(matches):
        title = match.group(1).strip()
        start = match.end()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        body = text[start:end].strip()
        if body:
            sections.append((title, body))
    return sections


def import_file(store: MemoryStore, path: Path, *, split: bool) -> list[dict]:
    raw = path.read_text(encoding="utf-8")
    base_title = path.stem
    created: list[dict] = []

    chunks = split_sections(raw) if split else [(base_title, raw)]
    for title, body in chunks:
        note_title = f"{base_title} — {title}" if split and len(chunks) > 1 else base_title
        note_id = f"import-{uuid.uuid4().hex[:10]}"
        body_md = f"\n# {note_title}\n\n{body}\n"
        result = store.write_inbox(
            note_title,
            body_md,
            memory_id=note_id,
            tags=["import", "工作", "2026"],
            source="import",
        )
        created.append(result)
    return created


def main() -> int:
    parser = argparse.ArgumentParser(description="Import work dump files into 00-Inbox")
    parser.add_argument(
        "--dir",
        type=Path,
        default=None,
        help="Directory with .md/.txt files (default: 00-Inbox/imports)",
    )
    parser.add_argument(
        "--no-split",
        action="store_true",
        help="Do not split on ## headings; one file -> one inbox note",
    )
    args = parser.parse_args()

    root = Path(__file__).resolve().parents[1]
    import_dir = args.dir or (root / "00-Inbox" / "imports")
    if not import_dir.is_dir():
        print(f"Import directory not found: {import_dir}")
        return 1

    store = MemoryStore(root)
    files = sorted([*import_dir.glob("*.md"), *import_dir.glob("*.txt")])
    files = [f for f in files if f.name.upper() != "README.MD"]
    if not files:
        print(f"No .md/.txt files in {import_dir}")
        return 0

    total = 0
    for path in files:
        results = import_file(store, path, split=not args.no_split)
        total += len(results)
        print(f"{path.name}: {len(results)} note(s)")

    print(f"Imported {total} inbox note(s). Run: python tools/process_inbox.py")
    print(f"Date tag baseline: {today_str()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())