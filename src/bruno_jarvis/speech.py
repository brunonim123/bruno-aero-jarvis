"""Optional local Windows speech synthesis using the built-in SAPI voice engine."""

from __future__ import annotations

import os
import threading
import uuid
from pathlib import Path

if os.getenv("LOCALAPPDATA"):
    AUDIO_DIR = Path(os.environ["LOCALAPPDATA"]) / "BRUNO AERO" / "JARVIS" / "audio"
else:
    AUDIO_DIR = Path.home() / ".bruno-aero-jarvis" / "audio"

_LOCK = threading.Lock()


def synthesize_speech(text: str) -> Path:
    clean = text.strip()
    if not clean or len(clean) > 3000:
        raise ValueError("Speech text must contain 1 to 3,000 characters.")
    if os.name != "nt":
        raise RuntimeError("Local SAPI speech is currently available on Windows only.")
    try:
        import pyttsx3
    except ImportError as exc:
        raise RuntimeError("Install the optional Windows voice dependency with uv sync.") from exc

    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    output = AUDIO_DIR / f"{uuid.uuid4().hex}.wav"
    with _LOCK:
        engine = pyttsx3.init("sapi5")
        voices = engine.getProperty("voices") or []
        preferred = None
        for voice in voices:
            details = " ".join(str(value) for value in [voice.name, voice.id, *getattr(voice, "languages", [])]).lower()
            if any(tag in details for tag in ("en_gb", "en-gb", "english (united kingdom)", "hazel", "george", "ryan")):
                preferred = voice.id
                if "natural" in details or "hazel" in details or "ryan" in details:
                    break
        if preferred:
            engine.setProperty("voice", preferred)
        engine.setProperty("rate", 188)
        engine.setProperty("volume", 1.0)
        engine.save_to_file(clean, str(output))
        engine.runAndWait()
        engine.stop()
    if not output.is_file() or output.stat().st_size < 100:
        output.unlink(missing_ok=True)
        raise RuntimeError("Windows speech engine did not produce audio.")
    return output
