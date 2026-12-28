# /// script
# requires-python = ">=3.11"
# dependencies = ["pyoxigraph==0.5.14"]
# ///
"""Make the suites of the W3C from clones of https://github.com/w3c/rdf-tests and https://github.com/w3c/data-shapes.

    uv run scripts/update_w3c.py <rdf-tests> <data-shapes>           write the suites
    uv run scripts/update_w3c.py <rdf-tests> <data-shapes> --check   only compare, and fail if something differs

It reads committed files only, at the commits in sources/w3c.toml. Each file of the W3C is copied byte for byte. It also writes
docs/numbers.md: the tests of each manifest, ours, and a reason for each one that is not in a suite.
"""
from __future__ import annotations

import argparse
import sys
import tomllib
from collections import Counter
from pathlib import Path

import proof
import suite_files
from clone import Clone
from graphs import RDF
from w3c_tests import MF, Test

SOURCES = suite_files.ROOT / 'sources'
RDF_TESTS_RIGHTS = """Copyright © {year} World Wide Web Consortium and the contributors of the tests.
Distributed by them under both the W3C Test Suite License and the W3C 3-clause
BSD License. LICENSE.txt has the text of both. This folder uses the second."""
SPARQL10_RIGHTS = """
tests/LICENSE and tests/README are files of the original too. They have the
W3C Software Notice and License of 2002, for the tests as they were in 2008."""
DATA_SHAPES_RIGHTS = """This software or document includes material copied from or derived from
"{title}",
{page}
Copyright © {year} World Wide Web Consortium.
https://www.w3.org/copyright/software-license-2023/

LICENSE.txt has the full text of the licence."""
# id, title, repository, folder, published address, licence, file with the licence, rights
SUITES = [
    (f'w3c-sparql{version}', f'Tests of the W3C for SPARQL {name}', 'rdf-tests', f'sparql/sparql{version}',
     f'https://w3c.github.io/rdf-tests/sparql/sparql{version}', 'https://www.w3.org/Consortium/Legal/2008/03-bsd-license',
     'w3c-tests-licence.txt', RDF_TESTS_RIGHTS + (SPARQL10_RIGHTS if version == 10 else ''))
    for version, name in ((10, '1.0'), (11, '1.1'), (12, '1.2, a draft'))
] + [('w3c-sparql12-rl', 'Tests of the W3C for SPARQL 1.2 RL, a draft', 'data-shapes', 'shacl12-test-suite/tests/sparql-rl',
      'https://w3c.github.io/rdf-tests/sparql-rl', 'https://www.w3.org/copyright/software-license-2023/',
      'w3c-software-licence.txt', DATA_SHAPES_RIGHTS)]
# Files of the original that are not in a manifest and belong to the suite.
EXTRA = {'w3c-sparql10': ['LICENSE', 'README']}


def toml(name: str) -> dict:
    return tomllib.loads((SOURCES / name).read_text(encoding='utf-8'))


class Suite:
    """One suite, from the folder of a repository."""

    def __init__(self, name: str, clone: Clone, left_out: dict) -> None:
        self.name, self.clone, self.left_out = name, clone, left_out
        self.files = suite_files.Files()
        self.cases: list[dict] = []
        # For each manifest: the tests by type, those in the suite, and the reasons for the others.
        self.numbers: dict[str, tuple[Counter, int, Counter]] = {}

    def convert(self, errata: list[dict]) -> None:
        by_case: dict[str, list[str]] = {}
        for erratum in errata:
            for case in erratum['cases']:
                by_case.setdefault(case, []).append(erratum['id'])
        for path in sorted(path for path in self.clone.files if path.endswith('.ttl') and 'manifest' in path.rsplit('/', 1)[1]):
            self.manifest(path, by_case)
        if lost := by_case.keys() - {case['id'] for case in self.cases}:
            raise ValueError(f'{self.name}: sources/errata.toml names cases that do not exist: {sorted(lost)}')
        for name in EXTRA.get(self.name, []):
            self.files.add(f'tests/{name}', self.clone.files[f'{self.clone.folder}/{name}'])

    def manifest(self, path: str, errata: dict[str, list[str]]) -> None:
        graph = self.clone.graph(path)
        listed = [test for _, entries in graph.having(MF + 'entries') for test in graph.items(entries)]
        others = [subject for subject, kind in graph.having(RDF + 'type') if kind.value.endswith('Test') and subject not in listed]
        types, reasons, taken = Counter(), Counter(), 0
        for iri in listed + others:
            test = Test(self.clone, self.files, path, iri)
            types[test.type] += 1
            reason = self.left_out['unlisted'][iri.value] if iri in others else (
                self.left_out['manifests'].get(path) or self.left_out['types'].get(test.type))
            if reason:
                reasons[reason] += 1
            else:
                self.cases.append(test.case(errata))
                taken += 1
        if types:
            self.numbers[path] = types, taken, reasons
        if taken or not types:
            # The manifest itself goes along, so everybody can look up a test.
            self.files.add('tests' + path.removeprefix(self.clone.folder), self.clone.files[path])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('rdf_tests', type=Path)
    parser.add_argument('data_shapes', type=Path)
    parser.add_argument('--check', action='store_true')
    options = parser.parse_args()
    places = {'rdf-tests': options.rdf_tests, 'data-shapes': options.data_shapes}
    sources, left_out = toml('w3c.toml'), toml('left-out.toml')
    all_errata = toml('errata.toml')['erratum']
    status, suites = 0, []
    for name, title, repository, folder, address, licence, licence_file, rights in SUITES:
        source = sources[repository]
        clone = Clone(places[repository], source['commit'], folder, address)
        if clone.date != source['date']:
            raise ValueError(f'the commit of {repository} is of {clone.date}; correct sources/w3c.toml')
        errata = [erratum for erratum in all_errata if erratum['suite'] == name]
        suite = Suite(name, clone, left_out)
        suite.convert(errata)
        page = f'{source["repository"]}/tree/{clone.commit}/{folder}'
        words = {'title': title, 'page': page, 'year': clone.date[:4]}
        notice = (SOURCES / 'w3c-notice.txt').read_text(encoding='utf-8').format(
            line='=' * len(title), date=clone.date, rights=rights.format(**words), **words)
        extra = {'NOTICE.txt': notice.encode(), 'LICENSE.txt': (SOURCES / licence_file).read_bytes()}
        about = {'id': name, 'title': title, 'source': page, 'retrieved': source['retrieved'], 'licence': licence, 'archive': None}
        entries = [{'id': erratum['id'], 'class': erratum['class'], 'reason': erratum['reason'].strip(), 'reference': erratum['reference']}
                   for erratum in errata]
        status |= suite_files.write(about, suite.cases, entries, suite.files.contents | extra, options.check)
        suites.append(suite)
    status |= proof.write_numbers(suites, options.check)
    for suite in suites:
        status |= proof.check_copies(suite)
    return status


if __name__ == '__main__':
    sys.exit(main())
