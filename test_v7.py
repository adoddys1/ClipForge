import io,hashlib,json,sys,tempfile,unittest,os
from pathlib import Path
from unittest.mock import patch,Mock
import clipforge as c, release, storage, settings, engine, perception, production, library6


def fake(tag):
    name="ClipForge-"+tag[1:].split("-")[0]+".exe"
    return dict(tag_name=tag,assets=[dict(name=name,browser_download_url=release.BASE+tag+"/"+name,
      digest="sha256:"+hashlib.sha256(b"demo").hexdigest())])


class Version7(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        for obj,key,value in [(settings,'ROOT',self.root),(settings,'PREF',self.root/'workspace.json'),
                              (release,'VERSION','0.7.0'),(release,'BETA',True),
                              (perception,'MODEL',self.root/'models'),(c,'window',Mock())]:
            p=patch.object(obj,key,value,create=True)
            p.start()
            self.addCleanup(p.stop)
        self.api=c.Api()

    def test_select_latest(self):
        rows=[fake('v0.7.1'),fake('v0.8.0-beta'),fake('v0.6.9'),fake('v0.7.0')]
        self.assertEqual(max(release.candidates(rows,True))[1],'v0.8.0-beta')
        self.assertEqual(max(release.candidates(rows,False))[1],'v0.7.1')
        self.assertEqual(list(release.candidates([fake('v0.7.0')],True))[0][1],'v0.7.0')
        rows[1]['assets'][0]['digest']=None
        self.assertEqual(max(release.candidates(rows,True))[1],'v0.7.1')

    def test_patch_install(self):
        rows=[fake('v0.7.1-beta')]
        def fetch(url,**kw):
            return io.BytesIO(b'demo' if url.endswith('.exe') else json.dumps(rows).encode())
        with patch('urllib.request.urlopen',side_effect=fetch),patch.object(sys,'frozen',True,create=True),patch('subprocess.Popen') as pop:
            path=Path(self.api.update_check(True))
            self.assertTrue(library6.install_update())
            self.assertEqual(pop.call_args.args[0],[str(path),'--install-update'])
            path.write_bytes(b'bad')
            with self.assertRaises(ValueError):library6.install_update()
            self.assertEqual(pop.call_count,1)

    def test_bad_prefs(self):
        for text in ['null','[]','{"advanced":"bad"}','{"features":null}','{']:
            settings.PREF.write_text(text)
            self.api.config()
        self.assertTrue(settings.PREF.with_suffix('.invalid').exists())
        settings.save({'studioPresets':{'a':{}},'channels':[],'stylePack8':[]})
        self.assertEqual(settings.read()['stylePack8'],[])
        self.assertIn('a',settings.read()['studioPresets'])

    def test_backup(self):
        for n in (1,2):
            self.api.snapshot(dict(items=[],queue=[],options={},number=n))
        library6.destination("recovery").write_text('{')
        self.assertEqual(self.api.resume()['number'],1)
        file=library6.root()/('a'*36+'.mp4')
        file.touch()
        self.assertTrue(self.api.cache_report(0)['broken'])
        self.assertTrue(file.exists())

    def test_invalid_weights(self):
        folder=perception.MODEL/'whisper-small'
        folder.mkdir(parents=True)
        for f in production.MODELS['small'][2]:(folder/f).touch()
        with patch.object(engine,'small_path',folder):
            self.assertFalse(engine.valid(folder))
        with patch("urllib.request.urlopen",return_value=io.BytesIO(b'{}')) as req:
            req.return_value.headers={}
            with self.assertRaises(ValueError):production.install(['small'],print)
            self.assertTrue(req.called)

    def test_atomic_save(self):
        p=self.root/'srt.srt'
        p.write_text('before')
        with patch.object(Path,'replace',side_effect=OSError):
            with self.assertRaises(OSError):settings.atomic(p,'new')
        self.assertEqual(p.read_text(),'before')

    def test_project(self):
        source=self.root/'ролик.mp4'
        source.write_bytes(c.sources[c.rings].read_bytes())
        key=c.add(source)
        with self.assertRaises(ValueError):self.api.prepare(key,99)
        converted=self.api.prepare(key,0)
        project=self.root/'монтаж.json'
        c.window.create_file_dialog.return_value=[str(project)]
        self.api.save_project(dict(items=[dict(id=converted),dict(id=key)],options={},cues={key:[]}))
        c.sources[converted].unlink()
        moved=source.rename(self.root/'new.mp4')
        c.window.create_file_dialog.side_effect=[[str(project)],[str(moved)]]
        restored=self.api.load_project()
        self.assertTrue(c.sources[restored['items'][0]['id']].is_file())
        self.assertEqual(c.sources[restored['items'][1]['id']],moved)

    def test_portable(self):
        p=self.root/'demo.json'
        path=self.root/'a.mp4'
        path.write_bytes(b'123')
        k=c.add(path)
        c.window.create_file_dialog.return_value=[str(p)]
        self.api.save_project(dict(items=[dict(id=k)],options={},cues={},portable=True))
        path.unlink()
        self.assertEqual(c.sources[self.api.load_project()['items'][0]['id']].read_bytes(),b'123')

    def test_disk_guard(self):
        cap=production.Capture(self.root,'test',2,1,{},c.add,local=True)
        p=cap.process=Mock()
        p.poll.return_value=None
        with patch('shutil.disk_usage',return_value=Mock(free=100)):
            cap.supervise(p)
        self.assertEqual(cap.error,'space')
        self.assertTrue(cap.stop_event.is_set())
        self.assertIn('low disk',(self.root/'capture.log').read_text())


