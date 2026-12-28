#![doc = include_str!("../README.md")]

mod embedded;
mod part;
mod suite;

/// The runner, and what a product implements.
pub use conformance_core;
pub use {part::Part, suite::SparqlSuite};
