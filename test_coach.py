import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import coach


def response():
    report = {"moments": [{"second": 13, "evidence": "cue", "instead": "wait",
                           "why": "cover"}], "focus": "repeat"}
    return {"output": [
        {"type": "video_read_call_output", "output": {
            "frames": [{"timestamp_seconds": 13}], "audio": {"start_seconds": 0}}},
        {"type": "message", "content": [{"type": "output_text", "text": json.dumps(report)}]}]}


class ReviewTests(unittest.TestCase):
    def test_overlap(self):
        data = coach.interpret(response(), True, 170, 180, 360)
        self.assertEqual(data["moments"][0]["second"], 183)
        with self.assertRaises(ValueError):
            coach.interpret(response(), True, 170, 190, 360)

    def test_missing_sound(self):
        r = response()
        del r["output"][0]["output"]["audio"]
        with self.assertRaises(ValueError):
            coach.interpret(r, True, 0, 0, 180)
        coach.interpret(r, False, 0, 0, 180)

    def test_long_match(self):
        events = []
        with patch.object(coach, "probe", return_value=(5400, 2)), \
                patch.object(coach, "encode") as encode, \
                patch.object(coach, "review", return_value={"focus": "", "moments": []}):
            coach.analyze(Path("match"), {"profile": "general", "audio": True, "context": ""},
                          lambda **e: events.append(e))
        self.assertEqual(encode.call_count, 30)
        self.assertEqual(encode.call_args.args[2:], (5210, 190, 2))
        self.assertEqual(events[-1], {"done": True})

    def test_real_media(self):
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "source"
            clip = Path(d) / "clip.mp4"
            coach.run("ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc2=s=320x180",
                      "-f", "lavfi", "-i", "sine=440", "-f", "lavfi", "-i", "sine=800",
                      "-map", "0", "-map", "1", "-map", "2", "-t", "2", "-f", "matroska", src)
            self.assertEqual(coach.probe(src)[1], 2)
            for tracks in (2, 0):
                coach.encode(src, clip, 0, 2, tracks)
                self.assertEqual(coach.probe(clip)[1], int(bool(tracks)))
            with patch.object(coach, "api", side_effect=[
                    {"id": "test"}, ValueError("failed"), {"deleted": True}]) as api:
                with self.assertRaises(ValueError):
                    coach.review(clip, "", False, 0, 0, 2, print)
                self.assertEqual(api.call_args.args, ("DELETE", "/files/test"))


if __name__ == "__main__":
    unittest.main()
