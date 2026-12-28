"""The result of a query, read from each format of the W3C, and written with its own words in N-Quads. Needs pyoxigraph."""
from __future__ import annotations

import dataclasses
import json
from xml.etree import ElementTree

import pyoxigraph as ox

from graphs import RDF, Graph, Labels

RS = 'http://www.w3.org/2001/sw/DataAccess/tests/result-set#'
XSD = 'http://www.w3.org/2001/XMLSchema#'
XML = '{http://www.w3.org/XML/1998/namespace}'
ITS = '{http://www.w3.org/2005/11/its}'
SPARQL = '{http://www.w3.org/2005/sparql-results#}'
DIRECTIONS = {'ltr': ox.BaseDirection.LTR, 'rtl': ox.BaseDirection.RTL}


def literal(value: str, datatype: str | None, language: str | None, direction: str | None) -> ox.Literal:
    if direction:
        return ox.Literal(value, language=language, direction=DIRECTIONS[direction])
    if language:
        return ox.Literal(value, language=language)
    return ox.Literal(value, datatype=ox.NamedNode(datatype or XSD + 'string'))


@dataclasses.dataclass
class Rows:
    """The answer to SELECT, or to ASK when `boolean` has a value."""

    variables: list[str] = dataclasses.field(default_factory=list)
    rows: list[dict] = dataclasses.field(default_factory=list)
    # The place of each row, if the order counts. Rows with the same place may change.
    places: list[int] | None = None
    boolean: bool | None = None

    @classmethod
    def read(cls, content: bytes, ending: str, address: str) -> Rows | None:
        """None if the file has a graph and no result of SELECT or ASK."""
        if ending == 'srx':
            return cls.from_xml(content)
        if ending == 'srj':
            return cls.from_json(content)
        if ending == 'tsv':
            return cls.from_tsv(content)
        return cls.from_graph(Graph(content, address))

    @classmethod
    def from_xml(cls, content: bytes) -> Rows:
        root = ElementTree.fromstring(content)

        def term(node):
            word, text = node.tag.removeprefix(SPARQL), node.text or ''
            if word == 'uri':
                return ox.NamedNode(text)
            if word == 'bnode':
                return ox.BlankNode(text)
            if word == 'triple':
                return ox.Triple(*(term(node.find(SPARQL + part)[0]) for part in ('subject', 'predicate', 'object')))
            if word != 'literal':
                raise ValueError(f'<{word}> is no term')
            return literal(text, node.get('datatype'), node.get(XML + 'lang'), node.get(ITS + 'dir'))
        boolean = root.find(SPARQL + 'boolean')
        if boolean is not None:
            return cls(boolean={'true': True, 'false': False}[boolean.text.strip()])
        return cls([variable.get('name') for variable in root.iter(SPARQL + 'variable')],
                   [{binding.get('name'): term(binding[0]) for binding in row} for row in root.iter(SPARQL + 'result')])

    @classmethod
    def from_json(cls, content: bytes) -> Rows:
        data = json.loads(content)

        def term(node: dict):
            word, value = node['type'], node['value']
            if word == 'uri':
                return ox.NamedNode(value)
            if word == 'bnode':
                return ox.BlankNode(value)
            if word == 'triple':
                return ox.Triple(*(term(value[part]) for part in ('subject', 'predicate', 'object')))
            if word != 'literal':
                raise ValueError(f'"{word}" is no type of a term')
            return literal(value, node.get('datatype'), node.get('xml:lang'), node.get('its:dir'))
        if 'boolean' in data:
            return cls(boolean=data['boolean'])
        return cls(data['head']['vars'], [{name: term(node) for name, node in row.items()} for row in data['results']['bindings']])

    @classmethod
    def from_tsv(cls, content: bytes) -> Rows:
        head, *lines = content.decode('utf-8').removesuffix('\n').split('\n')
        variables, rows = [name.removeprefix('?') for name in head.rstrip('\r').split('\t')], []
        for line in lines:
            cells = line.rstrip('\r').split('\t')
            if len(cells) != len(variables):
                raise ValueError('a row has another number of cells than the head')
            # A cell is written as in Turtle, with its short forms for numbers.
            rows.append({name: next(ox.parse(f'<urn:s> <urn:p> {cell} .', format=ox.RdfFormat.TURTLE)).object
                         for name, cell in zip(variables, cells) if cell})
        return cls(variables, rows)

    @classmethod
    def from_graph(cls, graph: Graph) -> Rows | None:
        found = [subject for subject, kind in graph.having(RDF + 'type') if kind.value == RS + 'ResultSet']
        if not found:
            return None
        [result] = found
        boolean = graph.one(result, RS + 'boolean')
        if boolean is not None:
            return cls(boolean={'true': True, 'false': False}[boolean.value])
        rows, places = [], []
        for solution in graph.all(result, RS + 'solution'):
            bindings = graph.all(solution, RS + 'binding')
            row = {graph.one(node, RS + 'variable').value: graph.one(node, RS + 'value') for node in bindings}
            if len(row) != len(bindings) or None in row.values():
                raise ValueError(f'{graph.address}: a row with a broken binding')
            rows.append(row)
            places.append(graph.one(solution, RS + 'index'))
        if any(places) and not all(places):
            raise ValueError(f'{graph.address}: only some rows have a place')
        return cls([name.value for name in graph.all(result, RS + 'resultVariable')], rows,
                   [int(place.value) for place in places] if any(places) else None)

    def as_text(self) -> bytes:
        """N-Quads, in the order of the rows. The labels of blank nodes say what they are."""
        labels, facts = Labels(), []

        def say(subject, word: str, value) -> None:
            facts.append(ox.Quad(subject, ox.NamedNode(word), value))
        result = ox.BlankNode('result')
        say(result, RDF + 'type', ox.NamedNode(RS + 'ResultSet'))
        if self.boolean is not None:
            say(result, RS + 'boolean', ox.Literal(self.boolean))
        for name in self.variables:
            say(result, RS + 'resultVariable', ox.Literal(name))
        for number, row in enumerate(self.rows, 1):
            solution = ox.BlankNode(f'row{number}')
            say(result, RS + 'solution', solution)
            if self.places:
                say(solution, RS + 'index', ox.Literal(self.places[number - 1]))
            for column, name in enumerate(sorted(row), 1):
                binding = ox.BlankNode(f'row{number}c{column}')
                say(solution, RS + 'binding', binding)
                say(binding, RS + 'variable', ox.Literal(name))
                say(binding, RS + 'value', labels.of(row[name]))
        return b''.join(ox.serialize([fact], format=ox.RdfFormat.N_QUADS) for fact in facts)


