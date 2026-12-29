"""Environment-backed configuration with lightweight defaults."""

from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Settings:
    ollama_url: str = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434").rstrip("/")
    model: str = os.getenv("JARVIS_MODEL", "qwen3.5:2b")
    host: str = os.getenv("JARVIS_HOST", "127.0.0.1")
    port: int = int(os.getenv("JARVIS_PORT", "8765"))
    num_ctx: int = int(os.getenv("JARVIS_NUM_CTX", "4096"))
    num_predict: int = int(os.getenv("JARVIS_NUM_PREDICT", "512"))
    keep_alive: str = os.getenv("JARVIS_KEEP_ALIVE", "10m")
    request_timeout: float = float(os.getenv("JARVIS_TIMEOUT", "180"))


settings = Settings()
