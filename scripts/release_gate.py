#!/usr/bin/env python3
"""Say whether this commit may be released.

Only `publish = ["crates-io"]` in Cargo.toml opens the gate. A missing key keeps it closed. With an open gate, no
dependency may come from a folder: a checkout of this repository alone could not be built.
"""
from __future__ import annotations

import os
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KINDS = ('dependencies', 'dev-dependencies', 'build-dependencies')


def is_open(manifest: dict) -> bool:
    return manifest['package'].get('publish') == ['crates-io']


def from_folders(manifest: dict) -> list[str]:
    """The names of the dependencies that have a path."""
    places = [manifest, *manifest.get('target', {}).values()]
    entries = [entry for place in places for kind in KINDS for entry in place.get(kind, {}).items()]
    return sorted(name for name, value in entries if isinstance(value, dict) and 'path' in value)


def main() -> int:
    manifest = tomllib.loads((ROOT / 'Cargo.toml').read_text(encoding='utf-8'))
    is_released = is_open(manifest)
    if is_released and (names := from_folders(manifest)):
        print(f'Remove the path of {", ".join(names)} in Cargo.toml first', file=sys.stderr)
        return 1
    print(f'The release gate is {"open" if is_released else "closed"}')
    if output := os.environ.get('GITHUB_OUTPUT'):
        with open(output, 'a', encoding='utf-8') as stream:
            stream.write(f'open={str(is_released).lower()}\n')
    return 0


if __name__ == '__main__':
    sys.exit(main())
