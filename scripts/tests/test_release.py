"""Tests of the release gate and of the check of the package."""
import sys
import tomllib
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCRIPTS))

import release_gate  # noqa: E402
import test_package  # noqa: E402

WORKFLOWS = SCRIPTS.parent / '.github' / 'workflows'


class Gate(unittest.TestCase):
    def test_only_crates_io_opens_it(self):
        for line, is_open in (('publish = ["crates-io"]', True), ('publish = false', False),
                              ('publish = true', False), ('publish = []', False), ('', False)):
            manifest = tomllib.loads(f'[package]\nname = "x"\n{line}\n')
            self.assertEqual(release_gate.is_open(manifest), is_open, line)

    def test_a_folder_is_found_in_every_table(self):
        manifest = tomllib.loads('''
            [dependencies]
            a = { path = "../a" }
            b = "1"
            [dev-dependencies]
            c = { version = "1", path = "../c" }
            [target.'cfg(unix)'.dependencies]
            d = { path = "../d" }
            e = { version = "1" }
        ''')
        self.assertEqual(release_gate.from_folders(manifest), ['a', 'c', 'd'])


class Package(unittest.TestCase):
    def test_the_size_has_a_warning_and_a_limit(self):
        self.assertIsNone(test_package.size_problem(5_000_000))
        self.assertTrue(test_package.size_problem(5_000_001).startswith('::warning::'))
        self.assertTrue(test_package.size_problem(9_000_001).startswith('::error::'))

    def test_a_lost_file_is_named(self):
        self.assertEqual(test_package.missing(['src/a.rs', 'docs/b.md'], {'x-1/src/a.rs'}, 'x-1'), ['docs/b.md'])


class Workflows(unittest.TestCase):
    def test_the_tests_run_on_three_systems_and_the_release_waits_for_them(self):
        ci = (WORKFLOWS / 'ci.yml').read_text(encoding='utf-8')
        self.assertIn('os: [ubuntu-latest, macos-latest, windows-latest]', ci)
        self.assertIn('python: ["3.11", "3.x"]', ci)
        release = (WORKFLOWS / 'release.yml').read_text(encoding='utf-8')
        self.assertIn('workflows: ["CI"]', release)
        self.assertTrue(ci.startswith('name: CI\n'))
        self.assertIn('scripts/release_gate.py', release)


if __name__ == '__main__':
    unittest.main()
