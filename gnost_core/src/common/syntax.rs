//! A tree-sitter tree with the source it was parsed from, and a walk that cannot overflow the stack.

use tree_sitter::{Language, Node, Parser, Tree};

/// A parsed file: the grammar's tree and the bytes node text is read from.
pub struct Syntax<'s> {
    pub source: &'s str,
    tree: Tree,
}

impl<'s> Syntax<'s> {
    /// Parse with a grammar; None when the parser gives up.
    pub fn parse(parser: &mut Parser, language: &Language, source: &'s str) -> Option<Self> {
        parser.set_language(language).ok()?;
        let tree = parser.parse(source, None)?;
        Some(Syntax { source, tree })
    }

    pub fn root(&self) -> Node<'_> {
        self.tree.root_node()
    }

    pub fn text(&self, node: Node) -> &'s str {
        &self.source[node.start_byte()..node.end_byte()]
    }

    /// Every node, parents before children, in source order.
    pub fn walk(&self) -> Vec<Node<'_>> {
        let mut found = Vec::new();
        let mut stack = vec![self.root()];
        while let Some(node) = stack.pop() {
            found.push(node);
            let mut cursor = node.walk();
            let children: Vec<Node> = node.children(&mut cursor).collect();
            stack.extend(children.into_iter().rev());
        }
        found
    }
}

/// The children of a node, anonymous ones included.
pub fn children(node: Node) -> Vec<Node> {
    let mut cursor = node.walk();
    node.children(&mut cursor).collect()
}
