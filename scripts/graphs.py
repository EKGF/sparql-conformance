"""Graphs in memory, and facts as text that is the same in each run. Needs pyoxigraph."""
from __future__ import annotations

import collections
from collections.abc import Iterable

import pyoxigraph as ox

RDF = 'http://www.w3.org/1999/02/22-rdf-syntax-ns#'
RDFS = 'http://www.w3.org/2000/01/rdf-schema#'
NIL = ox.NamedNode(RDF + 'nil')
FORMATS = {'ttl': ox.RdfFormat.TURTLE, 'nt': ox.RdfFormat.N_TRIPLES, 'nq': ox.RdfFormat.N_QUADS,
           'trig': ox.RdfFormat.TRIG, 'rdf': ox.RdfFormat.RDF_XML}


def read(content: bytes, address: str) -> list[ox.Quad]:
    """The facts of a file, in the order of the file.

    Not `pyoxigraph.Store`: that changes literals, for instance "300"^^xsd:byte into an xsd:integer.
    """
    return list(ox.parse(content, format=FORMATS[address.rsplit('.', 1)[1]], base_iri=address))


class Graph:
    """The facts of one file, by subject."""

    def __init__(self, content: bytes, address: str) -> None:
        self.address, self.facts = address, read(content, address)
        self.about = collections.defaultdict(dict)
        for fact in self.facts:
            self.about[fact.subject].setdefault(fact.predicate.value, []).append(fact.object)

    def all(self, subject, predicate: str) -> list:
        return self.about[subject].get(predicate, []) if subject in self.about else []

    def one(self, subject, predicate: str):
        """The only value, or None if there is no value."""
        found = self.all(subject, predicate)
        if len(found) > 1:
            raise ValueError(f'{self.address}: {subject} has {len(found)} values of {predicate}')
        return found[0] if found else None

    def having(self, predicate: str) -> list[tuple]:
        """The subjects and values of a predicate."""
        return [(fact.subject, fact.object) for fact in self.facts if fact.predicate.value == predicate]

    def items(self, node) -> list:
        """The members of a list."""
        found, seen = [], set()
        while node != NIL:
            first, rest = self.all(node, RDF + 'first'), self.all(node, RDF + 'rest')
            if len(first) != 1 or len(rest) != 1 or node in seen:
                raise ValueError(f'{self.address}: a broken list')
            seen.add(node)
            found.append(first[0])
            node = rest[0]
        return found


class Labels:
    """Gives blank nodes a label by their first appearance. Those of the reader differ in each run."""

    def __init__(self) -> None:
        self.names: dict[ox.BlankNode, ox.BlankNode] = {}

    def of(self, term):
        if isinstance(term, ox.BlankNode):
            return self.names.setdefault(term, ox.BlankNode(f'b{len(self.names) + 1}'))
        if isinstance(term, ox.Triple):
            return ox.Triple(self.of(term.subject), term.predicate, self.of(term.object))
        return term


def as_text(facts: Iterable[ox.Quad]) -> bytes:
    """Facts as sorted N-Quads, each once."""
    labels = Labels()
    lines = {ox.serialize([ox.Quad(labels.of(fact.subject), fact.predicate, labels.of(fact.object), labels.of(fact.graph_name))],
                          format=ox.RdfFormat.N_QUADS).decode() for fact in facts}
    return ''.join(sorted(lines)).encode()
