//! The Go rules: the shared ones with this grammar's node names, and the rules that only exist here.
//!
//! `errors.rs`: error checks that hide the error. `calls.rs`: `defer`, `panic`, shells and prints.
//! `naming.rs`: MixedCaps. `names.rs`: where each name of a file is read, written and declared.

use std::collections::HashSet;
use std::sync::LazyLock;

use regex::Regex;
use tree_sitter::Node;

use super::context::{Check, Ctx, Hit};
use super::lang::Lang;
use super::shared;
use crate::common::syntax::children;
use crate::common::text::{self, py_strip};
use crate::go::{head_end, marks_generated};

mod calls;
mod errors;
mod names;
mod naming;
#[cfg(test)]
mod tests;

pub struct Go;

static LOGGERS: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"(?i)(^|\.)\w*log(ger|rus)?(\(\))?\.\w+$").unwrap());
// Links, imports, directives, and struct fields that end in a tag: none can be broken over two lines.
static EXEMPT: LazyLock<Regex> = LazyLock::new(|| {
    Regex::new(concat!(
        r#"https?://|^\s*import\b|^\s*(?:[\w.]+\s+)?(?:"[^"\s]+"|`[^`\s]+`)\s*(?://.*)?$"#,
        r#"|^\s*//go:|^\s*[\w*][^`=]*`\w+:"[^`]*`\s*(?://.*)?$"#,
    ))
    .unwrap()
});
// Go ends a statement with the line, so each form needs more shape than a keyword, which prose has too.
static CODE: LazyLock<Regex> = LazyLock::new(|| {
    Regex::new(
        r#"(?x)
        ^[\w.]+(?:\[[^\]]*\])?(?:,\s*[\w.]+)*\s*(?::|[-+*/%&|^]|<<|>>)=\s*[^\s=]    # x, err := f
        | ^[\w.]+(?:\[[^\]]*\])?(?:,\s*[\w.]+)*\s+=\s+(?:[^\s=/]+|[^/]*(?:\w\(|[+*&|{\["`]).*)$
        | ^[A-Za-z_][\w.]*\(.*\)$                                                  # f(x)
        | ^[A-Za-z_][\w.]*(?:\+\+|--)$
        | ^(?:\}\s*else\b|if|for|switch|select|func)\b.*\{$
        | ^\}(?:\)|\(.*\)|\)\(.*\))$
        | ^[\w.]+\s*<-\s*\S+$
        | ^return\s+(?:nil|true|false|err|-?\d+|\w+(?:\.\w+)*\(.*\)|[&"`].*)$
        | ^return\s+[^\s,]+(?:,\s*[^\s,]+)*,\s*(?:nil|true|false|err)$
        | ^case\s+[^\s,]+(?:,\s*[^\s,]+)*:$
        | ^(?:defer|go)\s+[\w.]+\(.*[)\{]$
        | ^(?:var|const)\s+\w+(?:\s+[\w.*\[\]]+)?\s*=\s*\S
        | ^var\s+\w+\s+[\w.*\[\]]+$
        | ^type\s+\w+(?:\[.*\])?\s+(?:struct|interface)\s*\{
        | ^import\s+(?:\w+\s+)?"\S+"$
        "#,
    )
    .unwrap()
});

const PRINTS: [&str; 5] = ["fmt.Print", "fmt.Println", "fmt.Printf", "print", "println"];

const RULES: [(&str, Check); 15] = [
    ("ROB-EMPTY-CATCH", shared::empty_catch),
    ("ROB-DEFER-IN-LOOP", calls::defer_in_loop),
    ("ROB-PANIC", calls::library_panic),
    ("ROB-UNSAFE-EXEC", calls::unsafe_exec),
    ("MNT-COMPLEXITY", shared::complexity),
    ("MNT-LONG-FUNCTION", shared::long_function),
    ("MNT-LONG-FILE", shared::long_file),
    ("MNT-DEEP-NESTING", shared::deep_nesting),
    ("MNT-MANY-PARAMS", shared::many_parameters),
    ("OBS-SWALLOWED-ERROR", errors::swallowed_error),
    ("OBS-PRINT-LOGGING", calls::print_logging),
    ("RDB-NAMING", naming::naming),
    ("RDB-LONG-LINE", shared::long_line),
    ("RDB-COMMENTED-CODE", shared::commented_code),
    ("RDB-TODO", shared::todo_comment),
];

impl Lang for Go {
    fn functions(&self) -> &'static [&'static str] {
        &["function_declaration", "method_declaration", "func_literal"]
    }
    fn callbacks(&self) -> &'static [&'static str] {
        &["func_literal"]
    }
    fn nesting(&self) -> &'static [&'static str] {
        &[
            "if_statement",
            "for_statement",
            "expression_switch_statement",
            "type_switch_statement",
            "select_statement",
        ]
    }
    /// `default` is a node of its own, `default_case`, and adds no path.
    fn decisions(&self) -> &'static [&'static str] {
        &[
            "if_statement",
            "for_statement",
            "expression_case",
            "type_case",
            "communication_case",
        ]
    }
    fn short_circuit(&self) -> &'static [&'static str] {
        &["&&", "||"]
    }
    fn comments(&self) -> &'static [&'static str] {
        &["comment"]
    }

    /// The declared name; a function literal takes the name of the variable it is assigned to.
    fn function_name(&self, ctx: &Ctx, node: Node) -> String {
        ctx.field_text(node, "name")
            .or_else(|| assigned_to(ctx, node).map(|target| ctx.text(target)))
            .map_or_else(|| "<func>".to_string(), |name| name.into_owned())
    }

    /// Declared parameters without the receiver: `a, b int` is two and an unnamed one is one.
    fn parameter_count(&self, node: Node) -> usize {
        let Some(list) = node.child_by_field_name("parameters") else {
            return 0;
        };
        children(list)
            .into_iter()
            .filter(|c| {
                matches!(
                    c.kind(),
                    "parameter_declaration" | "variadic_parameter_declaration"
                )
            })
            .map(|c| declared_names(c).len().max(1))
            .sum()
    }

    /// The text before the arguments of a call, for example `log.Printf`.
    fn call_target(&self, ctx: &Ctx, node: Node) -> Option<String> {
        if node.kind() != "call_expression" {
            return None;
        }
        let function = node.child_by_field_name("function")?;
        Some(py_strip(&ctx.text(function)).to_string())
    }

    /// Go has no catch clause; `errors.rs` reads its error checks.
    fn catch_parameter(&self, _ctx: &Ctx, _clause: Node) -> Option<String> {
        None
    }

    /// `else if`: an `if` can only be a direct child of another as its alternative.
    fn continues(&self, parent: Node, node: Node) -> bool {
        parent.kind() == "if_statement" && node.kind() == "if_statement"
    }

    fn logger_names(&self) -> &'static Regex {
        &LOGGERS
    }
    fn exempt_line(&self) -> &'static Regex {
        &EXEMPT
    }
    fn code_line(&self) -> &'static Regex {
        &CODE
    }
    fn is_console(&self, target: &str) -> bool {
        PRINTS.contains(&target)
    }
    fn extra_empty_catch(&self, ctx: &Ctx, node: Node) -> Option<Hit> {
        errors::empty_check(ctx, node)
    }
    fn documented_rows(&self, ctx: &Ctx) -> HashSet<usize> {
        documented_rows(ctx)
    }
    fn explains(&self, ctx: &Ctx, comment: Node) -> bool {
        ctx.follows_code(comment)
    }
    /// By content only: the path is absolute, and a folder `gen` above the project says nothing.
    fn is_generated(&self, ctx: &Ctx) -> bool {
        let Some(&root) = ctx.nodes.first() else {
            return false;
        };
        let end = head_end(root);
        marks_generated(&ctx.slice(0, end)) || text::is_generated("", ctx.source())
    }

    fn rules(&self) -> &'static [(&'static str, Check)] {
        &RULES
    }
}

/// The names a parameter, `var`, `const` or type declaration binds, without the commas between them.
fn declared_names(node: Node) -> Vec<Node> {
    let mut cursor = node.walk();
    node.children_by_field_name("name", &mut cursor)
        .filter(|c| matches!(c.kind(), "identifier" | "type_identifier"))
        .collect()
}

/// What a function literal is assigned to, in `f := func...`, `f = func...` and `var f = func...`.
fn assigned_to<'a>(ctx: &Ctx<'a>, literal: Node) -> Option<Node<'a>> {
    let values = ctx
        .parent(literal)
        .filter(|p| p.kind() == "expression_list")?;
    let position = shared::named_children(values)
        .iter()
        .position(|v| v.id() == literal.id())?;
    let statement = ctx.parent(values)?;
    match statement.kind() {
        "short_var_declaration" | "assignment_statement" => {
            let left = statement.child_by_field_name("left")?;
            shared::named_children(left).get(position).copied()
        }
        "var_spec" => declared_names(statement).get(position).copied(),
        _ => None,
    }
}

/// True for a file of `package main`: a command, which owns the process and its output.
fn is_command(ctx: &Ctx) -> bool {
    ctx.nodes
        .iter()
        .find(|n| n.kind() == "package_clause")
        .is_some_and(|clause| {
            children(*clause)
                .into_iter()
                .any(|c| c.kind() == "package_identifier" && ctx.text(c) == "main")
        })
}

/// The rows of the package clause, of package-level declarations, and of struct fields and interface
/// methods: godoc reads the comment above them. A declaration in a body has no documentation.
fn documented_rows(ctx: &Ctx) -> HashSet<usize> {
    let mut rows = HashSet::new();
    let mut stack: Vec<(Node, bool)> = ctx.nodes.first().map(|n| (*n, false)).into_iter().collect();
    while let Some((node, in_body)) = stack.pop() {
        let documented = match node.kind() {
            "field_declaration" | "method_elem" | "type_elem" => true,
            "package_clause"
            | "function_declaration"
            | "method_declaration"
            | "type_declaration"
            | "const_declaration"
            | "var_declaration"
            | "type_spec"
            | "type_alias"
            | "const_spec"
            | "var_spec" => !in_body,
            _ => false,
        };
        if documented {
            rows.insert(node.start_position().row);
        }
        let in_body = in_body || node.kind() == "block";
        stack.extend(children(node).into_iter().map(|c| (c, in_body)));
    }
    rows
}
