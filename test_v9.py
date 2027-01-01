import io
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import patch, Mock

import clipforge as c
import production
import providers


class Preview9(unittest.TestCase):
    def test_probe(self):
        for msg, code in [
            ("This live stream recording is not available.", "ended"),
            ("channel offline", "offline"),
            ("HTTP Error 429", "quota"),
            ("Please sign in", "access"),
            ("timed out", "timeout"),
        ]:
            with patch("production.resolve_live", side_effect=RuntimeError(msg)):
                self.assertEqual(c.Api().stream_probe("https://www.youtube.com/@NASA/live"), code)
        self.assertEqual(c.Api().stream_probe("file:///bad.m3u8"), "invalid")

    def test_playlist(self):
        for text, status in [(b"#EXTM3U\n#EXT-X-ENDLIST", "ended"),(b"Error","invalid"),(b"#EXTM3U\n#EXTINF:6,\nchunk.ts","online")]:
            with patch("urllib.request.urlopen",return_value=io.BytesIO(text)):
                self.assertEqual(production.probe_live("https://example.org/live.m3u8"), status)

    def test_space(self):
        with tempfile.TemporaryDirectory() as d:
            session=production.Capture(Path(d),None,10,1,{},None,local=True)
            process=Mock()
            process.poll.return_value=None
            session.process=process
            with patch("production.shutil.disk_usage",return_value=Mock(free=0)):
                session.supervise(process)
            self.assertEqual(session.error,"space")
            self.assertTrue(session.stop_event.is_set())
            process.wait.assert_called_once()

    def test_delivery_unconfirmed(self):
        import test_v6
        video=test_v6.Release()
        video.setUp()
        self.addCleanup(video.doCleanups)
        video.generate()
        with patch("settings.read", return_value={"output":str(video.root),"locale":"en"}), patch("sharing.upload",side_effect=TimeoutError("private")):
            with self.assertRaisesRegex(ValueError,"Delivery unconfirmed") as ex:
                c.Api().share(video.opts(),"youtube","private","title","","",dict(description="body"))
        self.assertNotIn("private",str(ex.exception))
        folder=next(video.root.glob("Transfer-*"))
        self.assertEqual((folder/"caption.txt").read_text("utf8"),"title\n\nbody")
        self.assertGreater(production.inspect(folder/"clip.mp4")["duration"],2.9)

    def test_delivery_confirmed(self):
        with tempfile.TemporaryDirectory() as d, patch("settings.read",return_value={"output":d}), patch("sharing.upload",return_value="ok"), patch("clipforge.render",side_effect=lambda o,p:p.write_bytes(b"fixture")):
            self.assertEqual(c.Api().share({},"youtube","private","title","",""),"ok")
            self.assertEqual(list(Path(d).iterdir()),[])

    def test_provider_error(self):
        opener=Mock()
        opener.open.side_effect=urllib.error.HTTPError("https://example.org",429,"private",{},None)
        with patch("urllib.request.build_opener",return_value=opener):
            with self.assertRaisesRegex(ValueError,"429.*Quota") as ex:
                providers.send(dict(type="openai",url="https://example.org"),"dummy","chat/completions",b"{}")
        self.assertNotIn("private",str(ex.exception))

    def test_playlist_resume(self):
        with patch("urllib.request.urlopen",return_value=io.BytesIO(b"#EXTM3U\n#EXT-X-MEDIA-SEQUENCE:40\n#EXTINF:2,\na.ts\n#EXTINF:3,\nb.ts\n#EXTINF:2,\nc.ts\n")):
            window=production.hls_window("https://example.org/live.m3u8")
        self.assertEqual(window,(40,[2,3,2],False))
        self.assertEqual(production.resume_position(40,window,5.02)[0],2)
        self.assertEqual(production.resume_position(40,window,2.5),(1,.5,False))
        self.assertEqual(production.resume_position(37,window,2),(0,0,True))
        self.assertEqual(production.resume_position(41,window,3),(2,0,False))

    def test_incomplete_upload(self):
        import sharing
        from unittest.mock import MagicMock
        opener = MagicMock()
        response = opener.open.return_value.__enter__.return_value
        response.status = 206
        response.read.return_value = b""
        with patch("urllib.request.build_opener", return_value=opener):
            with self.assertRaises(ValueError):
                sharing.request("https://example.org",b"clip",{},"PUT",expected=201)
            sharing.request("https://example.org",b"clip",{},"PUT",expected=206)

    def test_missing_receipt(self):
        import sharing
        with tempfile.TemporaryDirectory() as d:
            clip=Path(d)/"clip.mp4"
            clip.write_bytes(b"fixture")
            with patch("sharing.request", return_value=({},b'{"data":{"upload_url":"https://example.org/upload"}}')) as send:
                with self.assertRaises(ValueError):
                    sharing.upload(clip,"tiktok","dummy","QA")
                self.assertEqual(send.call_count,1)
            with patch("sharing.request", side_effect=[({"Location":"https://www.googleapis.com/upload/test"},b""),({},b'{"id":""}')]):
                with self.assertRaises(ValueError):
                    sharing.upload(clip,"youtube","dummy","QA")

    def test_gemini_request(self):
        import json
        from unittest.mock import MagicMock
        opener=MagicMock()
        response=opener.open.return_value.__enter__.return_value
        response.read.return_value=json.dumps({"choices":[{"message":{"content":'{"start":2,"end":6}'}}]}).encode()
        profile=dict(type="openai",url="https://generativelanguage.googleapis.com/v1beta/openai",model="gemini-test")
        with patch("urllib.request.build_opener",return_value=opener):
            self.assertEqual(providers.highlight([[2,6,"fixture"]],profile,"dummy","test"),[2,6])
        req=opener.open.call_args.args[0]
        self.assertEqual(req.full_url,profile["url"]+"/chat/completions")
        self.assertEqual(req.get_header("Authorization"),"Bearer dummy")
        self.assertEqual(json.loads(req.data)["model"],"gemini-test")

    def test_hls_resume_avoids_input_seek(self):
        for elapsed in (8.16, 8.75):
            with self.subTest(elapsed=elapsed), tempfile.TemporaryDirectory() as d:
                folder = Path(d)
                (folder/"Live-00000.mp4").touch()
                session = production.Capture(folder,"https://example.org/live.m3u8",12,2,None,lambda f:"clip",local=True)
                session.watcher = session.reader = Mock()
                cmds = []

                def start(cmd):
                    cmds.append(cmd)
                    session.network_failure = len(cmds)==1
                    return Mock(returncode=0)

                with patch.object(session,"start_process",side_effect=start), patch.object(session.stop_event,"wait",return_value=False), patch("production.inspect",return_value={"duration":elapsed}), patch("production.hls_window",side_effect=[(10,[4,4],False),(10,[4,4,4,4],False)]):
                    session.run()
                self.assertEqual(len(cmds),2)
                for cmd in cmds:
                    self.assertEqual(cmd[cmd.index("-reconnect_streamed")+1], "0")
                retry = cmds[1]
                self.assertEqual(retry[retry.index("-live_start_index")+1],"2")
                self.assertEqual(retry[retry.index("-segment_start_number")+1],"1")
                if elapsed==8.16:
                    self.assertNotIn("-ss",retry)
                else:
                    self.assertGreater(retry.index("-ss"),retry.index("-i"))
                    self.assertEqual(float(retry[retry.index("-ss")+1]),.75)
