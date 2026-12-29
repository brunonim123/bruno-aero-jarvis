"""API request and response models."""

import base64

from pydantic import BaseModel, Field, field_validator


class Message(BaseModel):
    role: str = Field(pattern="^(system|user|assistant)$")
    content: str = Field(min_length=1, max_length=100_000)
    images: list[str] = Field(default_factory=list, max_length=1)

    @field_validator("images")
    @classmethod
    def validate_images(cls, images: list[str]) -> list[str]:
        for image in images:
            if len(image) > 7_000_000:
                raise ValueError("Image exceeds the 5 MB limit.")
            try:
                raw = base64.b64decode(image, validate=True)
            except Exception as exc:
                raise ValueError("Image must be valid base64.") from exc
            if len(raw) > 5 * 1024 * 1024:
                raise ValueError("Image exceeds the 5 MB limit.")
            valid = (
                raw.startswith(b"\x89PNG\r\n\x1a\n")
                or raw.startswith(b"\xff\xd8\xff")
                or (raw.startswith(b"RIFF") and raw[8:12] == b"WEBP")
            )
            if not valid:
                raise ValueError("Only PNG, JPEG and WebP images are supported.")
        return images


class ChatRequest(BaseModel):
    messages: list[Message] = Field(min_length=1, max_length=80)
    model: str | None = None
    temperature: float = Field(default=0.35, ge=0, le=2)
    num_predict: int | None = Field(default=None, ge=1, le=4096)
    pilot_mode: bool = False


class MemoryRequest(BaseModel):
    text: str = Field(min_length=1, max_length=2000)


class SpeechRequest(BaseModel):
    text: str = Field(min_length=1, max_length=3000)
