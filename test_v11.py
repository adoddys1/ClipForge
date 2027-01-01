import io, tempfile, unittest
from pathlib import Path
from unittest.mock import patch, Mock

import archives, encoding11, intelligence, finishing, compositor, production, semantic


class Workflow11(unittest.TestCase):
    def test_public_archives(self):
        for url,key in [("https://www.twitch.tv/demo/videos","315"),
                        ("https://kick.com/demo","140b4de9-9b04-4451-b4d9-afe5d500c1b6")]:
            with patch("yt_dlp.YoutubeDL") as client:
                client.return_value.__enter__.return_value.extract_info.return_value = dict(entries=[
                    dict(id="12",is_live=True),dict(id="13",availability="subscriber_only"),
                    dict(id="../../filename"),dict(id="v"+key if key=="315" else key,title="last")])
                self.assertEqual(archives.feed(url),[(key,"last")])
                self.assertTrue(archives.address(url,key).endswith("/videos/"+key))
        for invalid in ("https://kick.com/../test","https://twitch.tv/videos/12","https://bad.invalid/test"):
            with self.assertRaises(ValueError):
                archives.channel(invalid)

    def test_chat_times(self):
        row='{"replayChatItemAction":{"videoOffsetTimeMsec":"8100","actions":[{"addChatItemAction":{}}]}}'
        self.assertEqual(archives.chat_times([row,"invalid",row,"{}"]),[8,8])

    def test_chat_replay_file(self):
        row='{"replayChatItemAction":{"videoOffsetTimeMsec":"8100","actions":[{"addChatItemAction":{}}]}}'
        with patch("yt_dlp.YoutubeDL") as client:
            def download(*args, **kwargs):
                tmp = Path(client.call_args.args[0]["outtmpl"]).parent
                (tmp/"replay.live_chat.json").write_text(row+"\ninvalid\n"+row,encoding="utf8")
            client.return_value.__enter__.return_value.extract_info.side_effect = download
            self.assertEqual(archives.youtube_chat("AbCde_12345"),[8,8])
            self.assertFalse(Path(client.call_args.args[0]["outtmpl"]).parent.exists())

    def test_resume_model(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"test.part"
            for status,body in ((206,b"def"), (200,b"abcdef")):
                p.write_bytes(b"abc")
                stream = io.BytesIO(body)
                stream.status=status
                stream.headers={"Content-Range":"bytes 3-5/6"}
                with patch("urllib.request.urlopen", return_value=stream) as fetch:
                    production.download_part("https://example.invalid/a",p,6,lambda n:None)
                    self.assertEqual(fetch.call_args.args[0].get_header("Range"),"bytes=3-")
                self.assertEqual(p.read_bytes(),b"abcdef")

    def test_gpu_fallback(self):
        app=Mock()
        app.ff.side_effect=[ValueError("driver"),None]
        args=["-i","test","-c:v","libx264","-preset","veryfast","-crf","19","out.mp4"]
        with patch("encoding11.choose",return_value="qsv"):
            encoding11.encode(app,{"encoder":"auto"},args,"folder")
        self.assertIn("h264_qsv",app.ff.call_args_list[0].args[0])
        self.assertEqual(app.ff.call_args_list[1].args[0],args)
        self.assertIn("fallback",encoding11.last)

    def test_trimmed_timeline(self):
        opts=dict(start=20,end=30,manualCuts=[[21,22],[21.5,23],[25,26]],promo="ad",
                  adTimes="4,7",adFreeze=True,adLength=1,
                  subs=[[20,24,"one two three four",[[20,21],[21,22],[22,23],[23,24]]],
                        [27,29,"ending"]])
        plan=compositor.timeline(opts)
        self.assertEqual(plan["times"],[2,4])
        self.assertEqual(plan["duration"],9)
        self.assertEqual(plan["subs"],[[0,2,"one four"],[6,8,"ending"]])
        self.assertEqual(opts["subs"][0][2],"one two three four")
        with self.assertRaises(ValueError):
            finishing.speech_edits(dict(start=0,end=2,manualCuts=[[0,2]]))
        self.assertEqual(finishing.speech_edits(dict(start=0,end=2,manualCuts=[[0,1]]))[1],[(1,2)])

    def test_multiple_kinds_single_visual_pass(self):
        import numpy as np
        model=Mock()
        model.clip.side_effect=[np.array([1.,0.]),np.array([0.,1.])]
        with patch("semantic.path", return_value=True), patch("semantic.model",return_value=model), \
                patch("semantic.vector",side_effect=[np.array([1.,0.]),np.array([0.,1.])]), \
                patch("semantic.frames",return_value=[(2,None),(15,None)]) as frames:
            hits=intelligence.category(None,0,20,dict(categories=["action","emotion"],limit=1,seconds=4),[])
        self.assertEqual(len(hits),2)
        self.assertEqual(model.clip.call_count,2)
        frames.assert_called_once()

    def test_complete_replies(self):
        ctx=intelligence.Context(0,20,[[1,4,"what happened?"],[4,7,"that was close"],[13,14,"hello"]])
        self.assertAlmostEqual(ctx.near(6.6,6,8),7.12)
        self.assertGreater(ctx.score(1,7,"test"),ctx.score(2,6,"test"))

    def test_render_two_cuts_freeze_and_loop(self):
        import test_v6,clipforge as c,av
        fixture=test_v6.Release()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        fixture.generate()
        result=fixture.root/"v11.mp4"
        opts=dict(fixture.opts(),manualCuts=[[.3,.6],[1.5,1.9]],promo=fixture.id,
                  adTimes="1",adFreeze=True,adLength=.5,adSound=True,hits=True,
                  bg=c.motions["drop"],finale=True)
        c.render(opts,result)
        with av.open(str(result)) as stream:
            for track in (stream.streams.audio[0],stream.streams.video[0]):
                self.assertAlmostEqual(float(track.duration*track.time_base),2.8,delta=.1)

    def test_camera_and_mask(self):
        import test_v6,clipforge as c
        fixture=test_v6.Release()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        fixture.generate()
        def follow(*args,track=None):
            track.extend([[0,.1,.2],[.4,.15,.25]])
            return [10,20,20,30]
        result=fixture.root/"tracked.mp4"
        with patch("finishing.follow",side_effect=follow),patch("banner.detect",side_effect=[[5,5,20,20],[40,50,20,20]]):
            c.render(dict(fixture.opts(),end=.8,autoCam=True,moveCam11=True,autoBlur=True,moveMask11=True),result)
        self.assertGreater(production.inspect(result)["duration"],.7)


    def test_motion_burst_and_audio(self):
        import gameplay,numpy as np
        movement=np.zeros(80)
        movement[31:36]=15
        muted=gameplay.score(movement,[],4,24,1)
        self.assertEqual(len(muted),1)
        self.assertAlmostEqual(muted[0][1],12.5,delta=1)
        loud=gameplay.score(movement,[-55]*31+[-12]*6+[-55]*43,4,24,1)
        self.assertGreater(loud[0][0],muted[0][0])
        self.assertIn("audio",loud[0][2])

    def test_sustained_action_outranks_overlay(self):
        import gameplay,numpy as np
        overlay=np.full(80,2.)
        overlay[32:37]=60
        action=overlay.copy()
        action[23:47]=16
        action[32:37]=48
        levels=[-50]*32+[-14]*5+[-50]*43
        brief=gameplay.score(overlay,levels,0,20,1)
        sustained=gameplay.score(action,levels,0,20,1)
        self.assertTrue(brief and sustained)
        self.assertGreater(sustained[0][0],brief[0][0])

    def test_motion_rejects_flash_cut_and_constant_scroll(self):
        import gameplay,numpy as np
        frames=np.zeros((80,54,96),dtype=np.uint8)
        frames[31]=255
        frames[44:,:,30:]=190
        self.assertFalse(gameplay.score(gameplay.motion(frames),[],0,20,1))
        self.assertFalse(gameplay.score(np.full(80,24.),[],0,20,1))

    def test_archive_incomplete_not_imported(self):
        import settings
        with tempfile.TemporaryDirectory() as td,patch.object(settings,"read",return_value={"output":td}),patch("yt_dlp.YoutubeDL") as client:
            app=Mock()
            def extract(*args,**kwargs):
                Path(client.call_args.args[0]["outtmpl"]).write_bytes(b"fixture")
                return dict(duration=9000,title="replay")
            client.return_value.__enter__.return_value.extract_info.side_effect=extract
            with patch("production.inspect",return_value={"duration":7200}),self.assertRaises(ValueError):
                archives.fetch("https://twitch.tv/demo","100",app,360)
            app.add.assert_not_called()
            self.assertFalse(client.call_args.args[0]["skip_unavailable_fragments"])
            with patch("production.inspect",return_value={"duration":9000}):
                archives.fetch("https://twitch.tv/demo","100",app,360)
                archives.fetch("https://twitch.tv/demo","100",app,360)
            self.assertEqual(client.call_count,2)
            self.assertEqual(app.add.call_args.args[0].name,"100-360p.mp4")


    def test_motion_rating_does_not_count_volume_twice(self):
        opts=dict(mode="peaks",smart=True,seconds=12,_audio=[-40]*100,
                  _motionLift={0:6,12:20},_signals={0:["game","volume"],12:["game","volume"]})
        hits=intelligence.refine(None,0,24,opts,[],[[0,12,"game · motion + audio"],[12,24,"game · motion + audio"]])
        self.assertEqual(hits[0][0],12)
        self.assertNotEqual(hits[0][2],hits[1][2])
        self.assertNotIn("volume",hits[0][2])
        self.assertTrue(all(not h[2].endswith("10/10") for h in hits))
        opts["_motionLift"]={0:38,12:53}
        strong=intelligence.refine(None,0,24,opts,[],[[0,12,"game · motion + audio"],[12,24,"game · motion + audio"]])
        self.assertNotEqual(strong[0][2],strong[1][2])
        self.assertEqual(strong[0][0],12)
