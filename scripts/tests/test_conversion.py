"""Tests of the converter. Needs pyoxigraph:

    uv run --with pyoxigraph==0.5.14 python -m unittest discover -s scripts/tests
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

try:
    import pyoxigraph as ox
except ImportError:
    raise unittest.SkipTest('pyoxigraph is not here') from None

import proof  # noqa: E402
from graphs import as_text  # noqa: E402
from rows import Rows  # noqa: E402
from w3c_tests import calculated  # noqa: E402

XSD = 'http://www.w3.org/2001/XMLSchema#'
XML = b"""<sparql xmlns="http://www.w3.org/2005/sparql-results#" xmlns:its="http://www.w3.org/2005/11/its"><head><variable name="x"/><variable
name="y"/></head><results><result><binding name="x"><uri>http://e/a</uri></binding></result><result><binding name="y"><literal xml:lang="en"
its:dir="ltr"> b </literal></binding></result><result/></results></sparql>"""
JSON = b"""{"head":{"vars":["x","y"]},"results":{"bindings":[{"x":{"type":"uri","value":"http://e/a"}},{"y":{"type":"literal","value":" b ",
"xml:lang":"en","its:dir":"ltr"}},{}]}}"""
TSV = b'?x\t?y\n<http://e/a>\t\n\t" b "@en--ltr\n\t\n'


class Results(unittest.TestCase):
    def test_every_format_gives_the_same_rows(self):
        read = [Rows.read(content, ending, '') for content, ending in ((XML, 'srx'), (JSON, 'srj'), (TSV, 'tsv'))]
        self.assertEqual(read[0], read[1])
        self.assertEqual(read[0], read[2])
        self.assertEqual(len(read[0].rows), 3)
        # And again after writing.
        self.assertEqual(Rows.read(read[0].as_text(), 'nq', 'http://e/x.nq'), read[0])

    def test_a_row_can_be_there_twice_and_the_order_stays(self):
        rows = Rows(['x'], [{'x': ox.Literal('b')}, {'x': ox.Literal('b')}, {'x': ox.Literal('a')}], [1, 1, 2])
        self.assertEqual(Rows.read(rows.as_text(), 'nq', 'http://e/x.nq'), rows)

    def test_a_blank_node_in_two_rows_stays_one(self):
        node = ox.BlankNode()
        rows = Rows.read(Rows(['x'], [{'x': node}, {'x': ox.Triple(node, ox.NamedNode('http://e/p'), node)}]).as_text(), 'nq', 'http://e/x.nq')
        self.assertEqual(rows.rows[0]['x'], rows.rows[1]['x'].subject)

    def test_a_boolean(self):
        self.assertIs(Rows.read(b'{"head":{},"boolean":false}', 'srj', '').boolean, False)
        self.assertIs(Rows.read(Rows(boolean=False).as_text(), 'nq', 'http://e/x.nq').boolean, False)

    def test_a_graph_is_no_result(self):
        self.assertIsNone(Rows.read(b'<http://e/a> <http://e/b> <http://e/c> .', 'ttl', 'http://e/x.ttl'))

    def test_a_spelling_stays(self):
        self.assertIn(b'"300"^^<' + XSD.encode() + b'byte>', as_text(ox.parse(
            f'<http://e/a> <http://e/b> "300"^^<{XSD}byte> .', format=ox.RdfFormat.TURTLE)))


class Calculated(unittest.TestCase):
    def test_which_variables_have_a_calculated_value(self):
        for query, expected in (
            ('SELECT ?x ?y { ?x ?p ?y }', []),
            ('SELECT (COUNT(*) AS ?x) {}', ['x']),
            ('SELECT (MAX(DISTINCT ?p) AS ?x) {}', []),
            ('SELECT (MAX(?z) AS ?x) { BIND(1 + 1 AS ?z) }', ['x']),
            ('SELECT (?z AS ?x) {}', []),
            ('SELECT (AVG(IF(isNumeric(?p), ?p, COALESCE(<http://e/#f>(?p), 0))) as $x) {}', ['x']),
            ('SELECT ("a) AS ?x)" AS ?y) {}', ['y']),
        ):
            self.assertEqual(calculated(query, ['x', 'y']), expected, query)


class Proof(unittest.TestCase):
    def test_comments_and_texts_do_not_count(self):
        types, names = proof.count_in_text(b'''# :a a mf:QueryEvaluationTest ; mf:name "a" .
            :b rdf:type mf:QueryEvaluationTest ; mf:name """ mf:name "x" """ .
            <#c> a mf:PositiveSyntaxTest11; mf:name "a # b" .''')
        self.assertEqual((dict(types), names), ({'QueryEvaluationTest': 1, 'PositiveSyntaxTest11': 1}, 2))


if __name__ == '__main__':
    unittest.main()
