//! The files of the suites. `build.rs` makes the tables.

use std::borrow::Cow;

include!(concat!(env!("OUT_DIR"), "/suites.rs"));

pub(crate) fn sparql_cases(path: &str) -> Option<Cow<'static, [u8]>> {
    find(&SPARQL_CASES, path)
}

pub(crate) fn w3c_sparql10(path: &str) -> Option<Cow<'static, [u8]>> {
    find(&W3C_SPARQL10, path)
}

pub(crate) fn w3c_sparql11(path: &str) -> Option<Cow<'static, [u8]>> {
    find(&W3C_SPARQL11, path)
}

pub(crate) fn w3c_sparql12(path: &str) -> Option<Cow<'static, [u8]>> {
    find(&W3C_SPARQL12, path)
}

pub(crate) fn w3c_sparql12_rl(path: &str) -> Option<Cow<'static, [u8]>> {
    find(&W3C_SPARQL12_RL, path)
}

fn find(
    files: &[(&str, &'static [u8])],
    path: &str,
) -> Option<Cow<'static, [u8]>> {
    let at = files.binary_search_by_key(&path, |(name, _)| name).ok()?;
    Some(Cow::Borrowed(files[at].1))
}
