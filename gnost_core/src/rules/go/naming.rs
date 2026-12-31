//! MixedCaps: an underscore inside a Go name.

use std::sync::LazyLock;

use regex::Regex;
use tree_sitter::Node;

use super::super::context::{Ctx, Hit};
use super::declared_names;
use crate::common::syntax::children;

static INNER_UNDERSCORE: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"[\p{L}\p{N}]_+[\p{L}\p{N}]").unwrap());

/// The names a node declares, except parameters and struct fields, which the rule leaves alone.
fn declared(node: Node) -> Vec<Node> {
    let list = match node.kind() {
        "function_declaration" | "method_declaration" => {
            return node.child_by_field_name("name").into_iter().collect();
        }
        "type_spec" | "type_alias" | "const_spec" | "var_spec" => return declared_names(node),
        "short_var_declaration" | "range_clause" | "receive_statement" => "left",
        "type_switch_statement" => "alias",
        _ => return Vec::new(),
    };
    let parts = children(node);
    if !parts.iter().any(|c| c.kind() == ":=") {
        return Vec::new();
    }
    node.child_by_field_name(list)
        .map(children)
        .unwrap_or_default()
        .into_iter()
        .filter(|c| c.kind() == "identifier")
        .collect()
}

/// Names from C keep their form, so a cgo file is left out.
fn uses_cgo(ctx: &Ctx) -> bool {
    ctx.nodes
        .iter()
        .filter(|n| n.kind() == "import_spec")
        .any(|n| ctx.field_text(*n, "path").is_some_and(|p| p == "\"C\""))
}

pub fn naming(ctx: &Ctx, hits: &mut Vec<Hit>) {
    if uses_cgo(ctx) {
        return;
    }
    for name in ctx.nodes.iter().flat_map(|n| declared(*n)) {
        let text = ctx.text(name);
        if INNER_UNDERSCORE.is_match(&text) {
            hits.push(Hit::new(
                "RDB-NAMING",
                ctx.line(name),
                format!("`{text}` has an underscore; Go uses MixedCaps"),
            ));
        }
    }
}
