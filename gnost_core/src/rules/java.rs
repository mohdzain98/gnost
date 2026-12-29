//! The Java rules: the shared ones with this grammar's node names, plus the rules that only exist here
//! (generic catch, string equality, `Runtime.exec`, god class, `printStackTrace`).

use std::sync::LazyLock;

use regex::Regex;
use tree_sitter::Node;

use super::context::{operator_of, Check, Ctx, Hit};
use super::lang::Lang;
use super::shared;
use crate::common::syntax::children;
use crate::common::text::py_strip;

pub struct Java;

static LOGGERS: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"^(log|logger|LOG|LOGGER|LOGGING|Log|System\.err)\b").unwrap());
static EXEMPT: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"https?://|^\s*(import|package)\b").unwrap());
static CODE: LazyLock<Regex> = LazyLock::new(|| {
    Regex::new(
        r"[;{}]\s*$|^\s*(if|else|for|while|return|import|throw|new|try|catch|switch)\b|\)\s*\{?\s*$",
    )
    .unwrap()
});
static SNAKE: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"^[a-z][a-z0-9]*(_[a-z0-9]+)+$").unwrap());

const PREFIXES: [&str; 2] = ["System.out.", "System.err."];
const CONSOLE_METHODS: [&str; 4] = ["print", "println", "printf", "format"];
const BROAD: [&str; 2] = ["Exception", "Throwable"];

const RULES: [(&str, Check); 17] = [
    ("ROB-EMPTY-CATCH", shared::empty_catch),
    ("ROB-CATCH-GENERIC", catch_generic),
    ("ROB-STRING-EQUALITY", string_equality),
    ("ROB-UNSAFE-EXEC", unsafe_exec),
    ("MNT-COMPLEXITY", shared::complexity),
    ("MNT-LONG-FUNCTION", shared::long_function),
    ("MNT-LONG-FILE", shared::long_file),
    ("MNT-DEEP-NESTING", shared::deep_nesting),
    ("MNT-MANY-PARAMS", shared::many_parameters),
    ("MNT-GOD-CLASS", god_class),
    ("OBS-SWALLOWED-ERROR", shared::swallowed_error),
    ("OBS-PRINT-LOGGING", shared::print_logging),
    ("OBS-PRINT-STACKTRACE", print_stacktrace),
    ("RDB-NAMING", naming),
    ("RDB-LONG-LINE", shared::long_line),
    ("RDB-COMMENTED-CODE", shared::commented_code),
    ("RDB-TODO", shared::todo_comment),
];

impl Lang for Java {
    fn functions(&self) -> &'static [&'static str] {
        &[
            "method_declaration",
            "constructor_declaration",
            "compact_constructor_declaration",
            "lambda_expression",
        ]
    }
    fn callbacks(&self) -> &'static [&'static str] {
        &["lambda_expression"]
    }
    fn nesting(&self) -> &'static [&'static str] {
        &[
            "if_statement",
            "for_statement",
            "enhanced_for_statement",
            "while_statement",
            "do_statement",
            "try_statement",
            "try_with_resources_statement",
            "switch_expression",
            "switch_statement",
            "synchronized_statement",
        ]
    }
    fn decisions(&self) -> &'static [&'static str] {
        &[
            "if_statement",
            "for_statement",
            "enhanced_for_statement",
            "while_statement",
            "do_statement",
            "switch_block_statement_group",
            "switch_rule",
            "catch_clause",
            "ternary_expression",
        ]
    }
    fn short_circuit(&self) -> &'static [&'static str] {
        &["&&", "||"]
    }
    fn comments(&self) -> &'static [&'static str] {
        &["line_comment", "block_comment"]
    }

    /// A `default` label adds no path of its own.
    fn counts_as_decision(&self, node: Node) -> bool {
        if !matches!(node.kind(), "switch_block_statement_group" | "switch_rule") {
            return true;
        }
        let label = children(node)
            .into_iter()
            .find(|c| c.kind() == "switch_label");
        let default = label
            .and_then(|l| children(l).first().map(|f| f.kind() == "default"))
            .unwrap_or(false);
        !default
    }

    /// The method or constructor name; a lambda takes the name of its variable.
    fn function_name(&self, ctx: &Ctx, node: Node) -> String {
        if let Some(name) = ctx.field_text(node, "name") {
            return name.into_owned();
        }
        let target = node
            .parent()
            .filter(|p| p.kind() == "variable_declarator")
            .and_then(|p| p.child_by_field_name("name"));
        target.map_or_else(|| "<lambda>".to_string(), |t| ctx.text(t).into_owned())
    }

    /// Declared parameters of a method, constructor or lambda.
    fn parameter_count(&self, node: Node) -> usize {
        let Some(params) = node.child_by_field_name("parameters") else {
            return 0;
        };
        if params.kind() == "identifier" {
            return 1; // `x -> ...`
        }
        let mut cursor = params.walk();
        params
            .named_children(&mut cursor)
            .filter(|c| {
                !matches!(
                    c.kind(),
                    "line_comment" | "block_comment" | "receiver_parameter"
                )
            })
            .count()
    }

    /// The text before the argument list of a method call, for example `log.error`.
    fn call_target(&self, ctx: &Ctx, node: Node) -> Option<String> {
        if node.kind() != "method_invocation" {
            return None;
        }
        let end = node
            .child_by_field_name("arguments")
            .map_or(node.end_byte(), |a| a.start_byte());
        Some(py_strip(&ctx.slice(node.start_byte(), end)).to_string())
    }

    /// The name bound by `catch (IOException e)`.
    fn catch_parameter(&self, ctx: &Ctx, clause: Node) -> Option<String> {
        let parameter = children(clause)
            .into_iter()
            .find(|c| c.kind() == "catch_formal_parameter")?;
        ctx.field_text(parameter, "name").map(|n| n.into_owned())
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
        PREFIXES.iter().any(|prefix| {
            target
                .strip_prefix(prefix)
                .is_some_and(|rest| CONSOLE_METHODS.contains(&rest))
        })
    }

    fn rules(&self) -> &'static [(&'static str, Check)] {
        &RULES
    }
}

/// Catching Exception or Throwable also catches bugs and errors nobody meant to handle.
fn catch_generic(ctx: &Ctx, hits: &mut Vec<Hit>) {
    for &node in &ctx.nodes {
        if node.kind() != "catch_type" {
            continue;
        }
        let broad = children(node)
            .into_iter()
            .filter(|c| c.kind() == "type_identifier")
            .map(|c| ctx.text(c))
            .find(|name| BROAD.contains(&name.as_ref()));
        if let Some(name) = broad {
            hits.push(Hit::new(
                "ROB-CATCH-GENERIC",
                ctx.line(node),
                format!("`catch ({name} ...)` is too broad"),
            ));
        }
    }
}

/// `==` compares references; two equal strings can still be different objects.
fn string_equality(ctx: &Ctx, hits: &mut Vec<Hit>) {
    for &node in &ctx.nodes {
        if node.kind() != "binary_expression" || !matches!(operator_of(node), Some("==" | "!=")) {
            continue;
        }
        let literal = ["left", "right"].iter().any(|side| {
            node.child_by_field_name(side)
                .is_some_and(|s| s.kind() == "string_literal")
        });
        if literal {
            hits.push(Hit::new(
                "ROB-STRING-EQUALITY",
                ctx.line(node),
                "A string is compared with `==`".to_string(),
            ));
        }
    }
}

/// Running an operating-system command built from a variable allows command injection.
fn unsafe_exec(ctx: &Ctx, hits: &mut Vec<Hit>) {
    for &node in &ctx.nodes {
        if node.kind() != "method_invocation" {
            continue;
        }
        let name = node.child_by_field_name("name");
        let target = node.child_by_field_name("object");
        let (Some(name), Some(target)) = (name, target) else {
            continue;
        };
        if ctx.text(name) != "exec" || !ctx.text(target).ends_with("getRuntime()") {
            continue;
        }
        let first = node.child_by_field_name("arguments").and_then(|a| {
            let mut cursor = a.walk();
            let first = a.named_children(&mut cursor).next();
            first
        });
        if first.is_some_and(|f| f.kind() != "string_literal") {
            hits.push(Hit::new(
                "ROB-UNSAFE-EXEC",
                ctx.line(node),
                "`Runtime.exec` runs a command that is not a literal".to_string(),
            ));
        }
    }
}

/// A class with very many methods usually does too many things.
fn god_class(ctx: &Ctx, hits: &mut Vec<Hit>) {
    let limit = ctx.limits.max_class_methods;
    for &node in &ctx.nodes {
        if node.kind() != "class_declaration" {
            continue;
        }
        let Some(body) = node.child_by_field_name("body") else {
            continue;
        };
        let mut cursor = body.walk();
        let count = body
            .named_children(&mut cursor)
            .filter(|c| c.kind() == "method_declaration")
            .count();
        if count > limit {
            let label = ctx
                .field_text(node, "name")
                .map_or_else(|| "<class>".to_string(), |n| n.into_owned());
            let severity = if count > 2 * limit { "medium" } else { "low" };
            hits.push(
                Hit::new(
                    "MNT-GOD-CLASS",
                    ctx.line(node),
                    format!("`{label}` has {count} methods (limit {limit})"),
                )
                .severity(severity),
            );
        }
    }
}

/// `printStackTrace()` writes to standard error, outside the application's logging.
fn print_stacktrace(ctx: &Ctx, hits: &mut Vec<Hit>) {
    for &node in &ctx.nodes {
        if node.kind() == "method_invocation"
            && node
                .child_by_field_name("name")
                .is_some_and(|n| ctx.text(n) == "printStackTrace")
        {
            hits.push(Hit::new(
                "OBS-PRINT-STACKTRACE",
                ctx.line(node),
                "`printStackTrace()` is called".to_string(),
            ));
        }
    }
}

/// camelCase for methods and variables, PascalCase for classes.
fn naming(ctx: &Ctx, hits: &mut Vec<Hit>) {
    for &node in &ctx.nodes {
        let Some(name) = ctx.field_text(node, "name") else {
            continue;
        };
        let first = name.chars().next();
        let line = ctx.line(node);
        match node.kind() {
            "method_declaration"
                if first.is_some_and(char::is_uppercase) || SNAKE.is_match(&name) =>
            {
                hits.push(Hit::new(
                    "RDB-NAMING",
                    line,
                    format!("Method `{name}` should be camelCase"),
                ));
            }
            "variable_declarator" if SNAKE.is_match(&name) => {
                hits.push(Hit::new(
                    "RDB-NAMING",
                    line,
                    format!("`{name}` is in snake_case"),
                ));
            }
            "class_declaration" if first.is_some_and(char::is_lowercase) => {
                hits.push(Hit::new(
                    "RDB-NAMING",
                    line,
                    format!("Class `{name}` should start with a capital letter"),
                ));
            }
            _ => {}
        }
    }
}
