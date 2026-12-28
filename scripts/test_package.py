#!/usr/bin/env python3
"""Pack the crate as Cargo publishes it, and test exactly that archive.

It needs every dependency on crates.io.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# crates.io refuses a crate of more than 10 MB.
WARN_BYTES = 5_000_000
MAX_BYTES = 9_000_000
# The suites are most of the package.
PACKED = ('src', 'suites', 'tests', 'docs')


def size_problem(size: int) -> str | None:
    """What is wrong with this size, as a line for GitHub."""
    if size > MAX_BYTES:
        return f'::error::the package has {size} bytes, more than {MAX_BYTES}'
    if size > WARN_BYTES:
        return f'::warning::the package has {size} bytes, more than {WARN_BYTES}'
    return None


def missing(tracked: list[str], packed: set[str], name: str) -> list[str]:
    """The files in Git that the archive does not have."""
    return sorted(path for path in tracked if f'{name}/{path}' not in packed)


def run(*arguments: str, cwd: Path) -> None:
    subprocess.run(arguments, cwd=cwd, check=True)


def main() -> int:
    metadata = subprocess.check_output(
        ['cargo', 'metadata', '--locked', '--no-deps', '--format-version', '1'], cwd=ROOT)
    package, = json.loads(metadata)['packages']
    name = f'{package["name"]}-{package["version"]}'
    tracked = subprocess.check_output(['git', 'ls-files', '-z', *PACKED], cwd=ROOT, text=True, encoding='utf-8')
    with tempfile.TemporaryDirectory(prefix='crate-package-') as temporary:
        folder = Path(temporary)
        run('cargo', 'package', '--locked', '--no-verify', '--target-dir', str(folder / 'pack'), cwd=ROOT)
        archive = folder / 'pack' / 'package' / f'{name}.crate'
        size = archive.stat().st_size
        print(f'the package has {size} bytes')
        if problem := size_problem(size):
            print(problem)
        if size > MAX_BYTES:
            return 1
        with tarfile.open(archive) as bundle:
            if lost := missing(tracked.split('\0')[:-1], set(bundle.getnames()), name):
                print(f'::error::the package does not have {", ".join(lost)}')
                return 1
            bundle.extractall(folder, filter='data')
        os.environ['CARGO_TARGET_DIR'] = str(folder / 'target')
        # The file with the toolchain is not in the archive.
        os.environ['RUSTUP_TOOLCHAIN'] = subprocess.check_output(
            ['rustup', 'show', 'active-toolchain'], cwd=ROOT, encoding='utf-8').split()[0]
        run('cargo', 'test', '--locked', cwd=folder / name)
    return 0


if __name__ == '__main__':
    sys.exit(main())
