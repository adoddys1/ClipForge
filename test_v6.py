from pathlib import Path
import tempfile, unittest
from unittest.mock import patch
import clipforge as c, discovery, intelligence, production, finishing, library6, settings, broadcast, perception


class Release(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.source = self.root / "source.mp4"

    def generate(self):
        c.ff(
            [
                "-f",
                "lavfi",
                "-i",
                "testsrc2=s=480x270:r=30:d=6",
                "-f",
                "lavfi",
                "-i",
                "sine=frequency=200:duration=6",
                "-c:v",
                "libx264",
                "-c:a",
                "aac",
                self.source,
            ]
        )
        self.id = c.add(self.source)

    def opts(self):
        return dict(
            id=self.id,
            shape="v",
            bg=c.motions["orbit"],
            bgFit="contain",
            fit="cover",
            split=55,
            zoom=100,
            quality="720",
            start=0,
            end=3,
            title="Тест",
            lowerText="lower",
            subs=[[0.1, 2.1, "два слова", [[0.1, 0.4], [0.9, 2.1]]]],
            words="karaoke",
            font="Arial",
            size=7,
            color="#ffeebb",
            y=60,
            stroke=4,
        )

    def test_word_alignment(self):
        t = finishing.karaoke(
            "one two", 0, 2, "karaoke", "#ff4488", [[0, 0.25], [0.5, 2]]
        )
        self.assertEqual(t[1][0], 0.5)
        self.assertIn("112", t[1][2])

    def test_phrase(self):
        self.assertEqual(
            list(
                intelligence.occurrences(
                    [[2, 4, "новые скидки"], [4, 6, "на билеты"]], "скидка на билет"
                )
            )[0][1],
            2,
        )

    def test_balance(self):
        self.assertEqual(
            intelligence.hourly(
                [[3200, 3240], [6500, 6510], [2, 5], [7200, 7201]], 1, 3
            ),
            [[3200, 3240], [7200, 7201]],
        )

    def test_pause(self):
        opts = dict(mode="parts", seconds=10, limit=3, rate=False, snap=True)
        with patch("engine.envelope", return_value=[]):
            hits = discovery.find("video", 0, 30, opts, [[6, 9, "ok!"], [10, 12, "hi"]])
        self.assertLess(hits[0][1], 10)
        self.assertEqual(hits[0][1], hits[1][0])
        self.assertEqual(hits[-1][1], 30)

    def test_continuity(self):
        self.generate()
        opt = dict(
            mode="peaks",
            rise=2,
            volume=1,
            speech=2,
            limit=4,
            hour=3,
            seconds=4,
            after=True,
            whole=True,
            keywords="вау",
            autoSpeech=True,
        )
        session = production.Capture(
            self.root, self.source, 2, 1, opt, c.add, local=True
        )
        with patch("discovery.captions", return_value=[[1.8, 2.5, "Вау!"]]):
            session.thread.start()
            session.thread.join(25)
        info = session.poll()
        self.assertEqual(info["error"], "")
        key, name, dur, hits, lines, stage = info["clips"][0]
        self.assertEqual(stage, "final")
        self.assertGreater(dur, 5.9)
        self.assertTrue(hits[0][0] < 2 < hits[0][1])

    def test_draft(self):
        self.generate()
        with patch.object(settings, "ROOT", self.root):
            api = c.Api()
            api.snapshot(
                dict(
                    slot="new",
                    items=[dict(id=self.id)],
                    options={},
                    queue=[],
                    background=c.motions["spiral"],
                    keep=True,
                )
            )
            key = api.shelf()["drafts"][0][0]
            self.assertEqual(api.resume(key)["background"], c.motions["spiral"])
            api.prior(self.id, [[2, 4]])
            self.assertEqual(api.prior(c.add(self.source)), [[2, 4]])
            api.forget_draft(key)
            self.assertFalse(api.shelf()["drafts"])

    def test_cinema(self):
        import perception
        from contextlib import nullcontext
        installed = bool(perception.paths()[1])
        paths = nullcontext() if installed else patch("perception.paths", return_value=(None, "fixture"))
        session = nullcontext() if installed else patch("perception.yunet")
        self.generate()
        opt = dict(
            self.opts(),
            cinema=True,
            autoCam=True,
            camera=[10, 20, 30, 30],
            camHeight=26,
            camFit="blur",
            fps60=True,
            masks=[[5, 6, 16, 14], [10, 30, 10, 8]],
            vary=True,
            barTop=True,
            bar=True,
            finale=True,
        )
        with patch(
            "perception.locate", side_effect=lambda *a: [(30, 130, 320), (40, 520, 320)]
        ), paths, session:
            c.render(opt, self.root / "final.mp4")
        import av

        with av.open(str(self.root / "final.mp4")) as movie:
            self.assertEqual(round(float(movie.streams.video[0].average_rate)), 60)

    def test_breaks(self):
        self.generate()
        opt = dict(
            self.opts(),
            adTimes="0.5,1.8",
            adLength=0.6,
            adSound=True,
            adTone="dim",
            adFreeze=True,
            promo=self.id,
            adLabel="test",
            adSpeed=120,
        )
        out = self.root / "ad.mp4"
        c.render(opt, out)
        result = production.inspect(out)
        self.assertTrue(result["tracks"])
        self.assertAlmostEqual(result["duration"], 4.2, delta=0.13)

    def test_feed(self):
        self.assertEqual(
            broadcast.channel_tabs("https://youtube.com/@hello/live")[0],
            "https://www.youtube.com/@hello/videos",
        )
        with self.assertRaises(ValueError):
            broadcast.channel_tabs("https://example.com/@hello")
        import yt_dlp

        with patch.object(
            yt_dlp.YoutubeDL,
            "extract_info",
            return_value={
                "entries": [
                    dict(id="00000000001", url="/shorts/x"),
                    dict(id="00000000002", duration=33),
                    dict(id="00000000003", is_live=True),
                ]
            },
        ):
            self.assertEqual(
                broadcast.uploads("https://youtube.com/@hello"),
                [("00000000002", "00000000002")],
            )

    def test_resume_copy(self):
        with (
            patch.object(settings, "ROOT", self.root),
            patch.object(perception, "MODEL", self.root / "old"),
        ):
            perception.MODEL.mkdir()
            (perception.MODEL / "test.bin").write_bytes(b"test")
            library6.move_models(self.root / "new")
            self.assertEqual((settings.model_root() / "test.bin").read_bytes(), b"test")
            self.assertTrue((perception.MODEL / "test.bin").exists())

    def test_limit_with_adaptive_timing(self):
        opt = dict(
            mode="peaks",
            seconds=40,
            maximum=12,
            minimum=7,
            limit=1,
            keywords="вау",
            smart=True,
            adaptive=True,
        )
        with patch("engine.envelope", return_value=[]):
            hits = discovery.find(
                "video", 0, 80, opt, [[40, 44, "вот вау", [[40, 41], [43, 44]]]]
            )
        self.assertTrue(hits[0][0] <= 43 <= hits[0][1])
        self.assertTrue(7 <= hits[0][1] - hits[0][0] <= 12.001)

    def test_rank_with_reaction(self):
        opts = dict(mode="parts", seconds=10, limit=3, rate=True)
        with (
            patch("engine.envelope", return_value=[-60] * 120),
            patch("perception.detect_events", return_value=[(300, 16, "laugh")]),
        ):
            hits = discovery.find(None, 0, 30, opts, [[10.1, 14, "Вот это да!"]])
            self.assertEqual(hits[0][0], 10)
            self.assertIn("laugh", hits[0][2])

    def test_no_tokens(self):
        with patch.object(settings, "ROOT", self.root):
            with self.assertRaises(ValueError):
                c.Api().snapshot(dict(slot="publishing", plans=[dict(token="secret")]))
            self.assertFalse(library6.destination("publishing").exists())

    def test_preserve_word_times(self):
        with patch(
            "engine.transcribe", return_value=[[0, 0.25, "one"], [0.7, 1, "two"]]
        ):
            self.assertEqual(
                discovery.captions(None, 0, 2, "en")[0][3], [[0, 0.25], [0.7, 1]]
            )

    def test_real_motion_files(self):
        import av

        for key in c.motions.values():
            with av.open(str(c.sources[key])) as f:
                self.assertEqual(float(f.streams.video[0].average_rate), 60)
                self.assertEqual(f.streams.video[0].frames, 240)
