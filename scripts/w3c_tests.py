"""Makes a case of each test of the W3C for SPARQL. Needs pyoxigraph."""
from __future__ import annotations

import re

import pyoxigraph as ox

import suite_files
from clone import Clone
from graphs import RDF, RDFS, Graph, as_text, read
from rows import Rows

MF = 'http://www.w3.org/2001/sw/DataAccess/tests/test-manifest#'
QT = 'http://www.w3.org/2001/sw/DataAccess/tests/test-query#'
UT = 'http://www.w3.org/2009/sparql/tests/test-update#'
DAWGT = 'http://www.w3.org/2001/sw/DataAccess/tests/test-dawg#'
SRLT = 'http://www.w3.org/ns/sparql-rl-tests#'
SD = 'http://www.w3.org/ns/sparql-service-description#'
ENT = 'http://www.w3.org/ns/entailment/'
OWL_PROFILE = 'http://www.w3.org/ns/owl-profile/'
TOOL = {'tool': 'scripts/update_w3c.py of sparql-conformance, with pyoxigraph', 'version': ox.__version__}
# The regimes of SPARQL 1.1 use the semantics of RDF of 2004.
SEMANTICS = {'Simple': 'simple-entailment', 'RDF': 'rdf-entailment', 'RDFS': 'rdfs', 'D': 'd-entailment', 'RIF': 'rif-core-entailment',
             'OWL-Direct': 'owl2-direct-semantics', 'OWL-RDF-Based': 'owl2-rdf-based-semantics'}
OWL_PROFILES = {'DL': 'owl2-dl', 'EL': 'owl2-el', 'QL': 'owl2-ql', 'RL': 'owl2-rl', 'Full': 'owl2-full'}
QUERIES = ['sparql10-query', 'sparql11-query', 'sparql12-query-basic', 'sparql12-query']
UPDATES = ['sparql11-update', 'sparql12-update']
WELL_FORMED, STRATIFIED = 'sparql12-rl-well-formed', 'sparql12-rl-stratified'
# What needs triple terms, which SPARQL 1.2 Basic doesn't have.
TRIPLE_TERMS = re.compile(r'<<|\{\||~|\b(?:triple|istriple|subject|predicate|object)\s*\(|<triple>|"triple"', re.IGNORECASE)
RESULT_FORMATS = {'csv': 'csv-tsv', 'tsv': 'csv-tsv', 'srj': 'json', 'srx': 'xml'}


def calculated(query: str, variables: list[str]) -> list[str]:
    """The variables of a result that get their value from an expression. Products may spell such a number in another way.

    A variable that only has another name, or MIN, MAX or SAMPLE of a variable, gives a term as it is.
    """
    sources = {}
    text = re.sub(r'"(?:[^"\\\n]|\\.)*"|\'(?:[^\'\\\n]|\\.)*\'|<[^<>\s]*>|#[^\n]*', ' "" ', query)
    for match in re.finditer(r'\bAS\s*[?$](\w+)\s*\)', text, re.IGNORECASE):
        depth, start = 0, match.start()
        while start and depth >= 0:
            start -= 1
            depth += {')': 1, '(': -1}.get(text[start], 0)
        sources.setdefault(match[1], []).append(text[start + 1:match.start()].strip())

    def is_calculated(name: str, seen: frozenset = frozenset()) -> bool:
        for expression in sources.get(name, ()) if name not in seen else ():
            passed = re.fullmatch(r'(?:(?:MIN|MAX|SAMPLE)\s*\(\s*(?:DISTINCT\s*)?)?[?$](\w+)\s*\)?', expression, re.IGNORECASE)
            if not passed or is_calculated(passed[1], seen | {name}):
                return True
        return False
    return [name for name in variables if is_calculated(name)]


class Test:
    """One test of a manifest."""

    def __init__(self, clone: Clone, files: suite_files.Files, manifest: str, iri: ox.NamedNode) -> None:
        self.clone, self.files, self.manifest, self.iri = clone, files, manifest, iri
        self.graph: Graph = clone.graph(manifest)
        self.folder = manifest.rsplit('/', 1)[0].rsplit('/', 1)[1]
        self.local = re.split('[#/]', iri.value)[-1]
        self.id = f'{self.folder}-{self.local}'
        self.type = self.kind()
        self.action = self.graph.one(iri, MF + 'action')
        self.documents: list[dict] = []
        self.names: dict[str, str] = {}

    def kind(self) -> str:
        found = [kind.value.split('#')[1] for kind in self.graph.all(self.iri, RDF + 'type')]
        if len(found) > 1:
            raise ValueError(f'{self.manifest}: {self.iri} has the types {found}')
        return found[0] if found else 'no type'

    # Documents

    def use(self, node: ox.NamedNode, name: str) -> str:
        """The name of an original file in this case."""
        path = self.clone.path(node.value)
        if path not in self.names:
            self.names[path] = name
            self.documents.append(self.files.document(name, 'tests' + path.removeprefix(self.clone.folder), node.value, self.clone.files[path]))
        return self.names[path]

    def content(self, name: str) -> tuple[bytes, str, str]:
        """The content of a document, the end of its name, and its address."""
        [document] = [document for document in self.documents if document['name'] == name]
        return self.files.contents[document['path']], document['path'].rsplit('.', 1)[1], document['base']

    def derive(self, name: str, source: str, part: str, content: bytes) -> str:
        path = f'derived/{self.folder}/{self.local}.{name}.nq'
        self.documents.append(self.files.document(name, path, None, content, {'document': source, 'part': part, **TOOL}))
        return name

    def derive_facts(self, name: str, source: str, part: str) -> str:
        content, _, address = self.content(source)
        return self.derive(name, source, part, as_text(read(content, address)))

    # Questions

    def dataset(self, node, vocabulary: str, name: str) -> list[dict]:
        """The files of a dataset, in our order: the default graph first."""
        plain = [{'graph': None, 'node': data} for data in self.graph.all(node, vocabulary + 'data')]
        named = []
        for graph in self.graph.all(node, vocabulary + 'graphData'):
            file, label = self.graph.one(graph, vocabulary + 'graph'), self.graph.one(graph, RDFS + 'label')
            named.append({'graph': label.value if label else graph.value, 'node': file or graph})
        return [{'graph': entry['graph'], 'document': self.use(entry['node'], f'{name}{word}-{number}')}
                for word, entries in (('data', plain), ('graph', named))
                for number, entry in enumerate(sorted(entries, key=lambda entry: (entry['graph'] or '', entry['node'].value)), 1)]

    def common(self, word: str, text: str, vocabulary: str) -> dict:
        services = sorted((self.graph.one(node, QT + 'endpoint').value, node) for node in self.graph.all(self.action, QT + 'serviceData')) \
            if vocabulary == QT else []
        return {word: text, 'dataset': self.dataset(self.action, vocabulary, ''),
                'services': [{'endpoint': endpoint, 'dataset': self.dataset(node, QT, f'service-{number}-')}
                             for number, (endpoint, node) in enumerate(services, 1)],
                'requires': sorted(feature.value for feature in self.graph.all(self.iri, MF + 'requires'))}

    def evaluation(self) -> list[tuple[str, dict, list[str]]]:
        fields = self.common('query', self.use(self.graph.one(self.action, QT + 'query'), 'query'), QT)
        source = self.use(self.graph.one(self.iri, MF + 'result'), 'expected')
        content, ending, address = self.content(source)
        is_reduced = MF + 'LaxCardinality' in [value.value for value in self.graph.all(self.iri, MF + 'resultCardinality')]
        fields |= {'form': 'solutions', 'ordered': False, 'reduced': is_reduced, 'calculated': []}
        if ending == 'csv':
            # The cells don't say what they were, so nobody can make rows of them.
            return [('write-result', {**fields, 'result': source, 'write_as': 'text/csv'}, self.result_profiles('csv'))]
        result = Rows.read(content, ending, address)
        if result is None:
            fields |= {'form': 'graph', 'result': self.derive_facts('result', source, 'expected-facts')}
            return [('query', fields, self.query_profiles())]
        fields |= {'form': 'solutions' if result.boolean is None else 'boolean', 'ordered': bool(result.places),
                   'calculated': calculated(self.content(fields['query'])[0].decode(), result.variables),
                   'result': self.derive('result', source, 'expected-solutions', result.as_text())}
        checks = [('query', fields, self.query_profiles())]
        if self.folder in ('csv-tsv-res', 'json-res'):
            checks.append(('write-result', {**fields, 'write_as': suite_files.MEDIA_TYPES[ending]}, self.result_profiles(ending)))
        return checks

    def change(self) -> list[tuple[str, dict, list[str]]]:
        fields = self.common('update', self.use(self.graph.one(self.action, UT + 'request'), 'update'), UT)
        expected = self.dataset(self.graph.one(self.iri, MF + 'result'), UT, 'expected-')
        for number, entry in enumerate(expected, 1):
            entry['document'] = self.derive_facts(f'result-{number}', entry['document'], 'expected-facts')
        return [('update', {**fields, 'result': expected}, self.versions(UPDATES))]

    def derivation(self) -> list[tuple[str, dict, list[str]]]:
        rules = self.use(self.graph.one(self.action, SRLT + 'ruleset'), 'rules')
        data = self.use(self.graph.one(self.action, SRLT + 'data'), 'data')
        source = self.use(self.graph.one(self.iri, MF + 'result'), 'expected')
        return [('derive', {'data': data, 'rules': rules, 'facts': self.derive_facts('facts', source, 'expected-facts')}, ['sparql12-rl'])]

    # Profiles

    @property
    def version(self) -> str:
        return re.search(r'sparql1[012]', self.manifest)[0]

    def versions(self, names: list[str]) -> list[str]:
        """The profiles of the version of this test, and of later ones."""
        found = [name for name in names if name >= self.version]
        needs_triple_terms = any(TRIPLE_TERMS.search(self.content(document['name'])[0].decode()) for document in self.documents)
        if self.version == 'sparql12' and (needs_triple_terms or 'triple-terms' in self.folder):
            found = [name for name in found if not name.endswith('-basic')]
        return found

    def query_profiles(self) -> list[str]:
        if self.folder == 'service':
            return self.versions(['sparql11-federated-query', 'sparql12-federated-query'])
        if self.folder == 'entailment':
            return ['sparql11-entailment', *sorted(OWL_PROFILES[word] for word in self.words(SD + 'EntailmentProfile', OWL_PROFILE))]
        return self.versions(QUERIES)

    def result_profiles(self, ending: str) -> list[str]:
        return self.versions([f'sparql{version}-results-{RESULT_FORMATS[ending]}' for version in (11, 12)])

    def words(self, predicate: str, start: str) -> list[str]:
        """The values of a word that can have a list."""
        found = []
        if isinstance(self.action, ox.BlankNode):
            for node in self.graph.all(self.action, predicate):
                found += [node] if isinstance(node, ox.NamedNode) else self.graph.items(node)
        return [node.value.removeprefix(start) for node in found]

    def language(self, kind: str) -> list[tuple[str, dict, list[str]]]:
        """A text that is right or wrong by the grammar."""
        text = self.use(self.action, 'text')
        is_update = 'Update' in self.type
        if self.folder == 'syntax-fed':
            profiles = self.versions(['sparql11-federated-query', 'sparql12-federated-query'])
        elif self.type.startswith('Rules'):
            profiles = ['sparql12-rl']
        else:
            profiles = self.versions(UPDATES if is_update else QUERIES)
        return [(kind, {'document': text}, profiles)]

    def stage(self, kind: str, profile: str) -> list[tuple[str, dict, list[str]]]:
        """Rules that satisfy a condition, or not."""
        return [(kind, {'documents': [self.use(self.action, 'rules')], 'profile': profile}, [profile])]

    def questions(self) -> list[tuple[str, dict, list[str]]]:
        kind = self.type
        if kind in ('QueryEvaluationTest', 'CSVResultFormatTest'):
            return self.evaluation()
        if kind == 'UpdateEvaluationTest':
            return self.change()
        if kind == 'RulesEvalTest':
            return self.derivation()
        for word, stage in (('WellFormedness', WELL_FORMED), ('Stratification', STRATIFIED)):
            if kind.startswith('Rules') and word in kind:
                return self.stage('member' if 'Positive' in kind else 'not-member', stage)
        match = re.fullmatch(r'(?:Rules)?(Positive|Negative)(?:Update)?SyntaxTest(?:11|12)?', kind)
        if not match:
            raise ValueError(f'{self.iri.value}: what is a {kind}?')
        return self.language('read' if match[1] == 'Positive' else 'refuse')

    def case(self, errata: dict[str, list[str]]) -> dict:
        checks = self.questions()
        semantics = sorted(SEMANTICS[word] for word in self.words(SD + 'entailmentRegime', ENT))
        approval = self.graph.one(self.iri, DAWGT + 'approval')
        title = self.graph.one(self.iri, MF + 'name')
        return {'id': self.id, 'name': f'{self.folder}/{self.local}', 'iri': self.iri.value, 'title': title.value if title else self.local,
                'origin': 'w3c-approved' if approval and approval.value == DAWGT + 'Approved' else 'w3c-draft',
                'documents': self.documents, 'imports': [],
                'checks': [suite_files.check(self.id, kind, fields, profiles, semantics, errata.get(self.id, []))
                           for kind, fields, profiles in checks]}
