# sparql-conformance

**Test whether your product answers SPARQL the way the standard says: with the tests of the W3C for 1.0, 1.1 and the drafts of 1.2.**

SPARQL is the W3C's language for asking and changing data in RDF. This repository has queries, updates and data with the right answers. A
product is asked one question after the other, and its answers are compared with the right ones.

Your product depends on this crate, as a development dependency. This crate depends on no product.

## The suites

| Suite | What it has |
| --- | --- |
| `w3c-sparql10` | 484 tests: 285 queries with their answer, 199 texts that are right or wrong SPARQL |
| `w3c-sparql11` | 601 tests: queries, updates, formats of results, federated queries, entailment, and right or wrong texts |
| `w3c-sparql12` | 271 tests for the drafts of 1.2, most of them about triple terms |
| `w3c-sparql12-rl` | 394 tests for SPARQL 1.2 RL, a draft of a language for rules |

[Each manifest of the W3C with its numbers](https://ekgf.org/sparql-conformance/numbers/), and the reason for each test that is not here.

## State

This is a prototype. The suites are complete. Their indexes use five kinds of checks that the released versions of
[`conformance-core`](https://github.com/EKGF/conformance-core) don't know yet: `query`, `query-fails`, `update`, `update-fails` and `write-result`.
Cases of our own come later.

## Licence

The code: [MIT](https://github.com/EKGF/sparql-conformance/blob/main/LICENSE). The tests of the W3C for SPARQL and the files made from them: the W3C's
3-clause BSD License. Those for SPARQL RL: the W3C Software and Document License of 2023. See `NOTICE.txt` and `LICENSE.txt` in their
folders in `suites/`.
