# /// script
# requires-python = ">=3.11"
# dependencies = ["pyoxigraph==0.5.14"]
# ///
"""Do the expected rows of the W3C hold together? It reads the suites only, and asks no product.

- Every literal of a row is in the data or in the query, except where the query calculates a value. A result that breaks this has
  changed the spelling of a term.
- Every variable of a row is in the head.
- FROM and FROM NAMED name only graphs of the dataset.

    uv run scripts/check_expected.py
"""
from __future__ import annotations

import json
import re
import sys

import pyoxigraph as ox

import suite_files
from graphs import read
from rows import Rows


def parts(term):
    if isinstance(term, ox.Triple):
        yield from (*parts(term.subject), *parts(term.object))
    yield term


def problems(check: dict, content, bases: dict[str, str]) -> set[str]:
    """What is wrong with one check. `content` gives the content of a document."""
    entries = check['dataset'] + [entry for service in check['services'] for entry in service['dataset']]
    given = {part for entry in entries for fact in read(content(entry['document']), bases[entry['document']])
             for term in (fact.subject, fact.object) for part in parts(term)}
    query = content(check['query']).decode()
    # Escapes stand for a character. The query has the text of a literal with them, or with one or both sorts replaced.
    points = re.sub(r'\\u([0-9A-Fa-f]{4})', lambda match: chr(int(match[1], 16)), query)
    plain = re.sub(r'\\(.)', lambda match: {'n': '\n', 't': '\t', 'r': '\r'}.get(match[1], match[1]), query)
    result, found = Rows.read(content(check['result']), 'nq', 'result.nq'), set()
    for row in result.rows:
        found |= {f'?{name} is not in the head' for name in row.keys() - set(result.variables)}
        found |= {f'?{name} has {part}, which is not in the question' for name, term in row.items() if name not in check['calculated']
                  for part in parts(term) if isinstance(part, ox.Literal) and part not in given
                  and not any(part.value in text for text in (query, points, plain))}
    return found


def graphs_of(check: dict, query: str) -> set[str]:
    """The graphs in FROM that the dataset doesn't have."""
    base = re.search(r'\bBASE\s*<([^>]*)>', query, re.IGNORECASE)
    named = re.findall(r'\bFROM\s+(?:NAMED\s+)?<([^>]*)>', query, re.IGNORECASE)
    there = {entry['graph'] for entry in check['dataset']}
    return set() if base else {name for name in named if not any(graph and graph.endswith(name) for graph in there)}


def main() -> int:
    status, checked = 0, 0
    for index in sorted(suite_files.SUITES.glob('*/index.json')):
        for case in json.loads(index.read_text(encoding='utf-8'))['cases']:
            paths = {document['name']: index.parent / document['path'] for document in case['documents']}
            bases = {document['name']: document['base'] for document in case['documents']}
            for check in case['checks']:
                if case['origin'] == 'own' or check['kind'] != 'query' or check['form'] != 'solutions':
                    continue
                checked += 1
                found = problems(check, lambda name: paths[name].read_bytes(), bases)
                found |= {f'FROM <{name}> is not in the dataset' for name in graphs_of(check, paths[check['query']].read_text(encoding='utf-8'))}
                for problem in sorted(found):
                    print(f'{"erratum" if check["errata"] else "wrong"}: {check["id"]}: {problem}')
                    status |= not check['errata']
    print(f'looked at {checked} results')
    return int(status)


if __name__ == '__main__':
    sys.exit(main())
