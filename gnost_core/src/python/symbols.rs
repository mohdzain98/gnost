//! Per-file symbols for the call graph, like `gnost/facts/symbols.py`: functions, classes, imports
//! and the calls each function makes (in the order they are written).

use std::collections::HashMap;

use pyo3::prelude::*;
use ruff_python_ast::visitor::{self, Visitor};
use ruff_python_ast::{Expr, ExprCall, Stmt, StmtClassDef};
use ruff_text_size::Ranged;

use super::imports::is_main_guard;
use super::tree;
use crate::common::text;

const MODULE: &str = "<module>"; // code that runs when the file is imported
const MAIN: &str = "<main>"; // the body of `if __name__ == "__main__":`

/// A call site as plain values: (kind, base, name, line); kind is "name", "attr" or "self".
type CallRow = (String, Option<String>, String, usize);
/// A function: (qualified name, line, calls).
type FuncRow = (String, usize, Vec<CallRow>);

/// The functions, classes and imports of one file.
#[pyclass(get_all)]
#[derive(Clone, Debug, Default)]
pub struct RawSymbols {
    functions: Vec<FuncRow>,
    classes: Vec<(String, Vec<String>)>, // class and its base names
    imports: Vec<(String, String, Option<String>, u32)>, // local name, module, name, level
}

/// A list of named items that keeps the first position of a name and the last value, like a dict.
pub struct Ordered<T> {
    pub items: Vec<(String, T)>,
    index: HashMap<String, usize>,
}

impl<T> Ordered<T> {
    pub fn new() -> Self {
        Ordered {
            items: Vec::new(),
            index: HashMap::new(),
        }
    }

    pub fn insert(&mut self, key: String, value: T) {
        match self.index.get(&key) {
            Some(&at) => self.items[at].1 = value,
            None => {
                self.index.insert(key.clone(), self.items.len());
                self.items.push((key, value));
            }
        }
    }
}

/// The call as a row, or None for calls the graph cannot follow.
fn call_row(call: &ExprCall, starts: &[usize]) -> Option<CallRow> {
    let line = text::line_of(starts, call.range().start().to_usize());
    match &*call.func {
        Expr::Name(name) => Some(("name".into(), None, name.id.to_string(), line)),
        Expr::Attribute(attribute) => {
            let Expr::Name(base) = &*attribute.value else {
                return None;
            };
            let base = base.id.to_string();
            let kind = if base == "self" || base == "cls" {
                "self"
            } else {
                "attr"
            };
            Some((kind.into(), Some(base), attribute.attr.to_string(), line))
        }
        _ => None,
    }
}

struct CallReader<'t> {
    starts: &'t [usize],
    found: Vec<(usize, CallRow)>,
}

impl<'a> Visitor<'a> for CallReader<'_> {
    fn visit_expr(&mut self, expr: &'a Expr) {
        if let Expr::Call(call) = expr {
            if let Some(row) = call_row(call, self.starts) {
                self.found.push((call.range().start().to_usize(), row));
            }
        }
        visitor::walk_expr(self, expr);
    }
}

/// The call sites under the statements, in the order they are written.
fn calls_in<'a>(body: impl IntoIterator<Item = &'a Stmt>, starts: &[usize]) -> Vec<CallRow> {
    let mut reader = CallReader {
        starts,
        found: Vec::new(),
    };
    for stmt in body {
        reader.visit_stmt(stmt);
    }
    reader.found.sort_by_key(|(offset, _)| *offset);
    reader.found.into_iter().map(|(_, row)| row).collect()
}

/// The line of a statement; a decorated function or class starts at its `def` or `class`.
fn stmt_line(stmt: &Stmt, starts: &[usize]) -> usize {
    let at = match stmt {
        Stmt::FunctionDef(node) => node.name.start(),
        Stmt::ClassDef(node) => node.name.start(),
        _ => stmt.start(),
    };
    text::line_of(starts, at.to_usize())
}

/// The imports of a file by local name; the one met last in Python's tree walk keeps the name.
pub fn read_imports(body: &[Stmt]) -> Vec<(String, String, Option<String>, u32)> {
    let mut names = Ordered::new();
    for (_, stmt) in tree::statements(body) {
        match stmt {
            Stmt::Import(node) => {
                for alias in &node.names {
                    let full = alias.name.as_str();
                    let first = full.split('.').next().unwrap_or_default();
                    let (local, module) = match &alias.asname {
                        Some(asname) => (asname.to_string(), full),
                        None => (first.to_string(), first),
                    };
                    names.insert(local, (module.to_string(), None, 0));
                }
            }
            Stmt::ImportFrom(node) => {
                let module = node
                    .module
                    .as_ref()
                    .map(|m| m.to_string())
                    .unwrap_or_default();
                for alias in &node.names {
                    let local = alias.asname.as_ref().unwrap_or(&alias.name).to_string();
                    let entry = (module.clone(), Some(alias.name.to_string()), node.level);
                    names.insert(local, entry);
                }
            }
            _ => {}
        }
    }
    names
        .items
        .into_iter()
        .map(|(local, (module, name, level))| (local, module, name, level))
        .collect()
}

fn bases(node: &StmtClassDef) -> Vec<String> {
    node.bases()
        .iter()
        .filter_map(|base| match base {
            Expr::Name(name) => Some(name.id.to_string()),
            _ => None,
        })
        .collect()
}

/// The functions, classes and imports of a parsed file, with the calls each function makes.
pub fn read_symbols(body: &[Stmt], starts: &[usize]) -> RawSymbols {
    let mut functions: Ordered<(usize, Vec<CallRow>)> = Ordered::new();
    let mut classes: Ordered<Vec<String>> = Ordered::new();
    let mut module_level: Vec<&Stmt> = Vec::new();
    let mut main_level: Vec<&Stmt> = Vec::new();
    for stmt in body {
        match stmt {
            Stmt::FunctionDef(node) => {
                let calls = calls_in(&node.body, starts);
                functions.insert(node.name.to_string(), (stmt_line(stmt, starts), calls));
            }
            Stmt::ClassDef(node) => {
                classes.insert(node.name.to_string(), bases(node));
                for item in &node.body {
                    if let Stmt::FunctionDef(method) = item {
                        let qualified = format!("{}.{}", node.name, method.name);
                        let calls = calls_in(&method.body, starts);
                        functions.insert(qualified, (stmt_line(item, starts), calls));
                    }
                }
            }
            Stmt::If(node) if is_main_guard(&node.test) => main_level.extend(&node.body),
            Stmt::Import(_) | Stmt::ImportFrom(_) => {}
            _ => module_level.push(stmt),
        }
    }
    if let Some(first) = main_level.first() {
        let calls = calls_in(main_level.iter().copied(), starts);
        functions.insert(MAIN.to_string(), (stmt_line(first, starts), calls));
    }
    let module_calls = calls_in(module_level.iter().copied(), starts);
    if !module_calls.is_empty() {
        functions.insert(MODULE.to_string(), (1, module_calls));
    }
    RawSymbols {
        functions: functions
            .items
            .into_iter()
            .map(|(name, (line, calls))| (name, line, calls))
            .collect(),
        classes: classes.items,
        imports: read_imports(body),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn symbols(source: &str) -> RawSymbols {
        let parsed = ruff_python_parser::parse_module(source).unwrap();
        read_symbols(parsed.suite(), &text::line_starts(source))
    }

    #[test]
    fn functions_methods_and_calls_are_listed() {
        let found = symbols("import os\nclass A(B):\n    def m(self):\n        self.n()\n        os.path()\ndef f():\n    g()\nf()\n");
        let names: Vec<&str> = found.functions.iter().map(|f| f.0.as_str()).collect();
        assert_eq!(names, ["A.m", "f", "<module>"]);
        assert_eq!(found.functions[0].2[0].0, "self");
        assert_eq!(found.functions[0].2[1].0, "attr");
        assert_eq!(found.classes, [("A".to_string(), vec!["B".to_string()])]);
    }

    #[test]
    fn calls_on_one_line_keep_the_order_they_are_written() {
        let found = symbols("def f():\n    a(b()) + c()\n");
        let calls: Vec<&str> = found.functions[0].2.iter().map(|c| c.2.as_str()).collect();
        assert_eq!(calls, ["a", "b", "c"]);
    }

    #[test]
    fn a_deeper_import_keeps_the_name() {
        let found = symbols("from a import x\ndef f():\n    from b import x\n");
        assert_eq!(
            found.imports,
            [("x".to_string(), "b".to_string(), Some("x".to_string()), 0)]
        );
    }
}
