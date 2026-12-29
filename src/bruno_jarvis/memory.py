"""Small explicit user-controlled local memory store."""

from __future__ import annotations

import json
import os
import threading
import uuid
from pathlib import Path
from typing import Any

if os.getenv("LOCALAPPDATA"):
    MEMORY_DIR = Path(os.environ["LOCALAPPDATA"]) / "BRUNO AERO" / "JARVIS"
else:
    MEMORY_DIR = Path.home() / ".bruno-aero-jarvis"
MEMORY_FILE = MEMORY_DIR / "memory.json"
_LOCK = threading.Lock()


def _read() -> list[dict[str, Any]]:
    try:
        data = json.loads(MEMORY_FILE.read_text(encoding="utf-8"))
        if isinstance(data, list):
            return [x for x in data if isinstance(x, dict) and "id" in x and "text" in x]
    except (OSError, json.JSONDecodeError):
        pass
    return []


def list_memories() -> list[dict[str, str]]:
    with _LOCK:
        return [{"id": str(x["id"]), "text": str(x["text"])} for x in _read()]


def add_memory(text: str) -> dict[str, str]:
    clean = text.strip()
    if not clean or len(clean) > 2000:
        raise ValueError("Memory must contain between 1 and 2,000 characters.")
    with _LOCK:
        rows = _read()
        item = {"id": uuid.uuid4().hex, "text": clean}
        rows.append(item)
        rows = rows[-100:]
        MEMORY_DIR.mkdir(parents=True, exist_ok=True)
        temporary = MEMORY_FILE.with_suffix(".tmp")
        temporary.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
        temporary.replace(MEMORY_FILE)
        return item


def delete_memory(memory_id: str) -> bool:
    with _LOCK:
        rows = _read()
        updated = [x for x in rows if str(x.get("id")) != memory_id]
        if len(updated) == len(rows):
            return False
        MEMORY_DIR.mkdir(parents=True, exist_ok=True)
        temporary = MEMORY_FILE.with_suffix(".tmp")
        temporary.write_text(json.dumps(updated, ensure_ascii=False, indent=2), encoding="utf-8")
        temporary.replace(MEMORY_FILE)
        return True
