"""Tests of the check of commit messages, with a small repository and a stand-in for cog."""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / '.scripts' / 'check-commits.sh'
# Accepts only messages that start with "ok", and writes down what it saw.
COG = '#!/bin/sh\necho "$2" >> "$SEEN"\ncase "$2" in ok*) exit 0 ;; esac\nexit 1\n'


@unittest.skipIf(os.name == 'nt', 'the script runs only on Linux')
class CheckCommits(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name)
        self.seen = self.folder / 'seen'
        self.repository = self.folder / 'repository'
        self.repository.mkdir()
        cog = self.folder / 'cog'
        cog.write_text(COG, encoding='utf-8')
        cog.chmod(0o755)
        self.env = {
            'PATH': f'{self.folder}{os.pathsep}{os.environ["PATH"]}', 'SEEN': str(self.seen),
            'HOME': str(self.folder), 'GIT_CONFIG_NOSYSTEM': '1',
            'GIT_AUTHOR_NAME': 'a', 'GIT_AUTHOR_EMAIL': 'a@example.org',
            'GIT_COMMITTER_NAME': 'a', 'GIT_COMMITTER_EMAIL': 'a@example.org',
        }
        self.git('init', '-q')
        self.commit('first')

    def git(self, *arguments: str) -> str:
        return subprocess.run(['git', *arguments], cwd=self.repository, env=self.env, check=True,
                              capture_output=True, encoding='utf-8').stdout.strip()

    def commit(self, message: str) -> str:
        self.git('commit', '-q', '--allow-empty', '-m', message)
        return self.git('rev-parse', 'HEAD')

    def check(self, *arguments: str) -> tuple[int, list[str]]:
        """The exit code, and the messages that were checked, the newest first."""
        self.seen.write_text('', encoding='utf-8')
        done = subprocess.run([SCRIPT, *arguments], cwd=self.repository, env=self.env, capture_output=True)
        return done.returncode, self.seen.read_text(encoding='utf-8').split()

    def test_only_new_commits_are_checked(self):
        base = self.commit('bad')
        self.commit('ok1')
        self.commit('ok2')
        self.assertEqual(self.check(base, 'HEAD'), (0, ['ok2', 'ok1']))

    def test_without_a_base_all_after_the_first_are_checked(self):
        self.commit('ok1')
        self.commit('ok2')
        for base in ('0' * 40, '', '1' * 40):
            self.assertEqual(self.check(base, 'HEAD'), (0, ['ok2', 'ok1']), base)
        self.commit('bad')
        self.assertEqual(self.check('0' * 40, 'HEAD'), (1, ['bad', 'ok2', 'ok1']))

    def test_a_wrong_message_fails(self):
        base = self.commit('ok1')
        self.commit('bad')
        self.commit('ok2')
        self.assertEqual(self.check(base, 'HEAD'), (1, ['ok2', 'bad']))

    def test_a_head_that_is_not_there_is_an_error(self):
        self.assertEqual(self.check('0' * 40, 'nothing')[0], 2)
        self.assertEqual(self.check('HEAD')[0], 2)


if __name__ == '__main__':
    unittest.main()
