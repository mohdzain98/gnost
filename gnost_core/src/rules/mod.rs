//! The JavaScript, TypeScript, Java and Go rules of `gnost analyze`, run in parallel over many files.
//!
//! Python keeps the rule definitions (ids, titles, severities, fix text) and decides which rules run on
//! which file; this module only finds the places. A hit is plain values and Python builds the finding.

mod context;
mod ecmascript;
mod go;
mod java;
mod lang;
mod shared;
#[cfg(test)]
mod tests;

use std::fs;
use std::io::Read;

use pyo3::prelude::*;
use tree_sitter::Parser;

use crate::source::Grammar;
use context::{Ctx, Hit, Limits};
use lang::Lang;

const MAX_FILE_BYTES: u64 = 2_000_000; // bigger files are bundles or data, not hand-written code

const HEAD_BYTES: u64 = 64 * 1024; // enough for a license and the marker of generated code

/// One hit: (rule id, line, message, function, severity).
type HitRow = (String, usize, String, Option<String>, Option<String>);

/// What the rules found in one file; `error` says why the file was skipped.
#[pyclass(get_all)]
#[derive(Clone, Debug)]
pub struct RawRules {
    path: String,
    error: Option<String>,
    hits: Vec<HitRow>,
}

fn skipped(path: &str, reason: &str) -> RawRules {
    RawRules {
        path: path.to_string(),
        error: Some(reason.to_string()),
        hits: Vec::new(),
    }
}

/// A file that needs no rules: read, and without hits.
fn clean(path: &str) -> RawRules {
    RawRules {
        path: path.to_string(),
        error: None,
        hits: Vec::new(),
    }
}

/// True when the start of a Go file that is too large to parse holds the marker of generated code.
fn starts_generated(path: &str) -> bool {
    let mut head = Vec::new();
    let read = fs::File::open(path).and_then(|f| f.take(HEAD_BYTES).read_to_end(&mut head));
    let text = String::from_utf8_lossy(&head);
    let comments = text.split("\npackage ").next().unwrap_or("");
    read.is_ok() && crate::go::marks_generated(comments)
}

impl Limits {
    /// The seven limits by name; a missing one is a bug in the caller.
    pub fn from_map(map: &std::collections::HashMap<String, usize>) -> PyResult<Limits> {
        let get = |name: &str| {
            map.get(name).copied().ok_or_else(|| {
                pyo3::exceptions::PyValueError::new_err(format!("missing limit {name}"))
            })
        };
        Ok(Limits {
            max_complexity: get("max_complexity")?,
            max_function_lines: get("max_function_lines")?,
            max_file_lines: get("max_file_lines")?,
            max_nesting: get("max_nesting")?,
            max_parameters: get("max_parameters")?,
            max_class_methods: get("max_class_methods")?,
            max_line_length: get("max_line_length")?,
        })
    }
}

/// Parse the bytes and run the named rules; the reason when the file cannot be parsed.
fn run_rules(
    path: &str,
    bytes: &[u8],
    grammar: Grammar,
    ids: &[String],
    limits: &Limits,
    parser: &mut Parser,
) -> Result<Vec<Hit>, &'static str> {
    let lang: &dyn Lang = match grammar {
        Grammar::Java => &java::Java,
        Grammar::JavaScript | Grammar::TypeScript | Grammar::Tsx => &ecmascript::EcmaScript,
        Grammar::Go => &go::Go,
    };
    parser
        .set_language(&grammar.language())
        .map_err(|_| "cannot parse")?;
    let tree = parser.parse(bytes, None).ok_or("cannot parse")?;
    let ctx = Ctx::new(path, lang, limits, bytes, tree.root_node());
    let mut found: Vec<Hit> = Vec::new();
    if lang.is_generated(&ctx) {
        return Ok(found);
    }
    for id in ids {
        if let Some((_, check)) = lang.rules().iter().find(|(rule, _)| rule == id) {
            check(&ctx, &mut found);
        }
    }
    Ok(found)
}

/// Run the named rules on one file with the parser of the thread.
fn check_file(path: &str, ids: &[String], limits: &Limits, parser: &mut Parser) -> RawRules {
    let Some(grammar) = Grammar::of(path) else {
        return skipped(path, "no grammar");
    };
    match fs::metadata(path) {
        Ok(meta) if meta.len() > MAX_FILE_BYTES => {
            if matches!(grammar, Grammar::Go) && starts_generated(path) {
                return clean(path);
            }
            return skipped(path, "file too large");
        }
        Ok(_) => {}
        Err(_) => return skipped(path, "cannot be read"),
    }
    let Ok(bytes) = fs::read(path) else {
        return skipped(path, "cannot be read");
    };
    match run_rules(path, &bytes, grammar, ids, limits, parser) {
        Err(reason) => skipped(path, reason),
        Ok(found) => RawRules {
            path: path.to_string(),
            error: None,
            hits: found
                .into_iter()
                .map(|h| {
                    (
                        h.rule.to_string(),
                        h.line,
                        h.message,
                        h.function,
                        h.severity.map(str::to_string),
                    )
                })
                .collect(),
        },
    }
}

/// The hits of each (path, rule ids) job, in order, read in parallel with the GIL released.
pub fn check(
    py: Python<'_>,
    jobs: Vec<(String, Vec<String>)>,
    limits: &std::collections::HashMap<String, usize>,
) -> PyResult<Vec<RawRules>> {
    use rayon::prelude::*;
    let limits = Limits::from_map(limits)?;
    Ok(py.detach(|| {
        jobs.par_iter()
            .map_init(Parser::new, |parser, (path, ids)| {
                check_file(path, ids, &limits, parser)
            })
            .collect()
    }))
}
