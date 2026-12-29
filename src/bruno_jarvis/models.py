"""API request and response models."""

from pydantic import BaseModel, Field


class Message(BaseModel):
    role: str = Field(pattern="^(system|user|assistant)$")
    content: str = Field(min_length=1, max_length=100_000)


class ChatRequest(BaseModel):
    messages: list[Message] = Field(min_length=1, max_length=80)
    model: str | None = None
    temperature: float = Field(default=0.6, ge=0, le=2)
    num_predict: int | None = Field(default=None, ge=1, le=4096)


class MemoryRequest(BaseModel):
    text: str = Field(min_length=1, max_length=2000)
