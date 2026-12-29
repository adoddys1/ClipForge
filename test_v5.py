from pathlib import Path
import tempfile, unittest, json
from unittest.mock import patch
import clipforge as c, production, discovery, semantic, settings, sharing, banner, advanced


class Studio(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.video = self.root / "source.mp4"

    def test_all_parts(self):
        self.assertEqual(
            len(
                discovery.find(
                    None,
                    0,
                    404,
                    dict(mode="parts", seconds=4, limit=1, entire=True),
                    [],
                )
            ),
            101,
        )

    def test_opening(self):
        self.assertTrue(all(discovery.openings([c.ROOT / "rings.mp4"] * 2)))

    def test_filter(self):
        self.assertTrue(semantic.gambling(None, 1, 10, [[5, 9, "реклама казино"]]))

    def test_post_stream(self):
        c.ff(["-f", "lavfi", "-i", "color=blue:s=320x240:d=5", self.video])
        capture = production.Capture(
            self.root,
            self.video,
            2,
            1,
            dict(mode="parts", seconds=4, limit=2, hour=1, after=True),
            c.add,
            local=True,
        )
        capture.thread.start()
        self.addCleanup(capture.stop)
        capture.thread.join(20)
        events = capture.poll()
        self.assertEqual(events["status"], "done")
        self.assertEqual(len(events["clips"]), 3)
        self.assertEqual(sum(len(x[3]) for x in events["clips"]), 1)
        self.assertTrue(capture.analyze(Path("Live-01801.mp4"), 2, capture.options))

    @unittest.skipUnless(semantic.path("e5"), "Optional E5")
    def test_meaning(self):
        hit = discovery.find(
            None,
            0,
            32,
            dict(mode="e5", keywords="сломался автомобиль", seconds=5, limit=1),
            [[1, 4, "отдыхали на пляже"], [21, 24, "машина заглохла на дороге"]],
        )
        self.assertGreater(hit[0][0], 15)

    @unittest.skipUnless(semantic.path("clip"), "Optional CLIP")
    def test_visual(self):
        c.ff(
            [
                "-f",
                "lavfi",
                "-i",
                "color=blue:s=320x240:d=2",
                "-f",
                "lavfi",
                "-i",
                "color=red:s=320x240:d=2",
                "-filter_complex",
                "[0:v][1:v]concat=n=2:v=1:a=0",
                self.video,
            ]
        )
        hit = discovery.find(
            self.video,
            0,
            4,
            dict(mode="clip", keywords="red image", step=1, seconds=1, limit=1),
            [],
        )
        self.assertGreater(hit[0][0], 1.7)

    def test_ocr(self):
        c.ff(
            [
                "-f",
                "lavfi",
                "-i",
                "color=blue:s=1280x720:d=0.25",
                "-vf",
                "drawtext=fontfile='C\\:/Windows/Fonts/arial.ttf':text='PROMO CODE':x=130:y=120:fontsize=84:fontcolor=white",
                self.video,
            ]
        )
        with patch("semantic.path", return_value=None):
            box = banner.detect(self.video, 0, advanced.powershell)
        self.assertTrue(box)
        self.assertTrue(box[0] < 14 and box[1] < 20)

    def test_recover(self):
        with patch.object(settings, "ROOT", self.root):
            path = c.cache / "draft-test.mp4"
            path.write_bytes(b"demo")
            key = c.add(path)
            doc = dict(
                items=[dict(id=key)],
                queue=[dict(id=key, bg=c.rings)],
                options={},
                background=c.rings,
            )
            self.assertFalse(c.Api().snapshot(doc))
            doc["keep"] = True
            self.assertTrue(c.Api().snapshot(doc))
            path.unlink()
            self.assertEqual(c.Api().resume()["items"][0]["id"], key)
            self.assertEqual(c.sources[key].read_bytes(), b"demo")
            self.assertTrue(c.sources[c.rings].is_file())

    def test_publish(self):
        self.video.write_bytes(b"mock")
        with patch("sharing.request", return_value=({}, b'{"ok":true}')) as req:
            sharing.upload(
                self.video,
                "telegram",
                "mock",
                "Clip",
                "-42",
                options={"document": True},
            )
            self.assertTrue(req.call_args.args[0].endswith("/sendDocument"))
        with patch(
            "sharing.request",
            side_effect=[
                ({"Location": "https://www.googleapis.com/upload/test"}, b""),
                ({}, b'{"id":"ok"}'),
            ],
        ) as req:
            sharing.upload(
                self.video,
                "youtube",
                "mock",
                "Clip",
                options={"privacy": "unlisted", "tags": "one,two"},
            )
            data = json.loads(req.call_args_list[0].args[1])
            self.assertEqual(data["status"]["privacyStatus"], "unlisted")
            self.assertEqual(data["snippet"]["tags"], ["one", "two"])
        with patch(
            "sharing.request",
            side_effect=[
                (
                    {},
                    b'{"data":{"creator_username":"demo","privacy_level_options":["SELF_ONLY"]}}',
                ),
                (
                    {},
                    b'{"data":{"upload_url":"https://example.com","publish_id":"ok"}}',
                ),
                ({}, b""),
            ],
        ) as req:
            sharing.upload(
                self.video,
                "tiktok",
                "mock",
                "Clip",
                options={"direct": True, "creator": "demo", "privacy": "SELF_ONLY"},
            )
            self.assertTrue(
                json.loads(req.call_args_list[1].args[1])["post_info"][
                    "disable_comment"
                ]
            )
