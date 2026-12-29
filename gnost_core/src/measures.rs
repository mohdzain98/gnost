//! Measures of one parsed Python file, like `gnost/facts/measures.py`: the highest cyclomatic
//! complexity of a function, method or class (as radon counts it) and the silent `except` blocks.

use ruff_python_ast::visitor::{self, Visitor};
use ruff_python_ast::{
    Comprehension, ExceptHandler, Expr, Pattern, Stmt, StmtClassDef, StmtFunctionDef, StmtMatch,
};

const LOG_NAMES: [&str; 8] = [
    "debug",
    "info",
    "warning",
    "warn",
    "error",
    "exception",
    "critical",
    "log",
];

/// The highest complexity of a block and the number of except blocks that report nothing.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Measures {
    pub complexity: f64,
    pub silent_handlers: usize,
}

/// A class as radon sees it: its own complexity and the complexities of its methods.
struct ClassBlock {
    real: i64,
    methods: Vec<i64>,
}

impl ClassBlock {
    /// The average complexity of its methods plus one (radon's `Class.complexity`).
    fn complexity(&self) -> i64 {
        match self.methods.len() as i64 {
            0 => self.real,
            count => self.real / count + i64::from(count > 1),
        }
    }
}

/// Radon's `ComplexityVisitor`: decision points of what it visits, and the blocks it finds.
#[derive(Default)]
struct Complexity {
    count: i64,
    functions: Vec<i64>,
    classes: Vec<ClassBlock>,
}

impl Complexity {
    fn child(&self, stmts: &[Stmt]) -> Vec<Complexity> {
        stmts
            .iter()
            .map(|stmt| {
                let mut visitor = Complexity::default();
                visitor.visit_stmt(stmt);
                visitor
            })
            .collect()
    }

    fn function(&mut self, node: &StmtFunctionDef) {
        let body: i64 = self.child(&node.body).iter().map(|v| v.count).sum();
        self.functions.push(1 + body);
    }

    fn class(&mut self, node: &StmtClassDef) {
        let mut real = 1;
        let mut methods = Vec::new();
        for visitor in self.child(&node.body) {
            real += visitor.count + visitor.functions.iter().sum::<i64>();
            methods.extend(visitor.functions);
        }
        self.classes.push(ClassBlock { real, methods });
    }

    fn match_cases(&mut self, node: &StmtMatch) {
        // radon looks for a bare `_` or capture, but its `any()` is true for any case at all
        let bare = node.cases.iter().any(|case| is_bare(&case.pattern));
        let counted = node.cases.len() as i64 - i64::from(bare);
        self.count += counted.max(0);
    }
}

fn is_bare(pattern: &Pattern) -> bool {
    matches!(pattern, Pattern::MatchAs(node) if node.pattern.is_none())
}

impl<'a> Visitor<'a> for Complexity {
    fn visit_stmt(&mut self, stmt: &'a Stmt) {
        match stmt {
            Stmt::FunctionDef(node) => return self.function(node),
            Stmt::ClassDef(node) => return self.class(node),
            Stmt::Assert(_) => return self.count += 1,
            Stmt::If(node) => {
                let elifs = node.elif_else_clauses.iter().filter(|c| c.test.is_some());
                self.count += 1 + elifs.count() as i64;
            }
            Stmt::Try(node) => {
                let star = node.handlers.first().is_some_and(|handler| handler.is_star);
                if !star {
                    self.count += node.handlers.len() as i64 + i64::from(!node.orelse.is_empty());
                }
            }
            Stmt::For(node) => self.count += 1 + i64::from(!node.orelse.is_empty()),
            Stmt::While(node) => self.count += 1 + i64::from(!node.orelse.is_empty()),
            Stmt::Match(node) => self.match_cases(node),
            _ => {}
        }
        visitor::walk_stmt(self, stmt);
    }

    fn visit_expr(&mut self, expr: &'a Expr) {
        match expr {
            Expr::BoolOp(node) => self.count += node.values.len() as i64 - 1,
            Expr::If(_) => self.count += 1,
            _ => {}
        }
        visitor::walk_expr(self, expr);
    }

    fn visit_comprehension(&mut self, comprehension: &'a Comprehension) {
        self.count += comprehension.ifs.len() as i64 + 1;
        visitor::walk_comprehension(self, comprehension);
    }
}

/// True when an except block (its type included) raises, logs or prints.
#[derive(Default)]
struct Reports(bool);

impl<'a> Visitor<'a> for Reports {
    fn visit_stmt(&mut self, stmt: &'a Stmt) {
        self.0 |= matches!(stmt, Stmt::Raise(_));
        visitor::walk_stmt(self, stmt);
    }

    fn visit_expr(&mut self, expr: &'a Expr) {
        if let Expr::Call(call) = expr {
            self.0 |= match &*call.func {
                Expr::Attribute(attribute) => LOG_NAMES.contains(&attribute.attr.as_str()),
                Expr::Name(name) => matches!(name.id.as_str(), "print" | "warn"),
                _ => false,
            };
        }
        visitor::walk_expr(self, expr);
    }
}

#[derive(Default)]
struct Silent(usize);

impl<'a> Visitor<'a> for Silent {
    fn visit_except_handler(&mut self, handler: &'a ExceptHandler) {
        let mut reports = Reports::default();
        reports.visit_except_handler(handler);
        self.0 += usize::from(!reports.0);
        visitor::walk_except_handler(self, handler);
    }
}

/// The complexity and the silent except blocks of a parsed file.
pub fn read_measures(body: &[Stmt]) -> Measures {
    let mut module = Complexity::default();
    for stmt in body {
        module.visit_stmt(stmt);
    }
    let mut blocks = module.functions;
    for class in &module.classes {
        blocks.push(class.complexity());
        blocks.extend(&class.methods);
    }
    let mut silent = Silent::default();
    silent.visit_body(body);
    Measures {
        complexity: blocks.into_iter().max().unwrap_or(1) as f64,
        silent_handlers: silent.0,
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn measures(source: &str) -> Measures {
        let parsed = ruff_python_parser::parse_module(source).unwrap();
        read_measures(parsed.suite())
    }

    #[test]
    fn a_function_counts_its_decision_points() {
        let found = measures("def f(a, b):\n    if a and b:\n        pass\n    for x in a:\n        pass\n    return [i for i in a if i]\n");
        assert_eq!(found.complexity, 6.0); // 1 + if + and + for + comprehension (2)
    }

    #[test]
    fn a_file_without_blocks_has_complexity_one() {
        assert_eq!(measures("x = 1 if y else 2\n").complexity, 1.0);
    }

    #[test]
    fn silent_handlers_are_those_that_report_nothing() {
        let found = measures("try:\n    a()\nexcept A:\n    pass\nexcept B:\n    raise\nexcept C:\n    log.error(1)\nexcept D:\n    print('x')\n");
        assert_eq!(found.silent_handlers, 1);
    }
}
