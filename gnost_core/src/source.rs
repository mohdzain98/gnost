//! The facts of one JavaScript, TypeScript or Java file: its imports and the entry reasons of its text.

use std::fs;
use std::path::Path;

use pyo3::prelude::*;
use tree_sitter::{Language, Parser};

use crate::common::syntax::Syntax;
use crate::common::{text, Groups};
use crate::{ecmascript, java};

/// The imports of a file as (target, deferred) and the reasons it may be an entry point.
#[pyclass(get_all)]
#[derive(Clone, Debug)]
pub struct RawSource {
    pub path: String,
    pub has_error: bool, // unreadable or not parsed: Python reads the file itself
    pub imports: Vec<(String, bool)>,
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
            _ => None,
        }
    }

    pub fn language(self) -> Language {
        match self {
            Grammar::JavaScript => tree_sitter_javascript::LANGUAGE.into(),
            Grammar::TypeScript => tree_sitter_typescript::LANGUAGE_TYPESCRIPT.into(),
            Grammar::Tsx => tree_sitter_typescript::LANGUAGE_TSX.into(),
            Grammar::Java => tree_sitter_java::LANGUAGE.into(),
        }
    }
}

fn failed(path: &str) -> RawSource {
    RawSource {
        path: path.to_string(),
        has_error: true,
        imports: Vec::new(),
        entry_reasons: Vec::new(),
        generated: false,
        style: None,
    }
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
    let (imports, entry_reasons) = match grammar {
        Grammar::Java => (
            java::imports(&syntax)
                .into_iter()
                .map(|t| (t, false))
                .collect(),
            java::entry_reasons(&content),
        ),
        _ => (
            ecmascript::imports(&syntax),
            ecmascript::entry_reasons(&content),
        ),
    };
    let style = (want_style && !matches!(grammar, Grammar::Java)).then(|| {
        let typescript = matches!(grammar, Grammar::TypeScript | Grammar::Tsx);
        ecmascript::style::style_of(&syntax, path, &content, typescript)
    });
    RawSource {
        path: path.to_string(),
        has_error: false,
        imports,
        entry_reasons,
        generated: text::is_generated(path, &content),
        style,
    }
}
