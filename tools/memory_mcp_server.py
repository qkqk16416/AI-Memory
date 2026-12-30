from __future__ import annotations

import json
import sys
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from mcp.server.mcpserver import MCPServer

from memory_core.store import MemoryStore

mcp = MCPServer("ai-memory")
store = MemoryStore()


@mcp.tool()
def search_memory(query: str) -> str:
    """Search memories by keyword across filename, title, tags, and body."""
    return json.dumps(store.search_memory(query), ensure_ascii=False, indent=2)


@mcp.tool()
def read_memory(memory_id: str | None = None, rel_path: str | None = None) -> str:
    """Read a memory by id or repository-relative Markdown path."""
    try:
        return json.dumps(store.read_memory(memory_id=memory_id, rel_path=rel_path), ensure_ascii=False, indent=2)
    except (FileNotFoundError, ValueError) as exc:
        return json.dumps({"found": False, "error": str(exc)}, ensure_ascii=False, indent=2)


@mcp.tool()
def list_memory(category: str | None = None) -> str:
    """List memories. Optional category: inbox, profile, projects, knowledge, conversations, people, archive."""
    try:
        return json.dumps(store.list_memory(category=category), ensure_ascii=False, indent=2)
    except ValueError as exc:
        return json.dumps({"error": str(exc)}, ensure_ascii=False, indent=2)


@mcp.tool()
def write_inbox(
    title: str,
    body: str,
    memory_id: str | None = None,
    tags: list[str] | None = None,
    source: str = "cursor",
) -> str:
    """Write a new raw memory into 00-Inbox."""
    try:
        return json.dumps(
            store.write_inbox(title, body, memory_id=memory_id, tags=tags, source=source),
            ensure_ascii=False,
            indent=2,
        )
    except ValueError as exc:
        return json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False, indent=2)


@mcp.tool()
def upsert_memory(meta_json: str, body: str) -> str:
    """Create or update a formal memory. meta_json is a JSON object string with required front matter fields."""
    import json as _json

    try:
        meta = _json.loads(meta_json)
        if not isinstance(meta, dict):
            raise ValueError("meta_json must decode to an object")
        return json.dumps(store.upsert_memory(meta, body), ensure_ascii=False, indent=2)
    except (ValueError, _json.JSONDecodeError) as exc:
        return json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False, indent=2)


@mcp.tool()
def archive_memory(memory_id: str) -> str:
    """Move a memory into 06-Archive and mark it archived."""
    try:
        return json.dumps(store.archive_memory(memory_id), ensure_ascii=False, indent=2)
    except FileNotFoundError as exc:
        return json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    mcp.run()