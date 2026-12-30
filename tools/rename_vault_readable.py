from __future__ import annotations

import sys
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from memory_core.frontmatter import dump_markdown, parse_markdown
from memory_core.paths import is_memory_markdown, repo_root
from memory_core.textutil import pick_note_filename, safe_filename

SKIP_NAMES = frozenset({"README.md", "目录说明.md"})


def main() -> int:
    root = repo_root()
    moved: list[tuple[str, str]] = []

    dirs_with_files: dict[Path, list[Path]] = {}
    for path in root.rglob("*.md"):
        if not is_memory_markdown(path, root):
            continue
        if path.name in SKIP_NAMES:
            continue
        if path.name == ".gitkeep":
            continue
        dirs_with_files.setdefault(path.parent, []).append(path)

    for directory in sorted(dirs_with_files, key=lambda p: str(p)):
        for path in sorted(dirs_with_files[directory], key=lambda p: p.name):
            try:
                note = parse_markdown(path.read_text(encoding="utf-8"))
            except ValueError:
                continue
            title = str(note.meta.get("title") or path.stem).strip()
            if not title:
                continue
            new_name = pick_note_filename(title, directory, skip=path)
            if path.name == new_name:
                continue
            dest = directory / new_name
            dest.write_text(dump_markdown(note.meta, note.body), encoding="utf-8")
            path.unlink(missing_ok=True)
            rel_old = path.relative_to(root).as_posix()
            rel_new = dest.relative_to(root).as_posix()
            moved.append((rel_old, rel_new))
            print(f"{rel_old} -> {rel_new}")

    print(f"\nRenamed {len(moved)} file(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())