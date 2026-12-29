"""Run with python -m unittest -v. No network calls, model downloads or credentials."""

import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import engine
import providers
import perception
import settings


class Tests(unittest.TestCase):
    def test_endpoints(self):
        for url in ["https://example.org", "https://example.org/v1/"]:
            self.assertEqual(
                providers.endpoint({"url": url}, "messages"),
                "https://example.org/v1/messages",
            )
        for url in [
            "http://example.org",
            "https://user@example.org",
            "https://example.org/?token=test",
        ]:
            with self.assertRaises(ValueError):
                providers.endpoint({"url": url}, "messages")

    def test_adapters(self):
        for kind in ["anthropic", "openai"]:
            res = '{"start":2.5,"end":10}'
            obj = {
                "choices": [{"message": {"content": res}}],
                "content": [{"type": "text", "text": res}],
            }
            with patch.object(providers, "send", return_value=obj) as mock:
                self.assertEqual(
                    providers.highlight(
                        [[2, 10, "speech"]],
                        {"model": "demo", "type": kind},
                        "dummy",
                        "test",
                    ),
                    [2.5, 10],
                )
                self.assertEqual(
                    mock.call_args.args[2],
                    "messages" if kind == "anthropic" else "chat/completions",
                )
        with patch.object(
            providers,
            "send",
            return_value={"words": [{"word": "hi", "start": 0.5, "end": 1}]},
        ):
            self.assertEqual(
                providers.recognize(
                    b"a" * 1200,
                    2,
                    10,
                    "en",
                    {"type": "openai", "audio": "speech"},
                    "dummy",
                ),
                [[2.5, 3, "hi"]],
            )

    def test_settings(self):
        with (
            tempfile.TemporaryDirectory() as temp,
            patch.object(settings, "ROOT", Path(temp)),
            patch.object(settings, "PREF", Path(temp) / "test.json"),
        ):
            settings.save(
                {
                    "theme": "ocean",
                    "profiles": [{"url": "https://example.org", "key": "do-not-store"}],
                }
            )
            self.assertNotIn("do-not-store", json.dumps(settings.read()))
            self.assertEqual(settings.read()["theme"], "ocean")

    def test_split(self):
        opts = dict(mode="parts", seconds=10, limit=4)
        self.assertEqual(
            [x[:2] for x in engine.analyze("", 0, 24, opts, [])],
            [[0, 10], [10, 20], [20, 24]],
        )

    def test_sounds_and_motion(self):
        import numpy as np

        samples = np.ones(16000, "f").tobytes()
        movement = np.tile(np.array([0, 255], "u1")[:, None], (2, 54 * 96)).tobytes()
        opts = dict(laugh=True, shout=True, game=True)
        for moving in [False, True]:
            with (
                patch.object(perception, "paths", return_value=(Path("."), None)),
                patch.object(
                    perception,
                    "classify",
                    return_value={"Laughter": 0.49, "Yell": 0.39, "Explosion": 0.35},
                ),
                patch.object(perception.subprocess, "run") as proc,
            ):
                proc.side_effect = [
                    type("R", (), {"stdout": raw})
                    for raw in (samples, movement if moving else bytes(len(movement)))
                ]
                matches = perception.detect_events("", 0, 5, opts, [])
                self.assertEqual(len(matches), 3 if moving else 2)

    def test_phrase(self):
        opts = dict(mode="peaks", seconds=5, limit=4, keywords="good game")
        self.assertEqual(
            len(engine.analyze("", 0, 10, opts, [[1, 2, "good"], [2, 3, "game"]])), 1
        )


if __name__ == "__main__":
    unittest.main()
