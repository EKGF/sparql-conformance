"""The suites are whole, and the index has the form of docs/index.md. Standard library only."""
import hashlib
import json
import re
import sys
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts'))

from suite_files import MEDIA_TYPES, SUITES  # noqa: E402

ENDS = ['profiles', 'semantics', 'recognized_datatypes', 'errata', 'corrected']
QUESTION = ['dataset', 'services', 'requires']
QUERY = ['query', *QUESTION, 'form', 'ordered', 'reduced', 'calculated', 'result']
FIELDS = {
    'query': QUERY, 'write-result': [*QUERY, 'write_as'], 'update': ['update', *QUESTION, 'result'],
    'read': ['document'], 'refuse': ['document'], 'derive': ['data', 'rules', 'facts'],
    'member': ['documents', 'profile'], 'not-member': ['documents', 'profile'],
}


class Suites(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.indexes = {folder: json.loads((folder / 'index.json').read_text(encoding='utf-8')) for folder in sorted(SUITES.iterdir())}

    def checks(self):
        for index in self.indexes.values():
            for case in index['cases']:
                for check in case['checks']:
                    yield case, check

    def test_the_numbers(self):
        numbers = {folder.name: (len(index['cases']), sum(len(case['checks']) for case in index['cases']))
                   for folder, index in self.indexes.items()}
        self.assertEqual(numbers, {'sparql-cases': (119, 119), 'w3c-sparql10': (484, 484), 'w3c-sparql11': (601, 608), 'w3c-sparql12': (271, 271),
                                   'w3c-sparql12-rl': (394, 394)})

    def test_every_document_is_there_with_its_checksum(self):
        for folder, index in self.indexes.items():
            named = {document['path']: document['sha256'] for case in index['cases'] for document in case['documents']}
            for path, checksum in named.items():
                self.assertEqual(hashlib.sha256((folder / path).read_bytes()).hexdigest(), checksum, path)
            there = {path.relative_to(folder).as_posix() for path in folder.rglob('*') if path.is_file()}
            # Besides the documents: the index, the licence, and the manifests of the W3C.
            for path in there - named.keys():
                self.assertRegex(path, r'^(index\.json|LICENSE\.txt|NOTICE\.txt|tests/(LICENSE|README)|tests/(.*/)?manifest[a-z0-9-]*\.ttl|'
                                       r'tests/extended-manifest-evaluation\.ttl)$')

    def test_the_checks_have_their_fields(self):
        for case, check in self.checks():
            self.assertEqual(list(check), ['id', 'kind', *FIELDS[check['kind']], *ENDS])
            self.assertTrue(check['profiles'], check['id'])
            self.assertTrue(check['id'].startswith(case['id'] + '/'))

    def test_the_question_never_shows_the_answer(self):
        for case, check in self.checks():
            documents = {document['name']: document for document in case['documents']}
            entries = check.get('dataset', []) + [entry for service in check.get('services', []) for entry in service['dataset']]
            asked = [entry['document'] for entry in entries] + [check[word] for word in ('query', 'update', 'document', 'data', 'rules') if word in check]
            asked += check.get('documents', [])
            for name in asked:
                self.assertIsNone(documents[name]['derived_from'], check['id'])
            answers = {'update': lambda: [entry['document'] for entry in check['result']], 'derive': lambda: [check['facts']],
                       'query': lambda: [check['result']],
                       'write-result': lambda: [] if check['write_as'] == MEDIA_TYPES['csv'] else [check['result']]}
            for name in answers.get(check['kind'], list)():
                if case['origin'] == 'own':
                    self.assertRegex(name, '^result', check['id'])
                    self.assertNotIn(name, asked, check['id'])
                    continue
                part = 'expected-solutions' if check.get('form') in ('solutions', 'boolean') else 'expected-facts'
                self.assertEqual(documents[name]['derived_from']['part'], part, check['id'])

    def test_each_own_case_names_its_sections(self):
        for case, check in self.checks():
            if case['origin'] == 'own':
                [document] = [document for document in case['documents'] if document['name'] == check['kind']]
                lines = (SUITES / 'sparql-cases' / document['path']).read_text(encoding='utf-8').splitlines()
                self.assertEqual(lines[0], f'# {case["title"]}.')
                self.assertRegex(lines[1], r'^# https://www\.w3\.org/TR/\S+#\S+$', case['id'])

    def test_every_erratum_is_used(self):
        errata = tomllib.loads((ROOT / 'sources/errata.toml').read_text(encoding='utf-8'))['erratum']
        used = {name for _, check in self.checks() for name in check['errata']}
        self.assertEqual(used, {erratum['id'] for erratum in errata})

    def test_no_script_names_a_place_on_a_computer(self):
        for path in [*ROOT.glob('scripts/**/*.py'), *(path for path in ROOT.glob('sources/**/*') if path.is_file()), *ROOT.glob('docs/*')]:
            self.assertIsNone(re.search(r'/(Users|home)/\w', path.read_text(encoding='utf-8')), path.name)


if __name__ == '__main__':
    unittest.main()
