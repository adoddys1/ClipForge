import unittest,tempfile,shutil
from pathlib import Path
from unittest.mock import patch
import manager as m,release


class ManagerTests(unittest.TestCase):
    def test_manifest(self):
        self.assertEqual(m.identity(),(release.TAG,release.EXE))
        self.assertEqual(len(m.sources()),len(m.SOURCE))
        for f in m.SOURCE:
            self.assertFalse(Path(f).is_absolute())
            self.assertNotIn("..",Path(f).parts)

    def test_bump(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            (root/'release.py').write_text('VERSION = "0.7.0"\nBETA = True\n')
            with patch.object(m,'ROOT',root):
                self.assertEqual(m.identity(),('v0.7.0-beta','ClipForge-0.7.exe'))
                m.bump(2,True)
                self.assertEqual(m.identity(),('v0.7.1-beta','ClipForge-0.7.1.exe'))
                m.bump(1,True)
                m.bump(None,False)
                self.assertEqual(m.identity(),('v0.8.0','ClipForge-0.8.0.exe'))

    def test_reject_change(self):
        with patch.object(m,'changes',return_value='new'),patch.object(m,'git') as git:
            with self.assertRaises(ValueError):m.push('old')
            git.assert_not_called()

    def test_requested_push(self):
        with patch.object(m,'changes',return_value='files'),patch.object(m,'git') as git,patch.object(m,'verify'),patch.object(m,'log'),patch('webbrowser.open'):
            m.push('files')
            self.assertEqual(git.call_args.args,('push','origin','HEAD:refs/heads/main'))


    def test_missing_receipt(self):
        with tempfile.TemporaryDirectory() as d,patch.object(m,"DIST",Path(d)):
            with self.assertRaisesRegex(ValueError,"сборки"):
                m.verify()

    def test_stable_filter(self):
        from test_v7 import fake
        rows=[None,dict(tag_name=None),dict(tag_name="v1.1.0",assets=[{},None]),fake("v1.1.0-beta"),fake("v1.0.1")]
        with patch.object(release,"VERSION","1.0.0"),patch.object(release,"BETA",False):
            self.assertEqual(max(release.candidates(rows,False))[1],"v1.0.1")
            self.assertEqual(max(release.candidates(rows,True))[1],"v1.1.0-beta")
