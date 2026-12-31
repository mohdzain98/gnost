//! One file as the rules see it: its bytes, its tree, the numbered limits, and what a rule reports.

use std::borrow::Cow;
use std::cell::OnceCell;
use std::collections::HashMap;

use tree_sitter::Node;

use super::lang::Lang;
use crate::common::syntax::children;
use crate::common::text::split_lines;

/// The thresholds of `RuleSettings` (Python holds the defaults and sends them with every call).
pub struct Limits {
    pub max_complexity: usize,
    pub max_function_lines: usize,
    pub max_file_lines: usize,
    pub max_nesting: usize,
    pub max_parameters: usize,
    pub max_class_methods: usize,
    pub max_line_length: usize,
}

/// One place where a rule found something, as plain values.
pub struct Hit {
    pub rule: &'static str,
    pub line: usize,
    pub message: String,
    pub function: Option<String>,
    pub severity: Option<&'static str>, // overrides the rule's own severity
}

impl Hit {
    pub fn new(rule: &'static str, line: usize, message: String) -> Hit {
        Hit {
            rule,
            line,
            message,
            function: None,
            severity: None,
        }
    }

    pub fn function(mut self, name: String) -> Hit {
        self.function = Some(name);
        self
    }

    pub fn severity(mut self, severity: &'static str) -> Hit {
        self.severity = Some(severity);
        self
    }
}

/// A rule: reads the file and appends its hits.
pub type Check = fn(&Ctx, &mut Vec<Hit>);

/// Everything a rule may look at for one file.
pub struct Ctx<'a> {
    pub path: &'a str,
    pub lang: &'a dyn Lang,
    pub limits: &'a Limits,
    pub nodes: Vec<Node<'a>>, // parents before children, in source order
    bytes: &'a [u8],
    decoded: Cow<'a, str>,
    parents: OnceCell<HashMap<usize, usize>>, // node id to the index of its parent, filled when asked
}

impl<'a> Ctx<'a> {
    pub fn new(
        path: &'a str,
        lang: &'a dyn Lang,
        limits: &'a Limits,
        bytes: &'a [u8],
        root: Node<'a>,
    ) -> Ctx<'a> {
        Ctx {
            path,
            lang,
            limits,
            nodes: walk(root),
            bytes,
            decoded: String::from_utf8_lossy(bytes),
            parents: OnceCell::new(),
        }
    }

    /// The source text of a node (bad bytes become U+FFFD, as Python decodes them).
    pub fn text(&self, node: Node) -> Cow<'a, str> {
        String::from_utf8_lossy(&self.bytes[node.start_byte()..node.end_byte()])
    }

    /// The text between two byte offsets.
    pub fn slice(&self, start: usize, end: usize) -> Cow<'a, str> {
        String::from_utf8_lossy(&self.bytes[start..end])
    }

    /// The parent of a node. `Node::parent` walks down from the root, which is slow in deep code.
    pub fn parent(&self, node: Node) -> Option<Node<'a>> {
        let parents = self.parents.get_or_init(|| {
            let nodes = self.nodes.iter().enumerate();
            nodes
                .flat_map(|(at, parent)| children(*parent).into_iter().map(move |c| (c.id(), at)))
                .collect()
        });
        parents
            .get(&node.id())
            .and_then(|&at| self.nodes.get(at))
            .copied()
    }

    /// True when something else than space stands before the node on its line.
    pub fn follows_code(&self, node: Node) -> bool {
        self.bytes[..node.start_byte()]
            .iter()
            .rev()
            .take_while(|byte| **byte != b'\n')
            .any(|byte| !byte.is_ascii_whitespace())
    }

    pub fn field_text(&self, node: Node, field: &str) -> Option<Cow<'a, str>> {
        node.child_by_field_name(field).map(|n| self.text(n))
    }

    /// The 1-based line a node starts on.
    pub fn line(&self, node: Node) -> usize {
        node.start_position().row + 1
    }

    /// The whole source, decoded as `text` decodes a node.
    pub fn source(&self) -> &str {
        &self.decoded
    }

    /// The source split like Python's `splitlines`.
    pub fn lines(&self) -> Vec<&str> {
        split_lines(&self.decoded)
    }

    /// Every function, method and lambda of the language.
    pub fn functions(&self) -> impl Iterator<Item = Node<'a>> + '_ {
        let kinds = self.lang.functions();
        self.nodes
            .iter()
            .copied()
            .filter(move |n| kinds.contains(&n.kind()))
    }

    /// The nodes of a function's own body: a nested function is listed but not entered.
    pub fn own_nodes(&self, node: Node<'a>) -> Vec<Node<'a>> {
        let functions = self.lang.functions();
        let mut found = Vec::new();
        let mut stack: Vec<Node> = children(node).into_iter().rev().collect();
        while let Some(current) = stack.pop() {
            found.push(current);
            if functions.contains(&current.kind()) {
                continue;
            }
            stack.extend(children(current).into_iter().rev());
        }
        found
    }
}

/// Every node, parents before children, in source order, without recursion.
fn walk(root: Node) -> Vec<Node> {
    let mut found = Vec::new();
    let mut stack = vec![root];
    while let Some(node) = stack.pop() {
        found.push(node);
        stack.extend(children(node).into_iter().rev());
    }
    found
}

/// The operator token of a binary expression.
pub fn operator_of(node: Node) -> Option<&'static str> {
    node.child_by_field_name("operator").map(|o| o.kind())
}
