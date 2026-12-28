---
title: The tests of the W3C
nav_order: 2
permalink: /w3c/
description: How the W3C's tests for SPARQL became suites, and which of them have a mistake.
---

# The tests of the W3C

They come from [w3c/rdf-tests](https://github.com/w3c/rdf-tests) and, for SPARQL RL, from [w3c/data-shapes](https://github.com/w3c/data-shapes), each
from one commit. `sources/w3c.toml` names them. Each file is an exact copy, with the manifests. We added an index, and a file in N-Quads for each expected answer.

## How the words match

| In the manifest | In the index |
| --- | --- |
| `mf:QueryEvaluationTest` | `query` |
| The same, in the folders for JSON and TSV | `query`, and `write-result` for the format |
| `mf:CSVResultFormatTest` | `write-result`. The cells don't say what they were, so there is no `query` |
| `mf:UpdateEvaluationTest` | `update` |
| Positive and negative syntax tests | `read`, `refuse` |
| `srlt:RulesEvalTest` | `derive`: exactly the new facts |
| Tests of rules that are well-formed, or have layers | `member`, `not-member`, with a profile for each condition |
| `sd:entailmentRegime`, `sd:EntailmentProfile` | `semantics`, and the profiles of OWL 2 |
| `mf:resultCardinality mf:LaxCardinality` | `reduced`: each row at least once, and not more often than in the file |

A test of an older version counts for the newer ones too, because each version is meant to include the one before. That is our reading, and the W3C
doesn't say so for each test. A test of 1.2 counts for SPARQL 1.2 Basic if it has no triple terms.

The W3C changed the tests of 1.0 later to fit RDF 1.1. So `w3c-sparql10` tests the language of 1.0 over RDF 1.1.

## Proof that nothing was lost

`scripts/update_w3c.py --check` makes everything again and compares. Then it does two things that don't depend on the converter: it compares each
copy with the checksum that Git has for the original, and it counts the tests in the bare text of the manifests.
[The numbers](numbers.md) come from there.

## Mistakes that change an answer

The index has these as errata. Such a check is neither passed nor failed. Nothing was reported to the W3C.

**`cast-decimal` of 1.1** gives values back that are not in the data. The data has `0E1` and `1E0`, and the result has `0.0` and `1.0` in the same place. The query
doesn't touch them. The five other tests of casts have the same data and give them back unchanged.

**`tsv03` of 1.1** has `1.0e6` where the data has `1.0E6`. With a small `e` it is another term.

**`rif01`, `rif03`, `rif04` and `rif06` of 1.1** need rules in files that the repository doesn't have.

**`order-2` of 1.2** expects one order for six triple terms. The draft says that two triple terms have no order.

`scripts/check_expected.py` compares all expected rows with the data and the query. It found the first two and `rif03`, and nothing else.

## Oddities that change nothing

- `link-path-2` of SPARQL RL has the files of `link-path-1`. So it asks the same again, and the files `link-2-*` are not used.
- `head_non_existing_direct` of the Graph Store Protocol is described, but isn't in the list of tests.
- `service5` has a variable as the address of a service. The standard only describes that in an informative section, so the test has `requires`.
- 29 tests have `ORDER BY` for the whole result without a place for each row. Their order isn't tested.

## What the standard leaves open

A function that must give an error may give a value in a product that extends it. SPARQL 1.1, section 17.6, calls such a product "still conformant". Some
tests of the W3C expect the error all the same, for instance those named `open-world`. They are in the suites as they are.
