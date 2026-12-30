from __future__ import annotations

import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "tools"
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))


@pytest.fixture()
def memory_root(tmp_path: Path) -> Path:
    for name in (
        "00-Inbox",
        "01-Profile",
        "02-Projects",
        "03-Knowledge",
        "04-Conversations",
        "05-People",
        "06-Archive/inbox",
    ):
        (tmp_path / name).mkdir(parents=True, exist_ok=True)

    sample = ROOT / "01-Profile" / "communication-style.md"
    shutil.copy(sample, tmp_path / "01-Profile" / "communication-style.md")
    return tmp_path