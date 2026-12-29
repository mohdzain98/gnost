//! The facts of one Python file, read from one parse: what `gnost/facts/python.py` builds.
//!
//! A file that does not parse still gets its text facts and the text-pattern imports; Python
//! uses them only to compare, and reads such a file itself.

use std::collections::HashMap;
use std::fs;
use std::sync::OnceLock;

use pyo3::prelude::*;
use rayon::prelude::*;
use rayon::{ThreadPool, ThreadPoolBuilder};

use crate::common::{text, Groups};

mod imports;
mod measures;
mod routes;
mod style;
mod symbols;
mod tree;

use imports::Import;
pub use routes::RawRoutes;
pub use symbols::RawSymbols;

/// An import as plain values: (target, names, level, deferred).
type ImportRow = (String, Vec<String>, u32, bool);

/// The facts of one file as plain values. `has_error` means it did not parse (or could not be
/// read); then `imported`, `called`, `symbols`, `measures` and `style` are None.
#[pyclass(get_all)]
#[derive(Clone, Debug)]
pub struct RawFacts {
    pub path: String,
    pub has_error: bool,
    pub loc: usize,
    pub generated: bool,
    pub complexity: f64,
    pub imports: Vec<ImportRow>,
    pub entry_reasons: Vec<String>,
    pub imported: Option<Vec<String>>,
    pub called: Option<Vec<String>>,
    pub symbols: Option<RawSymbols>,
    pub routes: Option<RawRoutes>,
    pub measures: Option<(f64, usize)>, // highest complexity, silent except blocks
    pub style: Option<HashMap<String, HashMap<String, u64>>>,
}

fn rows(found: Vec<Import>) -> Vec<ImportRow> {
    found
        .into_iter()
        .map(|i| (i.target, i.names, i.level, i.deferred))
        .collect()
}

fn unreadable(path: &str) -> RawFacts {
    RawFacts {
        path: path.to_string(),
        has_error: true,
        loc: 0,
        generated: false,
        complexity: 0.0,
        imports: Vec::new(),
        entry_reasons: Vec::new(),
        imported: None,
        called: None,
        symbols: None,
        routes: None,
        measures: None,
        style: None,
    }
}

/// CPython refuses more than 200 nested brackets, so code deeper than that is not valid Python.
const MAX_NESTING: usize = 200;
/// The parser recurses on nesting and on long chains (`a + b + ...`); this stack outlasts them.
const STACK_BYTES: usize = 64 * 1024 * 1024;

/// The deepest bracket nesting of the text, counted without looking at strings or comments.
fn nesting(content: &str) -> usize {
    let (mut depth, mut deepest) = (0usize, 0usize);
    for byte in content.bytes() {
        match byte {
            b'(' | b'[' | b'{' => {
                depth += 1;
                deepest = deepest.max(depth);
            }
            b')' | b']' | b'}' => depth = depth.saturating_sub(1),
            _ => {}
        }
    }
    deepest
}

fn pool() -> &'static ThreadPool {
    static POOL: OnceLock<ThreadPool> = OnceLock::new();
    POOL.get_or_init(|| {
        ThreadPoolBuilder::new()
            .stack_size(STACK_BYTES)
            .build()
            .expect("a thread pool can be built")
    })
}

/// The facts of each path, in order, read in parallel on threads with a large stack.
pub fn read_many(paths: &[String], want_style: bool) -> Vec<RawFacts> {
    pool().install(|| {
        paths
            .par_iter()
            .map(|path| read_python(path, want_style))
            .collect()
    })
}

/// Read one file; `want_style` also counts the style choices (`gnost learn`).
pub fn read_python(path: &str, want_style: bool) -> RawFacts {
    let Ok(bytes) = fs::read(path) else {
        return unreadable(path);
    };
    let content = text::decode(&bytes);
    let mut facts = RawFacts {
        loc: text::count_lines(&content),
        generated: text::is_generated(path, &content),
        complexity: text::estimated_complexity(&content),
        ..unreadable(path)
    };
    let parsed = if content.contains('\0') || nesting(&content) > MAX_NESTING {
        None // Python refuses null bytes and brackets nested too deep
    } else {
        ruff_python_parser::parse_module(&content).ok()
    };
    let Some(parsed) = parsed else {
        facts.imports = rows(imports::imports_regex(&content));
        facts.entry_reasons = imports::entry_reasons_regex(&content);
        return facts;
    };
    let body = parsed.suite();
    let signals = imports::read_signals(body);
    facts.has_error = false;
    facts.imports = rows(imports::read_imports(body));
    facts.entry_reasons = imports::entry_reasons(&signals);
    facts.imported = Some(signals.imported);
    facts.called = Some(signals.called);
    facts.symbols = Some(symbols::read_symbols(body, &text::line_starts(&content)));
    facts.routes = Some(routes::read_routes(body, &text::line_starts(&content)));
    let measured = measures::read_measures(body);
    facts.measures = Some((measured.complexity, measured.silent_handlers));
    facts.style = want_style.then(|| -> Groups { style::style_of(body, &content) });
    facts
}

#[cfg(test)]
mod tests {
    use super::*;

    fn write(name: &str, text: &str) -> String {
        let path = std::env::temp_dir().join(name);
        fs::write(&path, text).unwrap();
        path.to_str().unwrap().to_string()
    }

    #[test]
    fn nesting_counts_the_deepest_level_of_brackets() {
        assert_eq!(nesting("f(a[1], {2: (3)})"), 3);
        assert_eq!(
            nesting(")))((("),
            3,
            "a close bracket never goes below zero"
        );
        assert_eq!(nesting("x = 1"), 0);
    }

    #[test]
    fn a_file_that_parses_gets_every_fact() {
        let path = write(
            "gnost_core_py_ok.py",
            "import os\nif __name__ == '__main__':\n    pass\n",
        );
        let facts = read_python(&path, true);
        assert!(!facts.has_error && facts.style.is_some());
        assert_eq!(facts.imports, [("os".into(), vec![], 0, false)]);
        assert_eq!(facts.entry_reasons, ["__main__ guard"]);
        assert_eq!(facts.imported, Some(vec!["os".to_string()]));
    }

    #[test]
    fn a_file_that_does_not_parse_keeps_the_text_facts() {
        let path = write("gnost_core_py_bad.py", "import os\nprint 'x'\n");
        let facts = read_python(&path, true);
        assert!(facts.has_error && facts.style.is_none() && facts.called.is_none());
        assert_eq!(facts.imports[0].0, "os");
        assert_eq!(facts.loc, 2);
    }

    #[test]
    fn a_missing_file_is_an_error() {
        assert!(read_python("/no/such/file.py", false).has_error);
    }
}
