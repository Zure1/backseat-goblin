import base64
import os
import threading
import unittest
from unittest.mock import patch

import requests

import coach


class LocalServerTests(unittest.TestCase):
    def test_browser_request(self):
        with coach.ThreadingHTTPServer(("127.0.0.1", 0), coach.App) as server:
            host = "127.0.0.1:" + str(server.server_port)
            url = "http://" + host
            threading.Thread(target=server.serve_forever, daemon=True).start()
            self.addCleanup(server.shutdown)
            with patch.object(coach, "HOST", host), patch.dict(os.environ, OPENAI_API_KEY="mock"):
                self.assertIn("Backseat Goblin", requests.get(url, timeout=5).text)
                self.assertEqual(requests.post(url + "/review", timeout=5).status_code, 403)

                def fake(path, options, emit):
                    self.assertEqual(path.read_bytes(), b"fake media")
                    emit(status="Working")
                    emit(done=True)

                with patch.object(coach, "analyze", fake):
                    result = requests.post(url + "/review", data=b"fake media", timeout=5,
                                           headers={"Origin": url, "X-Coach": base64.b64encode(b"{}")})
                    self.assertEqual(result.text.splitlines(), ['{"status": "Working"}', '{"done": true}'])
