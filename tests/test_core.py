from __future__ import annotations

import asyncio
import unittest

from fastapi.testclient import TestClient

from bruno_jarvis.config import Settings
from bruno_jarvis.models import ChatRequest, Message
from bruno_jarvis.ollama import OllamaClient, _tool_call_unsupported
from bruno_jarvis.tools import calculate, execute_tool, system_info
from bruno_jarvis.skills import list_skills, load_skill
from bruno_jarvis.documents import add_document
from bruno_jarvis.desktop import open_application, open_website
from bruno_jarvis.transcription import transcribe_audio
from bruno_jarvis.app import app
from bruno_jarvis import desktop_pilot



class LocalApiSecurityTests(unittest.TestCase):
    def test_rejects_nonlocal_host(self) -> None:
        with TestClient(app, base_url="http://127.0.0.1:8765") as client:
            response = client.get("/", headers={"host": "attacker.example"})
            self.assertEqual(response.status_code, 400)

    def test_rejects_cross_origin_post(self) -> None:
        with TestClient(app) as client:
            response = client.post(
                "/api/memory",
                json={"text": "test"},
                headers={"host": "127.0.0.1:8765", "origin": "https://attacker.example"},
            )
            self.assertEqual(response.status_code, 403)

    def test_allows_user_navigation_to_local_dashboard_from_external_page(self) -> None:
        with TestClient(app) as client:
            response = client.get(
                "/",
                headers={
                    "host": "127.0.0.1:8765",
                    "sec-fetch-site": "cross-site",
                    "sec-fetch-mode": "navigate",
                    "sec-fetch-dest": "document",
                },
            )
            self.assertEqual(response.status_code, 200)
            self.assertIn("BRUNO AERO", response.text)

    def test_still_rejects_cross_site_subresource_requests(self) -> None:
        with TestClient(app) as client:
            response = client.get(
                "/api/health",
                headers={"host": "127.0.0.1:8765", "sec-fetch-site": "cross-site"},
            )
            self.assertEqual(response.status_code, 403)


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



class SafeToolTests(unittest.TestCase):
    def test_system_info_includes_resource_metrics(self) -> None:
        info = system_info()
        self.assertIn("cpu_load_percent", info)
        self.assertIn("memory_used_percent", info)

    def test_calculator(self) -> None:
        self.assertEqual(calculate("(12 + 8) * 3")["result"], 60)

    def test_calculator_rejects_code(self) -> None:
        with self.assertRaises((ValueError, SyntaxError)):
            calculate("open('/etc/passwd').read()")


    def test_installed_skills_are_allow_listed(self) -> None:
        self.assertIn("aerospace_research", {item["id"] for item in list_skills()})
        self.assertIn("Workflow", load_skill("software_engineering")["instructions"])

    def test_unknown_skill_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            load_skill("../README")

    def test_invalid_image_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            Message(role="user", content="Describe this", images=["bm90YW5pbWFnZQ=="])

    def test_document_upload_rejects_unknown_extension(self) -> None:
        with self.assertRaises(ValueError):
            add_document("payload.exe", b"not allowed")

    def test_desktop_actions_reject_unapproved_targets(self) -> None:
        with self.assertRaises(ValueError):
            open_application("powershell")
        with self.assertRaises(ValueError):
            open_website("http://example.com")
        with self.assertRaises(ValueError):
            open_website("https://127.0.0.1")

    def test_transcription_rejects_oversized_audio_before_loading_model(self) -> None:
        with self.assertRaises(ValueError):
            transcribe_audio(b"x" * (20 * 1024 * 1024 + 1))

    def test_pilot_is_disarmed_by_default_and_rejects_input(self) -> None:
        desktop_pilot.disarm()
        self.assertFalse(desktop_pilot.status()["armed"])
        with self.assertRaises(PermissionError):
            desktop_pilot.click(10, 10)
        with self.assertRaises(PermissionError):
            desktop_pilot.type_text("hello")

    def test_pilot_key_allow_list_rejects_enter(self) -> None:
        desktop_pilot.arm()
        try:
            with self.assertRaises(ValueError):
                desktop_pilot.press_key("enter")
        finally:
            desktop_pilot.disarm()

    def test_unknown_tool_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            execute_tool("shell_exec", {"command": "whoami"})


class OllamaPayloadTests(unittest.TestCase):
    def test_tool_call_unsupported_detection(self) -> None:
        self.assertTrue(_tool_call_unsupported(400, "model does not support tools"))
        self.assertTrue(_tool_call_unsupported(422, "unsupported tool schema"))
        self.assertFalse(_tool_call_unsupported(500, "model does not support tools"))
        self.assertFalse(_tool_call_unsupported(400, "invalid JSON payload"))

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
