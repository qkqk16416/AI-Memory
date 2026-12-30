from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TOOLS = ROOT / "tools"
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from memory_core.auto_capture import run_auto_capture


def main() -> int:
    raw = sys.stdin.read()
    if not raw.strip():
        print(json.dumps({"ok": True, "skipped": "empty stdin"}))
        return 0
    payload = json.loads(raw)
    if not payload.get("transcript_path") and os.environ.get("CURSOR_TRANSCRIPT_PATH"):
        payload["transcript_path"] = os.environ["CURSOR_TRANSCRIPT_PATH"]
    result = run_auto_capture(payload, root=ROOT)
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())