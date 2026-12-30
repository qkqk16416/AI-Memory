from __future__ import annotations

import shutil
import uuid
from dataclasses import dataclass
from pathlib import Path

from memory_core.classify import classify_type
from memory_core.constants import LIST_CATEGORIES, TYPE_TO_DIR
from memory_core.frontmatter import (
    MemoryNote,
    dump_markdown,
    parse_markdown,
    validate_meta,
)
from memory_core.merge import merge_bodies, should_merge
from memory_core.paths import assert_writable_relative, iter_memory_files, repo_root
from memory_core.textutil import contains_sensitive, pick_note_filename, safe_filename, summarize, today_str


@dataclass
class SearchHit:
    id: str
    title: str
    type: str
    path: str
    summary: str

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "type": self.type,
            "path": self.path,
            "summary": self.summary,
        }


class MemoryStore:
    def __init__(self, root: Path | None = None) -> None:
        self.root = (root or repo_root()).resolve()

    def _read_path(self, path: Path) -> MemoryNote:
        note = parse_markdown(path.read_text(encoding="utf-8"), path=str(path.relative_to(self.root)))
        return note

    def _all_notes(self) -> list[MemoryNote]:
        notes: list[MemoryNote] = []
        for path in iter_memory_files(self.root):
            try:
                notes.append(self._read_path(path))
            except ValueError:
                continue
        return notes

    def find_by_id(self, memory_id: str) -> MemoryNote | None:
        for note in self._all_notes():
            if note.id == memory_id:
                return note
        return None

    def find_path_by_id(self, memory_id: str) -> Path | None:
        for path in iter_memory_files(self.root):
            try:
                note = self._read_path(path)
            except ValueError:
                continue
            if note.id == memory_id:
                return path
        return None

    def search_memory(self, query: str) -> list[dict]:
        q = query.strip().lower()
        if not q:
            return []
        hits: list[SearchHit] = []
        for path in iter_memory_files(self.root):
            rel = str(path.relative_to(self.root)).replace("\\", "/")
            try:
                note = self._read_path(path)
            except ValueError:
                continue
            blob = " ".join(
                [
                    path.name,
                    note.title,
                    " ".join(map(str, note.meta.get("tags", []))),
                    note.body,
                ]
            ).lower()
            if q in blob:
                hits.append(
                    SearchHit(
                        id=note.id,
                        title=note.title,
                        type=note.type,
                        path=rel,
                        summary=summarize(note.body),
                    )
                )
        return [h.to_dict() for h in hits]

    def read_memory(self, memory_id: str | None = None, rel_path: str | None = None) -> dict:
        if memory_id:
            path = self.find_path_by_id(memory_id)
            if path is None:
                raise FileNotFoundError(f"Memory not found for id: {memory_id}")
            note = self._read_path(path)
            return {
                "found": True,
                "path": str(path.relative_to(self.root)).replace("\\", "/"),
                "content": dump_markdown(note.meta, note.body),
            }
        if rel_path:
            target = assert_writable_relative(rel_path, self.root)
            if not target.is_file():
                raise FileNotFoundError(f"Memory file not found: {rel_path}")
            note = self._read_path(target)
            return {
                "found": True,
                "path": rel_path.replace("\\", "/"),
                "content": dump_markdown(note.meta, note.body),
            }
        raise ValueError("Provide memory_id or rel_path")

    def list_memory(self, category: str | None = None) -> list[dict]:
        if category:
            folder = LIST_CATEGORIES.get(category)
            if folder is None:
                raise ValueError(f"Unknown category: {category}")
            prefix = self.root / folder
            paths = sorted(prefix.rglob("*.md")) if prefix.is_dir() else []
        else:
            paths = list(iter_memory_files(self.root))

        items: list[dict] = []
        for path in paths:
            try:
                note = self._read_path(path)
            except ValueError:
                continue
            items.append(
                {
                    "id": note.id,
                    "title": note.title,
                    "type": note.type,
                    "status": note.status,
                    "path": str(path.relative_to(self.root)).replace("\\", "/"),
                }
            )
        return items

    def _write_note(self, rel_path: str, meta: dict, body: str) -> str:
        if contains_sensitive(body) or contains_sensitive(str(meta)):
            raise ValueError("Refusing to write sensitive content")
        missing = validate_meta(meta)
        if missing:
            raise ValueError(f"Missing required fields: {', '.join(missing)}")
        target = assert_writable_relative(rel_path, self.root)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(dump_markdown(meta, body), encoding="utf-8")
        return str(target.relative_to(self.root)).replace("\\", "/")

    def write_inbox(
        self,
        title: str,
        body: str,
        *,
        memory_id: str | None = None,
        tags: list | None = None,
        source: str = "cursor",
    ) -> dict:
        if not title or not str(title).strip():
            raise ValueError("Missing required fields: title")
        if not body or not str(body).strip():
            raise ValueError("Missing required fields: body")
        note_id = memory_id or f"inbox-{uuid.uuid4().hex[:12]}"
        meta = {
            "id": note_id,
            "type": "inbox",
            "title": title.strip(),
            "tags": tags or [],
            "updated": today_str(),
            "source": source,
            "status": "active",
        }
        inbox_dir = self.root / "00-Inbox"
        filename = pick_note_filename(title.strip(), inbox_dir)
        rel = f"00-Inbox/{filename}"
        written = self._write_note(rel, meta, body if body.startswith("\n") else f"\n{body.strip()}\n")
        return {"ok": True, "id": note_id, "path": written}

    def upsert_memory(self, meta: dict, body: str) -> dict:
        missing = validate_meta(meta)
        if missing:
            raise ValueError(f"Missing required fields: {', '.join(missing)}")
        memory_type = str(meta["type"])
        if memory_type == "inbox":
            raise ValueError("Use write_inbox for inbox notes")
        folder = TYPE_TO_DIR.get(memory_type)
        if folder is None:
            raise ValueError(f"Unsupported type: {memory_type}")

        meta = dict(meta)
        meta["updated"] = today_str()
        note_id = str(meta["id"])
        existing_path = self.find_path_by_id(note_id)
        if existing_path:
            rel = str(existing_path.relative_to(self.root)).replace("\\", "/")
        else:
            target_dir = self.root / folder
            filename = pick_note_filename(str(meta["title"]), target_dir)
            rel = f"{folder}/{filename}"
        written = self._write_note(rel, meta, body if body.startswith("\n") else f"\n{body.strip()}\n")
        return {"ok": True, "id": note_id, "path": written, "created": existing_path is None}

    def archive_memory(self, memory_id: str) -> dict:
        path = self.find_path_by_id(memory_id)
        if path is None:
            raise FileNotFoundError(f"Memory not found for id: {memory_id}")
        rel = path.relative_to(self.root)
        target = self.root / "06-Archive" / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        note = self._read_path(path)
        note.meta["status"] = "archived"
        note.meta["updated"] = today_str()
        target.write_text(dump_markdown(note.meta, note.body), encoding="utf-8")
        path.unlink()
        return {
            "ok": True,
            "id": memory_id,
            "path": str(target.relative_to(self.root)).replace("\\", "/"),
        }

    def process_inbox(self) -> dict:
        inbox_dir = self.root / "00-Inbox"
        processed: list[dict] = []
        needs_review: list[dict] = []

        for path in sorted(inbox_dir.glob("*.md")):
            try:
                note = self._read_path(path)
            except ValueError:
                continue
            if note.status == "archived":
                continue

            target_type = classify_type(note)
            if target_type is None:
                note.meta["status"] = "needs_review"
                note.meta["updated"] = today_str()
                path.write_text(dump_markdown(note.meta, note.body), encoding="utf-8")
                needs_review.append({"id": note.id, "path": str(path.relative_to(self.root))})
                continue

            incoming = MemoryNote(
                meta={**note.meta, "type": target_type, "status": "active", "source": note.meta.get("source", "python")},
                body=note.body,
            )
            incoming.meta["updated"] = today_str()

            merged = False
            for formal_path in iter_memory_files(self.root):
                if formal_path.parent.name.startswith("00-") or "06-Archive" in str(formal_path):
                    continue
                try:
                    existing = self._read_path(formal_path)
                except ValueError:
                    continue
                if existing.type != target_type:
                    continue
                if should_merge(existing, incoming):
                    existing.meta["updated"] = today_str()
                    if incoming.meta.get("source"):
                        existing.meta.setdefault("merged_sources", [])
                        src = incoming.meta.get("source")
                        if src not in existing.meta["merged_sources"]:
                            existing.meta["merged_sources"].append(src)
                    existing.body = merge_bodies(existing.body, incoming.body)
                    formal_path.write_text(
                        dump_markdown(existing.meta, existing.body),
                        encoding="utf-8",
                    )
                    archive_target = self.root / "06-Archive" / "inbox" / path.name
                    shutil.move(str(path), str(archive_target))
                    processed.append(
                        {
                            "id": note.id,
                            "action": "merged",
                            "into": str(formal_path.relative_to(self.root)),
                        }
                    )
                    merged = True
                    break

            if merged:
                continue

            folder = TYPE_TO_DIR[target_type]
            target_dir = self.root / folder
            filename = pick_note_filename(note.title, target_dir)
            rel = f"{folder}/{filename}"
            self._write_note(rel, incoming.meta, incoming.body)
            archive_target = self.root / "06-Archive" / "inbox" / path.name
            shutil.move(str(path), str(archive_target))
            processed.append({"id": note.id, "action": "created", "path": rel})

        return {"processed": processed, "needs_review": needs_review}