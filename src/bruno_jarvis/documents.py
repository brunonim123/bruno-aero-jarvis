"""Local document library with bounded text extraction and search."""

from __future__ import annotations

import json
import os
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

if os.getenv("LOCALAPPDATA"):
    DATA_DIR = Path(os.environ["LOCALAPPDATA"]) / "BRUNO AERO" / "JARVIS" / "documents"
else:
    DATA_DIR = Path.home() / ".bruno-aero-jarvis" / "documents"
INDEX_FILE = DATA_DIR / "index.json"
MAX_TEXT_CHARS = 250_000
ALLOWED_EXTENSIONS = {".txt", ".md", ".csv", ".json", ".pdf"}


def _load_index() -> list[dict[str, Any]]:
    try:
        value = json.loads(INDEX_FILE.read_text(encoding="utf-8"))
        return value if isinstance(value, list) else []
    except (OSError, json.JSONDecodeError):
        return []


def _save_index(items: list[dict[str, Any]]) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    temporary = INDEX_FILE.with_suffix(".tmp")
    temporary.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
    temporary.replace(INDEX_FILE)


def add_document(filename: str, raw: bytes) -> dict[str, str]:
    suffix = Path(filename).suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        raise ValueError("Supported formats: TXT, Markdown, CSV, JSON and PDF.")
    if not raw or len(raw) > 10 * 1024 * 1024:
        raise ValueError("Document must be between 1 byte and 10 MB.")
    if suffix == ".pdf":
        from io import BytesIO
        from pypdf import PdfReader

        reader = PdfReader(BytesIO(raw))
        if len(reader.pages) > 50:
            raise ValueError("PDFs are limited to 50 pages.")
        text = "\n".join((page.extract_text() or "") for page in reader.pages)
    else:
        text = raw.decode("utf-8-sig")
    text = text.replace("\x00", "").strip()
    if not text:
        raise ValueError("No readable text was found in this document.")
    if len(text) > MAX_TEXT_CHARS:
        text = text[:MAX_TEXT_CHARS]
    document_id = uuid.uuid4().hex
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    (DATA_DIR / f"{document_id}.txt").write_text(text, encoding="utf-8")
    item = {
        "id": document_id,
        "name": Path(filename).name[:180],
        "chars": len(text),
        "added_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    index = _load_index()
    index.append(item)
    _save_index(index[-100:])
    return {key: str(value) for key, value in item.items()}


def list_documents() -> list[dict[str, Any]]:
    return _load_index()


def delete_document(document_id: str) -> bool:
    index = _load_index()
    match = next((item for item in index if item.get("id") == document_id), None)
    if not match:
        return False
    try:
        (DATA_DIR / f"{document_id}.txt").unlink(missing_ok=True)
    except OSError:
        return False
    _save_index([item for item in index if item.get("id") != document_id])
    return True


def search_documents(query: str) -> dict[str, Any]:
    terms = [term.lower() for term in re.findall(r"[\w-]{2,}", query)[:12]]
    if not terms:
        raise ValueError("Enter a search query with at least one meaningful word.")
    hits: list[dict[str, Any]] = []
    for item in _load_index():
        document_id = str(item.get("id", ""))
        path = DATA_DIR / f"{document_id}.txt"
        try:
            text = path.read_text(encoding="utf-8")
        except OSError:
            continue
        lower = text.lower()
        positions = [lower.find(term) for term in terms]
        positions = [pos for pos in positions if pos >= 0]
        if not positions:
            continue
        pos = min(positions)
        snippet = text[max(0, pos - 220): min(len(text), pos + 500)].replace("\n", " ")
        hits.append({"name": item.get("name", "Document"), "snippet": snippet})
        if len(hits) >= 5:
            break
    return {"query": query, "matches": hits}
