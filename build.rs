//! Puts the files of the suites into the crate: one sorted table for each
//! suite.

use std::{
    env,
    fmt::Write as _,
    fs,
    io,
    path::{Path, PathBuf},
};

/// The folder of each suite and the name of its table.
const SUITES: [(&str, &str); 5] = [
    ("sparql-cases", "SPARQL_CASES"),
    ("w3c-sparql10", "W3C_SPARQL10"),
    ("w3c-sparql11", "W3C_SPARQL11"),
    ("w3c-sparql12", "W3C_SPARQL12"),
    ("w3c-sparql12-rl", "W3C_SPARQL12_RL"),
];

fn main() -> io::Result<()> {
    let variable = |name| {
        env::var_os(name)
            .map(PathBuf::from)
            .ok_or(io::ErrorKind::NotFound)
    };
    let root = variable("CARGO_MANIFEST_DIR")?;
    let mut code = String::new();
    for (folder, table) in SUITES {
        let folder = root.join("suites").join(folder);
        let mut files = Vec::new();
        collect(&folder, "", &mut files)?;
        files.sort_unstable();
        // Writing to a String can't fail.
        let _ = writeln!(
            code,
            "static {table}: [(&str, &[u8]); {}] = [",
            files.len()
        );
        for file in files {
            let path = folder.join(&file).display().to_string();
            let _ = writeln!(code, "    ({file:?}, include_bytes!({path:?})),");
        }
        code.push_str("];\n");
    }
    fs::write(variable("OUT_DIR")?.join("suites.rs"), code)
}

/// Adds the paths of all files, from the folder of the suite and with `/`.
fn collect(
    folder: &Path,
    start: &str,
    files: &mut Vec<String>,
) -> io::Result<()> {
    println!("cargo::rerun-if-changed={}", folder.display());
    for entry in fs::read_dir(folder)? {
        let entry = entry?;
        let name = entry.file_name().into_string().map_err(|name| {
            io::Error::other(format!("{} is not UTF-8", name.display()))
        })?;
        let path = format!("{start}{name}");
        if entry.file_type()?.is_dir() {
            collect(&entry.path(), &format!("{path}/"), files)?;
        } else {
            files.push(path);
        }
    }
    Ok(())
}
