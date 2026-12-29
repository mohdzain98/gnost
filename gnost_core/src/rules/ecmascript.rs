//! The JavaScript and TypeScript rules: the shared ones with this grammar's node names, plus the rules
//! that only exist here (loose equality, eval, unsafe HTML, `any`, `@ts-ignore`).

use std::sync::LazyLock;

use regex::Regex;
use tree_sitter::Node;

use super::context::{operator_of, Check, Ctx, Hit};
use super::lang::Lang;
use super::shared;
use crate::common::syntax::children;

pub struct EcmaScript;

static LOGGERS: LazyLock<Regex> = LazyLock::new(|| {
    Regex::new(
        r"(?i)^(console|logger|log|winston|pino|bunyan|Sentry|Rollbar|Bugsnag|captureException)\b",
    )
    .unwrap()
});
static EXEMPT: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"https?://|^\s*(import|export)\b.*from|require\(").unwrap());
static CODE: LazyLock<Regex> = LazyLock::new(|| {
    Regex::new(
        r"[;{}]\s*$|^\s*(const|let|var|function|if|else|for|while|return|import|export|await)\b|\)\s*\{?\s*$|=>",
    )
    .unwrap()
});
static SNAKE: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"^[a-z][a-z0-9]*(_[a-z0-9]+)+$").unwrap());
static TS_SUPPRESS: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"@ts-(ignore|nocheck)\b").unwrap());

const FUNCTIONS: [&str; 7] = [
    "function_declaration",
    "function_expression",
    "function",
    "arrow_function",
    "method_definition",
    "generator_function_declaration",
    "generator_function",
];
const HANDLERS: [&str; 3] = ["arrow_function", "function_expression", "function"];
const CONSOLE_METHODS: [&str; 4] = ["log", "debug", "info", "trace"];

const RULES: [(&str, Check); 17] = [
    ("ROB-EMPTY-CATCH", shared::empty_catch),
    ("ROB-LOOSE-EQUALITY", loose_equality),
    ("ROB-UNSAFE-EVAL", unsafe_eval),
    ("ROB-UNSAFE-HTML", unsafe_html),
    ("ROB-UNTYPED-ANY", untyped_any),
    ("ROB-TS-SUPPRESS", ts_suppress),
    ("MNT-COMPLEXITY", shared::complexity),
    ("MNT-LONG-FUNCTION", shared::long_function),
    ("MNT-LONG-FILE", shared::long_file),
    ("MNT-DEEP-NESTING", shared::deep_nesting),
    ("MNT-MANY-PARAMS", shared::many_parameters),
    ("OBS-SWALLOWED-ERROR", shared::swallowed_error),
    ("OBS-PRINT-LOGGING", shared::print_logging),
    ("RDB-NAMING", naming),
    ("RDB-LONG-LINE", shared::long_line),
    ("RDB-COMMENTED-CODE", shared::commented_code),
    ("RDB-TODO", shared::todo_comment),
];

impl Lang for EcmaScript {
    fn functions(&self) -> &'static [&'static str] {
        &FUNCTIONS
    }
    fn callbacks(&self) -> &'static [&'static str] {
        &["arrow_function", "function_expression", "function"]
    }
    fn nesting(&self) -> &'static [&'static str] {
        &[
            "if_statement",
            "for_statement",
            "for_in_statement",
            "while_statement",
            "do_statement",
            "try_statement",
            "switch_statement",
        ]
    }
    fn decisions(&self) -> &'static [&'static str] {
        &[
            "if_statement",
            "for_statement",
            "for_in_statement",
            "while_statement",
            "do_statement",
            "switch_case",
            "catch_clause",
            "ternary_expression",
        ]
    }
    fn short_circuit(&self) -> &'static [&'static str] {
        &["&&", "||", "??"]
    }
    fn comments(&self) -> &'static [&'static str] {
        &["comment"]
    }

    /// From the declaration, or the variable, property or assignment the function is given to.
    fn function_name(&self, ctx: &Ctx, node: Node) -> String {
        if let Some(name) = ctx.field_text(node, "name") {
            return name.into_owned();
        }
        let target = node.parent().and_then(|parent| match parent.kind() {
            "variable_declarator" => parent.child_by_field_name("name"),
            "pair" => parent.child_by_field_name("key"),
            "assignment_expression" => parent.child_by_field_name("left"),
            _ => None,
        });
        target.map_or_else(|| "<anonymous>".to_string(), |t| ctx.text(t).into_owned())
    }

    /// Declared parameters (a TypeScript `this` parameter is not counted).
    fn parameter_count(&self, node: Node) -> usize {
        let Some(params) = node.child_by_field_name("parameters") else {
            return usize::from(node.child_by_field_name("parameter").is_some());
        };
        let mut cursor = params.walk();
        params
            .named_children(&mut cursor)
            .filter(|child| {
                if child.kind() == "comment" {
                    return false;
                }
                let is_this = matches!(child.kind(), "required_parameter" | "optional_parameter")
                    && children(*child).first().is_some_and(|f| f.kind() == "this");
                !is_this
            })
            .count()
    }

    fn call_target(&self, ctx: &Ctx, node: Node) -> Option<String> {
        if node.kind() != "call_expression" {
            return None;
        }
        ctx.field_text(node, "function").map(|t| t.into_owned())
    }

    /// The identifier in `catch (err)`; None for `catch {` and destructuring.
    fn catch_parameter(&self, ctx: &Ctx, clause: Node) -> Option<String> {
        let parameter = clause.child_by_field_name("parameter")?;
        (parameter.kind() == "identifier").then(|| ctx.text(parameter).into_owned())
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
        let (head, method) = target.split_once('.').unwrap_or((target, ""));
        head == "console" && CONSOLE_METHODS.contains(&method)
    }

    /// An empty `.catch(() => {})` handler.
    fn extra_empty_catch(&self, ctx: &Ctx, node: Node) -> Option<Hit> {
        if node.kind() != "call_expression" {
            return None;
        }
        let function = node.child_by_field_name("function")?;
        let arguments = node.child_by_field_name("arguments")?;
        if function.kind() != "member_expression" {
            return None;
        }
        let property = function.child_by_field_name("property")?;
        if ctx.text(property) != "catch" {
            return None;
        }
        let mut cursor = arguments.walk();
        let handler = arguments.named_children(&mut cursor).next()?;
        if !HANDLERS.contains(&handler.kind()) {
            return None;
        }
        let body = handler.child_by_field_name("body")?;
        (body.kind() == "statement_block" && body.named_child_count() == 0).then(|| {
            Hit::new(
                "ROB-EMPTY-CATCH",
                ctx.line(node),
                "The `.catch()` handler is empty".to_string(),
            )
        })
    }

    fn rules(&self) -> &'static [(&'static str, Check)] {
        &RULES
    }
}

/// `==` and `!=` convert types silently; `x == null` is the accepted way to test both nulls.
fn loose_equality(ctx: &Ctx, hits: &mut Vec<Hit>) {
    for &node in &ctx.nodes {
        if node.kind() != "binary_expression" {
            continue;
        }
        let Some(op) = operator_of(node).filter(|op| matches!(*op, "==" | "!=")) else {
            continue;
        };
        let nullish = ["left", "right"].iter().any(|side| {
            node.child_by_field_name(side)
                .is_some_and(|s| matches!(s.kind(), "null" | "undefined"))
        });
        if !nullish {
            hits.push(Hit::new(
                "ROB-LOOSE-EQUALITY",
                ctx.line(node),
                format!("`{op}` compares with type conversion"),
            ));
        }
    }
}

/// `eval` and `new Function` run text as code.
fn unsafe_eval(ctx: &Ctx, hits: &mut Vec<Hit>) {
    for &node in &ctx.nodes {
        if node.kind() == "call_expression" {
            let function = node.child_by_field_name("function");
            if function.is_some_and(|f| f.kind() == "identifier" && ctx.text(f) == "eval") {
                hits.push(Hit::new(
                    "ROB-UNSAFE-EVAL",
                    ctx.line(node),
                    "`eval()` runs a string as code".to_string(),
                ));
            }
        } else if node.kind() == "new_expression" {
            let constructor = node.child_by_field_name("constructor");
            if constructor.is_some_and(|c| ctx.text(c) == "Function") {
                hits.push(Hit::new(
                    "ROB-UNSAFE-EVAL",
                    ctx.line(node),
                    "`new Function()` builds code from a string".to_string(),
                ));
            }
        }
    }
}

/// A string or template without a `${}` substitution.
fn literal(node: Option<Node>) -> bool {
    node.is_some_and(|n| {
        matches!(n.kind(), "string" | "template_string")
            && children(n)
                .iter()
                .all(|c| c.kind() != "template_substitution")
    })
}

/// In `dangerouslySetInnerHTML={{ __html: ... }}`, whether the first `__html` value is a literal.
fn literal_html(ctx: &Ctx, node: Node) -> bool {
    let mut stack = children(node);
    while let Some(current) = stack.pop() {
        if current.kind() == "pair" {
            let key = current.child_by_field_name("key");
            if key.is_some_and(|k| ctx.text(k) == "__html") {
                return literal(current.child_by_field_name("value"));
            }
        }
        stack.extend(children(current));
    }
    false
}

/// Writing a non-literal value into innerHTML or dangerouslySetInnerHTML allows script injection.
fn unsafe_html(ctx: &Ctx, hits: &mut Vec<Hit>) {
    for &node in &ctx.nodes {
        if node.kind() == "assignment_expression" {
            let left = node.child_by_field_name("left");
            let property = left
                .filter(|l| l.kind() == "member_expression")
                .and_then(|l| l.child_by_field_name("property"));
            let Some(property) = property else { continue };
            let name = ctx.text(property);
            if matches!(name.as_ref(), "innerHTML" | "outerHTML")
                && !literal(node.child_by_field_name("right"))
            {
                hits.push(Hit::new(
                    "ROB-UNSAFE-HTML",
                    ctx.line(node),
                    format!("`{name}` is set from a value that is not a literal"),
                ));
            }
        } else if node.kind() == "jsx_attribute" {
            let first = children(node).first().map(|f| ctx.text(*f));
            if first.as_deref() == Some("dangerouslySetInnerHTML") && !literal_html(ctx, node) {
                hits.push(Hit::new(
                    "ROB-UNSAFE-HTML",
                    ctx.line(node),
                    "`dangerouslySetInnerHTML` is set from a value that is not a literal"
                        .to_string(),
                ));
            }
        }
    }
}

/// An explicit `any` switches off type checking for that value.
fn untyped_any(ctx: &Ctx, hits: &mut Vec<Hit>) {
    if ctx.path.ends_with(".d.ts") {
        return;
    }
    for &node in &ctx.nodes {
        if node.kind() == "predefined_type" && ctx.text(node) == "any" {
            hits.push(Hit::new(
                "ROB-UNTYPED-ANY",
                ctx.line(node),
                "A value is typed as `any`".to_string(),
            ));
        }
    }
}

/// `@ts-ignore` and `@ts-nocheck` hide type errors instead of fixing them.
fn ts_suppress(ctx: &Ctx, hits: &mut Vec<Hit>) {
    for &node in &ctx.nodes {
        if node.kind() != "comment" {
            continue;
        }
        let text = ctx.text(node);
        if let Some(found) = TS_SUPPRESS.captures(&text) {
            hits.push(Hit::new(
                "ROB-TS-SUPPRESS",
                ctx.line(node),
                format!("`@ts-{}` hides type errors", &found[1]),
            ));
        }
    }
}

/// camelCase for functions and variables, PascalCase for classes.
fn naming(ctx: &Ctx, hits: &mut Vec<Hit>) {
    for &node in &ctx.nodes {
        let line = || ctx.line(node);
        match node.kind() {
            "function_declaration" | "generator_function_declaration" => {
                if let Some(name) = ctx.field_text(node, "name").filter(|n| SNAKE.is_match(n)) {
                    hits.push(Hit::new(
                        "RDB-NAMING",
                        line(),
                        format!("Function `{name}` is in snake_case"),
                    ));
                }
            }
            "variable_declarator" => {
                let name = node
                    .child_by_field_name("name")
                    .filter(|n| n.kind() == "identifier");
                if let Some(name) = name.map(|n| ctx.text(n)).filter(|n| SNAKE.is_match(n)) {
                    hits.push(Hit::new(
                        "RDB-NAMING",
                        line(),
                        format!("`{name}` is in snake_case"),
                    ));
                }
            }
            "class_declaration" => {
                let name = ctx.field_text(node, "name").unwrap_or_default();
                let first = name.chars().next();
                if first.is_some_and(char::is_lowercase) && !name.starts_with('_') {
                    hits.push(Hit::new(
                        "RDB-NAMING",
                        line(),
                        format!("Class `{name}` should start with a capital letter"),
                    ));
                }
            }
            _ => {}
        }
    }
}
