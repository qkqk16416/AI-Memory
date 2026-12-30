from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from memory_core.store import MemoryStore
from memory_core.textutil import draft_title_from_body, safe_filename, today_str

KNOWLEDGE_DIR = "03-Knowledge/桌面知识文档"

SOURCE_ROOT = Path(r"C:\Users\ECCOM\Desktop\知识文档")
SKIP_DIRS = {"_render_agent", "course-to-docm", "__pycache__"}
SKIP_EXT = {".png", ".py", ".pyc", ".ps1", ".bat"}
MAX_BODY_CHARS = 12000
TEXT_EXT = {".md", ".txt"}
OFFICE_EXT = {".docx", ".docm", ".doc"}
PDF_EXT = {".pdf"}


def extract_text(path: Path) -> str:
    ext = path.suffix.lower()
    if ext in TEXT_EXT:
        return path.read_text(encoding="utf-8", errors="replace")
    if ext in OFFICE_EXT:
        if ext != ".doc":
            try:
                import mammoth

                with path.open("rb") as handle:
                    result = mammoth.extract_raw_text(handle)
                text = (result.value or "").strip()
                if text:
                    return text
            except Exception:
                pass
        if ext in {".doc", ".docm", ".docx"}:
            try:
                import win32com.client  # type: ignore

                word = win32com.client.Dispatch("Word.Application")
                word.Visible = False
                doc = word.Documents.Open(str(path.resolve()))
                text = doc.Content.Text
                doc.Close(False)
                word.Quit()
                return str(text).strip()
            except Exception:
                return ""
        return ""
    if ext in PDF_EXT:
        try:
            from pypdf import PdfReader

            reader = PdfReader(str(path))
            parts = []
            for page in reader.pages[:40]:
                parts.append(page.extract_text() or "")
            return "\n".join(parts).strip()
        except Exception:
            return ""
    return ""


def distill_body(title: str, raw: str, source: Path) -> str:
    raw = re.sub(r"\n{3,}", "\n\n", raw).strip()
    if len(raw) > MAX_BODY_CHARS:
        raw = raw[: MAX_BODY_CHARS - 80] + "\n\n…（正文过长，已截断；完整版见桌面源文件）"
    return (
        f"# {title}\n\n"
        f"**来源**：`{source}`（桌面知识文档，归纳入库于 {today_str()}）\n\n"
        f"{raw}\n"
    )


def doc_id_for(path: Path) -> str:
    rel = path.relative_to(SOURCE_ROOT).as_posix()
    digest = hashlib.sha1(rel.encode("utf-8")).hexdigest()[:16]
    return f"knowledge-doc-{digest}"


def display_title(path: Path, raw: str) -> str:
    stem = path.stem
    if re.match(r"ch\d+", stem, re.I):
        return draft_title_from_body(raw, stem)
    return stem


def note_relpath(title: str, taken: set[str]) -> str:
    base = safe_filename(title)
    candidate = f"{KNOWLEDGE_DIR}/{base}.md"
    if candidate not in taken:
        taken.add(candidate)
        return candidate
    index = 2
    while True:
        candidate = f"{KNOWLEDGE_DIR}/{base} ({index}).md"
        if candidate not in taken:
            taken.add(candidate)
            return candidate
        index += 1


def tags_for(path: Path, title: str) -> list[str]:
    tags = ["知识文档", "藏经阁", "import"]
    name = title + path.as_posix()
    mapping = {
        "AI Agent": "AI Agent",
        "MCP": "MCP",
        "性能": "性能优化",
        "异常监控": "监控",
        "微前端": "微前端",
        "设计模式": "设计模式",
        "低代码": "低代码",
        "知识模板": "知识模板",
        "需求到方案": "需求分析",
        "视频交互": "视频",
    }
    for key, tag in mapping.items():
        if key in name:
            tags.append(tag)
    return list(dict.fromkeys(tags))


def iter_source_files() -> list[Path]:
    files: list[Path] = []
    for path in sorted(SOURCE_ROOT.rglob("*")):
        if not path.is_file():
            continue
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.suffix.lower() in SKIP_EXT:
            continue
        if path.suffix.lower() in TEXT_EXT | OFFICE_EXT | PDF_EXT:
            files.append(path)
    return files


def main() -> int:
    if not SOURCE_ROOT.is_dir():
        print(f"Source not found: {SOURCE_ROOT}")
        return 1

    store = MemoryStore()
    created = 0
    skipped = 0
    taken_paths: set[str] = set()

    for path in iter_source_files():
        raw = extract_text(path)
        if not raw or len(raw.strip()) < 80:
            print(f"SKIP (no text): {path.name}")
            skipped += 1
            continue

        title = display_title(path, raw)
        note_id = doc_id_for(path)
        meta = {
            "id": note_id,
            "type": "knowledge",
            "title": title,
            "tags": tags_for(path, title),
            "updated": today_str(),
            "source": "import",
            "status": "active",
        }
        body = distill_body(title, raw, path)
        rel_path = note_relpath(title, taken_paths)
        store._write_note(rel_path, meta, body)
        created += 1
        print(f"OK: {path.relative_to(SOURCE_ROOT)}")

    print(f"\nImported {created} knowledge notes, skipped {skipped}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())