//! Imports and entry points of Java files, like `JavaQueries` and `JavaAdapter` in Python: explicit
//! imports plus the classes of the same package a file refers to without importing.

use std::collections::BTreeSet;
use std::sync::LazyLock;

use regex::Regex;
use tree_sitter::Node;

use crate::common::syntax::{children, Syntax};

const DECLARATIONS: [&str; 5] = [
    "class_declaration",
    "interface_declaration",
    "enum_declaration",
    "record_declaration",
    "annotation_type_declaration",
];
const NAME_NODES: [&str; 2] = ["scoped_identifier", "identifier"];

static MAIN: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"public\s+static\s+void\s+main\s*\(\s*String").unwrap());

/// The entry reasons the text gives, in the order the Python adapter lists them.
pub fn entry_reasons(content: &str) -> Vec<String> {
    let mut found = Vec::new();
    if MAIN.is_match(content) {
        found.push("public static void main".to_string());
    }
    if content.contains("@SpringBootApplication") {
        found.push("@SpringBootApplication".to_string());
    }
    if content.contains("implements CommandLineRunner") {
        found.push("CommandLineRunner".to_string());
    }
    found
}

fn name_of<'a>(syntax: &'a Syntax, node: Node) -> Option<&'a str> {
    children(node)
        .into_iter()
        .find(|c| NAME_NODES.contains(&c.kind()))
        .map(|c| syntax.text(c))
}

fn package(syntax: &Syntax) -> String {
    for node in children(syntax.root()) {
        if node.kind() == "package_declaration" {
            return name_of(syntax, node).unwrap_or("").to_string();
        }
    }
    String::new()
}

/// Imported class names; a static import names its class and a wildcard import is skipped.
fn explicit_imports(syntax: &Syntax) -> Vec<String> {
    let mut found = Vec::new();
    for node in children(syntax.root()) {
        if node.kind() != "import_declaration" {
            continue;
        }
        let Some(mut text) = name_of(syntax, node) else {
            continue;
        };
        let kids = children(node);
        let has_star = kids.iter().any(|c| c.kind() == "asterisk");
        let is_static = kids.iter().any(|c| c.kind() == "static");
        if has_star && !is_static {
            continue;
        }
        if is_static && !has_star {
            if let Some((class, _)) = text.rsplit_once('.') {
                text = class;
            }
        }
        found.push(text.to_string());
    }
    found
}

/// An uppercase identifier is a class name in an annotation, `Utils.run()` or `Config.X`.
fn is_class_name(node: Node) -> bool {
    let Some(parent) = node.parent() else {
        return false;
    };
    match parent.kind() {
        "marker_annotation" | "annotation" => true,
        "method_invocation" | "field_access" => parent
            .child_by_field_name("object")
            .is_some_and(|object| object.id() == node.id()),
        _ => false,
    }
}

/// The imports of a file, then `package.Name` for each class it uses and does not import or declare.
pub fn imports(syntax: &Syntax) -> Vec<String> {
    let imported = explicit_imports(syntax);
    let package = package(syntax);
    let mut targets = imported.clone();
    if !package.is_empty() {
        let mut known: BTreeSet<&str> = imported
            .iter()
            .map(|t| t.rsplit('.').next().unwrap_or(t))
            .collect();
        let mut referenced = BTreeSet::new();
        for node in syntax.walk() {
            let kind = node.kind();
            if DECLARATIONS.contains(&kind) {
                known.extend(node.child_by_field_name("name").map(|n| syntax.text(n)));
            } else if kind == "type_identifier" {
                referenced.insert(syntax.text(node));
            } else if kind == "identifier" {
                let text = syntax.text(node);
                if text.chars().next().is_some_and(char::is_uppercase) && is_class_name(node) {
                    referenced.insert(text);
                }
            }
        }
        for name in referenced.difference(&known) {
            targets.push(format!("{package}.{name}"));
        }
    }
    let mut seen = BTreeSet::new();
    targets.retain(|t| seen.insert(t.clone()));
    targets
}
