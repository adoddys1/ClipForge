import unittest
from unittest.mock import patch
import discovery, intelligence


class Ranking(unittest.TestCase):
    def search(self, levels, lines=(), **extras):
        options = dict(mode="peaks", smart=True, seconds=8, limit=1, speech=2)
        options.update(extras)
        with patch("engine.envelope", return_value=levels), patch("perception.detect_events", return_value=[]):
            return discovery.find(None, 0, len(levels)/4, options, lines)

    def test_short_click_loses_to_sustained_event(self):
        audio = [-42]*240
        audio[40] = -1
        audio[160:165] = [-20]*5
        row = self.search(audio)[0]
        self.assertTrue(row[0] <= 40 < row[1])

    def test_quiet_section(self):
        audio = [-12]*200 + [-52]*120
        audio[280:284] = [-33]*4
        row = self.search(audio)[0]
        self.assertTrue(row[0] <= 70 < row[1])

    def test_reaction(self):
        audio = [-40]*240
        audio[40:45] = [-12]*5
        audio[160:165] = [-18]*5
        row = self.search(audio, [[40,42,"Ого, что произошло?"]], chat=[40,41,42])[0]
        self.assertIn("speech",row[2])
        self.assertIn("chat",row[2])
        self.assertTrue(row[0] <= 40 < row[1])

    def test_repeat_and_override(self):
        lines = [[t,t+2,"Ого, как он это сделал за одну секунду?"] for t in (10,30)]
        for opts,count in [({},1),({"unique":False},2),({"keywords":"секунду"},2)]:
            self.assertEqual(len(self.search([-45]*180,lines,limit=3,**opts)),count)

    def test_silence(self):
        self.assertEqual(self.search([-90]*240),[])
    def test_fillers_keep_original_timings(self):
        from finishing import speech_edits
        lines = [[10,14,"Смотри эм вот",[[10,11],[11,11.4],[13,14]]]]
        opt, spans = speech_edits(dict(start=10,end=14,cleanGaps=True,cleanFillers=True,subs=lines))
        self.assertEqual(opt["subs"][0][2],"Смотри вот")
        self.assertEqual(lines[0][2],"Смотри эм вот")
        self.assertEqual(opt["subs"][0][3],[[10,11],[13,14]])
        self.assertAlmostEqual(sum(b-a for a,b in spans),2.36)

    def test_render_speech(self):
        import test_v6,clipforge,av
        video=test_v6.Release()
        video.setUp()
        self.addCleanup(video.doCleanups)
        video.generate()
        result=video.root/"clean.mp4"
        clipforge.render(dict(video.opts(),cleanGaps=True,subs=[[0,.5,"hello"],[2.5,3,"world"]]),result)
        with av.open(str(result)) as stream:
            for track in [stream.streams.audio[0],stream.streams.video[0]]:
                self.assertAlmostEqual(float(track.duration*track.time_base),1.36,delta=.09)

    def test_face_switch(self):
        import finishing
        boxes=[[0,100,200,30],[1,520,200,30],[2,104,200,30]]
        self.assertEqual(finishing.stabilize(boxes)[1][1],102)
        boxes[-1][1]=520
        self.assertEqual(finishing.stabilize(boxes)[1][1],520)

    def test_style_pack(self):
        import advanced, io
        from pathlib import Path
        raw=Path("styles.json").read_bytes()
        with patch("advanced.urllib.request.urlopen",return_value=io.BytesIO(raw)):
            self.assertEqual(len(advanced.Features().style_pack()),3)
        with patch("advanced.urllib.request.urlopen",return_value=io.BytesIO(raw.replace(b'"name"',b'"extra":1,"name"'))):
            with self.assertRaises(ValueError):
                advanced.Features().style_pack()

    def test_movie_window(self):
        import production
        from unittest.mock import Mock
        data=b"pts_time:2.5\nlavfi.scene_score=0.8\npts_time:10.25\nlavfi.scene_score=0.95\n"
        opt=dict(mode="movie",limit=4,seconds=3,smart=True,minScore=5)
        with patch("production.subprocess.run",return_value=Mock(returncode=0,stdout=data)),patch("engine.envelope",return_value=[]):
            results=discovery.find("movie",6,16,opt,[])
        self.assertEqual(len(results),1)
        self.assertTrue(results[0][0]<=8.5<results[0][1])
        self.assertIn("80%",results[0][2])

    def test_hourly_rank(self):
        import production
        from pathlib import Path
        session=production.Capture(None,None,30,1,{},None,local=True)
        with patch("discovery.find",return_value=[[15,20,"best"],[0,4,"first"]]):
            self.assertEqual(session.analyze(Path("Live-00000.mp4"),30,dict(hour=1)),[[15,20,"best"]])
            self.assertEqual(session.analyze(Path("Live-00001.mp4"),30,dict(hour=1)),[])
            self.assertEqual(len(session.analyze(Path("Live-00002.mp4"),30,dict(hour=1,_captureOffset=3601.5))),1)
            self.assertEqual(session.history[-1],3616.5)

    def test_text_profile_no_audio(self):
        import providers
        with patch("providers.send") as send:
            with self.assertRaises(ValueError):
                providers.recognize(b"x"*1200,0,10,"ru",dict(type="openai",audio=""),"dummy")
            with self.assertRaises(ValueError):
                providers.highlight([[0,1,"Hello"]],dict(type="openai",model=""),"dummy","")
            send.assert_not_called()

    def test_cloud_timing(self):
        import providers
        words=[dict(start=-1,end=.3,word="one"),dict(start=.3,end=11,word="two"),dict(start=12,end=16,word="late")]
        with patch("providers.send",return_value=dict(words=words)):
            self.assertEqual(providers.recognize(b"x"*1200,20,30,"en",dict(type="openai",audio="speech"),"dummy"),[[20,20.3,"one"],[20.3,30,"two"]])

    def test_stalled_capture(self):
        import production,tempfile
        from pathlib import Path
        from unittest.mock import Mock
        with tempfile.TemporaryDirectory() as d:
            session=production.Capture(Path(d),None,10,1,{},None,local=True)
            process=Mock()
            process.poll.return_value=None
            session.process=process
            with patch("production.time.monotonic",side_effect=[0,1,95]), patch.object(session.stop_event,"wait",side_effect=[False,True]), patch("production.shutil.disk_usage",return_value=Mock(free=2**31)):
                session.supervise(process)
            self.assertEqual(session.error,"connection")
            self.assertTrue(session.stop_event.is_set())
            process.wait.assert_called_once()
