"""Proves that nothing of the W3C was changed or lost.

It doesn't trust the converter. It takes the checksums from Git, and counts the tests in the text of the manifests, without reading them as RDF.
"""
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter

import suite_files

NUMBERS = suite_files.ROOT / 'docs' / 'numbers.md'
HEAD = """---
title: Numbers
nav_order: 3
permalink: /numbers/
description: How many tests each manifest of the W3C has, how many are in our suites, and why some are not.
---

# How many tests there are

`scripts/update_w3c.py` writes this page. Each line is a manifest of the W3C. A test can have more than one check: the answer of a query, and
the same answer written in a format.
"""
COMMENT_OR_TEXT = re.compile(r'"""(?:[^"\\]|\\.|"(?!""))*"""|"(?:[^"\\\n]|\\.)*"|<[^<>\s]*>|#[^\n]*', re.DOTALL)
TEST_TYPE = re.compile(r'(?:\brdf:type|\sa)\s+(?:mf|ut|srlt):(\w+Test(?:11|12)?)\b')
# Each test has one name, also a test without a type.
TEST_NAME = re.compile(r'\bmf:name\s')


def write_numbers(suites: list, is_check: bool) -> int:
    lines, reasons = [HEAD], {}
    for suite in suites:
        lines.append(f'## {suite.name}\n\n| Manifest | W3C | Ours | Not in the suite |\n| --- | ---: | ---: | --- |')
        total = [0, 0, 0]
        for path, (types, taken, left) in suite.numbers.items():
            notes = [f'{number} ({reasons.setdefault(reason, len(reasons) + 1)})' for reason, number in sorted(left.items())]
            short = path.removeprefix(suite.clone.folder + '/')
            lines.append(f'| `{short}` | {types.total()} | {taken} | {", ".join(notes)} |')
            total = [total[0] + types.total(), total[1] + taken, total[2] + left.total()]
        if total[0] != total[1] + total[2]:
            raise ValueError(f'{suite.name}: {total} does not add up')
        lines.append(f'| **All** | **{total[0]}** | **{total[1]}** | **{total[2]}** |\n')
        kinds = Counter(check['kind'] for case in suite.cases for check in case['checks'])
        lines.append('Checks: ' + ', '.join(f'{number} `{kind}`' for kind, number in sorted(kinds.items())) + '.\n')
    lines.append('## Why tests are not in the suite\n')
    lines += [f'{number}. {reason}.' for reason, number in reasons.items()]
    content = '\n'.join(lines) + '\n'
    if is_check:
        if NUMBERS.read_text(encoding='utf-8') == content:
            print('docs/numbers.md: the same')
            return 0
        print('differs: docs/numbers.md')
        return 1
    NUMBERS.write_text(content, encoding='utf-8')
    return 0


def count_in_text(content: bytes) -> tuple[Counter, int]:
    """The types and the number of the tests that the text of a manifest has, without comments and strings."""
    text = COMMENT_OR_TEXT.sub(lambda match: '' if match[0].startswith('#') else '""', content.decode('utf-8'))
    return Counter(TEST_TYPE.findall(text)), len(TEST_NAME.findall(text))


def check_copies(suite) -> int:
    """Look at the files on the disk, and not at what the converter had in mind."""
    folder, wrong = suite_files.SUITES / suite.name, []
    checksums = suite.clone.checksums()
    index = json.loads((folder / 'index.json').read_text(encoding='utf-8'))
    copies = {path.relative_to(folder).as_posix(): path.read_bytes() for path in (folder / 'tests').rglob('*') if path.is_file()}
    for path, content in copies.items():
        checksum = hashlib.sha1(b'blob %d\0' % len(content) + content).hexdigest()
        if checksums.get(suite.clone.folder + path.removeprefix('tests')) != checksum:
            wrong.append(f'not a copy of the file of the W3C: {path}')
    named = {document['path'] for case in index['cases'] for document in case['documents']}
    wrong += [f'a document without a file: {path}' for path in named if not (folder / path).is_file()]
    if len({case['iri'] for case in index['cases']}) != len(index['cases']):
        wrong.append('two cases have the same address')
    # The text of all manifests against the index.
    for path, (types, _, _) in suite.numbers.items():
        counted, names = count_in_text(suite.clone.files[path])
        if names != types.total() or counted != Counter({kind: number for kind, number in types.items() if kind != 'no type'}):
            wrong.append(f'{path}: the text has {names} tests, {dict(counted)}, and we read {dict(types)}')
    in_text = sum(count_in_text(content)[1] for path, content in suite.clone.files.items() if path.endswith('.ttl'))
    left = sum(left.total() for _, _, left in suite.numbers.values())
    if in_text != len(index['cases']) + left:
        wrong.append(f'the texts have {in_text} tests; the index has {len(index["cases"])}, and {left} have a reason')
    unused = [path for path in suite.clone.files if 'tests' + path.removeprefix(suite.clone.folder) not in copies]
    print('\n'.join(f'wrong: {suite.name}: {line}' for line in wrong)
          or f'{suite.name}: {len(copies)} copies are right; {in_text} tests = {len(index["cases"])} cases + {left} left out; '
             f'{len(unused)} files of the W3C are not needed')
    return 1 if wrong else 0
