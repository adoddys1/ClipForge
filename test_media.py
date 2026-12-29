import tempfile, unittest, time
from pathlib import Path
import clipforge as c, production, engine
from unittest.mock import patch


class Media(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.video = self.root / "source.mp4"
        c.ff(
            [
                "-f",
                "lavfi",
                "-i",
                "color=red:s=320x180:d=2",
                "-f",
                "lavfi",
                "-i",
                "color=white:s=320x180:d=3",
                "-f",
                "lavfi",
                "-i",
                "sine=frequency=250:d=5",
                "-filter_complex",
                "[0:v][1:v]concat=n=2:v=1:a=0[out]",
                "-map",
                "[out]",
                "-map",
                "2:a",
                "-c:v",
                "libx264",
                "-c:a",
                "aac",
                self.video,
            ]
        )
        self.id = c.add(self.video)

    def test_scenes(self):
        result = production.movie_scenes(self.video, 0, 5, dict(seconds=2, limit=2))
        self.assertEqual(len(result), 1)
        self.assertTrue(result[0][0] < 2 < result[0][1])

    def test_capture(self):
        stream = production.Capture(
            self.root,
            self.video,
            2,
            1,
            dict(mode="parts", seconds=4, limit=2),
            c.add,
            local=True,
        )
        stream.thread.start()
        self.addCleanup(stream.stop)
        during = False
        results = []
        while stream.thread.is_alive():
            info = stream.poll()
            results.extend(info["clips"])
            if results and stream.process and stream.process.poll() is None:
                during = True
            time.sleep(0.1)
        results.extend(stream.poll()["clips"])
        self.assertTrue(during)
        self.assertEqual(len(results), 3)
        self.assertTrue(all(x[3] for x in results))

    def test_background(self):
        for fit in ["contain", "stretch", "cover"]:
            target = self.root / (fit + ".mp4")
            c.render(
                dict(
                    id=self.id,
                    shape="v",
                    bg=self.id,
                    bgFit=fit,
                    fit="cover",
                    split=50,
                    zoom=110,
                    quality="720",
                    start=0.4,
                    end=1.2,
                    title="",
                    subs=[],
                    font="Arial",
                    size=7,
                    color="#ffffff",
                    y=60,
                    stroke=4,
                    blur=[0, 0, 15, 12],
                ),
                target,
            )
            data = c.ff(
                [
                    "-i",
                    target,
                    "-vf",
                    "crop=16:16:340:658",
                    "-frames:v",
                    "1",
                    "-pix_fmt",
                    "rgb24",
                    "-f",
                    "rawvideo",
                    "-",
                ]
            )
            self.assertEqual(max(data) < 20, fit == "contain")
            self.assertEqual(production.inspect(target)["height"], 1280)

    def test_parts_and_chat(self):
        options = dict(mode="count", seconds=5, limit=3)
        self.assertEqual(engine.analyze(self.video, 0, 5, options, [])[-1][1], 5)
        options.update(mode="peaks", rise=0, volume=0, chat=[1, 1.1, 1.3])
        self.assertTrue(
            engine.analyze(self.video, 0, 5, options, [])[0][2].startswith("chat")
        )

    def test_share_mock(self):
        import sharing

        with patch.object(
            sharing, "request", return_value=({}, b'{"ok":true}')
        ) as send:
            sharing.upload(self.video, "telegram", "placeholder", "Test", "123")
            self.assertIn(b"video/mp4", send.call_args.args[1])
        with patch.object(
            sharing,
            "request",
            side_effect=[
                ({"Location": "https://www.googleapis.com/upload/test"}, b""),
                ({}, b'{"id":"test"}'),
            ],
        ) as send:
            sharing.upload(self.video, "youtube", "placeholder", "Test")
            self.assertIn(b"private", send.call_args_list[0].args[1])
        with patch.object(
            sharing,
            "request",
            side_effect=[
                (
                    {},
                    b'{"data":{"publish_id":"ok","upload_url":"https://example.org/upload"}}',
                ),
                ({}, b""),
            ],
        ) as send:
            sharing.upload(self.video, "tiktok", "placeholder", "Test")
            self.assertEqual(send.call_args.args[1], self.video.read_bytes())

    def test_camera(self):
        target = self.root / "camera.mp4"
        c.render(
            dict(
                id=self.id,
                shape="v",
                bg=c.rings,
                bgFit="contain",
                fit="cover",
                split=55,
                zoom=110,
                quality="720",
                start=0,
                end=0.8,
                title="Title",
                subs=[],
                font="Arial",
                size=7,
                color="#ffffff",
                y=60,
                stroke=4,
                camera=[0, 0, 25, 25],
            ),
            target,
        )
        self.assertGreater(target.stat().st_size, 5000)
