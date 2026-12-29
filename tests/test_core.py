from __future__ import annotations

import asyncio
import unittest

from bruno_jarvis.config import Settings
from bruno_jarvis.models import ChatRequest
from bruno_jarvis.ollama import OllamaClient


class RequestModelTests(unittest.TestCase):
    def test_valid_chat_request(self) -> None:
        request = ChatRequest(messages=[{"role": "user", "content": "Hello"}])
        self.assertEqual(request.messages[0].role, "user")
        self.assertEqual(request.temperature, 0.6)

    def test_invalid_role_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            ChatRequest(messages=[{"role": "system-admin", "content": "Hello"}])

    def test_empty_message_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            ChatRequest(messages=[{"role": "user", "content": ""}])


class OllamaPayloadTests(unittest.TestCase):
    def test_stream_payload_uses_small_configured_defaults(self) -> None:
        settings = Settings(model="qwen3.5:2b", num_ctx=4096, num_predict=256)
        client = OllamaClient(settings)
        try:
            payload = client._payload(
                [{"role": "user", "content": "Hi"}],
                None,
                0.4,
                None,
                True,
            )
            self.assertEqual(payload["model"], "qwen3.5:2b")
            self.assertTrue(payload["stream"])
            self.assertEqual(payload["options"]["num_ctx"], 4096)
            self.assertEqual(payload["options"]["num_predict"], 256)
            self.assertEqual(payload["keep_alive"], "10m")
            self.assertEqual(payload["messages"][0]["role"], "system")
            self.assertIn("You are JARVIS", payload["messages"][0]["content"])
        finally:
            asyncio.run(client.close())


if __name__ == "__main__":
    unittest.main()
