---
title: SPARQL conformance
nav_order: 1
permalink: /
description: Conformance suites for SPARQL, with the tests of the W3C for 1.0, 1.1, the drafts of 1.2, and SPARQL RL.
---

# Does your product answer SPARQL the way the standard says?

A query has one right answer, and every product should give it. This repository has queries, updates and data with the right answers, so that you
can test a product.

| Suite | What it has |
| --- | --- |
| `sparql-cases` | 126 [cases of our own](cases.md) for SPARQL 1.1 and 1.2 |
| `w3c-sparql10` | 484 tests for SPARQL 1.0, over RDF 1.1 |
| `w3c-sparql11` | 601 tests for SPARQL 1.1 |
| `w3c-sparql12` | 271 tests for the drafts of SPARQL 1.2 |
| `w3c-sparql12-rl` | 394 tests for the draft of SPARQL 1.2 RL, a language for rules |

The others come from [the W3C](w3c.md). The drafts still change, and their tests with them.
[The numbers](numbers.md) show each part, and why some tests are not here.

## Two sorts of questions

**Language**: is this text right SPARQL? The product accepts it (`read`) or refuses it (`refuse`). `write-result` asks for the answer in a format, such as
JSON or CSV.

**Logic**: what is the answer? `query` asks for rows, a boolean or a graph. `update` asks for the whole dataset afterwards. `derive` asks for the facts that follow from rules.

## What counts in an answer

| | |
| --- | --- |
| Rows | A row that comes twice counts twice |
| Order | Only when the W3C's file gives each row a place. A query can have `ORDER BY` without that; then its order isn't tested |
| Blank nodes | Their names never count. The same node in two rows must stay the same node |
| Numbers | A calculated number is compared by its value, so `2.0` is as good as `2.00`. A term that comes from the data must come back as it was |
| Language tags | Small and capital letters are the same |
| Columns | Their order doesn't count, because `SELECT *` leaves it open |
| Empty graphs | They don't count after an update. A product may forget them |

`calculated` in the index names the variables with a calculated value. MIN, MAX and SAMPLE give a term back, so they are not among them.

A query that says `FROM <address>` means the graph with that name in the question. Nothing comes from the network. `services` has the data of each other
endpoint that a query asks. `requires` has the W3C's name of an optional feature: a product without it may say "not supported".
