//! The names in a Go file: what it declares at package level, what it uses through a qualifier
//! (`http.Get`) and what it uses without one. One walk of each top-level declaration.

use std::collections::{BTreeMap, BTreeSet};

use tree_sitter::Node;

use super::scopes::Scopes;
use crate::common::syntax::{children, Syntax};

const BLANK: &str = "_";
// Nodes whose `:=`, `var`, `const` and `type` are visible up to their end.
const SCOPES: [&str; 9] = [
    "block",
    "if_statement",
    "for_statement",
    "expression_switch_statement",
    "type_switch_statement",
    "expression_case",
    "default_case",
    "type_case",
    "communication_case",
];

/// The names of a file; none is the blank identifier.
#[derive(Default)]
pub struct Names<'s> {
    pub declares: BTreeSet<&'s str>, // package level, without methods
    pub qualified: BTreeMap<&'s str, BTreeSet<&'s str>>, // `x.Name` by `x`, when `x` is not a local
    pub free: BTreeSet<&'s str>,     // used without a qualifier where they are not a local
}

/// A node still to visit, with what the walk knows about the place it is in.
#[derive(Clone, Copy)]
struct Place<'t> {
    node: Node<'t>,
    scope_end: Option<usize>,     // None at package level
    body: Option<(usize, usize)>, // where the parameters of the nearest function are visible
    generic: (usize, usize), // where the type parameters of the nearest function or type are visible
}

/// Reads one top-level declaration.
struct Reader<'a, 's> {
    syntax: &'a Syntax<'s>,
    end: usize, // of the declaration
    declares: BTreeSet<&'s str>,
    scopes: Scopes<'s>,
    qualified: Vec<(Node<'a>, Node<'a>)>, // qualifier and name
    used: Vec<Node<'a>>,
    sites: BTreeSet<usize>, // the bytes where locals are bound: those are not uses
}

/// The names of all top-level nodes together.
pub fn read<'s>(syntax: &Syntax<'s>, items: &[Node]) -> Names<'s> {
    let mut names = Names::default();
    for item in items {
        let mut reader = Reader {
            syntax,
            end: item.end_byte(),
            declares: BTreeSet::new(),
            scopes: Scopes::default(),
            qualified: Vec::new(),
            used: Vec::new(),
            sites: BTreeSet::new(),
        };
        reader.walk(*item);
        reader.finish(&mut names);
    }
    names.declares.remove(BLANK);
    names.free.remove(BLANK);
    names
}

/// The direct children with this field name that are plain names, not commas or expressions.
fn named<'t>(node: Node<'t>, field: &str) -> Vec<Node<'t>> {
    let mut cursor = node.walk();
    node.children_by_field_name(field, &mut cursor)
        .filter(|c| matches!(c.kind(), "identifier" | "type_identifier"))
        .collect()
}

/// The names on the left of a `:=`; none when the statement assigns with `=`.
fn bound_left<'t>(node: Node<'t>, field: &str) -> Vec<Node<'t>> {
    let defines = children(node).iter().any(|c| c.kind() == ":=");
    match node.child_by_field_name(field) {
        Some(list) if defines => children(list)
            .into_iter()
            .filter(|c| c.kind() == "identifier")
            .collect(),
        _ => Vec::new(),
    }
}

impl<'a, 's> Reader<'a, 's> {
    fn walk(&mut self, item: Node<'a>) {
        let mut stack = vec![Place {
            node: item,
            scope_end: None,
            body: None,
            generic: (item.start_byte(), item.end_byte()),
        }];
        while let Some(place) = stack.pop() {
            let skipped = self.visit(place);
            let inside = Self::enter(place);
            stack.extend(
                children(place.node)
                    .into_iter()
                    .filter(|c| Some(c.id()) != skipped)
                    .map(|node| Place { node, ..inside }),
            );
        }
    }

    /// What the children of a node are in.
    fn enter(place: Place<'a>) -> Place<'a> {
        let node = place.node;
        let mut inside = place;
        match node.kind() {
            "type_spec" => inside.generic = (node.start_byte(), node.end_byte()),
            "function_declaration" | "method_declaration" | "func_literal" => {
                let body = node.child_by_field_name("body");
                inside.body = body.map(|b| (b.start_byte(), b.end_byte()));
            }
            "function_type" | "method_elem" => inside.body = None,
            kind if SCOPES.contains(&kind) => inside.scope_end = Some(node.end_byte()),
            _ => {}
        }
        inside
    }

    /// Record what a node binds or uses; the id of a child that must not be visited, if any.
    fn visit(&mut self, place: Place<'a>) -> Option<usize> {
        let node = place.node;
        let scope_end = place.scope_end.unwrap_or(self.end);
        match node.kind() {
            "identifier" | "type_identifier" => self.used.push(node),
            "function_declaration" => self.declare(&named(node, "name")),
            "method_declaration" => self.bind_receiver_types(node),
            "var_spec" | "const_spec" | "type_spec" | "type_alias" => {
                let names = named(node, "name");
                // A type is visible in its own definition, a variable or constant only after it.
                let from = match node.kind() {
                    "var_spec" | "const_spec" => node.end_byte(),
                    _ => node.start_byte(),
                };
                if place.scope_end.is_none() {
                    self.declare(&names);
                } else {
                    self.bind(&names, from, scope_end);
                }
            }
            "type_parameter_declaration" => {
                self.bind(&named(node, "name"), place.generic.0, place.generic.1);
            }
            "parameter_declaration" | "variadic_parameter_declaration" => {
                // Without a body (a function type) the names are bound but visible nowhere.
                let (from, to) = place.body.unwrap_or((self.end, self.end));
                self.bind(&named(node, "name"), from, to);
            }
            "short_var_declaration" | "range_clause" | "receive_statement" => {
                self.bind(&bound_left(node, "left"), node.end_byte(), scope_end);
            }
            "type_switch_statement" => self.bind_type_switch(node),
            "selector_expression" => self.qualify(node, "operand", "field"),
            "qualified_type" => {
                self.qualify(node, "package", "name");
                return node.child_by_field_name("name").map(|n| n.id());
            }
            "keyed_element" => return self.plain_key(node),
            _ => {}
        }
        None
    }

    fn declare(&mut self, names: &[Node]) {
        let syntax = self.syntax;
        self.declares.extend(names.iter().map(|n| syntax.text(*n)));
    }

    fn bind(&mut self, names: &[Node], from: usize, to: usize) {
        for name in names {
            self.sites.insert(name.start_byte());
            self.scopes.bind(self.syntax.text(*name), from, to);
        }
    }

    /// `switch x := y.(type)` binds x in the statements of each case, not in the types of the case.
    fn bind_type_switch(&mut self, switch: Node<'a>) {
        let names = bound_left(switch, "alias");
        for case in children(switch) {
            if !matches!(case.kind(), "type_case" | "default_case") {
                continue;
            }
            if let Some(colon) = children(case).iter().find(|c| c.kind() == ":") {
                self.bind(&names, colon.end_byte(), case.end_byte());
            }
        }
        self.sites.extend(names.iter().map(|n| n.start_byte()));
    }

    /// `func (s *Set[K, V])` binds K and V, which the grammar reads as type arguments.
    fn bind_receiver_types(&mut self, method: Node<'a>) {
        let mut stack: Vec<(Node, bool)> = method
            .child_by_field_name("receiver")
            .map(|receiver| (receiver, false))
            .into_iter()
            .collect();
        while let Some((node, in_arguments)) = stack.pop() {
            if in_arguments && node.kind() == "type_identifier" {
                self.bind(&[node], method.start_byte(), method.end_byte());
            }
            let in_arguments = in_arguments || node.kind() == "type_arguments";
            stack.extend(children(node).into_iter().map(|c| (c, in_arguments)));
        }
    }

    /// Keep `x.Name` until every local of the declaration is known.
    fn qualify(&mut self, node: Node<'a>, qualifier: &str, name: &str) {
        let qualifier = node.child_by_field_name(qualifier);
        if let (Some(qualifier), Some(name)) = (qualifier, node.child_by_field_name(name)) {
            if matches!(qualifier.kind(), "identifier" | "package_identifier") {
                self.qualified.push((qualifier, name));
            }
        }
    }

    /// The key of `Name: value` when it is a plain identifier: mostly a struct field, so not a use.
    fn plain_key(&self, element: Node<'a>) -> Option<usize> {
        let key = element.child_by_field_name("key")?;
        children(key)
            .iter()
            .any(|c| c.kind() == "identifier")
            .then_some(key.id())
    }

    /// Add what the declaration says to the names of the file.
    fn finish(mut self, names: &mut Names<'s>) {
        self.scopes.seal();
        let syntax = self.syntax;
        for (qualifier, name) in &self.qualified {
            let text = syntax.text(*qualifier);
            if !self.scopes.covers(text, qualifier.start_byte()) {
                let used = names.qualified.entry(text).or_default();
                used.insert(syntax.text(*name));
            }
        }
        for node in &self.used {
            let (text, at) = (syntax.text(*node), node.start_byte());
            if !self.sites.contains(&at) && !self.scopes.covers(text, at) {
                names.free.insert(text);
            }
        }
        names.declares.extend(self.declares);
    }
}
