---
title: Our own cases
nav_order: 4
permalink: /cases/
description: What the suite sparql-cases asks, where its answers come from, and what it leaves out.
---

# Our own cases

The suite `sparql-cases` has 120 small cases. Each asks about one sentence of a standard that the tests of the W3C leave out or only touch.
Products get these wrong easily, because a fast plan or the language that they are written in does something else.

| Name starts with | Cases | What it asks |
| --- | --- | --- |
| `scope-`, `select-`, `ask-`, `construct-`, `bnode-` | 21 | Which variables does a part of a query see? |
| `path-` | 9 | Paths of length zero, for terms that are not in the data |
| `graph-`, `from-` | 18 | What does a group in `GRAPH ?g` see, and what is in the dataset? |
| `count-`, `group-concat-`, `min-max-`, `sum-`, `aggregates-` | 19 | Counting, joining texts, and terms that come back as they were |
| `order-`, `less-`, `equal-`, `in-`, `condition-` and others | 30 | Which value is less, which are equal, and what counts as true? |
| `regex-`, `replace-` | 11 | The patterns of XPath, and not those of a programming language |
| `update-` | 12 | The dataset after an update |

Two cases are for SPARQL 1.1 only, because the draft of 1.2 changed what counts as true. The others are for 1.1 and 1.2.

## Some examples

- In `{ :x :q ?v . { BIND(BOUND(?v) AS ?z) } }` the inner group is evaluated first. So `?z` is false.
- `:absent :p* ?o` has one answer, `:absent`, also when no triple has that term.
- `GRAPH ?g { SELECT (COUNT(*) AS ?n) { ?s :p ?o } }` counts for each graph, and not once for all.
- `9007199254740992 < 9007199254740993` is true. If a product reads both as doubles, they are the same.
- `GROUP_CONCAT` of three empty texts with the separator `|` is `||`.
- `DELETE { ?s :p ?o } INSERT { ?s :p ?n }` finds all its rows before it changes something.

## Where the answers come from

The answer never comes from a product. Each query starts with the title of the case and the sections that give the answer:

```sparql
# FILTER inside GRAPH ?g doesn't see ?g.
# https://www.w3.org/TR/2013/REC-sparql11-query-20130321/#defn_evalGraph
# https://www.w3.org/TR/sparql12-query/#defn_evalGraph
```

If a standard leaves a choice, there is no case:

- **EXISTS with more than a pattern.** SPARQL 1.1 replaces "every occurrence of a variable" in the group
  ([section 18.6](https://www.w3.org/TR/2013/REC-sparql11-query-20130321/#defn_substitute)). For a subquery that doesn't return the variable, that
  gives another answer than the W3C's list of errata and some products. For a variable of the outer query in `BIND`, `VALUES` or `MINUS` inside
  `EXISTS`, the result of the replacement is not defined. The cases `scope-exists`, `scope-not-exists` and `graph-in-exists` have only patterns and
  `FILTER` inside, and there the replacement has one meaning.
- **Errors.** [Section 17.6](https://www.w3.org/TR/2013/REC-sparql11-query-20130321/#extensionFunctions) and the text about operators let a product
  give a value where the standard has a type error. So no case expects an error, or a variable without a value because of one. That is why the
  cases about scope ask `BOUND(?v)`.
- **Unbound values in aggregates.** Only `COUNT` leaves them out. For the other functions they are errors, so there is no case.
- **GROUP_CONCAT of numbers.** `CONCAT` takes texts only. The cases join texts, or `STR` of a number.
- **The order of the texts** in `GROUP_CONCAT`. The cases join equal texts, or ask for the length.
- **An aggregate that a later expression in the same SELECT uses**, as in `(COUNT(?v) AS ?n) (?n + 1 AS ?next)`. Section 16.1.2 allows it, but by
  the steps of 18.2.4.1 `?n` would have no value.
- **Empty graphs.** A store may forget them, so no graph is empty, neither before nor after.

## Long numbers

XML Schema asks for at least 18 digits in decimal numbers. The cases `order-long-integers` and `less-long-integers` have more. So
`requires` names this section, and a product with a limit may say "not supported". It may not give a wrong answer.
The cases `join-long-integers` and `str-keeps-the-spelling` have long numbers too. They only ask about terms, so they need no arithmetic.
