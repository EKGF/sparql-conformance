# /// script
# requires-python = ">=3.11"
# dependencies = ["pyoxigraph==0.5.14"]
# ///
"""Write the suite sparql-cases from the files in sources/sparql-cases.

    uv run scripts/write_cases.py           write suites/sparql-cases
    uv run scripts/write_cases.py --check   only compare, and fail if something differs

The sources say which answer is right, and which sections say so. pyoxigraph only reads and writes terms here; it answers no query.
"""
from __future__ import annotations

import sys
import tomllib

import pyoxigraph as ox

import suite_files
from graphs import RDF, as_text
from rows import Rows
from w3c_tests import calculated

SOURCE = suite_files.ROOT / 'sources/sparql-cases'
SUBJECTS = ('scope', 'paths', 'graphs', 'aggregates', 'values', 'patterns', 'updates')
EX = 'http://example.org/'
PREFIXES = {'': EX, 'rdf': RDF, 'xsd': 'http://www.w3.org/2001/XMLSchema#'}
VERSIONS = ('1.1', '1.2')
# The short names in `follows`, with the page for each version of SPARQL.
PAGES = {
    'query': ('https://www.w3.org/TR/2013/REC-sparql11-query-20130321/', 'https://www.w3.org/TR/sparql12-query/'),
    'update': ('https://www.w3.org/TR/2013/REC-sparql11-update-20130321/', 'https://www.w3.org/TR/sparql12-update/'),
    'xpath': ('https://www.w3.org/TR/2010/REC-xpath-functions-20101214/', 'https://www.w3.org/TR/2017/REC-xpath-functions-31-20170321/'),
    'xsd': ('https://www.w3.org/TR/2004/REC-xmlschema-2-20041028/',) * 2,
}
QUERY = {'1.1': ['sparql11-query'], '1.2': ['sparql12-query-basic', 'sparql12-query']}
PROFILES = {
    'query': QUERY, 'read': QUERY,
    'update': {'1.1': ['sparql11-update'], '1.2': ['sparql12-update']},
}
# A product may refuse numbers of more than 18 digits, but may not give a wrong answer for them.
LONG_NUMBERS = 'https://ekgf.org/sparql-conformance/cases/#long-numbers'
SUITE = {
    'id': 'sparql-cases', 'title': 'Small cases for SPARQL: scope, graphs, aggregates, comparison of values, patterns and updates',
    'source': PAGES['query'][0], 'retrieved': None, 'licence': 'https://spdx.org/licenses/MIT', 'archive': None,
}


def term(text: str):
    """A term as Turtle writes it."""
    [fact] = ox.parse(f'{head("@prefix", " .")}<urn:s> <urn:p> {text} .', format=ox.RdfFormat.TURTLE)
    return fact.object


def head(word: str, end: str = '') -> str:
    return ''.join(f'{word} {prefix}: <{address}>{end}\n' for prefix, address in PREFIXES.items())


class Case:
    """One question with its right answer. `shared` has the data of its file."""

    def __init__(self, entry: dict, shared: dict) -> None:
        self.id, self.title, self.follows = entry.pop('id'), entry.pop('title'), entry.pop('follows')
        self.versions = entry.pop('versions', list(VERSIONS))
        self.requires = [LONG_NUMBERS] if entry.pop('long_numbers', False) else []
        self.kind = next((kind for kind in ('update', 'read') if kind in entry), 'query')
        if 'asks' in entry:
            entry |= self.patterns(entry.pop('asks'))
        self.text = entry.pop(self.kind)
        name = entry.pop('use', 'default')
        self.data = entry.pop('data', None) or shared.get('data', {}).get(name)
        self.graphs = entry.pop('graphs', shared.get('graphs', {}))
        self.entry = entry
        self.files, self.documents = suite_files.Files(), []

    @staticmethod
    def patterns(asks: list) -> dict:
        """A column with REGEX for each pattern."""
        columns = [f'v{number}' for number in range(1, len(asks) + 1)]
        parts = [f'  (REGEX({", ".join(str(ox.Literal(text)) for text in (term(value).value, pattern, *([flags] if flags else [])))}) AS ?{name})'
                 for name, (value, pattern, flags, _) in zip(columns, asks)]
        return {'query': 'SELECT\n' + '\n'.join(parts) + '\n{}', 'columns': columns,
                'rows': [['true' if is_match else 'false' for *_, is_match in asks]]}

    def sections(self) -> list[str]:
        """The sections with their full address, for each version once."""
        pages = [(page, section) for page, section in (name.split(':') for name in self.follows)]
        return list(dict.fromkeys(f'{PAGES[page][VERSIONS.index(version)]}#{section}' for version in self.versions for page, section in pages))

    def add(self, name: str, ending: str, content: bytes) -> str:
        self.documents.append(self.files.document(name, f'cases/{self.id}/{name}.{ending}', None, content))
        return name

    def turtle(self, name: str, text: str) -> str:
        return self.add(name, 'ttl', f'{head("@prefix", " .")}\n{text}\n'.encode())

    def dataset(self, name: str, default: str | None, graphs: dict[str, str], write) -> list[dict]:
        found = [{'graph': None, 'document': write(name, default)}] if default else []
        return found + [{'graph': EX + graph, 'document': write(f'{name}-{graph}', text)} for graph, text in sorted(graphs.items())]

    def facts(self, name: str, text: str) -> str:
        # TriG is Turtle with graphs.
        return self.add(name, 'nq', as_text(ox.parse(f'{head("@prefix", " .")}{text}', format=ox.RdfFormat.TRIG)))

    def result(self) -> dict:
        """What the index says about the right answer."""
        if self.kind == 'update':
            if 'after_dataset' in self.entry:
                # One document for all graphs says which of them share a blank node.
                return {'result': [{'graph': None, 'document': self.facts('result', self.entry.pop('after_dataset'))}]}
            after, graphs = self.entry.pop('after'), self.entry.pop('after_graphs', {})
            return {'result': self.dataset('result', after, graphs, self.facts)}
        fields = {'form': 'solutions', 'ordered': self.entry.pop('ordered', False), 'reduced': False, 'calculated': []}
        if 'facts' in self.entry:
            return {**fields, 'form': 'graph', 'result': self.facts('result', self.entry.pop('facts'))}
        if 'boolean' in self.entry:
            rows = Rows(boolean=self.entry.pop('boolean'))
            return {**fields, 'form': 'boolean', 'result': self.add('result', 'nq', rows.as_text())}
        columns, rows = self.entry.pop('columns'), self.entry.pop('rows')
        if any(len(row) != len(columns) for row in rows):
            raise ValueError(f'{self.id}: a row has another number of cells than `columns`')
        found = Rows(columns, [{name: term(cell) for name, cell in zip(columns, row) if cell} for row in rows],
                     list(range(1, len(rows) + 1)) if fields['ordered'] else None)
        fields['calculated'] = calculated(self.text, columns)
        return {**fields, 'result': self.add('result', 'nq', found.as_text())}

    def record(self) -> dict:
        about = ''.join(f'# {line}\n' for line in (f'{self.title}.', *self.sections()))
        ending = 'ru' if self.kind == 'update' else 'rq'
        text = self.add(self.kind, ending, f'{about}{head("PREFIX")}\n{self.text}\n'.encode())
        if self.kind == 'read':
            # The question is only if this is a query. So there is no data and no result.
            fields = {'document': text}
        else:
            fields = {self.kind: text, 'dataset': self.dataset('data', self.data, self.graphs, self.turtle), 'services': [],
                      'requires': self.requires, **self.result()}
        if self.entry:
            raise ValueError(f'{self.id}: unknown fields: {", ".join(self.entry)}')
        profiles = [name for version in self.versions for name in PROFILES[self.kind][version]]
        return {'id': self.id, 'name': self.id, 'iri': None, 'title': self.title, 'origin': 'own', 'documents': self.documents,
                'imports': [], 'checks': [suite_files.check(self.id, self.kind, fields, profiles, [], [])]}


def cases() -> list[Case]:
    found = []
    for subject in SUBJECTS:
        source = tomllib.loads((SOURCE / f'{subject}.toml').read_text(encoding='utf-8'))
        found += [Case(entry, source) for entry in source['case']]
    return found


def main() -> int:
    every = cases()
    records = [case.record() for case in every]
    contents = {path: content for case in every for path, content in case.files.contents.items()}
    return suite_files.write(SUITE, records, [], contents, '--check' in sys.argv[1:])


if __name__ == '__main__':
    sys.exit(main())
