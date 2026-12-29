//! Imports and server entry points of JavaScript, TypeScript and TSX files, like
//! `EcmaScriptQueries` and `JavaScriptAdapter` in Python.

use std::sync::LazyLock;

use regex::Regex;
use tree_sitter::Node;

use crate::common::syntax::{children, Syntax};

pub mod style;

const LISTEN_REASON: &str = "Server listen() call";
// Children of a string that mean it is not a plain literal.
const NOT_LITERAL: [&str; 2] = ["template_substitution", "escape_sequence"];

static LISTEN: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"\b(?:app|server|srv|fastify|koa|http\w*)\.listen\s*\(").unwrap());
static CREATE_SERVER: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"\bcreateServer\s*\(").unwrap());

/// The entry reasons the text gives (the file-name one stays in Python).
pub fn entry_reasons(content: &str) -> Vec<String> {
    if LISTEN.is_match(content) || CREATE_SERVER.is_match(content) {
        vec![LISTEN_REASON.to_string()]
    } else {
        Vec::new()
    }
}

/// The value of a plain string literal, or None for anything else.
fn string_value(syntax: &Syntax, node: Option<Node>) -> Option<String> {
    let node = node?;
    if node.kind() != "string" && node.kind() != "template_string" {
        return None;
    }
    let kids = children(node);
    if kids.iter().any(|k| NOT_LITERAL.contains(&k.kind())) {
        return None;
    }
    let value: String = kids
        .iter()
        .filter(|k| k.kind() == "string_fragment")
        .map(|k| syntax.text(*k))
        .collect();
    (!value.is_empty()).then_some(value)
}

fn has_type_keyword(node: Node) -> bool {
    children(node)
        .iter()
        .any(|c| c.kind() == "type" && !c.is_named())
}

/// `import type`, `export type`, or an import whose every name is marked `type`.
fn type_only(node: Node) -> bool {
    if has_type_keyword(node) {
        return true;
    }
    let specifiers: Vec<Node> = children(node)
        .into_iter()
        .flat_map(children)
        .flat_map(children)
        .filter(|s| matches!(s.kind(), "import_specifier" | "export_specifier"))
        .collect();
    !specifiers.is_empty() && specifiers.into_iter().all(has_type_keyword)
}

fn statement(syntax: &Syntax, node: Node) -> Option<(String, bool)> {
    let mut source = node.child_by_field_name("source");
    if source.is_none() {
        // import x = require('y')
        for child in children(node) {
            if child.kind() == "import_require_clause" {
                source = children(child).into_iter().find(|c| c.kind() == "string");
            }
        }
    }
    string_value(syntax, source).map(|value| (value, type_only(node)))
}

/// `require('x')` is eager, `import('x')` is deferred.
fn call(syntax: &Syntax, node: Node) -> Option<(String, bool)> {
    let function = node.child_by_field_name("function")?;
    let arguments = node.child_by_field_name("arguments")?;
    let is_require = function.kind() == "identifier" && syntax.text(function) == "require";
    if function.kind() != "import" && !is_require {
        return None;
    }
    let first = children(arguments).into_iter().find(|c| c.is_named());
    string_value(syntax, first).map(|value| (value, !is_require))
}

/// Every literal import in the file as (target, deferred), in source order.
pub fn imports(syntax: &Syntax) -> Vec<(String, bool)> {
    let mut found = Vec::new();
    for node in syntax.walk() {
        let read = match node.kind() {
            "import_statement" | "export_statement" => statement(syntax, node),
            "call_expression" => call(syntax, node),
            _ => None,
        };
        found.extend(read);
    }
    found
}
