"""Exercise init selection with isolated command stubs, without running a build."""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HOOK = ROOT / 'iso/config/hooks/0600-nexu-status.chroot'

class StatusEnableHookTests(unittest.TestCase):
    def run_hook(self, init, sysv_installed):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            reporter = root / 'nexu-status.sh'
            reporter.write_text('#!/bin/sh\nexit 0\n')
            reporter.chmod(0o755)
            script = root / 'hook.sh'
            script.write_text(HOOK.read_text().replace('/usr/local/bin/nexu-status.sh', str(reporter)))
            bindir = root / 'bin'
            bindir.mkdir()
            log = root / 'calls'
            for name, body in {
                'readlink': 'printf "%s\\n" "$FAKE_INIT"',
                'dpkg-query': 'printf "%s" "$FAKE_PACKAGE"',
                'systemctl': 'printf "systemctl %s\\n" "$*" >> "$CALL_LOG"',
                'update-rc.d': 'printf "update-rc.d %s\\n" "$*" >> "$CALL_LOG"',
            }.items():
                p = bindir / name
                p.write_text('#!/bin/sh\n' + body + '\n')
                p.chmod(0o755)
            env = dict(os.environ, PATH=str(bindir) + os.pathsep + os.defpath,
                       FAKE_INIT=init, FAKE_PACKAGE='install ok installed' if sysv_installed else '',
                       CALL_LOG=str(log))
            result = subprocess.run(['sh', str(script)], env=env, text=True, capture_output=True)
            return result, log.read_text() if log.exists() else ''

    def test_sysv_registers_status_script(self):
        result, calls = self.run_hook('/usr/sbin/init', True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(calls, 'update-rc.d nexu-status-boot defaults\n')

    def test_systemd_enables_unit(self):
        result, calls = self.run_hook('/usr/lib/systemd/systemd', False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(calls, 'systemctl --root=/ enable nexu-status-boot.service\n')

    def test_unknown_init_fails_closed(self):
        result, calls = self.run_hook('/usr/sbin/other-init', False)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(calls, '')
        self.assertIn('Unsupported init', result.stderr)

if __name__ == '__main__':
    unittest.main()
