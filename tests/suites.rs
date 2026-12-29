//! The suites in the crate are whole, and each part has the right checks.

use {
    sparql_conformance::{
        Part,
        SparqlSuite,
        conformance_core::{
            Arguments,
            index::{Index, MediaType},
            judge::Answer,
            product::{FactSink, Product, ProductIdentity, Question, Reply},
            runner::{Runner, Selection},
        },
    },
    std::{
        collections::{BTreeMap, BTreeSet},
        path::Path,
    },
};

type Numbers = BTreeMap<String, usize>;

/// Can do nothing, so every check is only counted.
struct Nothing;

#[expect(clippy::unused_async_trait_impl, reason = "the trait asks for it")]
impl Product for Nothing {
    fn identity(&self) -> Option<ProductIdentity> { None }

    fn reads(&self, _: &MediaType) -> bool { true }

    async fn answer(&self, _: &Question, _: &mut FactSink) -> Reply {
        Answer::Unsupported("it can do nothing".into()).into()
    }
}

/// The number of checks of each kind.
async fn numbers(selection: Selection) -> Numbers {
    // The runner always says what it does; here nobody has to read it.
    let log = selection.to_string().replace("::", "-");
    let log = Path::new(env!("CARGO_TARGET_TMPDIR"))
        .join(log)
        .with_extension("log");
    let arguments = Arguments {
        quiet: true,
        logfile: Some(log.to_string_lossy().into_owned()),
        ..Arguments::default()
    };
    let outcome = Runner::new(Nothing)
        .select(selection)
        .run(&arguments)
        .await
        .unwrap();
    let [result] = outcome.results() else {
        panic!("one selection has one result");
    };
    let mut numbers = Numbers::new();
    for record in &result.records {
        *numbers.entry(record.kind.to_string()).or_default() += 1;
    }
    numbers
}

async fn has(suite: &SparqlSuite, part: Part, expected: &[(&str, usize)]) {
    let expected: Numbers = expected
        .iter()
        .map(|(kind, number)| ((*kind).to_owned(), *number))
        .collect();
    assert_eq!(
        numbers(suite.checks(part)).await,
        expected,
        "{part:?}"
    );
}

async fn is_whole(suite: &SparqlSuite, folder: &str, cases: usize) {
    let suite = suite.suite();
    suite.verify().await.unwrap();
    let index: &Index = suite.index();
    assert_eq!(index.cases.len(), cases);
    assert!(index.unlisted_profiles().is_empty());
    let root = Path::new(env!("CARGO_MANIFEST_DIR"))
        .join("suites")
        .join(folder);
    let text = std::fs::read_to_string(root.join("index.json")).unwrap();
    assert_eq!(index.to_json().unwrap(), text);
}

#[tokio::test(flavor = "multi_thread")]
async fn the_suite_sparql_cases_is_whole() {
    let suite = SparqlSuite::sparql_cases().unwrap();
    is_whole(&suite, "sparql-cases", 126).await;
    let expected: [(Part, &[(&str, usize)]); 5] = [
        (Part::Query11, &[("query", 113)]),
        (Part::Update11, &[("update", 12)]),
        (Part::QueryBasic12, &[("query", 111), ("read", 1)]),
        (Part::Query12, &[("query", 111), ("read", 1)]),
        (Part::Update12, &[("update", 12)]),
    ];
    for (part, numbers) in expected {
        has(&suite, part, numbers).await;
    }
}

#[tokio::test(flavor = "multi_thread")]
async fn the_suite_w3c_sparql10_is_whole() {
    let suite = SparqlSuite::w3c_sparql10().unwrap();
    is_whole(&suite, "w3c-sparql10", 484).await;
    let expected: [(Part, &[(&str, usize)]); 4] = [
        (Part::Query10, &[
            ("query", 285),
            ("read", 149),
            ("refuse", 50),
        ]),
        (Part::Query11, &[
            ("query", 285),
            ("read", 149),
            ("refuse", 50),
        ]),
        (Part::QueryBasic12, &[
            ("query", 285),
            ("read", 149),
            ("refuse", 50),
        ]),
        (Part::Query12, &[
            ("query", 285),
            ("read", 149),
            ("refuse", 50),
        ]),
    ];
    for (part, numbers) in expected {
        has(&suite, part, numbers).await;
    }
}

#[tokio::test(flavor = "multi_thread")]
async fn the_suite_w3c_sparql11_is_whole() {
    let suite = SparqlSuite::w3c_sparql11().unwrap();
    is_whole(&suite, "w3c-sparql11", 601).await;
    let expected: [(Part, &[(&str, usize)]); 12] = [
        (Part::Update11, &[
            ("read", 42),
            ("refuse", 13),
            ("update", 94),
        ]),
        (Part::Update12, &[
            ("read", 42),
            ("refuse", 13),
            ("update", 94),
        ]),
        (Part::Query11, &[
            ("query", 254),
            ("read", 65),
            ("refuse", 49),
        ]),
        (Part::QueryBasic12, &[
            ("query", 254),
            ("read", 65),
            ("refuse", 49),
        ]),
        (Part::Query12, &[
            ("query", 254),
            ("read", 65),
            ("refuse", 49),
        ]),
        (Part::ResultsCsvTsv11, &[("write-result", 7)]),
        (Part::ResultsCsvTsv12, &[("write-result", 7)]),
        (Part::Entailment11, &[("query", 70)]),
        (Part::ResultsJson11, &[("write-result", 4)]),
        (Part::ResultsJson12, &[("write-result", 4)]),
        (Part::FederatedQuery11, &[
            ("query", 7),
            ("read", 3),
        ]),
        (Part::FederatedQuery12, &[
            ("query", 7),
            ("read", 3),
        ]),
    ];
    for (part, numbers) in expected {
        has(&suite, part, numbers).await;
    }
}

#[tokio::test(flavor = "multi_thread")]
async fn the_suite_w3c_sparql12_is_whole() {
    let suite = SparqlSuite::w3c_sparql12().unwrap();
    is_whole(&suite, "w3c-sparql12", 271).await;
    let expected: [(Part, &[(&str, usize)]); 3] = [
        (Part::QueryBasic12, &[
            ("query", 23),
            ("read", 4),
            ("refuse", 15),
        ]),
        (Part::Query12, &[
            ("query", 65),
            ("read", 102),
            ("refuse", 81),
        ]),
        (Part::Update12, &[
            ("read", 18),
            ("refuse", 2),
            ("update", 3),
        ]),
    ];
    for (part, numbers) in expected {
        has(&suite, part, numbers).await;
    }
}

#[tokio::test(flavor = "multi_thread")]
async fn the_suite_w3c_sparql12_rl_is_whole() {
    let suite = SparqlSuite::w3c_sparql12_rl().unwrap();
    is_whole(&suite, "w3c-sparql12-rl", 394).await;
    let expected: [(Part, &[(&str, usize)]); 3] = [
        (Part::Rules12, &[
            ("derive", 75),
            ("read", 146),
            ("refuse", 66),
        ]),
        (Part::RulesStratified12, &[
            ("member", 11),
            ("not-member", 10),
        ]),
        (Part::RulesWellFormed12, &[
            ("member", 40),
            ("not-member", 46),
        ]),
    ];
    for (part, numbers) in expected {
        has(&suite, part, numbers).await;
    }
}

#[test]
fn every_part_has_its_own_profile() {
    let profiles: BTreeSet<_> = Part::ALL
        .iter()
        .map(|part| part.profile().to_string())
        .collect();
    assert_eq!(profiles.len(), Part::ALL.len());
}
