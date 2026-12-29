"""Minimal local audit trail for agent tool activity; never records arguments or results."""

from __future__ import annotations

import json
import os
import threading
from datetime import datetime, timezone
from pathlib import Path

if os.getenv("LOCALAPPDATA"):
    DATA_DIR = Path(os.environ["LOCALAPPDATA"]) / "BRUNO AERO" / "JARVIS"
else:
    DATA_DIR = Path.home() / ".bruno-aero-jarvis"
ACTIVITY_FILE = DATA_DIR / "activity.json"
_LOCK = threading.Lock()


def record_activity(tool: str, outcome: str) -> None:
    with _LOCK:
        try:
            rows = json.loads(ACTIVITY_FILE.read_text(encoding="utf-8"))
            if not isinstance(rows, list):
                rows = []
        except (OSError, json.JSONDecodeError):
            rows = []
        rows.append({
            "time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "tool": tool[:80],
            "outcome": outcome[:40],
        })
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        temporary = ACTIVITY_FILE.with_suffix(".tmp")
        temporary.write_text(json.dumps(rows[-200:], indent=2), encoding="utf-8")
        temporary.replace(ACTIVITY_FILE)


def list_activity() -> list[dict[str, str]]:
    with _LOCK:
        try:
            rows = json.loads(ACTIVITY_FILE.read_text(encoding="utf-8"))
            return rows[-50:] if isinstance(rows, list) else []
        except (OSError, json.JSONDecodeError):
            return []
