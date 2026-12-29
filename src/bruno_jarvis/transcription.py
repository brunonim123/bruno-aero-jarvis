"""Local speech recognition using Faster-Whisper, preferring the NVIDIA GPU."""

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


def _load_model(device: str, compute_type: str):
    from faster_whisper import WhisperModel

    return WhisperModel(
        os.getenv("JARVIS_WHISPER_MODEL", "small.en"),
        device=device,
        compute_type=compute_type,
        cpu_threads=max(2, min(os.cpu_count() or 4, 8)),
    )


def _get_model():
    global _MODEL
    if _MODEL is None:
        requested_device = os.getenv("JARVIS_WHISPER_DEVICE", "cuda")
        requested_compute = os.getenv(
            "JARVIS_WHISPER_COMPUTE_TYPE",
            "float16" if requested_device == "cuda" else "int8",
        )
        try:
            _MODEL = _load_model(requested_device, requested_compute)
        except Exception:
            if requested_device != "cuda":
                raise
            _MODEL = _load_model("cpu", "int8")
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
                beam_size=5,
                vad_filter=True,
                vad_parameters={"min_silence_duration_ms": 350},
                language="en",
                condition_on_previous_text=False,
                no_speech_threshold=0.55,
                log_prob_threshold=-1.0,
            )
            accepted = []
            for segment in segments:
                if getattr(segment, "no_speech_prob", 0.0) > 0.65:
                    continue
                phrase = segment.text.strip()
                if phrase:
                    accepted.append(phrase)
            text = " ".join(accepted).strip()
        if not text:
            raise ValueError("No clear speech was detected.")
        return text[:20_000]
    finally:
        path.unlink(missing_ok=True)
