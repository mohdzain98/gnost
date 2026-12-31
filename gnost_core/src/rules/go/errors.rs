//! Error checks, `if err != nil { ... }`: an empty block, and a block after which the error is lost.

use std::collections::HashMap;
use std::sync::LazyLock;

use regex::Regex;
use tree_sitter::Node;

use super::super::context::{operator_of, Ctx, Hit};
use super::super::shared::{named_children, HANDLING_WORDS};
use super::declared_names;
use super::names::{count_in, Names};
use crate::common::syntax::children;

// `err`, `err2`, `errFoo`, `readErr`, `parseError`, but not `errs`, `terror` or `errand`.
static ERROR_NAME: LazyLock<Regex> = LazyLock::new(|| {
    Regex::new(r"^(?:err|error)(?:[\p{Lu}\d_]\w*)?$|(?:Err|Error|_err|_error)\d*$").unwrap()
});

// `panic`, `os.Exit`, `runtime.Goexit`, and `Fatal` of any logger, test or package (`log.Fatalf`).
static EXIT: LazyLock<Regex> = LazyLock::new(|| {
    Regex::new(r"^panic$|^runtime\.Goexit$|(?:^|\.)(?:Exit|[Ff]atal\w*)$").unwrap()
});

// After one of their branches the code goes on behind the whole statement.
const BRANCHING: [&str; 4] = [
    "if_statement",
    "expression_switch_statement",
    "type_switch_statement",
    "select_statement",
];
const MAX_CLIMB: usize = 500; // deeper code is not hand-written: it is taken as handled

/// The errors that the condition compares with nil (`err != nil`, alone or inside `&&` and `||`).
fn checked_errors(ctx: &Ctx, node: Node) -> Vec<String> {
    let mut found = Vec::new();
    let mut stack: Vec<Node> = node.child_by_field_name("condition").into_iter().collect();
    while let Some(current) = stack.pop() {
        match (current.kind(), operator_of(current)) {
            ("parenthesized_expression", _) => stack.extend(named_children(current)),
            ("binary_expression", Some("&&" | "||")) => stack.extend(named_children(current)),
            ("binary_expression", Some("!=")) => {
                let sides = ["left", "right"].map(|side| current.child_by_field_name(side));
                if let [Some(left), Some(right)] = sides {
                    let compared = match (left.kind(), right.kind()) {
                        (_, "nil") => left,
                        ("nil", _) => right,
                        _ => continue,
                    };
                    found.extend(error_text(ctx, compared));
                }
            }
            _ => {}
        }
    }
    found
}

/// The text of `err` or `s.err` when its last name looks like an error.
fn error_text(ctx: &Ctx, node: Node) -> Option<String> {
    let last = match node.kind() {
        "identifier" => node,
        "selector_expression" => node.child_by_field_name("field")?,
        _ => return None,
    };
    ERROR_NAME
        .is_match(&ctx.text(last))
        .then(|| ctx.text(node).into_owned())
}

/// The value that holds an error: `s.conn` for `s.conn.err`.
fn owner(error: &str) -> Option<&str> {
    error.rsplit_once('.').map(|(owner, _)| owner.trim())
}

/// An error check with nothing in its block; a comment there counts as a stated reason.
pub fn empty_check(ctx: &Ctx, node: Node) -> Option<Hit> {
    if node.kind() != "if_statement"
        || node.child_by_field_name("consequence")?.named_child_count() > 0
    {
        return None;
    }
    if checked_errors(ctx, node).is_empty() {
        return None;
    }
    Some(Hit::new(
        "ROB-EMPTY-CATCH",
        ctx.line(node),
        "The error check has an empty block".to_string(),
    ))
}

/// A node with the index of its parent and of the function it is in.
struct Placed<'a> {
    node: Node<'a>,
    parent: Option<usize>,
    function: Option<usize>,
}

/// One file prepared for the check: each question about a block is then a search, not a walk.
struct Flow<'a, 'c> {
    ctx: &'c Ctx<'a>,
    names: Names,
    placed: Vec<Placed<'a>>,
    words: Vec<usize>, // where a handling word is, outside comments
    exits: Vec<(Option<usize>, usize)>, // (function, position) of what leaves it or logs, sorted
    jumps: Vec<(usize, String)>, // each `goto` and its label, in source order
    labels: HashMap<(usize, String), usize>, // where the labels of a function are
}

impl<'a, 'c> Flow<'a, 'c> {
    fn read(ctx: &'c Ctx<'a>) -> Self {
        let mut flow = Flow {
            ctx,
            names: Names::read(ctx),
            placed: place(ctx),
            words: Vec::new(),
            exits: Vec::new(),
            jumps: Vec::new(),
            labels: HashMap::new(),
        };
        for placed in &flow.placed {
            let node = placed.node;
            let at = node.start_byte();
            if is_word(node) && HANDLING_WORDS.is_match(&ctx.text(node)) {
                flow.words.push(at);
            }
            let label = || {
                children(node)
                    .into_iter()
                    .find(|c| c.kind() == "label_name")
            };
            match (node.kind(), placed.function) {
                ("goto_statement", _) => {
                    let target = label().map(|l| (at, ctx.text(l).into_owned()));
                    flow.jumps.extend(target);
                }
                ("labeled_statement", Some(function)) => {
                    let name = label().map(|l| ((function, ctx.text(l).into_owned()), at));
                    flow.labels.extend(name);
                }
                _ => {}
            }
            if leaves(ctx, node) {
                flow.exits.push((placed.function, at));
            }
        }
        flow.words.sort_unstable();
        flow.exits.sort_unstable();
        flow
    }

    /// True when the block of the check leaves the function, reports, or mentions the error.
    fn block_handles(&self, placed: &Placed, body: Node, errors: &[String]) -> bool {
        let (from, to) = (body.start_byte(), body.end_byte());
        let key = |at: usize| (placed.function, at);
        let exits = self.exits.partition_point(|e| *e < key(from));
        count_in(&self.words, from, to) > 0
            || self.exits.get(exits).is_some_and(|e| *e < key(to))
            || errors.iter().any(|e| {
                self.names.count(e, from, to) > 0
                    || owner(e).is_some_and(|o| self.names.whole_reads(o, from, to) > 0)
            })
    }

    /// True when the condition looks at the error itself, as in `errors.Is(err, io.EOF)`.
    fn condition_inspects(&self, node: Node, errors: &[String]) -> bool {
        node.child_by_field_name("condition").is_some_and(|c| {
            errors.iter().any(|error| {
                let compared = errors.iter().filter(|e| *e == error).count();
                self.names.count(error, c.start_byte(), c.end_byte()) > compared
            })
        })
    }

    /// True when the error is read in the `else`, or after the `if` before it is written again.
    fn used_later(&self, index: usize, error: &str) -> bool {
        let node = self.placed[index].node;
        let read_in_else = node.child_by_field_name("alternative").and_then(|n| {
            self.names
                .first_is_read(error, n.start_byte(), n.end_byte())
        });
        if read_in_else == Some(true) {
            return true;
        }
        let own = node
            .child_by_field_name("initializer")
            .is_some_and(|i| self.names.declares(error, i.start_byte(), i.end_byte() + 1));
        !own && (self.outlives(index, error)
            || self.read_after(index, error)
            || self.carried_on(index, error)
            || self.read_at_label(index, error))
    }

    /// True when the error is a named result, or a variable of an outer function that reads it: a
    /// closure runs at another time, so there the order in the source says nothing.
    fn outlives(&self, index: usize, error: &str) -> bool {
        let check = self.placed[index].node.start_byte();
        let mut function = self.placed[index].function;
        for _ in 0..MAX_CLIMB {
            let Some(at) = function else {
                return false;
            };
            let inner = self.placed[at].node;
            if self.names_result(inner, error) {
                return true;
            }
            let (from, to) = (inner.start_byte(), inner.end_byte());
            if inner.kind() != "func_literal" || self.names.declares(error, from, check) {
                return false;
            }
            function = self.placed[at].function;
            if let Some(outer) = function.map(|f| self.placed[f].node) {
                let all = self
                    .names
                    .reads(error, outer.start_byte(), outer.end_byte());
                if all > self.names.reads(error, from, to) {
                    return true;
                }
            }
        }
        true
    }

    fn names_result(&self, function: Node, error: &str) -> bool {
        let result = function.child_by_field_name("result");
        result
            .filter(|r| r.kind() == "parameter_list")
            .is_some_and(|list| {
                children(list)
                    .into_iter()
                    .flat_map(declared_names)
                    .any(|name| self.ctx.text(name) == error)
            })
    }

    /// True when the value that holds the error (`p` of `p.Error`) is used as a whole after the check.
    fn carried_on(&self, index: usize, error: &str) -> bool {
        let placed = &self.placed[index];
        let end = placed.function.map(|f| self.placed[f].node.end_byte());
        owner(error).zip(end).is_some_and(|(owner, end)| {
            self.names.whole_reads(owner, placed.node.end_byte(), end) > 0
        })
    }

    /// True when the block jumps to a label and the error is read there first.
    fn read_at_label(&self, index: usize, error: &str) -> bool {
        let placed = &self.placed[index];
        let Some(function) = placed.function else {
            return false;
        };
        let end = self.placed[function].node.end_byte();
        let body = placed.node.child_by_field_name("consequence");
        let jump = body.and_then(|b| {
            let first = self.jumps.partition_point(|j| j.0 < b.start_byte());
            self.jumps.get(first).filter(|j| j.0 < b.end_byte())
        });
        jump.and_then(|(_, label)| self.labels.get(&(function, label.clone())))
            .and_then(|&at| self.names.first_is_read(error, at, end))
            == Some(true)
    }

    /// Follow the code after an `if` outwards to the end of its function. The other cases of a switch
    /// and the `else` of an outer `if` do not run after it, so they are stepped over.
    fn read_after(&self, index: usize, error: &str) -> bool {
        let mut from = self.placed[index].node.end_byte();
        let mut above = self.placed[index].parent;
        for _ in 0..MAX_CLIMB {
            let Some(at) = above else {
                return false;
            };
            let node = self.placed[at].node;
            above = self.placed[at].parent;
            let kind = node.kind();
            let function = self.ctx.lang.functions().contains(&kind);
            let in_if = above.is_some_and(|p| self.placed[p].node.kind() == "if_statement");
            if function || kind.ends_with("_case") || (kind == "block" && in_if) {
                if let Some(read) = self.names.first_is_read(error, from, node.end_byte()) {
                    return read;
                }
            }
            if function {
                return false;
            }
            if BRANCHING.contains(&kind) {
                from = node.end_byte();
            }
        }
        true
    }
}

/// Every node in source order with its parent and its function.
fn place<'a>(ctx: &Ctx<'a>) -> Vec<Placed<'a>> {
    let mut placed: Vec<Placed> = Vec::new();
    let root = ctx.nodes.first().copied();
    let mut stack: Vec<Placed> = root
        .map(|node| Placed {
            node,
            parent: None,
            function: None,
        })
        .into_iter()
        .collect();
    while let Some(current) = stack.pop() {
        let index = placed.len();
        let is_function = ctx.lang.functions().contains(&current.node.kind());
        let function = if is_function {
            Some(index)
        } else {
            current.function
        };
        let inside = children(current.node).into_iter().rev().map(|node| Placed {
            node,
            parent: Some(index),
            function,
        });
        stack.extend(inside);
        placed.push(current);
    }
    placed
}

/// A name or a piece of a string, where a handling word can be.
fn is_word(node: Node) -> bool {
    node.is_named() && node.kind() != "comment" && node.named_child_count() == 0
}

/// A statement or call that ends the function or the program, or logs.
fn leaves(ctx: &Ctx, node: Node) -> bool {
    node.kind() == "return_statement"
        || ctx.lang.call_target(ctx, node).is_some_and(|target| {
            EXIT.is_match(&target) || ctx.lang.logger_names().is_match(&target)
        })
}

/// An error check whose block does something else than handle the error, after which nobody reads it.
pub fn swallowed_error(ctx: &Ctx, hits: &mut Vec<Hit>) {
    let flow = Flow::read(ctx);
    for (index, placed) in flow.placed.iter().enumerate() {
        let node = placed.node;
        if node.kind() != "if_statement" {
            continue;
        }
        let Some(body) = node.child_by_field_name("consequence") else {
            continue;
        };
        if named_children(body).iter().all(|c| c.kind() == "comment") {
            continue; // ROB-EMPTY-CATCH decides about a block without statements
        }
        let errors = checked_errors(ctx, node);
        if errors.is_empty()
            || flow.block_handles(placed, body, &errors)
            || flow.condition_inspects(node, &errors)
            || errors.iter().any(|error| flow.used_later(index, error))
        {
            continue;
        }
        hits.push(Hit::new(
            "OBS-SWALLOWED-ERROR",
            ctx.line(node),
            "The error is checked but not returned, logged or used".to_string(),
        ));
    }
}
