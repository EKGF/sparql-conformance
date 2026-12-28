---
title: Numbers
nav_order: 3
permalink: /numbers/
description: How many tests each manifest of the W3C has, how many are in our suites, and why some are not.
---

# How many tests there are

`scripts/update_w3c.py` writes this page. Each line is a manifest of the W3C. A test can have more than one check: the answer of a query, and
the same answer written in a format.

## w3c-sparql10

| Manifest | W3C | Ours | Not in the suite |
| --- | ---: | ---: | --- |
| `algebra/manifest.ttl` | 14 | 14 |  |
| `ask/manifest.ttl` | 4 | 4 |  |
| `basic/manifest.ttl` | 28 | 28 |  |
| `bnode-coreference/manifest.ttl` | 1 | 1 |  |
| `boolean-effective-value/manifest.ttl` | 7 | 7 |  |
| `bound/manifest.ttl` | 1 | 1 |  |
| `cast/manifest.ttl` | 7 | 7 |  |
| `construct/manifest.ttl` | 5 | 5 |  |
| `dataset/manifest.ttl` | 12 | 12 |  |
| `distinct/manifest.ttl` | 11 | 11 |  |
| `expr-builtin/manifest.ttl` | 25 | 25 |  |
| `expr-equals/manifest.ttl` | 15 | 15 |  |
| `expr-ops/manifest.ttl` | 18 | 18 |  |
| `graph/manifest.ttl` | 21 | 21 |  |
| `i18n/manifest.ttl` | 5 | 5 |  |
| `open-world/manifest.ttl` | 15 | 15 |  |
| `open-world/sameTerm-manifest.ttl` | 6 | 0 | 6 (1) |
| `optional-filter/manifest.ttl` | 6 | 5 | 1 (2) |
| `optional/manifest.ttl` | 7 | 7 |  |
| `reduced/manifest.ttl` | 2 | 2 |  |
| `regex/manifest.ttl` | 21 | 21 |  |
| `solution-seq/manifest.ttl` | 13 | 13 |  |
| `sort/extended-manifest.ttl` | 1 | 0 | 1 (3) |
| `sort/manifest.ttl` | 14 | 14 |  |
| `syntax-sparql1/manifest.ttl` | 81 | 81 |  |
| `syntax-sparql2/manifest.ttl` | 53 | 53 |  |
| `syntax-sparql3/manifest.ttl` | 51 | 51 |  |
| `syntax-sparql4/manifest.ttl` | 12 | 12 |  |
| `syntax-sparql5/manifest.ttl` | 2 | 2 |  |
| `triple-match/manifest.ttl` | 4 | 4 |  |
| `type-promotion/manifest.ttl` | 30 | 30 |  |
| **All** | **492** | **484** | **8** |

Checks: 285 `query`, 149 `read`, 50 `refuse`.

## w3c-sparql11

| Manifest | W3C | Ours | Not in the suite |
| --- | ---: | ---: | --- |
| `add/manifest.ttl` | 8 | 8 |  |
| `aggregates/manifest.ttl` | 47 | 47 |  |
| `basic-update/manifest.ttl` | 13 | 13 |  |
| `bind/manifest.ttl` | 10 | 10 |  |
| `bindings/manifest.ttl` | 30 | 30 |  |
| `cast/manifest.ttl` | 6 | 6 |  |
| `clear/manifest.ttl` | 4 | 4 |  |
| `construct/manifest.ttl` | 7 | 7 |  |
| `copy/manifest.ttl` | 6 | 6 |  |
| `csv-tsv-res/manifest.ttl` | 7 | 7 |  |
| `delete-data/manifest.ttl` | 6 | 6 |  |
| `delete-insert/manifest.ttl` | 17 | 17 |  |
| `delete-where/manifest.ttl` | 6 | 6 |  |
| `delete/manifest.ttl` | 19 | 19 |  |
| `drop/manifest.ttl` | 4 | 4 |  |
| `entailment/manifest.ttl` | 70 | 70 |  |
| `exists/manifest.ttl` | 6 | 6 |  |
| `functions/manifest.ttl` | 76 | 76 |  |
| `graph-store-protocol/manifest-direct.ttl` | 5 | 0 | 4 (4), 1 (5) |
| `graph-store-protocol/manifest-indirect.ttl` | 9 | 0 | 9 (4) |
| `grouping/manifest.ttl` | 6 | 6 |  |
| `http-rdf-update/manifest.ttl` | 18 | 0 | 18 (6) |
| `json-res/manifest.ttl` | 4 | 4 |  |
| `move/manifest.ttl` | 6 | 6 |  |
| `negation/manifest.ttl` | 12 | 12 |  |
| `project-expression/manifest.ttl` | 7 | 7 |  |
| `property-path/manifest.ttl` | 33 | 33 |  |
| `protocol/manifest.ttl` | 34 | 0 | 34 (4) |
| `service-description/manifest.ttl` | 3 | 0 | 3 (7) |
| `service/manifest.ttl` | 7 | 7 |  |
| `subquery/manifest.ttl` | 16 | 16 |  |
| `syntax-fed/manifest.ttl` | 3 | 3 |  |
| `syntax-query/manifest.ttl` | 97 | 97 |  |
| `syntax-update-1/manifest.ttl` | 54 | 54 |  |
| `syntax-update-2/manifest.ttl` | 1 | 1 |  |
| `update-silent/manifest.ttl` | 13 | 13 |  |
| **All** | **670** | **601** | **69** |

Checks: 331 `query`, 110 `read`, 62 `refuse`, 94 `update`, 11 `write-result`.

## w3c-sparql12

| Manifest | W3C | Ours | Not in the suite |
| --- | ---: | ---: | --- |
| `codepoint-escapes/manifest.ttl` | 14 | 14 |  |
| `eval-triple-terms/manifest.ttl` | 41 | 41 |  |
| `expression/manifest.ttl` | 5 | 5 |  |
| `grouping/manifest.ttl` | 2 | 2 |  |
| `lang-basedir/manifest.ttl` | 13 | 13 |  |
| `rdf11/manifest.ttl` | 3 | 3 |  |
| `syntax-triple-terms-negative/manifest.ttl` | 65 | 65 |  |
| `syntax-triple-terms-positive/manifest.ttl` | 113 | 113 |  |
| `syntax/manifest.ttl` | 6 | 6 |  |
| `version/manifest.ttl` | 9 | 9 |  |
| **All** | **271** | **271** | **0** |

Checks: 65 `query`, 120 `read`, 83 `refuse`, 3 `update`.

## w3c-sparql12-rl

| Manifest | W3C | Ours | Not in the suite |
| --- | ---: | ---: | --- |
| `eval/manifest.ttl` | 66 | 66 |  |
| `eval2/manifest.ttl` | 4 | 4 |  |
| `examples/manifest.ttl` | 5 | 5 |  |
| `stratification/manifest.ttl` | 21 | 21 |  |
| `syntax/manifest.ttl` | 212 | 212 |  |
| `wellformed/manifest.ttl` | 86 | 86 |  |
| **All** | **394** | **394** | **0** |

Checks: 75 `derive`, 51 `member`, 56 `not-member`, 146 `read`, 66 `refuse`.

## Why tests are not in the suite

1. The files of the queries are missing, and no other manifest includes these tests. They ask for the difference between plain literals and xsd:string, which RDF 1.1 no longer has.
2. The W3C took it out of the list of entries. It has the reading of a filter in double braces that was not chosen; the test with the chosen one is in the suite.
3. Only a manifest of extensions includes this test, and the main ones don't. It asks for the order of plain literals and xsd:string, which RDF 1.1 no longer distinguishes.
4. It asks a running server over HTTP. The index has no such question yet.
5. It is not in the list of entries, which looks like an oversight. It asks a running server over HTTP, like the others of its kind.
6. The W3C marks these tests as deprecated, and no other manifest includes them.
7. It asks a running server for the description of itself. The index has no such question yet.
