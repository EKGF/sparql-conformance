---
title: Our own cases
nav_order: 4
permalink: /cases/
description: What the suite sparql-cases asks, where its answers come from, and what it leaves out.
---

# Our own cases

The suite `sparql-cases` has 126 small cases. Each asks about one sentence of a standard that the tests of the W3C leave out or only touch.
Products get these wrong easily, because a fast plan or the language that they are written in does something else.

| Name starts with | Cases | What it asks |
| --- | --- | --- |
| `scope-`, `select-`, `ask-`, `construct-`, `bnode-` | 22 | Which variables does a part of a query see? |
| `path-` | 9 | Paths of length zero, for terms that are not in the data |
| `graph-`, `from-` | 18 | What does a group in `GRAPH ?g` see, and what is in the dataset? |
| `count-`, `group-concat-`, `min-max-`, `sum-`, `aggregates-` | 22 | Counting, joining texts, and terms that come back as they were |
| `order-`, `less-`, `equal-`, `in-`, `condition-` and others | 30 | Which value is less, which are equal, and what counts as true? |
| `regex-`, `replace-` | 13 | The patterns of XPath, and not those of a programming language |
| `update-` | 12 | The dataset after an update |

Two cases are for SPARQL 1.1 only, because the draft of 1.2 changed what counts as true. One is for 1.2 only, because 1.1 contradicts itself there.
The others are for 1.1 and 1.2.

## Some examples

- In `{ :x :q ?v . { BIND(BOUND(?v) AS ?z) } }` the inner group is evaluated first. So `?z` is false.
- `:absent :p* ?o` has one answer, `:absent`, also when no triple has that term.
- `GRAPH ?g { SELECT (COUNT(*) AS ?n) { ?s :p ?o } }` counts for each graph, and not once for all.
- `9007199254740992 < 9007199254740993` is true. If a product reads both as doubles, they are the same.
- `GROUP_CONCAT` of three empty texts with the separator `|` is `||`.
- `SUM` of 5 and an unbound value has no value. `AVG` of only unbound values is 0.
- With the flag `m`, `a\n^` does not match `"a\n"`: no line starts after a line end that is the last character.
- `DELETE { ?s :p ?o } INSERT { ?s :p ?n }` finds all its rows before it changes something.

## Where the answers come from

The answer never comes from a product. Nor does the choice of the cases: **the text decides whether there is a case, never what a product can
do.** If the text settles an answer, a case belongs here, also if no product that we know passes it. A product that fails it can say so in its
list of known failures, with the reason. If the text leaves the answer open, there is no case, also if all products agree.

Each query starts with the title of the case and the sections that give the answer:

```sparql
# FILTER inside GRAPH ?g doesn't see ?g.
# https://www.w3.org/TR/2013/REC-sparql11-query-20130321/#defn_evalGraph
# https://www.w3.org/TR/sparql12-query/#defn_evalGraph
```

These questions are open, so there is no case:

- **A subquery in EXISTS.** Does it see a variable of the outer query that it doesn't return? SPARQL 1.1 replaces "every occurrence of a variable" in
  the group ([section 18.6](https://www.w3.org/TR/2013/REC-sparql11-query-20130321/#defn_substitute)). [Erratum 8](https://www.w3.org/2013/sparql-errata#errata-query-8)
  says that a variable in a nested `SELECT` that isn't in its projection "should be considered a different variable". The draft of 1.2 gives the
  value to every group inside ([section 18.3.2.7](https://www.w3.org/TR/sparql12-query/#sparqlTranslateGraphPatterns)), and the working group still
  discusses it in [issue 475](https://github.com/w3c/sparql-query/issues/475).
- **BIND, VALUES or MINUS in EXISTS** with a variable of the outer query. SPARQL 1.1 replaces the variable there too, and the result of that is not
  defined. The cases `scope-exists`, `scope-not-exists` and `graph-in-exists` have only patterns and `FILTER` inside, and there the replacement has
  one meaning.
- **Errors of a function or an operator.** [Section 17.6](https://www.w3.org/TR/2013/REC-sparql11-query-20130321/#extensionFunctions) and the section about
  [operators](https://www.w3.org/TR/2013/REC-sparql11-query-20130321/#operatorExtensibility) let a product give a value where the standard has a type
  error, for instance for `1 + "a"`. So no case expects such an error, alone or in `SUM`. An unbound variable is different: it isn't a term, so no
  added operator can take it. For it, `SUM`, `AVG` and `GROUP_CONCAT` have an error, and so no value.
- **MIN and MAX with an unbound value.** They take the first value "as per the ORDER BY ASC clause" or `DESC`. The unbound value is an
  [error](https://www.w3.org/TR/2013/REC-sparql11-query-20130321/#aggregateAlgebra) in the list, and
  [ORDER BY](https://www.w3.org/TR/2013/REC-sparql11-query-20130321/#modOrderBy) orders "no value assigned to the variable or expression in this solution", and
  terms. Neither version says if that is the same.
- **GROUP_CONCAT of numbers.** `CONCAT` takes texts only. The cases join texts, or `STR` of a number.
- **The order of the texts** in `GROUP_CONCAT`. The cases join equal texts, or ask for the length.
- **The value of an expression that uses an earlier aggregate of the same SELECT**, as in `(COUNT(?v) AS ?n) (?n + 1 AS ?next)`.
  Section 16.1.2 says that the variable "may be used in an expression later in the same SELECT clause". But by the steps for
  [aggregates](https://www.w3.org/TR/2013/REC-sparql11-query-20130321/#sparqlGroupAggregate) `?n` becomes `Sample(?n)`, and the rows of the group have no `?n`. That holds for
  1.1 and for the draft of 1.2. In 1.1 it isn't even clear that this is a query: by
  [section 11.4](https://www.w3.org/TR/2013/REC-sparql11-query-20130321/#aggregateRestrictions) "only expressions consisting of aggregates and constants may be projected". The same section
  of 1.2 allows "an earlier SELECT expression in the same SELECT clause". So `select-alias-of-aggregate` asks for 1.2 only if a product reads the query.
- **Empty graphs.** A store may forget them, so no graph is empty, neither before nor after.

One case needs a remark. XPath describes `^` and `$` with the flag `m` twice. The introduction says that a line starts behind every line end. The
[definition of the flag](https://www.w3.org/TR/2017/REC-xpath-functions-31-20170321/#flags) adds "other than a newline that appears as the last character in the
string". The cases follow the definition: SPARQL refers to `fn:matches`, and that to this section for its flags.

## Long numbers

XML Schema asks for at least 18 digits in decimal numbers. The cases `order-long-integers` and `less-long-integers` have more. So
`requires` names this section, and a product with a limit may say "not supported". It may not give a wrong answer.
The cases `join-long-integers` and `str-keeps-the-spelling` have long numbers too. They only ask about terms, so they need no arithmetic.
