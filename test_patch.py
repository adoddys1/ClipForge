"""Offline regressions for the Windows desktop and the release manager."""
import io
import json
import os
import sys
import tempfile
import unittest
import urllib.parse
from pathlib import Path
from unittest.mock import Mock, MagicMock, patch

import advanced
import clipforge as c
import discovery
import finishing
import library6
import manager
import perception
import production
import providers
import release
import settings
import sharing


class PatchTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.api = c.Api()
        self.window = MagicMock()
        for obj, key, val in (
            (settings, "ROOT", self.root),
            (settings, "PREF", self.root / "prefs.json"),
            (perception, "MODEL", self.root / "models"),
            (c, "cache", self.root / "cache"),
            (c, "sources", c.sources.copy()),
            (c, "window", self.window),
        ):
            self.enterContext(patch.object(obj, key, val, create=True))
        c.cache.mkdir()
        settings.save({"output": str(self.root), "locale": "en"})

    def test_timed_caption_title_and_matches(self):
        lines = [[1, 2, "Hello world!", [[1, 1.4], [1.5, 2]]], [3, 5, "later"]]
        self.assertEqual(self.api.matches(lines, "world"), [(0, 1.5, "world")])
        self.assertEqual(discovery.title(lines, 1, 3), "Hello world!")
        self.assertEqual(discovery.title(lines, 6, 8), "")

    def test_malformed_font(self):
        font = self.root / "broken.ttf"
        font.write_bytes(b"bad")
        self.window.create_file_dialog.return_value = [str(font)]
        before = c.sources.copy()
        with self.assertRaisesRegex(ValueError, "font"):
            self.api.attach("font")
        self.assertEqual(before, c.sources)

    def test_drop_and_attach(self):
        event = self.window.dom.document.events.drop
        advanced.register_drop()
        event.__iadd__.assert_called_once_with(advanced.dropped)
        video = c.sources[c.rings]
        advanced.dropped({"dataTransfer": {"files": [
            {"pywebviewFullPath": str(video)}, {}, {"pywebviewFullPath": str(settings.PREF)}
        ]}})
        js = self.window.evaluate_js.call_args.args[0]
        self.assertTrue(js.startswith("void ingest("))
        (key, name), = json.loads(js[len("void ingest("):-1])
        self.assertEqual((c.sources[key], name), (video, video.name))
        self.window.create_file_dialog.return_value = [str(video)]
        self.assertEqual(self.api.attach("promo")[1], video.name)
        self.window.create_file_dialog.return_value = []
        self.assertIsNone(self.api.attach("logo"))

    def test_model_progress_and_reuse(self):
        import hashlib
        import modelcheck
        data = b"x" * 250000
        digest = hashlib.sha256(data).hexdigest()
        stream = io.BytesIO(data)
        stream.headers = {}
        with patch.dict(modelcheck.WEIGHTS, {("face", perception.FACE): (len(data), digest)}), \
                patch("urllib.request.urlopen", return_value=stream) as fetch:
            self.assertTrue(self.api.install_models(["face"])["face"])
            self.assertEqual((perception.MODEL / perception.FACE).read_bytes(), data)
            self.window.evaluate_js.assert_called_with("analysisStep(1000,1000)")
            self.window.reset_mock()
            self.api.install_models(["face"])
            self.window.evaluate_js.assert_called_with("analysisStep(1000,1000)")
            fetch.assert_called_once()

    def test_channel_feed_bad_records(self):
        with patch("yt_dlp.YoutubeDL") as dl:
            read = dl.return_value.__enter__.return_value.extract_info
            read.return_value = {"entries": [None, "bad", {"id": None},
                {"id": "abcdefghijk", "title": "clip", "duration": 3},
                {"id": "12345678901", "is_live": True}]}
            self.assertEqual(self.api.channel_feed("https://www.youtube.com/@sample"),
                             [("abcdefghijk", "clip")])
            self.assertEqual(read.call_count, 2)

    def test_channel_download_and_reuse(self):
        key = "12345678901"
        with patch("yt_dlp.YoutubeDL") as dl:
            client = dl.return_value.__enter__.return_value
            client.extract_info.return_value = {"title": "test"}
            client.prepare_filename.return_value = str(c.sources[c.rings])
            ident, name = self.api.channel_video(key)
            self.assertEqual(name, "test")
            path = c.sources[ident]
            self.assertEqual(path.read_bytes(), c.sources[c.rings].read_bytes())
            self.assertEqual(c.sources[self.api.channel_video(key)[0]], path)
            client.extract_info.assert_called_once()
            self.api.link("https://youtu.be/" + key, [1, 3])
            self.assertIn("download_ranges", dl.call_args.args[0])

    def test_invalid_times_and_failed_fetch(self):
        with patch("yt_dlp.YoutubeDL") as dl:
            for times in ([4, 1], [1, float("inf")], ["bad", 2]):
                with self.assertRaisesRegex(ValueError, "timestamps"):
                    self.api.link("https://youtu.be/12345678901", times)
            dl.assert_not_called()
            dl.return_value.__enter__.return_value.extract_info.side_effect = OSError("offline")
            with self.assertRaisesRegex(ValueError, "Cannot fetch"):
                self.api.link("https://youtu.be/12345678901")
            self.assertEqual(list(c.cache.iterdir()), [])

    def test_failed_channel_copy(self):
        with patch("clipforge.download", return_value=[c.rings, "test"]), \
                patch("shutil.copyfile", side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                self.api.channel_video("12345678901")
        self.assertEqual(list((self.root / "Channels").iterdir()), [])

    def test_invalid_history(self):
        history = self.root / "exports.json"
        path = str(c.sources[c.rings])
        for bad in (None, {}, [None, 42, [path], "bad.mp4"]):
            history.write_text(json.dumps(bad))
            self.assertEqual(self.api.shelf()["exports"], [])
            library6.log_export(Path(path))
            self.assertEqual(self.api.shelf()["exports"], [path])
            self.assertEqual(self.api.open_export(path)[1], "rings.mp4")
            with self.assertRaises(ValueError):
                self.api.open_export("not-listed.mp4")

    def test_relocate(self):
        self.window.create_file_dialog.return_value = [str(self.root / "target")]
        perception.MODEL.mkdir()
        old = perception.MODEL / "example"
        old.write_bytes(b"keep")
        folder = Path(self.api.relocate())
        self.assertEqual(folder / "models", settings.model_root())
        self.assertEqual((settings.model_root() / old.name).read_bytes(), old.read_bytes())
        with self.assertRaisesRegex(ValueError, "empty"):
            self.api.relocate()

    def test_startup_and_queue(self):
        with patch("winreg.OpenKey"), patch("winreg.SetValueEx") as enable, \
                patch("winreg.DeleteValue", side_effect=FileNotFoundError) as disable, \
                patch.object(sys, "frozen", True, create=True):
            self.api.autostart(True)
            self.assertEqual(enable.call_args.args[-1], '"' + sys.executable + '"')
            self.api.autostart(False)
            disable.assert_called_once()
        with patch("advanced.ctypes.windll") as win, patch("advanced.powershell") as toast, \
                patch("advanced.subprocess.Popen") as pop, patch("advanced.threading.Thread") as thread:
            thread.return_value.start.side_effect = lambda: thread.call_args.kwargs["target"]()
            with patch("advanced.time.sleep", side_effect=lambda _: advanced.awake.clear()):
                self.api.protect_sleep(True)
            self.assertEqual([x.args[0] for x in win.kernel32.SetThreadExecutionState.call_args_list],
                             [0x80000001, 0x80000000])
            self.api.protect_sleep(False)
            self.api.finish_queue("close", True)
            self.window.destroy.assert_called_once()
            self.assertIn("ShowBalloonTip", toast.call_args.args[0])
            self.api.finish_queue("sleep", False)
            win.powrprof.SetSuspendState.assert_called_once()
            self.api.finish_queue("shutdown", False)
            self.assertEqual(pop.call_args.args[0][0], "shutdown.exe")
        items = [Mock(), Mock()]
        with patch.object(c, "captures", dict(enumerate(items))):
            c.stop_all()
        for item in items:
            item.stop.assert_called_once()

    def test_install_missing_start_menu(self):
        src = self.root / "portable.exe"
        src.write_bytes(b"sample")
        with patch.dict(os.environ, {"APPDATA": str(self.root)}), \
                patch.object(sys, "frozen", True, create=True), patch.object(sys, "executable", str(src)), \
                patch("clipforge.subprocess.run") as run:
            dest = Path(self.api.install_app())
            self.assertEqual(dest.read_bytes(), src.read_bytes())
            env = run.call_args.kwargs["env"]
            self.assertTrue(Path(env["CF_MENU"]).parent.is_dir())
            self.assertEqual(Path(env["CF_APP"]), dest)

    def test_refresh_only_existing_startup(self):
        target = self.root / release.EXE
        with patch("winreg.OpenKey") as key, patch("winreg.QueryValueEx") as query, \
                patch("winreg.SetValueEx") as write:
            advanced.refresh_startup(target)
            key.assert_not_called()
            settings.save({"advanced": {"startup": True}})
            query.side_effect = FileNotFoundError
            advanced.refresh_startup(target)
            write.assert_not_called()
            query.side_effect = None
            advanced.refresh_startup(target)
            self.assertEqual(write.call_args.args[-1], f'"{target}"')

    def test_interrupted_install_keeps_previous_exe(self):
        dest = self.root / release.EXE
        dest.write_bytes(b"old")
        with patch.object(sys, "frozen", True, create=True), patch("shutil.copyfile", side_effect=OSError):
            with self.assertRaises(OSError):
                self.api.install_app()
        self.assertEqual(dest.read_bytes(), b"old")

    def test_manager_corrupt_receipt(self):
        with patch.object(manager, "DIST", self.root):
            (self.root / release.EXE).touch()
            for exe in (None, [], "bad"):
                receipt = dict(tag=release.TAG, source=manager.sources(), exe=exe)
                (self.root / "verified.json").write_text(json.dumps(receipt))
                with self.assertRaisesRegex(ValueError, "сборк"):
                    manager.verify()

    def test_manager_setup_offline(self):
        source = self.root / "bundled.exe"
        source.write_bytes(b"sample")
        with patch.object(manager, "ROOT", self.root), patch.object(manager, "PY", self.root / "python.exe"), \
                patch.object(manager, "run", return_value=str(source)) as run:
            manager.setup()
            self.assertEqual((self.root / "ffmpeg.exe").read_bytes(), b"sample")
            self.assertIn("venv", run.call_args_list[0].args)
            self.assertIn("requirements-lock.txt", run.call_args_list[1].args)

    def test_focus_offset(self):
        with patch("perception.paths", return_value=(None, "fake")), \
                patch("perception.yunet"), patch("perception.locate", return_value=(3, 600, 320)), \
                patch("perception.subprocess.check_output", return_value=bytes(640 * 640 * 3)):
            self.assertEqual(self.api.frame(c.rings, 0, 1, 640, 360, 0.5), [100, 50, 1])

    def test_oauth_local_return(self):
        import http.client
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(max_workers=1) as pool:
            def browser(url):
                params = urllib.parse.parse_qs(urllib.parse.urlsplit(url).query)
                redirect = urllib.parse.urlsplit(params["redirect_uri"][0])
                self.assertEqual(redirect.hostname, "127.0.0.1")
                def respond():
                    conn = http.client.HTTPConnection(redirect.hostname, redirect.port, timeout=5)
                    try:
                        query = urllib.parse.urlencode(dict(state=params["state"][0], code="local-code"))
                        conn.request("GET", redirect.path + "?" + query)
                        reply = conn.getresponse()
                        reply.read()
                        return reply.status
                    finally:
                        conn.close()
                self.reply = pool.submit(respond)
                return True
            for service in ("youtube", "tiktok"):
                with patch("connections.time") as clock, patch("webbrowser.open", side_effect=browser), \
                        patch("sharing.request", return_value=({}, b'{"access_token":"local-only"}')) as post:
                    clock.monotonic.side_effect = [0] * 6 + [181]
                    self.assertEqual(self.api.login(service, "demo", "", 0), "local-only")
                    self.assertEqual(self.reply.result(timeout=5), 200)
                    self.assertIn(b"code=local-code", post.call_args.args[1])
        self.assertIsNone(providers.NoRedirect().redirect_request(None, None, 302, "", {}, "https://example.org"))

    def test_browser_unavailable(self):
        with patch("webbrowser.open", return_value=False), \
                patch("connections.time.monotonic", side_effect=[0, 181]):
            with self.assertRaisesRegex(ValueError, "browser"):
                self.api.login("youtube", "demo", "", 0)

    def test_telegram_pair_and_test(self):
        def simulate(url, data, headers):
            if url.endswith("/getMe"):
                return {}, b'{"result":{"username":"test_bot"}}'
            if url.endswith("/getUpdates"):
                chat = {"type": "private", "id": 21}
                msg = {"text": "/start local", "chat": chat}
                return {}, json.dumps({"result": [{"message": msg}]}).encode()
            self.assertTrue(url.endswith("/sendMessage"))
            self.assertEqual(json.loads(data)["chat_id"], "21")
            return {}, b'{"ok":true}'
        with patch("sharing.request", side_effect=simulate), patch("webbrowser.open", return_value=True) as browser, \
                patch("secrets.token_urlsafe", return_value="local"), patch("library6.time.sleep"):
            self.assertEqual(self.api.account("telegram", "123:test"), "test_bot")
            self.assertEqual(self.api.telegram_pair("123:test"), "21")
            browser.assert_called_once_with("https://t.me/test_bot?start=local")
            self.assertTrue(self.api.bot_test("123:test", "21"))
            with self.assertRaisesRegex(ValueError, "destination"):
                self.api.bot_test("123:test", "bad recipient")

    def test_twitch_chat_stream(self):
        with patch("socket.create_connection"), patch("ssl.create_default_context") as tls:
            sock = tls.return_value.wrap_socket.return_value.__enter__.return_value
            sock.recv.side_effect = [b"PING :local\r\n:user JOIN #sample\r\n:user PRIV",
                                     b"MSG #sample :hello\r\n", b""]
            chat = sharing.Chat("Demo", "Sample", "test")
            chat.thread.start()
            chat.thread.join(5)
            self.assertFalse(chat.thread.is_alive())
            self.assertEqual(chat.status, "offline")
            self.assertEqual(chat.token, "")
            self.assertEqual(len(chat.events), 1)
            self.assertIsInstance(chat.events[0], float)
            sock.sendall.assert_called_with(b"PONG :local\r\n")

    def test_media_page_and_range(self):
        from wsgiref.util import setup_testing_defaults
        def get(path):
            environ = {"PATH_INFO": path, "HTTP_RANGE": "bytes=0-31"}
            setup_testing_defaults(environ)
            headers = Mock()
            response = c.app(environ, headers)
            try:
                return headers.call_args.args[0], b"".join(response)
            finally:
                if hasattr(response, "close"):
                    response.close()
        status, page = get("/")
        self.assertTrue(status.startswith("200"))
        self.assertIn(release.VERSION.encode(), page)
        self.assertNotIn(b"__SCRIPT__", page)
        status, data = get("/media/" + c.rings)
        self.assertTrue(status.startswith("206"))
        self.assertEqual(data, c.sources[c.rings].read_bytes()[:32])
        self.assertTrue(get("/media/missing")[0].startswith("404"))

    def test_render_borders_and_overlay(self):
        source = self.root / "sample.mp4"
        c.ff(["-f", "lavfi", "-i", "testsrc2=s=320x180:r=24:d=7",
              "-vf", "pad=320:240:0:30", "-c:v", "libx264", source])
        key = c.add(source)
        self.assertEqual(finishing.detect_borders(source, 0), [320, 180, 0, 30])
        self.assertTrue(all(matches for matches in self.api.intro([key, key])))
        mock_ocr = Mock(stdout=b'["PROMO",128,72,256,144]\n')
        with patch("advanced.powershell", return_value=mock_ocr):
            self.assertEqual(self.api.banner(key, 0), [7, 7, 17, 17])
            opts = dict(id=key, start=0, end=1, quality="720", shape="v", split=50,
                        fit="contain", bg=None, title="", subs=[], font="Arial", stroke=2,
                        color="#eeeeee", size=5, y=75, blackBars=True, autoBlur=True,
                        logo=c.rings)
            out = self.root / "render.mp4"
            c.render(opts, out)
            self.assertEqual(production.inspect(out)["height"], 1280)

    def test_batch_progress(self):
        def scan(path, start, end, opts, lines):
            opts["progress"](1, 2)
            return []
        with patch("discovery.find", side_effect=scan):
            self.api.detect(c.rings, 0, 1, {"batch": [1, 4]}, [])
        self.window.evaluate_js.assert_called_once_with("analysisStep(3,8)")

    def test_category_progress(self):
        import intelligence
        reports = []
        def rank(path, start, end, opts, lines):
            opts["progress"](1, 1)
            return []
        opts = dict(category="dialogue", progress=lambda a, b: reports.append(a / b))
        with patch("semantic.path", return_value=True), patch("semantic.rank", side_effect=rank):
            intelligence.category(None, 0, 2, opts, [[0, 2, "Hello"]])
        self.assertEqual(reports, [0.5, 1.0])

    def test_isolated_packaging(self):
        dirs = []
        def check(*args):
            work = Path(args[args.index("--workpath") + 1])
            self.assertTrue(work.is_dir())
            self.assertEqual(list(work.iterdir()), [])
            (work / "cached").touch()
            dirs.append(work)
        with patch.object(manager, "ROOT", self.root), patch.object(manager, "run", side_effect=check):
            manager.freeze("clipforge.py")
            manager.freeze("clipforge.py")
        self.assertNotEqual(dirs[0], dirs[1])
        self.assertFalse(any(d.exists() for d in dirs))

    def test_hls_complete_after_connection_close(self):
        for code, expected in ((0, ""), (1, "connection")):
            with self.subTest(code=code), tempfile.TemporaryDirectory() as d:
                folder = Path(d)
                (folder / "Live-00000.mp4").touch()
                session = production.Capture(folder, "https://example.org/live.m3u8", 6, 1, None, str, local=True)
                session.watcher = session.reader = Mock()
                session.network_failure = True
                with patch.object(session, "start_process", return_value=Mock(returncode=code)) as start, \
                        patch.object(session.stop_event, "wait", return_value=False), \
                        patch("production.inspect", return_value={"duration": 6.02}), \
                        patch("production.hls_window", side_effect=[(0, [2, 2], False), (0, [2, 2, 2], True)]):
                    session.run()
                self.assertEqual(session.error, expected)
                start.assert_called_once()
