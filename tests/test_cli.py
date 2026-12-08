#!/usr/bin/env python3
"""Offline regression tests. All install commands use mocks, never real sudo/APT/Brew."""
import errno
import fcntl
import os
from pathlib import Path
import pty
import re
import stat
import struct
import subprocess
import tempfile
import termios
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'ztk'
LINUX = 'curl wget git unzip gnupg2 software-properties-common build-essential apt-transport-https ca-certificates jq tree htop tmux zsh'.split()
MAC = 'curl wget git jq tree htop tmux zsh unzip'.split()

class CliTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.bin = self.root / 'bin'
        self.bin.mkdir()
        self.inventory = self.root / 'inventory'
        self.inventory.write_text('\n'.join(LINUX) + '\n')
        self.env = dict(os.environ, PATH=f'{self.bin}:{os.environ["PATH"]}',
                        TMPDIR=str(self.root), INVENTORY=str(self.inventory),
                        MOCK_OS='Linux', TERM='xterm-256color', NO_COLOR='')
        self.mock('uname', '''case "$1" in -s) echo "$MOCK_OS";; -m) echo x86_64;; -n) echo testhost;; esac''')
        self.mock('dpkg-query', '''for last; do :; done
if grep -Fxq -- "$last" "$INVENTORY"; then printf installed; else exit 1; fi''')
        self.mock('apt', '''echo 'Get:1 mocked package-manager output'
if [[ "${MOCK_FAIL:-}" == 1 ]]; then echo 'mock install failed' >&2; exit 42; fi
if [[ "$1" == install && "${MOCK_NO_INSTALL:-}" != 1 ]]; then
    shift; for arg; do [[ "$arg" == -* ]] || printf '%s\\n' "$arg" >> "$INVENTORY"; done
fi
exit 0''')
        self.mock('apt-cache', '''[[ "${MOCK_NO_CANDIDATE:-}" != 1 ]] && echo "  Candidate: 1.0" || echo "  Candidate: (none)"''')
        self.mock('sudo', '''case "$1" in -p) exit "${MOCK_AUTH_FAIL:-0}";; apt) exec apt "${@:2}";; *) echo 'Unexpected privileged command' >&2; exit 99;; esac''')
        self.mock('brew', '''case "$1" in
list) [[ "${MOCK_BREW_FAIL:-}" != 1 ]] || exit 1; cat "$INVENTORY";;
update) echo 'Updating Homebrew mock';;
install) shift; printf '%s\\n' "$@" >> "$INVENTORY"; echo 'Homebrew install mock';;
upgrade) echo 'Homebrew upgrade mock';;
*) exit 99;; esac''')
        self.mock('figlet', 'echo UNEXPECTED_FIGLET; exit 99')
        self.mock('lolcat', 'echo UNEXPECTED_LOLCAT; exit 99')

    def mock(self, name, body):
        f = self.bin / name
        f.write_text('#!/usr/bin/env bash\n' + body + '\n')
        f.chmod(0o755)

    def run_cli(self, *args, **changes):
        return subprocess.run(['bash', str(SCRIPT), *args], env={**self.env, **changes},
                              text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              stdin=subprocess.DEVNULL, timeout=15)

    def interactive(self, cols=100, choices=b'q\n', **changes):
        master, slave = pty.openpty()
        fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack('HHHH', 40, cols, 0, 0))
        proc = subprocess.Popen(['bash', str(SCRIPT)], stdin=slave, stdout=slave, stderr=slave,
                                env={**self.env, **changes})
        os.close(slave)
        try:
            os.write(master, choices)
            chunks = []
            while True:
                try: data = os.read(master, 65536)
                except OSError as exc:
                    if exc.errno == errno.EIO: break
                    raise
                if not data: break
                chunks.append(data)
            self.assertEqual(proc.wait(timeout=5), 0)
            return b''.join(chunks).decode('utf-8', errors='replace')
        finally:
            os.close(master)
            if proc.poll() is None: proc.kill(); proc.wait()

    def test_version_help(self):
        self.assertEqual(self.run_cli('--version').stdout.strip(), 'ZeroTrustKit v1.2.5')
        self.assertIn('--verbose', self.run_cli('--help').stdout)

    def test_linux_all_present(self):
        self.assertIn('[INSTALLED 14/14]', self.run_cli('--status').stdout)

    def test_linux_partial(self):
        self.inventory.write_text('\n'.join(x for x in LINUX if x not in ('git', 'tmux')) + '\n')
        out = self.run_cli('--status').stdout
        self.assertIn('[PARTIAL 12/14]', out)
        self.assertIn('Missing: git tmux', out)
        self.assertNotIn('\x1b[', out)

    def test_linux_none(self):
        self.inventory.write_text('')
        self.assertIn('[NOT INSTALLED 0/14]', self.run_cli('--status').stdout)

    def test_mac_inventory(self):
        self.inventory.write_text('\n'.join(MAC) + '\n')
        self.assertIn('[INSTALLED 9/9]', self.run_cli('--status', MOCK_OS='Darwin').stdout)
        self.inventory.write_text('\n'.join(MAC[:-1]) + '\n')
        out = self.run_cli('--status', MOCK_OS='Darwin').stdout
        self.assertIn('[PARTIAL 8/9]', out)
        self.assertIn('Missing: unzip', out)

    def test_mac_unknown(self):
        self.assertIn('[UNKNOWN:', self.run_cli('--status', MOCK_OS='Darwin', MOCK_BREW_FAIL='1').stdout)

    def test_quiet_install_and_recheck(self):
        self.inventory.write_text('curl\n')
        r = self.run_cli('--install', 'base_packages')
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn('[OK] Base Packages [INSTALLED 14/14]', r.stdout)
        self.assertNotIn('Get:1', r.stdout)
        self.assertEqual(list(self.root.glob('ztk-install.*')), [])
        self.assertIn('[INSTALLED 14/14]', self.run_cli('--status').stdout)

    def test_mac_install_and_recheck(self):
        self.inventory.write_text('curl\n')
        r = self.run_cli('--install', 'base_packages', MOCK_OS='Darwin')
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn('[INSTALLED 9/9]', r.stdout)
        self.assertNotIn('Homebrew install mock', r.stdout)

    def test_verbose(self):
        r = self.run_cli('--verbose', '--install', 'base_packages')
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn('Get:1 mocked', r.stdout)

    def test_failure_log(self):
        r = self.run_cli('--install', 'base_packages', MOCK_FAIL='1')
        self.assertEqual(r.returncode, 42, r.stdout)
        self.assertIn('[FAILED]', r.stdout)
        self.assertNotIn('[OK]', r.stdout)
        self.assertIn('mock install failed', r.stdout)
        logs = list(self.root.glob('ztk-install.*'))
        self.assertEqual(len(logs), 1)
        self.assertEqual(stat.S_IMODE(logs[0].stat().st_mode), 0o600)

    def test_postinstall_verification(self):
        self.inventory.write_text('curl\n')
        r = self.run_cli('--install', 'base_packages', MOCK_NO_INSTALL='1')
        self.assertNotEqual(r.returncode, 0)
        self.assertIn('Base package verification failed', r.stdout)
        self.assertNotIn('[OK]', r.stdout)

    def test_green_shield(self):
        out = self.interactive()
        self.assertIn('>_', out)
        self.assertIn('[###]', out)
        self.assertIn('[INSTALLED 14/14]', out)
        self.assertIn('\x1b[1;92m', out)
        self.assertNotIn('UNEXPECTED_', out)
        codes = re.findall(r'\x1b\[([0-9;]*)m', out)
        self.assertTrue(set(codes) <= {'0', '0;32', '1;92', '2;32', '1'}, codes)

    def test_narrow_and_no_color(self):
        out = self.interactive(cols=42, NO_COLOR='1')
        self.assertIn('ZeroTrustKit', out)
        self.assertIn('[###]', out)
        self.assertNotIn(' _____ ', out)
        self.assertNotRegex(out, r'\x1b\[[0-9;]*m')

    def test_failed_queue_not_successful(self):
        out = self.interactive(choices=b'1\n0\n\nq\n', MOCK_FAIL='1')
        self.assertIn('Failed tools remain selected for retry', out)
        self.assertNotIn('All operations completed!', out)
        self.assertIn('Queue: 1 tool(s)', out)

    @unittest.skipUnless(os.geteuid() != 0, 'Requires a non-root process')
    def test_auth_failure(self):
        r = self.run_cli('--install', 'base_packages', MOCK_AUTH_FAIL='1')
        self.assertNotEqual(r.returncode, 0)
        self.assertIn('authentication was not granted', r.stdout)
        self.assertNotIn('[OK]', r.stdout)

    def test_vendor_install_uses_configured_apt(self):
        for tool, package in [('azure_cli', 'azure-cli'), ('docker', 'docker-ce'), ('aws_cli', 'awscli'), ('kubernetes', 'kubectl')]:
            with self.subTest(tool=tool):
                r = self.run_cli('--install', tool)
                self.assertEqual(r.returncode, 0, r.stdout)
                self.assertIn(package, self.inventory.read_text().splitlines())

    def test_missing_vendor_package_fails_closed(self):
        r = self.run_cli('--install', 'lazydocker', MOCK_NO_CANDIDATE='1')
        self.assertNotEqual(r.returncode, 0)
        self.assertIn('No configured APT package', r.stdout)
        self.assertNotIn('[OK]', r.stdout)

    def test_no_remote_installers_or_docker_group_mutation(self):
        source = SCRIPT.read_text()
        for token in ('curl -', 'wget -', 'sudo -E', 'sudo usermod', 'apt-add-repository', 'sudo gpg'):
            self.assertNotIn(token, source)
        self.assertIn('APT::Get::AllowUnauthenticated=false', source)

    def test_invalid_tool(self):
        r = self.run_cli('--install', 'bogus')
        self.assertNotEqual(r.returncode, 0)
        self.assertIn('Unknown tool', r.stdout)

if __name__ == '__main__':
    unittest.main()
