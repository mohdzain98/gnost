//! The rules that mean the same thing in every language, written once against a `Lang`.
//!
//! Complexity, length, nesting, empty and swallowed catch blocks, long lines, commented-out code and
//! TODO comments. Each function reads the file and appends hits; ids, messages and severities match
//! `gnost/analysis/rules/` in Python, which keeps the rule definitions.

use std::sync::LazyLock;

use regex::Regex;
use tree_sitter::Node;

use super::context::{operator_of, Ctx, Hit};
use crate::common::text::{py_strip, split_lines};

/// Words that say an error is handled, when they are in the block that handles it.
pub static HANDLING_WORDS: LazyLock<Regex> = LazyLock::new(|| {
    Regex::new(r"(?i)error|fail|toast|notify|alert|report|capture|warn|log").unwrap()
});
static TODO: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"\b(TODO|FIXME|XXX|HACK)\b").unwrap());

const MIN_CODE_LINES: usize = 2;

fn severity_of(count: usize, limit: usize) -> &'static str {
    if count > 2 * limit {
        "medium"
    } else {
        "low"
    }
}

/// Branches, loops, cases, catches, ternaries and short-circuits in the function's own body.
fn decision_points(ctx: &Ctx, function: Node) -> usize {
    let lang = ctx.lang;
    ctx.own_nodes(function)
        .into_iter()
        .filter(|node| {
            let kind = node.kind();
            if lang.decisions().contains(&kind) && lang.counts_as_decision(*node) {
                return true;
            }
            kind == "binary_expression"
                && operator_of(*node).is_some_and(|op| lang.short_circuit().contains(&op))
        })
        .count()
}

/// The deepest chain of nested control statements in the function's own body.
fn max_nesting(ctx: &Ctx, function: Node) -> usize {
    let lang = ctx.lang;
    let mut deepest = 0;
    let mut stack: Vec<(Node, usize, bool)> = crate::common::syntax::children(function)
        .into_iter()
        .map(|c| (c, 0, false))
        .collect();
    while let Some((node, mut level, continues)) = stack.pop() {
        if lang.nesting().contains(&node.kind()) && !continues {
            level += 1;
            deepest = deepest.max(level);
        }
        if lang.callbacks().contains(&node.kind()) {
            continue; // a callback starts its own count
        }
        stack.extend(
            crate::common::syntax::children(node)
                .into_iter()
                .map(|c| (c, level, lang.continues(node, c))),
        );
    }
    deepest
}

pub fn complexity(ctx: &Ctx, hits: &mut Vec<Hit>) {
    let limit = ctx.limits.max_complexity;
    for node in ctx.functions() {
        let score = 1 + decision_points(ctx, node);
        if score > limit {
            let name = ctx.lang.function_name(ctx, node);
            let severity = if score > 2 * limit {
                "high"
            } else if score > limit + limit / 2 {
                "medium"
            } else {
                "low"
            };
            let message =
                format!("`{name}` has a cyclomatic complexity of {score} (limit {limit})");
            hits.push(
                Hit::new("MNT-COMPLEXITY", ctx.line(node), message)
                    .function(name)
                    .severity(severity),
            );
        }
    }
}

pub fn long_function(ctx: &Ctx, hits: &mut Vec<Hit>) {
    let limit = ctx.limits.max_function_lines;
    for node in ctx.functions() {
        let lines = node.end_position().row - node.start_position().row + 1;
        if lines > limit {
            let name = ctx.lang.function_name(ctx, node);
            let message = format!("`{name}` is {lines} lines long (limit {limit})");
            hits.push(
                Hit::new("MNT-LONG-FUNCTION", ctx.line(node), message)
                    .function(name)
                    .severity(severity_of(lines, limit)),
            );
        }
    }
}

pub fn long_file(ctx: &Ctx, hits: &mut Vec<Hit>) {
    let limit = ctx.limits.max_file_lines;
    let total = ctx.lines().len();
    if total > limit {
        let message = format!("The file has {total} lines (limit {limit})");
        hits.push(Hit::new("MNT-LONG-FILE", 1, message).severity(severity_of(total, limit)));
    }
}

pub fn deep_nesting(ctx: &Ctx, hits: &mut Vec<Hit>) {
    let limit = ctx.limits.max_nesting;
    for node in ctx.functions() {
        let depth = max_nesting(ctx, node);
        if depth > limit {
            let name = ctx.lang.function_name(ctx, node);
            let message = format!("`{name}` nests blocks {depth} levels deep (limit {limit})");
            hits.push(Hit::new("MNT-DEEP-NESTING", ctx.line(node), message).function(name));
        }
    }
}

pub fn many_parameters(ctx: &Ctx, hits: &mut Vec<Hit>) {
    let limit = ctx.limits.max_parameters;
    for node in ctx.functions() {
        let count = ctx.lang.parameter_count(node);
        if count > limit {
            let name = ctx.lang.function_name(ctx, node);
            let message = format!("`{name}` takes {count} parameters (limit {limit})");
            hits.push(Hit::new("MNT-MANY-PARAMS", ctx.line(node), message).function(name));
        }
    }
}

pub fn empty_catch(ctx: &Ctx, hits: &mut Vec<Hit>) {
    for &node in &ctx.nodes {
        if node.kind() == "catch_clause" {
            // a comment inside the block counts as a stated reason
            let empty = node
                .child_by_field_name("body")
                .is_some_and(|body| body.named_child_count() == 0);
            if empty {
                hits.push(Hit::new(
                    "ROB-EMPTY-CATCH",
                    ctx.line(node),
                    "The catch block is empty".to_string(),
                ));
            }
        } else if let Some(hit) = ctx.lang.extra_empty_catch(ctx, node) {
            hits.push(hit);
        }
    }
}

pub fn named_children(node: Node) -> Vec<Node> {
    let mut cursor = node.walk();
    node.named_children(&mut cursor).collect()
}

/// A catch block that mentions a reporting word, throws, calls a logger or uses the error.
fn handled(ctx: &Ctx, clause: Node, body: Node) -> bool {
    let lang = ctx.lang;
    let name = lang.catch_parameter(ctx, clause);
    let statements: Vec<String> = named_children(body)
        .into_iter()
        .filter(|c| !lang.comments().contains(&c.kind()))
        .map(|c| ctx.text(c).into_owned())
        .collect();
    if HANDLING_WORDS.is_match(&statements.join(" ")) {
        return true;
    }
    for node in ctx.own_nodes(body) {
        if node.kind() == "throw_statement" {
            return true;
        }
        if lang
            .call_target(ctx, node)
            .is_some_and(|t| lang.logger_names().is_match(&t))
        {
            return true;
        }
        if let Some(name) = &name {
            if node.kind() == "identifier" && ctx.text(node) == name.as_str() {
                return true; // the error is passed on or inspected
            }
        }
    }
    false
}

pub fn swallowed_error(ctx: &Ctx, hits: &mut Vec<Hit>) {
    for &node in &ctx.nodes {
        if node.kind() != "catch_clause" {
            continue;
        }
        let Some(body) = node.child_by_field_name("body") else {
            continue;
        };
        if !named_children(body)
            .iter()
            .any(|c| !ctx.lang.comments().contains(&c.kind()))
        {
            continue; // empty (or comment-only) blocks are covered by ROB-EMPTY-CATCH
        }
        if !handled(ctx, node, body) {
            hits.push(Hit::new(
                "OBS-SWALLOWED-ERROR",
                ctx.line(node),
                "The error is caught but not logged, rethrown or used".to_string(),
            ));
        }
    }
}

pub fn print_logging(ctx: &Ctx, hits: &mut Vec<Hit>) {
    for &node in &ctx.nodes {
        if let Some(target) = ctx.lang.call_target(ctx, node) {
            if ctx.lang.is_console(&target) {
                hits.push(Hit::new(
                    "OBS-PRINT-LOGGING",
                    ctx.line(node),
                    format!("`{target}` is used for output"),
                ));
            }
        }
    }
}

pub fn long_line(ctx: &Ctx, hits: &mut Vec<Hit>) {
    let limit = ctx.limits.max_line_length;
    for (index, line) in ctx.lines().into_iter().enumerate() {
        let length = line.chars().count();
        if length > limit && !ctx.lang.exempt_line().is_match(line) {
            hits.push(Hit::new(
                "RDB-LONG-LINE",
                index + 1,
                format!("The line is {length} characters (limit {limit})"),
            ));
        }
    }
}

/// Comments in source order, with consecutive `//` lines joined into one group.
fn comment_groups<'a>(ctx: &Ctx<'a>) -> Vec<Vec<Node<'a>>> {
    let mut groups: Vec<Vec<Node>> = Vec::new();
    for &node in &ctx.nodes {
        if !ctx.lang.comments().contains(&node.kind()) || ctx.lang.explains(ctx, node) {
            continue;
        }
        let joins = groups
            .last()
            .and_then(|g| g.last())
            .is_some_and(|previous| {
                ctx.text(*previous).starts_with("//")
                    && ctx.text(node).starts_with("//")
                    && node.start_position().row == previous.end_position().row + 1
            });
        if joins {
            groups.last_mut().unwrap().push(node);
        } else {
            groups.push(vec![node]);
        }
    }
    groups
}

pub fn commented_code(ctx: &Ctx, hits: &mut Vec<Hit>) {
    let code = ctx.lang.code_line();
    let documented = ctx.lang.documented_rows(ctx);
    for group in comment_groups(ctx) {
        if ctx.text(group[0]).starts_with("/**") {
            continue; // documentation comments are full of `{@code ...}` and `;`
        }
        if group
            .last()
            .is_some_and(|last| documented.contains(&(last.end_position().row + 1)))
        {
            continue;
        }
        let text = group
            .iter()
            .map(|n| ctx.text(*n))
            .collect::<Vec<_>>()
            .join("\n");
        let lines: Vec<&str> = split_lines(&text)
            .into_iter()
            .map(|l| py_strip(py_strip(l).trim_start_matches(['/', '*'])))
            .filter(|l| !l.is_empty())
            .collect();
        let found = lines.iter().filter(|l| code.is_match(l)).count();
        if found >= MIN_CODE_LINES && found * 2 >= lines.len() {
            hits.push(Hit::new(
                "RDB-COMMENTED-CODE",
                ctx.line(group[0]),
                "A comment contains code".to_string(),
            ));
        }
    }
}

pub fn todo_comment(ctx: &Ctx, hits: &mut Vec<Hit>) {
    for &node in &ctx.nodes {
        if !ctx.lang.comments().contains(&node.kind()) {
            continue;
        }
        let text = ctx.text(node);
        let found = TODO.captures_iter(&text).find(|c| {
            let start = c.get(0).unwrap().start();
            !text[..start].ends_with('-') // `(?<![\w-])`: `\b` covers the word part
        });
        if let Some(found) = found {
            hits.push(Hit::new(
                "RDB-TODO",
                ctx.line(node),
                format!("A `{}` comment is left in the code", &found[1]),
            ));
        }
    }
}
