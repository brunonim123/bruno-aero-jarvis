"""Lazy-loaded offline speech recognition with Faster-Whisper."""

from __future__ import annotations

import os
import threading
import uuid
from pathlib import Path

if os.getenv("LOCALAPPDATA"):
    AUDIO_DIR = Path(os.environ["LOCALAPPDATA"]) / "BRUNO AERO" / "JARVIS" / "audio"
else:
    AUDIO_DIR = Path.home() / ".bruno-aero-jarvis" / "audio"

_MODEL = None
_MODEL_LOCK = threading.Lock()


def _get_model():
    global _MODEL
    if _MODEL is None:
        from faster_whisper import WhisperModel

        model_name = os.getenv("JARVIS_WHISPER_MODEL", "base.en")
        device = os.getenv("JARVIS_WHISPER_DEVICE", "cpu")
        compute_type = os.getenv(
            "JARVIS_WHISPER_COMPUTE_TYPE",
            "int8" if device == "cpu" else "float16",
        )
        _MODEL = WhisperModel(
            model_name,
            device=device,
            compute_type=compute_type,
            cpu_threads=max(2, min(os.cpu_count() or 4, 8)),
        )
    return _MODEL


def transcribe_audio(raw: bytes, suffix: str = ".webm") -> str:
    if not raw or len(raw) > 20 * 1024 * 1024:
        raise ValueError("Audio must be between 1 byte and 20 MB.")
    allowed = {".webm", ".wav", ".mp3", ".m4a", ".ogg", ".mp4"}
    if suffix.lower() not in allowed:
        suffix = ".webm"
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    path = AUDIO_DIR / f"{uuid.uuid4().hex}{suffix.lower()}"
    path.write_bytes(raw)
    try:
        with _MODEL_LOCK:
            model = _get_model()
            segments, _info = model.transcribe(
                str(path),
                beam_size=3,
                vad_filter=True,
                language="en",
                condition_on_previous_text=False,
            )
            text = " ".join(segment.text.strip() for segment in segments).strip()
        if not text:
            raise ValueError("No speech was detected.")
        return text[:20_000]
    finally:
        path.unlink(missing_ok=True)
