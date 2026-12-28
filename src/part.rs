//! The parts of SPARQL that a product can have one by one.

use conformance_core::profile::Profile;

/// A part of SPARQL, in one version.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]
#[non_exhaustive]
pub enum Part {
    /// SPARQL 1.0 Query.
    Query10,
    /// SPARQL 1.1 Query.
    Query11,
    /// SPARQL 1.1 Update.
    Update11,
    /// SPARQL 1.1: queries that ask other endpoints.
    FederatedQuery11,
    /// SPARQL 1.1: queries that also see what follows from the data. Each
    /// check names the semantics that it asks for.
    Entailment11,
    /// SPARQL 1.1: results written as JSON.
    ResultsJson11,
    /// SPARQL 1.1: results written as CSV and TSV.
    ResultsCsvTsv11,
    /// SPARQL 1.2 Query with triple terms, a draft.
    Query12,
    /// SPARQL 1.2 Query without triple terms, a draft.
    QueryBasic12,
    /// SPARQL 1.2 Update, a draft.
    Update12,
    /// SPARQL 1.2: queries that ask other endpoints, a draft.
    FederatedQuery12,
    /// SPARQL 1.2: results written as JSON, a draft.
    ResultsJson12,
    /// SPARQL 1.2: results written as CSV and TSV, a draft.
    ResultsCsvTsv12,
    /// SPARQL 1.2 RL, a draft of a language for rules.
    Rules12,
    /// Is a set of rules in SPARQL 1.2 RL well-formed?
    RulesWellFormed12,
    /// Can a set of rules in SPARQL 1.2 RL be put in layers, so that no rule
    /// negates what it depends on?
    RulesStratified12,
}

impl Part {
    /// All of them.
    pub const ALL: [Self; 16] = [
        Self::Query10,
        Self::Query11,
        Self::Update11,
        Self::FederatedQuery11,
        Self::Entailment11,
        Self::ResultsJson11,
        Self::ResultsCsvTsv11,
        Self::Query12,
        Self::QueryBasic12,
        Self::Update12,
        Self::FederatedQuery12,
        Self::ResultsJson12,
        Self::ResultsCsvTsv12,
        Self::Rules12,
        Self::RulesWellFormed12,
        Self::RulesStratified12,
    ];

    /// The profile in the list of profiles.
    #[must_use]
    pub const fn profile(self) -> Profile {
        match self {
            Self::Query10 => Profile::SPARQL10_QUERY,
            Self::Query11 => Profile::SPARQL11_QUERY,
            Self::Update11 => Profile::SPARQL11_UPDATE,
            Self::FederatedQuery11 => Profile::SPARQL11_FEDERATED_QUERY,
            Self::Entailment11 => Profile::SPARQL11_ENTAILMENT,
            Self::ResultsJson11 => Profile::SPARQL11_RESULTS_JSON,
            Self::ResultsCsvTsv11 => Profile::SPARQL11_RESULTS_CSV_TSV,
            Self::Query12 => Profile::SPARQL12_QUERY,
            Self::QueryBasic12 => Profile::SPARQL12_QUERY_BASIC,
            Self::Update12 => Profile::SPARQL12_UPDATE,
            Self::FederatedQuery12 => Profile::SPARQL12_FEDERATED_QUERY,
            Self::ResultsJson12 => Profile::SPARQL12_RESULTS_JSON,
            Self::ResultsCsvTsv12 => Profile::SPARQL12_RESULTS_CSV_TSV,
            Self::Rules12 => Profile::SPARQL12_RL,
            Self::RulesWellFormed12 => Profile::SPARQL12_RL_WELL_FORMED,
            Self::RulesStratified12 => Profile::SPARQL12_RL_STRATIFIED,
        }
    }
}
