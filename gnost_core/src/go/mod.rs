//! What GNOST reads from a Go file: its imports with the names used from each, the names it may take
//! from other files of its package, the names it declares, and whether it is a command.

use std::sync::LazyLock;

use regex::Regex;
use tree_sitter::Node;

use crate::common::syntax::{children, Syntax};

mod imports;
mod names;
mod scopes;
#[cfg(test)]
mod tests;

const MAIN_REASON: &str = "func main in package main";

static BUILD_IGNORE: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"(?m)^//(?:go:build|\s*\+build)\s+ignore\s*$").unwrap());
// The marker Go itself defines (https://go.dev/s/generatedcode).
static GENERATED: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"(?m)^// Code generated .* DO NOT EDIT\.\r?$").unwrap());

/// The facts of one Go file; the target forms are described in `imports.rs`.
#[derive(Debug, Default)]
pub struct GoFacts {
    pub imports: Vec<String>,
    pub declares: Vec<String>, // package-level names without methods, sorted
    pub entry_reasons: Vec<String>,
    pub generated: bool,
}

/// Every fact of a file, from one walk of each top-level declaration.
pub fn read(syntax: &Syntax) -> GoFacts {
    let items = top_level(syntax);
    let names = names::read(syntax, &items);
    let head = head(syntax);
    let is_command = package_name(syntax, &items) == Some("main") && declares_main(syntax, &items);
    let mut entry_reasons = Vec::new();
    if is_command && !BUILD_IGNORE.is_match(head) {
        entry_reasons.push(MAIN_REASON.to_string());
    }
    GoFacts {
        imports: imports::targets(syntax, &items, &names),
        declares: names.declares.iter().map(|n| n.to_string()).collect(),
        entry_reasons,
        generated: marks_generated(head),
    }
}

/// The top-level nodes in source order; an error node is replaced by what the parser kept in it.
fn top_level<'t>(syntax: &'t Syntax) -> Vec<Node<'t>> {
    let mut found = Vec::new();
    let mut stack = vec![syntax.root()];
    while let Some(node) = stack.pop() {
        if node.is_error() || node.kind() == "source_file" {
            stack.extend(children(node).into_iter().rev());
        } else {
            found.push(node);
        }
    }
    found
}

/// Where the comments before the package clause end (before any code, when the clause is missing).
pub fn head_end(root: Node) -> usize {
    children(root)
        .into_iter()
        .find(|n| n.kind() != "comment")
        .map_or(root.end_byte(), |n| n.start_byte())
}

/// True when the text before the package clause holds Go's marker of a generated file.
pub fn marks_generated(head: &str) -> bool {
    GENERATED.is_match(head)
}

fn head<'s>(syntax: &Syntax<'s>) -> &'s str {
    let end = head_end(syntax.root());
    syntax.source.get(..end).unwrap_or("")
}

fn package_name<'s>(syntax: &Syntax<'s>, items: &[Node]) -> Option<&'s str> {
    let clause = items.iter().find(|n| n.kind() == "package_clause")?;
    let name = children(*clause)
        .into_iter()
        .find(|c| c.kind() == "package_identifier")?;
    Some(syntax.text(name))
}

/// `func main`; a method named main is another node kind.
fn declares_main(syntax: &Syntax, items: &[Node]) -> bool {
    items
        .iter()
        .filter(|n| n.kind() == "function_declaration")
        .filter_map(|n| n.child_by_field_name("name"))
        .any(|name| syntax.text(name) == "main")
}
