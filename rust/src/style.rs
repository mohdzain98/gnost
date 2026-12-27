//! Style counts of one Python file: the same groups and options as `gnost/facts/style.py`.
//!
//! Every measurement is a count per choice, so counts from many files merge by adding.
//! Only counts are produced, never source text.

use std::collections::HashMap;
use std::sync::LazyLock;

use regex::Regex;
use ruff_python_ast::visitor::{self, Visitor};
use ruff_python_ast::{ExceptHandler, Expr, Operator, Stmt, StmtClassDef, StmtFunctionDef};
use ruff_text_size::Ranged;

use crate::text;

pub type Groups = HashMap<String, HashMap<String, u64>>;

const LENGTH_CAP: usize = 200; // longer functions share one bucket
const FILE_BUCKET: usize = 50; // file lengths are counted in steps of this many lines
const LOG_OBJECTS: [&str; 6] = ["logging", "logger", "log", "_log", "LOG", "LOGGER"];
const LOG_METHODS: [&str; 7] = [
    "debug",
    "info",
    "warning",
    "warn",
    "error",
    "exception",
    "critical",
];
const TYPING_GENERICS: [&str; 6] = ["List", "Dict", "Tuple", "Set", "FrozenSet", "Type"];
const BUILTIN_GENERICS: [&str; 6] = ["list", "dict", "tuple", "set", "frozenset", "type"];
const LIBRARIES: [(&str, &[&str]); 5] = [
    ("http", &["requests", "httpx", "aiohttp"]),
    ("models", &["pydantic", "attrs", "marshmallow"]),
    ("cli", &["click", "typer", "argparse"]),
    ("dataframes", &["pandas", "polars"]),
    ("orm", &["sqlalchemy", "django", "peewee"]),
];

static SNAKE: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"^[a-z][a-z0-9]*(_[a-z0-9]+)+$").unwrap());
static CAMEL: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"^[a-z]+([A-Z][a-z0-9]*)+$").unwrap());
static PASCAL: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"^[A-Z][a-zA-Z0-9]*$").unwrap());
static UPPER: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"^[A-Z][A-Z0-9]*(_[A-Z0-9]+)*$").unwrap());
static GOOGLE: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"(?m)^\s*(Args|Arguments|Returns|Raises|Yields):\s*$").unwrap());
static NUMPY: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"(?m)^\s*(Parameters|Returns|Raises)\s*\n\s*-{3,}").unwrap());
static REST: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"(?m)^\s*:(param|returns?|raises?|type)\b").unwrap());

/// The style counts of a file's text, or None when it does not parse cleanly.
pub fn read_style(content: &str) -> Option<Groups> {
    if content.contains('\0') {
        return None; // Python refuses null bytes
    }
    let parsed = ruff_python_parser::parse_module(content).ok()?;
    let mut reader = Reader {
        groups: HashMap::new(),
        handlers: 0,
        starts: text::line_starts(content),
    };
    let body = &parsed.suite()[..];
    for stmt in body {
        reader.visit_stmt(stmt);
    }
    let loc = text::count_lines(content);
    reader.count("file.lines", &(loc / FILE_BUCKET * FILE_BUCKET).to_string());
    reader.read_module(body);
    Some(reader.groups)
}

struct Reader {
    groups: Groups,
    handlers: usize, // depth of except blocks we are inside
    starts: Vec<usize>,
}

impl Reader {
    fn count(&mut self, group: &str, option: &str) {
        *self
            .groups
            .entry(group.to_string())
            .or_default()
            .entry(option.to_string())
            .or_default() += 1;
    }

    fn read_module(&mut self, body: &[Stmt]) {
        self.docstring(body, true);
        let mut future = false;
        for stmt in body {
            match stmt {
                Stmt::ClassDef(_) => self.count("structure.top_level", "class"),
                Stmt::FunctionDef(_) => self.count("structure.top_level", "function"),
                Stmt::Assign(assign) => self.constants(assign),
                Stmt::ImportFrom(from) => {
                    future |= from
                        .module
                        .as_ref()
                        .is_some_and(|m| m.as_str() == "__future__");
                }
                _ => {}
            }
        }
        self.count(
            "imports.future_annotations",
            if future { "present" } else { "absent" },
        );
    }

    fn constants(&mut self, assign: &ruff_python_ast::StmtAssign) {
        let simple = matches!(
            &*assign.value,
            Expr::StringLiteral(_)
                | Expr::BytesLiteral(_)
                | Expr::NumberLiteral(_)
                | Expr::BooleanLiteral(_)
                | Expr::NoneLiteral(_)
                | Expr::EllipsisLiteral(_)
                | Expr::Tuple(_)
                | Expr::Dict(_)
                | Expr::List(_)
        );
        if !simple {
            return;
        }
        for target in &assign.targets {
            if let Expr::Name(name) = target {
                let id = name.id.as_str();
                if !id.starts_with("__") {
                    let option = if UPPER.is_match(id.trim_start_matches('_')) {
                        "upper"
                    } else {
                        "lower"
                    };
                    self.count("naming.constant", option);
                }
            }
        }
    }

    fn function(&mut self, node: &StmtFunctionDef) {
        let name = node.name.as_str();
        if !(name.starts_with("__") && name.ends_with("__")) {
            self.case("naming.function", name.trim_start_matches('_'));
            self.docstring(&node.body, !name.starts_with('_'));
        }
        for decorator in &node.decorator_list {
            let marker = base_name(&decorator.expression);
            if marker == "fixture" || marker == "parametrize" {
                self.count("tests.markers", marker);
            }
        }
        let mut positional = 0;
        for parameter in node.parameters.iter() {
            let variadic = parameter.kind.is_variadic();
            let name = parameter.name.as_str();
            if !variadic && (name == "self" || name == "cls") {
                continue;
            }
            if !variadic {
                positional += 1;
            }
            self.count(
                "typehints.params",
                if parameter.annotation.is_some() {
                    "annotated"
                } else {
                    "bare"
                },
            );
            self.annotation(parameter.annotation.as_deref());
        }
        self.count(
            "typehints.returns",
            if node.returns.is_some() {
                "annotated"
            } else {
                "bare"
            },
        );
        self.annotation(node.returns.as_deref());
        self.count("function.params", &positional.min(LENGTH_CAP).to_string());
        let first = text::line_of(&self.starts, node.name.start().to_usize());
        let last = text::line_of(&self.starts, node.range.end().to_usize().saturating_sub(1));
        self.count(
            "function.lines",
            &(last - first + 1).min(LENGTH_CAP).to_string(),
        );
    }

    fn class(&mut self, node: &StmtClassDef) {
        let name = node.name.as_str();
        if PASCAL.is_match(name) {
            self.count("naming.class", "pascal");
        } else if is_lower(name) || name.contains('_') {
            self.count("naming.class", "other");
        }
        self.docstring(&node.body, !name.starts_with('_'));
        let exception = node.arguments.as_ref().is_some_and(|args| {
            args.args.iter().any(|b| {
                let base = base_name(b);
                base.ends_with("Error") || base.ends_with("Exception")
            })
        });
        if exception {
            self.count("errors.exception_classes", "defined");
        }
    }

    fn case(&mut self, group: &str, name: &str) {
        if SNAKE.is_match(name) {
            self.count(group, "snake");
        } else if CAMEL.is_match(name) {
            self.count(group, "camel");
        }
    }

    fn docstring(&mut self, body: &[Stmt], public: bool) {
        let text = match body.first() {
            Some(Stmt::Expr(expr)) => match &*expr.value {
                Expr::StringLiteral(s) => s.value.to_str(),
                _ => "",
            },
            _ => "",
        };
        if public {
            self.count(
                "docstring.coverage",
                if text.is_empty() {
                    "missing"
                } else {
                    "present"
                },
            );
        }
        if !text.is_empty() {
            self.count("docstring.style", docstring_style(text));
        }
    }

    fn annotation(&mut self, node: Option<&Expr>) {
        if let Some(node) = node {
            let mut walker = Annotation {
                groups: &mut self.groups,
            };
            walker.visit_expr(node);
        }
    }

    fn library(&mut self, module: &str) {
        let root = module.split('.').next().unwrap_or("");
        if root == "pytest" || root == "unittest" {
            self.count("tests.framework", root);
        }
        for (family, names) in LIBRARIES {
            if names.contains(&root) {
                self.count(&format!("libs.{family}"), root);
            }
        }
    }
}

impl<'a> Visitor<'a> for Reader {
    fn visit_stmt(&mut self, stmt: &'a Stmt) {
        match stmt {
            Stmt::FunctionDef(node) => self.function(node),
            Stmt::ClassDef(node) => self.class(node),
            Stmt::Raise(node) if self.handlers > 0 && node.exc.is_some() => {
                self.count(
                    "errors.raise_in_handler",
                    if node.cause.is_some() {
                        "from"
                    } else {
                        "plain"
                    },
                );
            }
            Stmt::AnnAssign(node) => self.annotation(Some(&node.annotation)),
            Stmt::Import(node) => {
                self.count("imports.form", "import");
                for alias in &node.names {
                    self.library(alias.name.as_str());
                }
            }
            Stmt::ImportFrom(node) => {
                self.count(
                    "imports.form",
                    if node.level > 0 { "relative" } else { "from" },
                );
                if let (Some(module), 0) = (&node.module, node.level) {
                    self.library(module.as_str());
                }
            }
            _ => {}
        }
        visitor::walk_stmt(self, stmt);
    }

    fn visit_except_handler(&mut self, handler: &'a ExceptHandler) {
        match handler.type_.as_deref() {
            None => self.count("errors.except", "bare"),
            Some(kind) => {
                let name = base_name(kind);
                let broad = name == "Exception" || name == "BaseException";
                self.count("errors.except", if broad { "broad" } else { "specific" });
            }
        }
        self.handlers += 1;
        visitor::walk_except_handler(self, handler);
        self.handlers -= 1;
    }

    fn visit_expr(&mut self, expr: &'a Expr) {
        match expr {
            Expr::Call(call) => match &*call.func {
                Expr::Name(name) if name.id.as_str() == "print" => {
                    self.count("output.channel", "print")
                }
                Expr::Attribute(attr) => {
                    let method = attr.attr.as_str();
                    match &*attr.value {
                        Expr::Name(owner)
                            if LOG_OBJECTS.contains(&owner.id.as_str())
                                && LOG_METHODS.contains(&method) =>
                        {
                            self.count("output.channel", "logging");
                        }
                        Expr::StringLiteral(_) if method == "format" => {
                            self.count("strings.format", "format")
                        }
                        _ => {}
                    }
                }
                _ => {}
            },
            Expr::FString(fstring) => {
                self.count("strings.format", "fstring");
                // Python's ast gives each format spec its own f-string node
                for part in fstring.value.f_strings() {
                    for element in part.elements.interpolations() {
                        if element.format_spec.is_some() {
                            self.count("strings.format", "fstring");
                        }
                    }
                }
            }
            Expr::BinOp(op)
                if op.op == Operator::Mod && matches!(&*op.left, Expr::StringLiteral(_)) =>
            {
                self.count("strings.format", "percent");
            }
            _ => {}
        }
        visitor::walk_expr(self, expr);
    }
}

/// Counts the optional and generic styles inside one annotation.
struct Annotation<'g> {
    groups: &'g mut Groups,
}

impl Annotation<'_> {
    fn count(&mut self, group: &str, option: &str) {
        *self
            .groups
            .entry(group.to_string())
            .or_default()
            .entry(option.to_string())
            .or_default() += 1;
    }
}

impl<'a> Visitor<'a> for Annotation<'_> {
    fn visit_expr(&mut self, expr: &'a Expr) {
        match expr {
            Expr::BinOp(op)
                if op.op == Operator::BitOr
                    && (matches!(&*op.left, Expr::NoneLiteral(_))
                        || matches!(&*op.right, Expr::NoneLiteral(_))) =>
            {
                self.count("typehints.optional", "x_or_none");
            }
            Expr::Subscript(sub) => {
                let name = base_name(&sub.value);
                if name == "Optional" {
                    self.count("typehints.optional", "Optional");
                } else if TYPING_GENERICS.contains(&name) {
                    self.count("typehints.generics", "typing");
                } else if BUILTIN_GENERICS.contains(&name) {
                    self.count("typehints.generics", "builtin");
                }
            }
            _ => {}
        }
        visitor::walk_expr(self, expr);
    }
}

/// The last name of `a.b.C` or `C` (empty for other expressions).
fn base_name(expr: &Expr) -> &str {
    match expr {
        Expr::Name(name) => name.id.as_str(),
        Expr::Attribute(attr) => attr.attr.as_str(),
        Expr::Call(call) => base_name(&call.func),
        _ => "",
    }
}

/// Python's `str.islower`: some cased character, and none upper case.
fn is_lower(name: &str) -> bool {
    name.chars().any(char::is_lowercase) && !name.chars().any(char::is_uppercase)
}

fn docstring_style(text: &str) -> &'static str {
    if GOOGLE.is_match(text) {
        "google"
    } else if NUMPY.is_match(text) {
        "numpy"
    } else if REST.is_match(text) {
        "rest"
    } else {
        "plain"
    }
}
