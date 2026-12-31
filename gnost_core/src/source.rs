//! The facts of one JavaScript, TypeScript, Java or Go file: its imports, its entry reasons and, for Go, the
//! names its package gets from it.

use std::fs;
use std::path::Path;

use pyo3::prelude::*;
use tree_sitter::{Language, Parser};

use crate::common::syntax::Syntax;
use crate::common::{text, Groups};
use crate::{ecmascript, go, java};

/// The imports of a file as (target, deferred) and the reasons it may be an entry point.
#[pyclass(get_all)]
#[derive(Clone, Debug)]
pub struct RawSource {
    pub path: String,
    pub has_error: bool, // unreadable or not parsed: Python reads the file itself
    pub imports: Vec<(String, bool)>,
    pub declares: Vec<String>, // Go only: the package-level names, sorted
    pub entry_reasons: Vec<String>,
    pub generated: bool,
    pub style: Option<Groups>, // JS and TS only, when asked
}

#[derive(Clone, Copy)]
pub enum Grammar {
    JavaScript,
    TypeScript,
    Tsx,
    Java,
    Go,
}

impl Grammar {
    /// The grammar for a file extension, as in `gnost/parsing/factory.py`.
    pub fn of(path: &str) -> Option<Grammar> {
        let ext = Path::new(path).extension()?.to_str()?.to_lowercase();
        match ext.as_str() {
            "js" | "jsx" | "mjs" | "cjs" => Some(Grammar::JavaScript),
            "ts" | "mts" | "cts" => Some(Grammar::TypeScript),
            "tsx" => Some(Grammar::Tsx),
            "java" => Some(Grammar::Java),
            "go" => Some(Grammar::Go),
            _ => None,
        }
    }

    pub fn language(self) -> Language {
        match self {
            Grammar::JavaScript => tree_sitter_javascript::LANGUAGE.into(),
            Grammar::TypeScript => tree_sitter_typescript::LANGUAGE_TYPESCRIPT.into(),
            Grammar::Tsx => tree_sitter_typescript::LANGUAGE_TSX.into(),
            Grammar::Java => tree_sitter_java::LANGUAGE.into(),
            Grammar::Go => tree_sitter_go::LANGUAGE.into(),
        }
    }
}

fn failed(path: &str) -> RawSource {
    RawSource {
        path: path.to_string(),
        has_error: true,
        imports: Vec::new(),
        declares: Vec::new(),
        entry_reasons: Vec::new(),
        generated: false,
        style: None,
    }
}

/// Targets of a language without deferred imports.
fn eager(targets: Vec<String>) -> Vec<(String, bool)> {
    targets.into_iter().map(|t| (t, false)).collect()
}

/// Read one file with the parser of the thread.
pub fn read_source(path: &str, parser: &mut Parser, want_style: bool) -> RawSource {
    let (Some(grammar), Ok(bytes)) = (Grammar::of(path), fs::read(path)) else {
        return failed(path);
    };
    let content = text::decode(&bytes);
    let Some(syntax) = Syntax::parse(parser, &grammar.language(), &content) else {
        return failed(path);
    };
    let mut facts = RawSource {
        path: path.to_string(),
        has_error: false,
        imports: Vec::new(),
        declares: Vec::new(),
        entry_reasons: Vec::new(),
        generated: text::is_generated(path, &content),
        style: None,
    };
    match grammar {
        Grammar::Java => {
            facts.imports = eager(java::imports(&syntax));
            facts.entry_reasons = java::entry_reasons(&content);
        }
        Grammar::Go => {
            let read = go::read(&syntax);
            facts.imports = eager(read.imports);
            facts.declares = read.declares;
            facts.entry_reasons = read.entry_reasons;
            facts.generated |= read.generated;
        }
        Grammar::JavaScript | Grammar::TypeScript | Grammar::Tsx => {
            facts.imports = ecmascript::imports(&syntax);
            facts.entry_reasons = ecmascript::entry_reasons(&content);
            facts.style = want_style.then(|| {
                let typescript = !matches!(grammar, Grammar::JavaScript);
                ecmascript::style::style_of(&syntax, path, &content, typescript)
            });
        }
    }
    facts
}
