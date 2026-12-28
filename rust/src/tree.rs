//! The statements of a file in the order Python's `ast.walk` meets them.
//!
//! `ast.walk` goes level by level, so a statement deeper in the tree is read after every shallower
//! one. Where a later statement overwrites an earlier one (an import of the same name, a router
//! assigned twice), that order decides which one wins.

use ruff_python_ast::Stmt;

/// Every statement with its depth (statements of the module are 1), shallowest first and in the
/// order of the file within one depth.
pub fn statements(body: &[Stmt]) -> Vec<(u32, &Stmt)> {
    let mut found = Vec::new();
    descend(body, 1, &mut found);
    found.sort_by_key(|(depth, _)| *depth); // stable
    found
}

fn descend<'a>(body: &'a [Stmt], depth: u32, out: &mut Vec<(u32, &'a Stmt)>) {
    for stmt in body {
        out.push((depth, stmt));
        match stmt {
            Stmt::FunctionDef(node) => descend(&node.body, depth + 1, out),
            Stmt::ClassDef(node) => descend(&node.body, depth + 1, out),
            Stmt::With(node) => descend(&node.body, depth + 1, out),
            Stmt::For(node) => {
                descend(&node.body, depth + 1, out);
                descend(&node.orelse, depth + 1, out);
            }
            Stmt::While(node) => {
                descend(&node.body, depth + 1, out);
                descend(&node.orelse, depth + 1, out);
            }
            Stmt::If(node) => {
                descend(&node.body, depth + 1, out);
                // Python nests each `elif` in the `orelse` of the clause before it
                for (k, clause) in node.elif_else_clauses.iter().enumerate() {
                    let below = if clause.test.is_some() { 2 } else { 1 };
                    descend(&clause.body, depth + k as u32 + below, out);
                }
            }
            Stmt::Try(node) => {
                descend(&node.body, depth + 1, out);
                for handler in &node.handlers {
                    descend(&handler.body, depth + 2, out);
                }
                descend(&node.orelse, depth + 1, out);
                descend(&node.finalbody, depth + 1, out);
            }
            Stmt::Match(node) => {
                for case in &node.cases {
                    descend(&case.body, depth + 2, out);
                }
            }
            _ => {}
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn deeper_statements_come_after_shallower_ones() {
        let parsed = ruff_python_parser::parse_module(
            "def f():\n    a = 1\nb = 2\nif x:\n    c = 3\nelif y:\n    d = 4\n",
        )
        .unwrap();
        let depths: Vec<u32> = statements(parsed.suite()).iter().map(|(d, _)| *d).collect();
        assert_eq!(depths, [1, 1, 1, 2, 2, 3]);
    }
}
