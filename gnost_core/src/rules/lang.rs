//! What differs between languages for the rules that mean the same everywhere: the node names of the
//! grammar, a few small readers, the patterns and the language's own rule table.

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
    /// The rules of the language by id, in the order Python lists them.
    fn rules(&self) -> &'static [(&'static str, Check)];
}
