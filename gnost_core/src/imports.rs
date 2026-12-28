//! Imports, entry-point reasons and framework signals of one Python file, like `gnost/facts/imports.py`.
//!
//! Files that do not parse fall back to text patterns for imports and entry reasons.

use std::collections::BTreeSet;
use std::sync::LazyLock;

use regex::Regex;
use ruff_python_ast::visitor::{self, Visitor};
use ruff_python_ast::{CmpOp, Expr, ExprCall, Stmt, StmtIf};

/// One import: the target module, the names taken from it, the dots of a relative import, and
/// whether it does not run when the module loads (inside a function or under `TYPE_CHECKING`).
#[derive(Clone, Debug, PartialEq)]
pub struct Import {
    pub target: String,
    pub names: Vec<String>,
    pub level: u32,
    pub deferred: bool,
}

/// What a file imports (top-level module names) and which calls it makes, sorted, for a framework guess.
#[derive(Debug, Default)]
pub struct Signals {
    pub imported: Vec<String>,
    pub called: Vec<String>,
    pub guard: bool, // has an `if __name__ == "__main__"`
}

// Python's `\s` also covers the separators \x1c to \x1f.
const SPACE: &str = r"[\s\x1c-\x1f]";
static MAIN_GUARD: LazyLock<Regex> = LazyLock::new(|| {
    Regex::new(&format!(
        r#"if{SPACE}+__name__{SPACE}*=={SPACE}*['"]__main__['"]"#
    ))
    .unwrap()
});
static FASTAPI: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(&format!(r"FastAPI{SPACE}*\(")).unwrap());
static FLASK: LazyLock<Regex> = LazyLock::new(|| Regex::new(&format!(r"Flask{SPACE}*\(")).unwrap());
static IMPORT_LINE: LazyLock<Regex> = LazyLock::new(|| {
    Regex::new(&format!(r"(?m)^{SPACE}*import{SPACE}+([a-zA-Z0-9_\.]+)")).unwrap()
});
static FROM_LINE: LazyLock<Regex> = LazyLock::new(|| {
    Regex::new(&format!(
        r"(?m)^{SPACE}*from{SPACE}+(\.*)([a-zA-Z0-9_\.]*){SPACE}+import"
    ))
    .unwrap()
});

/// `TYPE_CHECKING` or `typing.TYPE_CHECKING`: the guard for imports only a type checker needs.
fn is_type_checking(test: &Expr) -> bool {
    match test {
        Expr::Name(name) => name.id.as_str() == "TYPE_CHECKING",
        Expr::Attribute(attribute) => attribute.attr.as_str() == "TYPE_CHECKING",
        _ => false,
    }
}

struct ImportReader {
    deferred: bool,
    found: Vec<Import>,
}

impl ImportReader {
    fn clause(&mut self, test: Option<&Expr>, body: &[Stmt]) {
        let saved = self.deferred;
        self.deferred |= test.is_some_and(is_type_checking);
        self.visit_body(body);
        self.deferred = saved;
    }
}

impl<'a> Visitor<'a> for ImportReader {
    fn visit_stmt(&mut self, stmt: &'a Stmt) {
        match stmt {
            Stmt::Import(node) => {
                for alias in &node.names {
                    self.found.push(Import {
                        target: alias.name.to_string(),
                        names: Vec::new(),
                        level: 0,
                        deferred: self.deferred,
                    });
                }
            }
            Stmt::ImportFrom(node) => self.found.push(Import {
                target: node
                    .module
                    .as_ref()
                    .map(|m| m.to_string())
                    .unwrap_or_default(),
                names: node
                    .names
                    .iter()
                    .filter(|alias| alias.name.as_str() != "*")
                    .map(|alias| alias.name.to_string())
                    .collect(),
                level: node.level,
                deferred: self.deferred,
            }),
            Stmt::FunctionDef(_) => {
                let saved = std::mem::replace(&mut self.deferred, true);
                visitor::walk_stmt(self, stmt);
                self.deferred = saved;
            }
            Stmt::If(node) => {
                self.clause(Some(&node.test), &node.body);
                for clause in &node.elif_else_clauses {
                    self.clause(clause.test.as_ref(), &clause.body);
                }
            }
            _ => visitor::walk_stmt(self, stmt),
        }
    }

    fn visit_expr(&mut self, _: &'a Expr) {} // an import is a statement
}

/// The imports of a parsed file, sorted by target (equal targets keep their order in the file).
pub fn read_imports(body: &[Stmt]) -> Vec<Import> {
    let mut reader = ImportReader {
        deferred: false,
        found: Vec::new(),
    };
    reader.visit_body(body);
    reader.found.sort_by(|a, b| a.target.cmp(&b.target));
    reader.found
}

/// `__name__ == "__main__"` in either order.
pub fn is_main_guard(test: &Expr) -> bool {
    let Expr::Compare(compare) = test else {
        return false;
    };
    if compare.ops.len() != 1 || compare.ops[0] != CmpOp::Eq {
        return false;
    }
    let sides = [&compare.operands[0], &compare.operands[1]];
    let has_name = sides
        .iter()
        .any(|side| matches!(side, Expr::Name(name) if name.id.as_str() == "__name__"));
    let has_main = sides
        .iter()
        .any(|side| matches!(side, Expr::StringLiteral(text) if text.value.to_str() == "__main__"));
    has_name && has_main
}

/// `FastAPI(...)` is "FastAPI", `fastapi.FastAPI()` too, `uvicorn.run()` is "uvicorn.run".
fn call_name(call: &ExprCall) -> String {
    match &*call.func {
        Expr::Name(name) => name.id.to_string(),
        Expr::Attribute(attribute) => match &*attribute.value {
            Expr::Name(object) if object.id.as_str() == "uvicorn" => {
                format!("uvicorn.{}", attribute.attr)
            }
            _ => attribute.attr.to_string(),
        },
        _ => String::new(),
    }
}

#[derive(Default)]
struct SignalReader {
    guard: bool,
    imported: BTreeSet<String>,
    called: BTreeSet<String>,
}

impl SignalReader {
    fn top_module(name: &str) -> String {
        name.split('.').next().unwrap_or_default().to_string()
    }

    fn if_statement(&mut self, node: &StmtIf) {
        self.guard |= is_main_guard(&node.test);
        for clause in &node.elif_else_clauses {
            self.guard |= clause.test.as_ref().is_some_and(is_main_guard);
        }
    }
}

impl<'a> Visitor<'a> for SignalReader {
    fn visit_stmt(&mut self, stmt: &'a Stmt) {
        match stmt {
            Stmt::If(node) => self.if_statement(node),
            Stmt::Import(node) => {
                for alias in &node.names {
                    self.imported.insert(Self::top_module(alias.name.as_str()));
                }
            }
            Stmt::ImportFrom(node) if node.level == 0 => {
                if let Some(module) = node.module.as_ref().filter(|m| !m.as_str().is_empty()) {
                    self.imported.insert(Self::top_module(module.as_str()));
                }
            }
            _ => {}
        }
        visitor::walk_stmt(self, stmt);
    }

    fn visit_expr(&mut self, expr: &'a Expr) {
        if let Expr::Call(call) = expr {
            self.called.insert(call_name(call));
        }
        visitor::walk_expr(self, expr);
    }
}

/// The framework signals of a parsed file, from one walk of its tree.
pub fn read_signals(body: &[Stmt]) -> Signals {
    let mut reader = SignalReader::default();
    reader.visit_body(body);
    Signals {
        imported: reader.imported.into_iter().collect(),
        called: reader.called.into_iter().collect(),
        guard: reader.guard,
    }
}

/// Why a file starts the app. Real syntax only: text that merely mentions `Flask(` does not count.
pub fn entry_reasons(signals: &Signals) -> Vec<String> {
    let called = |name: &str| signals.called.iter().any(|call| call == name);
    let mut reasons = Vec::new();
    if signals.guard {
        reasons.push("__main__ guard");
    }
    if called("FastAPI") {
        reasons.push("FastAPI app initialization");
    }
    if called("Flask") {
        reasons.push("Flask app initialization");
    }
    if called("uvicorn.run") {
        reasons.push("uvicorn.run");
    }
    reasons.into_iter().map(String::from).collect()
}

/// The entry reasons of a file that does not parse, from its text.
pub fn entry_reasons_regex(content: &str) -> Vec<String> {
    let checks: [(bool, &str); 4] = [
        (MAIN_GUARD.is_match(content), "__main__ guard"),
        (FASTAPI.is_match(content), "FastAPI app initialization"),
        (FLASK.is_match(content), "Flask app initialization"),
        (content.contains("uvicorn.run"), "uvicorn.run"),
    ];
    checks
        .into_iter()
        .filter(|(found, _)| *found)
        .map(|(_, reason)| reason.to_string())
        .collect()
}

/// The imports of a file that does not parse, from its text (not sorted, like the Python fallback).
pub fn imports_regex(content: &str) -> Vec<Import> {
    let plain = |target: String, level: u32| Import {
        target,
        names: Vec::new(),
        level,
        deferred: false,
    };
    let mut found: Vec<Import> = IMPORT_LINE
        .captures_iter(content)
        .map(|caps| plain(caps[1].to_string(), 0))
        .collect();
    found.extend(
        FROM_LINE
            .captures_iter(content)
            .map(|caps| plain(caps[2].to_string(), caps[1].len() as u32)),
    );
    found
}

#[cfg(test)]
mod tests {
    use super::*;

    fn parse(source: &str) -> Vec<Stmt> {
        ruff_python_parser::parse_module(source)
            .unwrap()
            .into_suite()
            .to_vec()
    }

    #[test]
    fn imports_in_functions_and_type_checking_are_deferred() {
        let body = parse(
            "import a\nfrom . import b\ndef f():\n    import c\nif TYPE_CHECKING:\n    import d\nelse:\n    import e\n",
        );
        let found: Vec<(String, bool)> = read_imports(&body)
            .into_iter()
            .map(|i| (i.target, i.deferred))
            .collect();
        assert_eq!(
            found,
            [
                ("".into(), false),
                ("a".into(), false),
                ("c".into(), true),
                ("d".into(), true),
                ("e".into(), false),
            ]
        );
    }

    #[test]
    fn an_elif_type_checking_clause_is_deferred_too() {
        let body = parse("if X:\n    import a\nelif typing.TYPE_CHECKING:\n    import b\n");
        let found: Vec<bool> = read_imports(&body)
            .into_iter()
            .map(|i| i.deferred)
            .collect();
        assert_eq!(found, [false, true]);
    }

    #[test]
    fn signals_find_the_guard_calls_and_modules() {
        let body = parse(
            "import os.path\nfrom fastapi import FastAPI\napp = FastAPI()\nif __name__ == '__main__':\n    uvicorn.run(app)\nf()()\n",
        );
        let signals = read_signals(&body);
        assert!(signals.guard);
        assert_eq!(signals.imported, ["fastapi", "os"]);
        assert_eq!(signals.called, ["", "FastAPI", "f", "uvicorn.run"]);
        assert_eq!(
            entry_reasons(&signals),
            [
                "__main__ guard",
                "FastAPI app initialization",
                "uvicorn.run"
            ]
        );
    }

    #[test]
    fn text_patterns_read_a_file_that_does_not_parse() {
        let found = imports_regex("import os\nfrom ..pkg import x\nprint 'x'\n");
        assert_eq!(found[0].target, "os");
        assert_eq!((found[1].target.as_str(), found[1].level), ("pkg", 2));
        assert_eq!(
            entry_reasons_regex("Flask (x)"),
            ["Flask app initialization"]
        );
    }
}
