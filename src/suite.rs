//! The suites in this crate.

use {
    crate::{Part, embedded},
    conformance_core::{
        runner::Selection,
        suite::{Suite, SuiteError},
    },
};

/// A suite with questions about queries, updates or rules.
#[derive(Debug, Clone)]
pub struct SparqlSuite(Suite);

impl SparqlSuite {
    /// Our own small cases for SPARQL 1.1 and 1.2: scope, graphs, aggregates,
    /// comparison of values, patterns and updates.
    ///
    /// # Errors
    /// When its index is wrong, which the tests of this crate exclude.
    pub fn sparql_cases() -> Result<Self, SuiteError> {
        Suite::open_embedded(embedded::sparql_cases).map(Self)
    }

    /// The tests of the W3C for SPARQL 1.0.
    ///
    /// # Errors
    /// When its index is wrong, which the tests of this crate exclude.
    pub fn w3c_sparql10() -> Result<Self, SuiteError> {
        Suite::open_embedded(embedded::w3c_sparql10).map(Self)
    }

    /// The tests of the W3C for SPARQL 1.1.
    ///
    /// # Errors
    /// When its index is wrong, which the tests of this crate exclude.
    pub fn w3c_sparql11() -> Result<Self, SuiteError> {
        Suite::open_embedded(embedded::w3c_sparql11).map(Self)
    }

    /// The tests of the W3C for the drafts of SPARQL 1.2.
    ///
    /// # Errors
    /// When its index is wrong, which the tests of this crate exclude.
    pub fn w3c_sparql12() -> Result<Self, SuiteError> {
        Suite::open_embedded(embedded::w3c_sparql12).map(Self)
    }

    /// The tests of the W3C for the draft of SPARQL 1.2 RL.
    ///
    /// # Errors
    /// When its index is wrong, which the tests of this crate exclude.
    pub fn w3c_sparql12_rl() -> Result<Self, SuiteError> {
        Suite::open_embedded(embedded::w3c_sparql12_rl).map(Self)
    }

    /// The suite, for a selection of your own.
    #[must_use]
    pub const fn suite(&self) -> &Suite { &self.0 }

    /// The checks for a part of SPARQL. Each selection gets its own table and
    /// report.
    #[must_use]
    pub fn checks(&self, part: Part) -> Selection {
        Selection::new(&self.0, part.profile().into())
    }
}
