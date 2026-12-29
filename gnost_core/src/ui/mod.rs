//! The UI counts of one file for the `gnost-ui` skill: how Tailwind classes, CSS and component libraries
//! are used. Only counts are produced, never source text, in groups named `ui.<question>`.

use std::fs;
use std::path::Path;

use pyo3::prelude::*;
use tree_sitter::Parser;

use crate::common::syntax::Syntax;
use crate::common::{text, Groups};
use crate::source::Grammar;

mod classes;
mod css;
mod markup;
mod script;

const MAX_FILE_BYTES: u64 = 1_000_000; // bigger files are bundles or data

/// The counts of a file as plain values. `has_error` means it was not read; `generated` that it is
/// generated code, which the counts leave out.
#[pyclass(get_all)]
#[derive(Clone, Debug)]
pub struct RawUi {
    pub path: String,
    pub has_error: bool,
    pub generated: bool,
    pub counts: Groups,
}

enum Kind {
    Style,
    Markup,
    Script,
}

fn kind_of(path: &str) -> Option<Kind> {
    let lower = path.to_lowercase();
    if lower.contains(".min.") || lower.ends_with(".d.ts") {
        return None;
    }
    match Path::new(&lower).extension()?.to_str()? {
        "css" | "scss" | "sass" | "pcss" => Some(Kind::Style),
        "html" | "htm" | "vue" | "svelte" | "astro" => Some(Kind::Markup),
        "js" | "jsx" | "mjs" | "cjs" | "ts" | "tsx" | "mts" | "cts" => Some(Kind::Script),
        _ => None,
    }
}

fn result(path: &str, has_error: bool, generated: bool, counts: Groups) -> RawUi {
    RawUi {
        path: path.to_string(),
        has_error,
        generated,
        counts,
    }
}

/// Read one file with the parser of the thread.
pub fn read_ui(path: &str, parser: &mut Parser) -> RawUi {
    let failed = || result(path, true, false, Groups::new());
    let Some(kind) = kind_of(path) else {
        return failed();
    };
    match fs::metadata(path) {
        Ok(meta) if meta.len() <= MAX_FILE_BYTES => {}
        _ => return failed(),
    }
    let Ok(bytes) = fs::read(path) else {
        return failed();
    };
    let content = text::decode(&bytes);
    if text::is_generated(path, &content) {
        return result(path, false, true, Groups::new());
    }
    let mut counts = Groups::new();
    match kind {
        Kind::Style => css::read(&mut counts, path, &content),
        Kind::Markup => markup::read(&mut counts, path, &content),
        Kind::Script => {
            let Some(grammar) = Grammar::of(path) else {
                return failed();
            };
            let Some(syntax) = Syntax::parse(parser, &grammar.language(), &content) else {
                return failed();
            };
            script::read(&mut counts, &syntax);
        }
    }
    result(path, false, false, counts)
}
