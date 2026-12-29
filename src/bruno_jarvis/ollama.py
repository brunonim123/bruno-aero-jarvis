"""Small Ollama client. One pooled HTTP connection is reused for requests."""

from __future__ import annotations

import json
from collections.abc import AsyncIterator
from typing import Any

import httpx

from .config import Settings


class OllamaError(RuntimeError):
    """Raised when the local Ollama service cannot complete a request."""


class OllamaClient:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._client = httpx.AsyncClient(
            base_url=settings.ollama_url,
            timeout=httpx.Timeout(settings.request_timeout, connect=3.0),
            limits=httpx.Limits(max_connections=8, max_keepalive_connections=4),
        )

    async def close(self) -> None:
        await self._client.aclose()

    async def health(self) -> dict[str, Any]:
        try:
            response = await self._client.get("/api/tags", timeout=3.0)
            response.raise_for_status()
            payload = response.json()
            models = [item.get("name", "") for item in payload.get("models", [])]
            return {
                "ok": True,
                "url": self.settings.ollama_url,
                "configured_model": self.settings.model,
                "installed_models": models,
                "model_installed": self.settings.model in models,
            }
        except (httpx.HTTPError, ValueError) as exc:
            return {
                "ok": False,
                "url": self.settings.ollama_url,
                "configured_model": self.settings.model,
                "error": str(exc),
            }

    def _payload(
        self,
        messages: list[dict[str, str]],
        model: str | None,
        temperature: float,
        num_predict: int | None,
        stream: bool,
    ) -> dict[str, Any]:
        prepared_messages = list(messages)
        if self.settings.system_prompt and not any(m.get("role") == "system" for m in prepared_messages):
            prepared_messages.insert(0, {"role": "system", "content": self.settings.system_prompt})
        return {
            "model": model or self.settings.model,
            "messages": prepared_messages,
            "stream": stream,
            "keep_alive": self.settings.keep_alive,
            "options": {
                "temperature": temperature,
                "num_ctx": self.settings.num_ctx,
                "num_predict": num_predict or self.settings.num_predict,
            },
        }

    async def chat(
        self,
        messages: list[dict[str, str]],
        model: str | None,
        temperature: float,
        num_predict: int | None,
    ) -> dict[str, Any]:
        try:
            response = await self._client.post(
                "/api/chat",
                json=self._payload(messages, model, temperature, num_predict, False),
            )
            response.raise_for_status()
            return response.json()
        except (httpx.HTTPError, ValueError) as exc:
            raise OllamaError(f"Ollama request failed: {exc}") from exc

    async def stream(
        self,
        messages: list[dict[str, str]],
        model: str | None,
        temperature: float,
        num_predict: int | None,
    ) -> AsyncIterator[dict[str, Any]]:
        try:
            async with self._client.stream(
                "POST",
                "/api/chat",
                json=self._payload(messages, model, temperature, num_predict, True),
            ) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if not line:
                        continue
                    try:
                        item = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    yield item
        except httpx.HTTPError as exc:
            raise OllamaError(f"Ollama stream failed: {exc}") from exc
