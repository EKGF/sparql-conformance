"""Writes the files of a suite, or compares them with what is there. Standard library only."""
from __future__ import annotations

import hashlib
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SUITES = ROOT / 'suites'
NQUADS = 'application/n-quads'
MEDIA_TYPES = {
    'ttl': 'text/turtle', 'nt': 'application/n-triples', 'nq': NQUADS, 'trig': 'application/trig', 'rdf': 'application/rdf+xml',
    'rq': 'application/sparql-query', 'ru': 'application/sparql-update', 'srl': 'application/sparql-rl',
    'srx': 'application/sparql-results+xml', 'srj': 'application/sparql-results+json',
    'csv': 'text/csv', 'tsv': 'text/tab-separated-values',
}
# conformance-core allows these characters in a path, and no more than 120 of them.
SAFE = re.compile(r'[A-Za-z0-9._/-]{1,120}')
# The XML declaration of a file, if it names an encoding.
ENCODING = re.compile(rb'\A(?:\xef\xbb\xbf)?<\?xml[^>]*?encoding\s*=\s*["\']([A-Za-z0-9._-]+)["\']')


class Files:
    """The files of one suite, and what the index says about them."""

    def __init__(self) -> None:
        self.contents: dict[str, bytes] = {}

    def add(self, path: str, content: bytes) -> None:
        if not SAFE.fullmatch(path):
            raise ValueError(f'the path {path} is not allowed')
        if self.contents.setdefault(path, content) != content:
            raise ValueError(f'two files want to be {path}')

    def document(self, name: str, path: str, base: str | None, content: bytes, derived: dict | None = None) -> dict:
        self.add(path, content)
        content.decode('utf-8')
        encoding = ENCODING.match(content)
        return {'name': name, 'path': path, 'media_type': MEDIA_TYPES[path.rsplit('.', 1)[1]], 'base': base,
                'declared_encoding': encoding[1].decode() if encoding else None,
                'sha256': hashlib.sha256(content).hexdigest(), 'derived_from': derived}


def check(case: str, kind: str, fields: dict, profiles: list[str], semantics: list[str], errata: list[str]) -> dict:
    """A check in the order of the format."""
    return {'id': f'{case}/{kind}', 'kind': kind, **fields, 'profiles': profiles, 'semantics': semantics,
            'recognized_datatypes': None, 'errata': errata, 'corrected': None}


def differences(folder: Path, wanted: dict[str, bytes]) -> list[str]:
    """The files that are missing, not wanted, or not the same."""
    there = {path.relative_to(folder).as_posix(): path for path in folder.rglob('*') if path.is_file()}
    return sorted(path for path in wanted.keys() | there.keys()
                  if path not in there or path not in wanted or there[path].read_bytes() != wanted[path])


def write(suite: dict, cases: list[dict], errata: list[dict], files: dict[str, bytes], is_check: bool) -> int:
    """Write suites/<id>, or only say what differs."""
    folder = SUITES / suite['id']
    cases = sorted(cases, key=lambda case: case['id'].encode())
    if len({case['id'].lower() for case in cases}) != len(cases):
        raise ValueError('two cases have the same id')
    if len({path.lower() for path in files}) != len(files):
        raise ValueError('two paths differ only in capitals')
    index = {'format': 1, 'suite': suite, 'cases': cases, 'errata': errata}
    wanted = files | {'index.json': (json.dumps(index, ensure_ascii=False, indent=2) + '\n').encode()}
    if is_check:
        wrong = differences(folder, wanted)
        print('\n'.join(f'differs: suites/{suite["id"]}/{path}' for path in wrong) or f'{suite["id"]}: the same {len(wanted)} files')
        return 1 if wrong else 0
    shutil.rmtree(folder, ignore_errors=True)
    for path, content in wanted.items():
        place = folder / path
        place.parent.mkdir(parents=True, exist_ok=True)
        place.write_bytes(content)
    print(f'wrote {suite["id"]}: {len(cases)} cases, {len(wanted)} files')
    return 0
