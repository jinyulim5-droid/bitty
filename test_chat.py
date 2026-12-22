import json
import os
import unittest
from unittest.mock import patch

import server


class ChatTests(unittest.TestCase):
    def setUp(self):
        self.client = server.app.test_client()
        server.recent.clear()

    @patch.dict(os.environ, {"OPENROUTER_API_KEY": "", "ANTHROPIC_API_KEY": ""})
    def test_offline(self):
        self.assertFalse(self.client.get("/api/health").json["ok"])
        self.assertEqual(self.client.post("/api/chat", json={"question":"Hi"}).status_code, 503)

    @patch.dict(os.environ, {"OPENROUTER_API_KEY": "test"})
    @patch("server.openai.OpenAI")
    def test_custom(self, mock):
        create = mock.return_value.__enter__.return_value.chat.completions.create
        answer = {"say":"Luz y lluvia.", "friends":"¿Qué colores ves?", "flag":False}
        create.return_value.choices.__getitem__.return_value.message.content = json.dumps(answer)
        origin = "https://jinyulim5-droid.github.io"
        response = self.client.post("/api/chat", headers={"Origin":origin},
            json={"question":"¿Cómo se forma?", "lang":"es",
                  "history":[{"w":"Child", "t":"Arcoíris"}]})
        self.assertEqual(response.json, answer)
        self.assertEqual(response.headers["Access-Control-Allow-Origin"], origin)
        messages = create.call_args.kwargs["messages"]
        self.assertIn("Spanish", messages[0]["content"])
        self.assertNotIn("Arcoíris", messages[1]["content"])
        self.assertIn("¿Cómo se forma?", messages[1]["content"])
        create.return_value.choices.__getitem__.return_value.message.content = "{}"
        self.assertEqual(self.client.post("/api/chat", json={"question":"Hi"}).status_code, 502)

    @patch.dict(os.environ, {"RENDER":"true", "OPENROUTER_API_KEY":"test", "BITTY_DEMO_CODE":""})
    @patch("server.router_answer")
    def test_protected_demo(self, answer):
        question = {"question": "Why is the sky blue?"}
        self.assertEqual(self.client.post("/api/chat", json=question).status_code, 503)
        os.environ["BITTY_DEMO_CODE"] = "unit-test-only"
        self.assertTrue(self.client.get("/api/health").json["locked"])
        self.assertEqual(self.client.post("/api/unlock", json={"code":"wrong"}).status_code, 401)
        self.assertEqual(self.client.post("/api/chat", json=question).status_code, 401)
        answer.assert_not_called()
        token = self.client.post("/api/unlock", json={"code":"unit-test-only"}).json["token"]
        headers = {"Authorization":"Bearer " + token}
        answer.return_value = {"say":"Test", "friends":"Test?", "flag":False}
        self.assertEqual(self.client.post("/api/chat", json=question, headers=headers).status_code, 200)
        os.environ["BITTY_DEMO_CODE"] = "changed-test-only"
        self.assertEqual(self.client.post("/api/chat", json=question, headers=headers).status_code, 401)
        answer.assert_called_once()
