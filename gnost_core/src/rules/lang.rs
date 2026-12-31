//! What differs between languages for the rules that mean the same everywhere: the node names of the
//! grammar, a few small readers, the patterns and the language's own rule table.

use std::collections::HashSet;

use regex::Regex;
use tree_sitter::Node;

use super::context::{Check, Ctx, Hit};

pub trait Lang: Sync {
    fn functions(&self) -> &'static [&'static str];
    fn callbacks(&self) -> &'static [&'static str]; // function nodes that count nesting on their own
    fn nesting(&self) -> &'static [&'static str];
    fn decisions(&self) -> &'static [&'static str];
    fn short_circuit(&self) -> &'static [&'static str];
    fn comments(&self) -> &'static [&'static str];

    /// The name of a function, or a placeholder for an anonymous one.
    fn function_name(&self, ctx: &Ctx, node: Node) -> String;
    fn parameter_count(&self, node: Node) -> usize;
    /// For a call node, the text of what is called (`console.log`, `logger.error`); else None.
    fn call_target(&self, ctx: &Ctx, node: Node) -> Option<String>;
    /// The name bound by a catch clause, if it has one.
    fn catch_parameter(&self, ctx: &Ctx, clause: Node) -> Option<String>;

    /// A node that only sometimes adds a path (a `default` label does not).
    fn counts_as_decision(&self, _node: Node) -> bool {
        true
    }
    /// A nesting node that continues its parent on the same level (Go's `else if`).
    fn continues(&self, _parent: Node, _node: Node) -> bool {
        false
    }
    /// A call target that names a logger or reporter.
    fn logger_names(&self) -> &'static Regex;
    /// Lines that are never reported as too long.
    fn exempt_line(&self) -> &'static Regex;
    /// A comment line that looks like code.
    fn code_line(&self) -> &'static Regex;
    fn is_console(&self, target: &str) -> bool;
    /// Language-specific forms of an empty handler (JavaScript's `.catch(() => {})`).
    fn extra_empty_catch(&self, _ctx: &Ctx, _node: Node) -> Option<Hit> {
        None
    }
    /// The 0-based rows that a documentation comment may end above: such a comment can hold code.
    fn documented_rows(&self, _ctx: &Ctx) -> HashSet<usize> {
        HashSet::new()
    }
    /// A comment that explains the code it stands beside, so what looks like code in it is not a leftover.
    fn explains(&self, _ctx: &Ctx, _comment: Node) -> bool {
        false
    }
    /// A generated file gets no hits. The other languages leave those files out in Python, if at all.
    fn is_generated(&self, _ctx: &Ctx) -> bool {
        false
    }
    /// The rules of the language by id, in the order Python lists them.
    fn rules(&self) -> &'static [(&'static str, Check)];
}
