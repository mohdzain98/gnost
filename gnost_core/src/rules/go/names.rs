//! Every use of a name in a Go file by position, so that a rule can ask what happens to a variable in a
//! range of the source without walking the tree again.

use std::collections::{HashMap, HashSet};

use tree_sitter::Node;

use super::super::context::Ctx;
use super::declared_names;
use crate::common::syntax::children;

const MAX_SELECTOR_BYTES: usize = 200; // `a.b.c...` nested without end must not cost its square

#[derive(Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
enum Use {
    Read,
    Write,
    Declare,
}

/// The positions of one name, sorted. A write counts at the end of its statement: `err = wrap(err)`
/// reads before it writes.
#[derive(Default)]
struct Uses {
    all: Vec<(usize, Use)>,
    reads: Vec<usize>,
    declares: Vec<usize>,
    whole: Vec<usize>, // reads of the value itself, not of one of its fields
}

/// The uses of each identifier and of each selector (`s.err`) by their text.
pub struct Names {
    uses: HashMap<String, Uses>, // only looked up, never listed
    constants: HashSet<String>,
}

/// The number of sorted positions in `from..to`.
pub fn count_in(positions: &[usize], from: usize, to: usize) -> usize {
    let start = positions.partition_point(|&at| at < from);
    let end = positions.partition_point(|&at| at < to);
    end.saturating_sub(start)
}

/// The nodes a statement or declaration writes or declares.
fn bound(node: Node) -> Option<(Use, Vec<Node>)> {
    let left = |field: &str| node.child_by_field_name(field).map(children);
    let has = |token: &str| children(node).iter().any(|c| c.kind() == token);
    match node.kind() {
        "short_var_declaration" => Some((Use::Declare, left("left")?)),
        "assignment_statement" if has("=") => Some((Use::Write, left("left")?)),
        "range_clause" | "receive_statement" => {
            let kind = if has(":=") { Use::Declare } else { Use::Write };
            Some((kind, left("left")?))
        }
        "type_switch_statement" => Some((Use::Declare, left("alias")?)),
        "var_spec" | "parameter_declaration" | "variadic_parameter_declaration" => {
            Some((Use::Declare, declared_names(node)))
        }
        "function_declaration" => Some((
            Use::Declare,
            node.child_by_field_name("name").into_iter().collect(),
        )),
        _ => None,
    }
}

/// Where a binding takes effect: after an assignment, at once for a parameter or a function.
fn effect_at(node: Node) -> usize {
    match node.kind() {
        "parameter_declaration" | "variadic_parameter_declaration" | "function_declaration" => {
            node.start_byte()
        }
        "type_switch_statement" => node
            .child_by_field_name("value")
            .map_or(node.start_byte(), |v| v.end_byte()),
        _ => node.end_byte(),
    }
}

impl Names {
    pub fn read(ctx: &Ctx) -> Names {
        let mut names = Names {
            uses: HashMap::new(),
            constants: HashSet::new(),
        };
        let mut targets: HashMap<usize, (usize, Use)> = HashMap::new();
        let mut operands: HashSet<usize> = HashSet::new();
        for &node in &ctx.nodes {
            if let Some((kind, bound)) = bound(node) {
                let at = effect_at(node);
                targets.extend(bound.into_iter().map(|n| (n.id(), (at, kind))));
            }
            if node.kind() == "selector_expression" {
                operands.extend(node.child_by_field_name("operand").map(|n| n.id()));
            }
            match node.kind() {
                "const_spec" => names.constants.extend(
                    declared_names(node)
                        .into_iter()
                        .map(|n| ctx.text(n).into_owned()),
                ),
                "identifier" => {}
                "selector_expression"
                    if node.end_byte() - node.start_byte() <= MAX_SELECTOR_BYTES => {}
                _ => continue,
            }
            if node.kind() != "const_spec" {
                let target = targets.get(&node.id()).copied();
                let (at, kind) = target.unwrap_or((node.start_byte(), Use::Read));
                let uses = names.uses.entry(ctx.text(node).into_owned()).or_default();
                uses.all.push((at, kind));
                if kind == Use::Read && !operands.contains(&node.id()) {
                    uses.whole.push(at);
                }
            }
        }
        for uses in names.uses.values_mut() {
            uses.all.sort_unstable();
            uses.whole.sort_unstable();
            let of = |wanted: Use| {
                let kept = uses.all.iter().filter(|(_, kind)| *kind == wanted);
                kept.map(|(at, _)| *at).collect()
            };
            (uses.reads, uses.declares) = (of(Use::Read), of(Use::Declare));
        }
        names
    }

    /// How often the name is used in `from..to`, in any way.
    pub fn count(&self, name: &str, from: usize, to: usize) -> usize {
        self.uses.get(name).map_or(0, |uses| {
            let start = uses.all.partition_point(|&(at, _)| at < from);
            let end = uses.all.partition_point(|&(at, _)| at < to);
            end.saturating_sub(start)
        })
    }

    pub fn reads(&self, name: &str, from: usize, to: usize) -> usize {
        let uses = self.uses.get(name);
        uses.map_or(0, |uses| count_in(&uses.reads, from, to))
    }

    /// How often the value itself is read in `from..to`: `use(p)` and `return p`, but not `p.n`.
    pub fn whole_reads(&self, name: &str, from: usize, to: usize) -> usize {
        let uses = self.uses.get(name);
        uses.map_or(0, |uses| count_in(&uses.whole, from, to))
    }

    /// Whether the first use in `from..to` reads the name; None when it is not used there.
    pub fn first_is_read(&self, name: &str, from: usize, to: usize) -> Option<bool> {
        let all = &self.uses.get(name)?.all;
        let first = all.get(all.partition_point(|&(at, _)| at < from))?;
        (first.0 < to).then_some(first.1 == Use::Read)
    }

    /// True when a variable, parameter or function of this name is declared in `from..to`.
    pub fn declares(&self, name: &str, from: usize, to: usize) -> bool {
        self.uses
            .get(name)
            .is_some_and(|uses| count_in(&uses.declares, from, to) > 0)
    }

    /// True when the file declares a constant of this name.
    pub fn is_constant(&self, name: &str) -> bool {
        self.constants.contains(name)
    }
}
