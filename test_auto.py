import json
import os
import unittest
from pathlib import Path
from unittest.mock import patch, Mock

import coach
import codex_runner as cli


class AutomaticTests(unittest.TestCase):
    @patch("codex_runner.executable", return_value="codex")
    @patch("codex_runner.subprocess.run")
    def test_refuse_api_auth(self, run, _):
        run.return_value = Mock(returncode=0, stdout=b"", stderr=b"Logged in using an API key")
        with patch.dict(os.environ, OPENAI_API_KEY="test", CODEX_API_KEY="test"):
            with self.assertRaisesRegex(ValueError, "ChatGPT"):
                cli.check_login()
            env = run.call_args.kwargs["env"]
            self.assertNotIn("OPENAI_API_KEY", env)
            self.assertNotIn("CODEX_API_KEY", env)

    def test_media_verification(self):
        def event(tool, parts, ref="test"):
            return json.dumps({"type": "item.completed", "item": {
                "server": "codex_apps", "status": "completed", "tool": "video_understanding." + tool,
                "arguments": {"source_ref": ref}, "result": {"content": parts}}})

        meta = event("get_metadata", [{"type": "text", "text": '{"source_ref":"test"}'}])
        frame = event("video_view", [{"type": "image"}])
        sound = [{"type": "audio"}]
        cli.verify_reads([meta, frame, event("video_view", sound)], True)
        cli.verify_reads([meta, frame], False)
        with self.assertRaises(ValueError):
            cli.verify_reads([meta, frame, event("video_view", sound, "different")], True)

    def test_stream_and_no_fallback(self):
        options = dict(mode="auto", audio=True, profile="finals", context="demo")
        events = []
        with patch.object(coach, "probe", return_value=(200, 1)), patch.object(coach, "encode"), \
                patch.object(coach, "check_login"), patch.object(coach, "api") as api, \
                patch.object(coach, "run_codex") as review:
            review.side_effect = [
                {"moments": [], "focus": "cover"},
                {"moments": [dict(second=13, evidence="cue", instead="wait", why="cover")],
                 "focus": "practice"},
                ValueError("quota")]
            coach.analyze(Path("match"), options, lambda **e: events.append(e))
            self.assertEqual(events[-2]["result"]["moments"][0]["second"], 183)
            self.assertTrue(events[-1]["done"])
            with self.assertRaisesRegex(ValueError, "quota"):
                coach.analyze(Path("match"), options, lambda **e: events.append(e))
            api.assert_not_called()
