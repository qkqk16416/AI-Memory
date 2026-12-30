from __future__ import annotations

from pathlib import Path

from memory_core.constants import BLOCKED_WRITE_PARTS, WRITE_ALLOWED_PREFIXES


def repo_root() -> Path:
    return Path(__file__).resolve().parent.parent.parent


def is_memory_markdown(path: Path, root: Path) -> bool:
    try:
        rel = path.resolve().relative_to(root.resolve())
    except ValueError:
        return False
    if rel.suffix.lower() != ".md":
        return False
    if path.name.startswith("."):
        return False
    parts = rel.parts
    if not parts:
        return False
    if parts[0] in BLOCKED_WRITE_PARTS:
        return False
    return parts[0] in WRITE_ALLOWED_PREFIXES


def assert_writable_relative(rel_path: str, root: Path) -> Path:
    rel = Path(rel_path.replace("\\", "/"))
    if rel.is_absolute():
        raise ValueError("Absolute paths are not allowed")
    if ".." in rel.parts:
        raise ValueError("Path traversal is not allowed")
    target = (root / rel).resolve()
    root_resolved = root.resolve()
    try:
        target.relative_to(root_resolved)
    except ValueError as exc:
        raise ValueError("Path is outside the repository") from exc
    if target.suffix.lower() != ".md":
        raise ValueError("Only Markdown memory files can be written")
    parts = rel.parts
    if not parts or parts[0] in BLOCKED_WRITE_PARTS:
        raise ValueError("Writing to this location is not allowed")
    allowed = False
    for prefix in WRITE_ALLOWED_PREFIXES:
        if parts[0] == prefix or str(rel).startswith(prefix + "/"):
            allowed = True
            break
    if not allowed:
        raise ValueError("Writing to this location is not allowed")
    return target


def iter_memory_files(root: Path):
    for prefix in WRITE_ALLOWED_PREFIXES:
        base = root / prefix
        if not base.is_dir():
            continue
        for path in sorted(base.rglob("*.md")):
            if is_memory_markdown(path, root):
                yield path