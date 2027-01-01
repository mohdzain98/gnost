//! Calls and statements that surprise the caller: `defer` in a loop, `panic` in a library, a shell
//! command built from a value, and prints in place of a log.

use std::sync::LazyLock;

use regex::Regex;
use tree_sitter::Node;

use super::super::context::{operator_of, Ctx, Hit};
use super::super::shared::{self, named_children};
use super::is_command;
use super::names::{count_in, Names};
use crate::common::syntax::children;

static MUST: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"^[Mm]ust(?:[^\p{Ll}]|$)").unwrap());
static COMMAND_FLAG: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"^(?:-[a-z]*c|/[cC]|-(?i:command))$").unwrap());

const POSIX_SHELLS: [&str; 5] = ["sh", "bash", "zsh", "dash", "ksh"];
const WINDOWS_SHELLS: [&str; 5] = ["cmd", "cmd.exe", "powershell", "powershell.exe", "pwsh"];

/// The loops around a node inside its function, and whether a `break` there leaves the last of them.
#[derive(Clone, Copy, Default)]
struct Loops {
    depth: usize,
    breaks: bool, // false in a `switch` or `select`, which takes the `break` for itself
}

impl Loops {
    fn inside(self, ctx: &Ctx, node: Node) -> Loops {
        match node.kind() {
            "for_statement" => Loops {
                depth: self.depth + 1,
                breaks: true,
            },
            "expression_switch_statement" | "type_switch_statement" | "select_statement" => Loops {
                breaks: false,
                ..self
            },
            kind if ctx.lang.functions().contains(&kind) => Loops::default(),
            _ => self,
        }
    }
}

/// A statement after which no loop around it runs again: `return`, `panic`, or a plain `break` out of
/// the only loop. After a `break` out of an inner loop the outer one comes back.
fn ends_loops(ctx: &Ctx, statement: Node, loops: Loops) -> bool {
    match statement.kind() {
        "return_statement" => true,
        "break_statement" => {
            loops.breaks && loops.depth == 1 && named_children(statement).is_empty()
        }
        "expression_statement" => statement
            .named_child(0)
            .is_some_and(|call| calls_builtin(ctx, call, "panic")),
        _ => false,
    }
}

/// A `defer` in a loop: the calls pile up until the function returns. It is fine when a later statement
/// of the same block ends the loops, because it then runs once.
pub fn defer_in_loop(ctx: &Ctx, hits: &mut Vec<Hit>) {
    let root = ctx.nodes.first().map(|n| (*n, Loops::default()));
    let mut stack: Vec<(Node, Loops)> = root.into_iter().collect();
    while let Some((node, around)) = stack.pop() {
        let loops = around.inside(ctx, node);
        let inside = children(node);
        if loops.depth > 0 {
            let end = inside.iter().rposition(|s| ends_loops(ctx, *s, loops));
            let repeated = inside.iter().skip(end.unwrap_or(0));
            for statement in repeated.filter(|s| s.kind() == "defer_statement") {
                hits.push(Hit::new(
                    "ROB-DEFER-IN-LOOP",
                    ctx.line(*statement),
                    "`defer` in a loop runs only when the function returns".to_string(),
                ));
            }
        }
        stack.extend(inside.into_iter().rev().map(|c| (c, loops)));
    }
    hits.sort_by_key(|hit| hit.line);
}

/// True for a call of the builtin with this name.
fn calls_builtin(ctx: &Ctx, node: Node, name: &str) -> bool {
    node.kind() == "call_expression"
        && node
            .child_by_field_name("function")
            .is_some_and(|f| f.kind() == "identifier" && ctx.text(f) == name)
}

/// `panic("unreachable")` says that the code never runs.
fn is_unreachable(ctx: &Ctx, call: Node) -> bool {
    call.child_by_field_name("arguments")
        .and_then(|list| list.named_child(0))
        .is_some_and(|argument| {
            is_string(argument) && ctx.text(argument).to_lowercase().contains("unreachable")
        })
}

/// A declaration that can hold calls. A `var` can, as in `var run = func() { ... }`. Inside a function
/// it is a part of that function, so callers skip it there.
fn is_declaration(node: Node) -> bool {
    matches!(
        node.kind(),
        "function_declaration" | "method_declaration" | "var_spec"
    )
}

/// A declaration that may panic: `init`, `MustCompile`.
fn may_panic(ctx: &Ctx, declaration: Node) -> bool {
    ctx.field_text(declaration, "name").is_some_and(|name| {
        MUST.is_match(&name) || (name == "init" && declaration.kind() == "function_declaration")
    })
}

/// A call of `panic` outside the places where Go code is expected to do it.
pub fn library_panic(ctx: &Ctx, hits: &mut Vec<Hit>) {
    let calls: Vec<Node> = ctx
        .nodes
        .iter()
        .copied()
        .filter(|n| calls_builtin(ctx, *n, "panic") && !is_unreachable(ctx, *n))
        .collect();
    if calls.is_empty() || is_command(ctx) || Names::read(ctx).declares("panic", 0, usize::MAX) {
        return;
    }
    let recovers: Vec<usize> = ctx
        .nodes
        .iter()
        .filter(|n| calls_builtin(ctx, **n, "recover"))
        .map(|n| n.start_byte())
        .collect();
    let mut calls = calls.into_iter().peekable();
    let mut end = 0; // of the package-level declaration the walk is in
    let mut allowed = false;
    for &node in &ctx.nodes {
        if is_declaration(node) && node.start_byte() >= end {
            end = node.end_byte();
            allowed = may_panic(ctx, node) || count_in(&recovers, node.start_byte(), end) > 0;
        }
        if calls.next_if(|call| call.id() == node.id()).is_none() {
            continue;
        }
        if !allowed || node.start_byte() >= end {
            hits.push(Hit::new(
                "ROB-PANIC",
                ctx.line(node),
                "`panic` in library code stops the caller's program".to_string(),
            ));
        }
    }
}

fn is_string(node: Node) -> bool {
    matches!(
        node.kind(),
        "interpreted_string_literal" | "raw_string_literal"
    )
}

/// The content of a string literal, as it is written.
fn literal(ctx: &Ctx, node: Node) -> Option<String> {
    let text = is_string(node).then(|| ctx.text(node))?;
    Some(text.trim_matches(['"', '`']).to_string())
}

/// What the file calls `os/exec`: one name for each time it imports it.
fn exec_qualifiers(ctx: &Ctx) -> Vec<String> {
    ctx.nodes
        .iter()
        .filter(|n| {
            n.kind() == "import_spec"
                && n.child_by_field_name("path")
                    .and_then(|p| literal(ctx, p))
                    .is_some_and(|p| p == "os/exec")
        })
        .map(|spec| {
            let alias = ctx.field_text(*spec, "name");
            alias.map_or_else(|| "exec".to_string(), |a| a.into_owned())
        })
        .collect()
}

/// A value fixed in the source: literals, constants of the file, and their concatenation. A constant
/// does not count where the declaration (`from..to`) has a variable of its name.
fn is_constant(ctx: &Ctx, names: &Names, value: Node, from: usize, to: usize) -> bool {
    let mut stack = vec![value];
    while let Some(node) = stack.pop() {
        match node.kind() {
            "interpreted_string_literal" | "raw_string_literal" | "comment" => {}
            "parenthesized_expression" => stack.extend(named_children(node)),
            "binary_expression" if operator_of(node) == Some("+") => {
                stack.extend(named_children(node));
            }
            "identifier" => {
                let name = ctx.text(node);
                if !names.is_constant(&name) || names.declares(&name, from, to) {
                    return false;
                }
            }
            _ => return false,
        }
    }
    true
}

/// The arguments that a shell runs as its command, when the call starts a shell with a command flag.
/// A POSIX shell runs the first one and passes the others as `$0`, `$1`...; the Windows shells join all.
fn shell_command<'a>(ctx: &Ctx<'a>, call: Node<'a>, qualifiers: &[String]) -> Vec<Node<'a>> {
    let target = ctx.lang.call_target(ctx, call).unwrap_or_default();
    let skipped = match target.rsplit_once('.') {
        Some((package, _)) if !qualifiers.iter().any(|q| q == package) => return Vec::new(),
        Some((_, "Command")) => 0,
        Some((_, "CommandContext")) => 1,
        _ => return Vec::new(),
    };
    let mut arguments = call
        .child_by_field_name("arguments")
        .map(named_children)
        .unwrap_or_default()
        .into_iter()
        .filter(|a| a.kind() != "comment")
        .skip(skipped);
    let program = arguments.next().and_then(|p| literal(ctx, p));
    let program = program.unwrap_or_default().to_lowercase();
    let shell = program.rsplit(['/', '\\']).next().unwrap_or("");
    let run = if POSIX_SHELLS.contains(&shell) {
        1
    } else if WINDOWS_SHELLS.contains(&shell) {
        usize::MAX
    } else {
        return Vec::new();
    };
    arguments
        .skip_while(|a| !literal(ctx, *a).is_some_and(|flag| COMMAND_FLAG.is_match(&flag)))
        .skip(1)
        .take(run)
        .collect()
}

/// `exec.Command("sh", "-c", text)` runs whatever ends up in the text.
pub fn unsafe_exec(ctx: &Ctx, hits: &mut Vec<Hit>) {
    let qualifiers = exec_qualifiers(ctx);
    if qualifiers.is_empty() {
        return;
    }
    let names = Names::read(ctx);
    let mut declaration = (0, 0); // the package-level function or variable the walk is in
    for &node in &ctx.nodes {
        if is_declaration(node) && node.start_byte() >= declaration.1 {
            declaration = (node.start_byte(), node.end_byte());
        }
        let (from, to) = declaration;
        let built = shell_command(ctx, node, &qualifiers)
            .into_iter()
            .any(|argument| !is_constant(ctx, &names, argument, from, to));
        if built {
            hits.push(Hit::new(
                "ROB-UNSAFE-EXEC",
                ctx.line(node),
                "A shell command is built from a value that is not a literal".to_string(),
            ));
        }
    }
}

/// Prints, except in a command, whose output they are, and when the file has its own `print`.
pub fn print_logging(ctx: &Ctx, hits: &mut Vec<Hit>) {
    if is_command(ctx) {
        return;
    }
    let mut found = Vec::new();
    shared::print_logging(ctx, &mut found);
    if found.is_empty() {
        return;
    }
    let names = Names::read(ctx);
    for own in ["print", "println"] {
        if names.declares(own, 0, usize::MAX) {
            let message = format!("`{own}` is used for output");
            found.retain(|hit| hit.message != message);
        }
    }
    hits.append(&mut found);
}
