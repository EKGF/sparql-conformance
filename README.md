# sparql-conformance

**Test whether your product answers SPARQL the way the standard says: with the tests of the W3C for 1.0, 1.1 and the drafts of 1.2.**

SPARQL is the W3C's language for asking and changing data in RDF. This repository has queries, updates and data with the right answers. A
product is asked one question after the other, and its answers are compared with the right ones. You connect your product through one trait of
[`conformance-core`](https://github.com/EKGF/conformance-core). It asks the questions, judges the answers and shows the results.

Your product depends on this crate, as a development dependency. This crate depends on no product.

## The suites

| Suite | What it has |
| --- | --- |
| `SparqlSuite::sparql_cases()` | 126 small cases of our own for SPARQL 1.1 and 1.2: scope, graphs, aggregates, comparison of values, patterns and updates |
| `SparqlSuite::w3c_sparql10()` | 484 tests: 285 queries with their answer, 199 texts that are right or wrong SPARQL |
| `SparqlSuite::w3c_sparql11()` | 601 tests: queries, updates, formats of results, federated queries, entailment, and right or wrong texts |
| `SparqlSuite::w3c_sparql12()` | 271 tests for the drafts of 1.2, most of them about triple terms |
| `SparqlSuite::w3c_sparql12_rl()` | 394 tests for SPARQL 1.2 RL, a draft of a language for rules |

`checks(part)` selects the checks for one part of SPARQL, such as `Part::Query11` or `Part::Update11`. So a product without updates is not asked
about them.

[Each manifest of the W3C with its numbers](https://ekgf.org/sparql-conformance/numbers/), and the reason for each test that is not here.

## Connect your product

Put this in `tests/sparql.rs`, and `harness = false` for that test in `Cargo.toml`:

```rust,no_run
use sparql_conformance::conformance_core::{
    index::MediaType,
    judge::Answer,
    product::{FactSink, Product, ProductIdentity, Question, Reply},
    runner::Runner,
};
use sparql_conformance::{Part, SparqlSuite};
use std::process::ExitCode;

struct MySparql;

impl Product for MySparql {
    fn identity(&self) -> Option<ProductIdentity> {
        Some(ProductIdentity { name: "my-sparql".into(), version: "1.0.0".into(), iri: None })
    }

    fn reads(&self, media_type: &MediaType) -> bool {
        ["text/turtle", "application/rdf+xml", "application/sparql-query"].contains(&media_type.as_str())
    }

    async fn answer(&self, question: &Question, facts: &mut FactSink) -> Reply {
        // Look at `question.asked`, read the documents, and answer. What your product can't do is "unsupported".
        let _ = (question, facts);
        Answer::Unsupported("not yet".into()).into()
    }
}

#[tokio::main]
async fn main() -> ExitCode {
    let queries = SparqlSuite::w3c_sparql11().expect("the suite is in the crate");
    Runner::new(MySparql).select(queries.checks(Part::Query11)).main().await
}
```

`cargo test --test sparql` then has a test for each check.

A product in Python needs no Rust: [conformance-core has a class for it](https://ekgf.org/conformance-core/python/).

## What the results say

The table has a row for each kind of check, and never one total. Seven tests have an erratum: they are neither passed nor failed.
[The tests of the W3C](https://ekgf.org/sparql-conformance/w3c/) says why, and [the first page](https://ekgf.org/sparql-conformance/) says what counts in an
answer.

## Licence

- **The code and our own cases:** [MIT](https://github.com/EKGF/sparql-conformance/blob/main/LICENSE).
- **The texts: this page, `CONTRIBUTING.md` and the pages in `docs/`:** [CC BY-SA 4.0](https://github.com/EKGF/sparql-conformance/blob/main/LICENSE-CC-BY-SA-4.0.txt). The examples of code in them are MIT too, so
  you can copy them into your product.
- **The tests of the W3C for SPARQL and the files made from them:** the W3C's 3-clause BSD License.
- **The tests of the W3C for SPARQL RL:** the W3C Software and Document License of 2023.

See `NOTICE.txt` and `LICENSE.txt` in the folders of these tests in `suites/`.
