"""Tests for the ISOLINUX auto-boot hook, without building an ISO."""
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HOOK = ROOT / 'iso/config/hooks/9999-nexu-autoboot.binary'

class AutobootHookTests(unittest.TestCase):
    def run_hook(self, cfg, live):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            iso = root / 'binary/isolinux'
            iso.mkdir(parents=True)
            (iso / 'isolinux.cfg').write_text(cfg)
            (iso / 'live.cfg').write_text(live)
            result = subprocess.run(['sh', str(HOOK)], cwd=root, text=True, capture_output=True)
            return result, (iso / 'isolinux.cfg').read_text()

    def test_selects_first_normal_live_entry(self):
        result, cfg = self.run_hook('include menu.cfg\ndefault vesamenu.c32\ntimeout 0\n',
                                    'label live-amd64\nlabel live-amd64-failsafe\n')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('timeout 50\n', cfg)
        self.assertIn('ontimeout live-amd64\n', cfg)
        self.assertNotIn('timeout 0\n', cfg)
        self.assertIn('default vesamenu.c32\n', cfg)

    def test_rejects_absent_live_entry(self):
        result, cfg = self.run_hook('timeout 0\n', 'label installer\n')
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(cfg, 'timeout 0\n')

    def test_replaces_previous_timeout(self):
        result, cfg = self.run_hook('TIMEOUT 0\nONTIMEOUT old\n', 'label live-\n')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(cfg, 'timeout 50\nontimeout live-\n')

if __name__ == '__main__':
    unittest.main()
