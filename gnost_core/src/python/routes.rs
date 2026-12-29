//! Route facts of one file, like `gnost/facts/routes.py`: decorators, router mounts, DRF
//! registrations and Django `urlpatterns`. Linking the files into routes stays in Python.

use pyo3::prelude::*;
use ruff_python_ast::visitor::{self, Visitor};
use ruff_python_ast::{Expr, ExprCall, Stmt, StmtFunctionDef};
use ruff_text_size::Ranged;

use super::tree;
use crate::common::text;

const HTTP_METHODS: [&str; 8] = [
    "get", "post", "put", "delete", "patch", "options", "head", "trace",
];
const PREFIX_KEYWORDS: [&str; 2] = ["prefix", "url_prefix"];
const DYNAMIC: &str = "<dynamic>"; // anything that is not a literal string

/// A route declared by a decorator or a DRF `register`: receiver, methods, path, handler, line.
type DeclRow = (String, Vec<String>, String, String, usize);
/// A mount: receiver, the mounted router as (name, attribute), prefix.
type MountRow = (String, (String, Option<String>), String);
/// A `urlpatterns` entry: pattern, view, include module, include router, line.
type UrlRow = (String, String, Option<String>, Option<String>, usize);

/// The route facts of one file as plain values (imports come from the symbols).
#[pyclass(get_all)]
#[derive(Clone, Debug, Default)]
pub struct RawRoutes {
    framework_hint: Vec<(String, String)>,
    own_prefix: Vec<(String, String)>,
    decls: Vec<DeclRow>,
    mounts: Vec<MountRow>,
    urlpatterns: Vec<UrlRow>,
    registered: Vec<DeclRow>,
}

fn const_str(expr: &Expr) -> Option<&str> {
    match expr {
        Expr::StringLiteral(literal) => Some(literal.value.to_str()),
        _ => None,
    }
}

fn keyword<'a>(call: &'a ExprCall, names: &[&str]) -> Option<&'a Expr> {
    call.arguments
        .keywords
        .iter()
        .find(|k| k.arg.as_ref().is_some_and(|a| names.contains(&a.as_str())))
        .map(|k| &k.value)
}

fn call_name(call: &ExprCall) -> &str {
    match &*call.func {
        Expr::Name(name) => name.id.as_str(),
        Expr::Attribute(attribute) => attribute.attr.as_str(),
        _ => "",
    }
}

/// `name` or `name.attr` as (name, attr).
fn reference(expr: &Expr) -> Option<(String, Option<String>)> {
    match expr {
        Expr::Name(name) => Some((name.id.to_string(), None)),
        Expr::Attribute(attribute) => match &*attribute.value {
            Expr::Name(base) => Some((base.id.to_string(), Some(attribute.attr.to_string()))),
            _ => None,
        },
        _ => None,
    }
}

fn string_list(expr: Option<&Expr>) -> Vec<String> {
    let Some(expr) = expr else {
        return Vec::new();
    };
    let items = match expr {
        Expr::List(node) => &node.elts,
        Expr::Tuple(node) => &node.elts,
        Expr::Set(node) => &node.elts,
        _ => {
            return const_str(expr)
                .filter(|s| !s.is_empty())
                .map(|s| vec![s.to_string()])
                .unwrap_or_default();
        }
    };
    items
        .iter()
        .filter_map(const_str)
        .filter(|s| !s.is_empty())
        .map(String::from)
        .collect()
}

fn framework(factory: &str) -> Option<&'static str> {
    match factory {
        "FastAPI" | "APIRouter" | "Router" => Some("FastAPI"),
        "Flask" | "Blueprint" => Some("Flask"),
        "DefaultRouter" | "SimpleRouter" => Some("Django"),
        _ => None,
    }
}

/// A dotted name for names, attributes and calls; `<dynamic>` otherwise.
fn expr_text(expr: &Expr) -> String {
    match expr {
        Expr::Name(name) => name.id.to_string(),
        Expr::Attribute(attribute) => format!("{}.{}", expr_text(&attribute.value), attribute.attr),
        Expr::Call(call) => expr_text(&call.func),
        _ => DYNAMIC.to_string(),
    }
}

fn decorator_decls(func: &StmtFunctionDef, starts: &[usize]) -> Vec<DeclRow> {
    let line = text::line_of(starts, func.name.range().start().to_usize());
    let mut found = Vec::new();
    for decorator in &func.decorator_list {
        let Expr::Call(call) = &decorator.expression else {
            continue;
        };
        let Expr::Attribute(attribute) = &*call.func else {
            continue;
        };
        let Expr::Name(receiver) = &*attribute.value else {
            continue;
        };
        let attr = attribute.attr.as_str();
        let first = call
            .arguments
            .args
            .first()
            .or_else(|| keyword(call, &["path", "rule"]));
        let path = first.and_then(const_str).unwrap_or(DYNAMIC);
        let methods = if HTTP_METHODS.contains(&attr) {
            vec![attr.to_uppercase()]
        } else if attr == "route" || attr == "api_route" {
            let listed: Vec<String> = string_list(keyword(call, &["methods"]))
                .iter()
                .map(|m| m.to_uppercase())
                .collect();
            if listed.is_empty() {
                vec!["GET".to_string()]
            } else {
                listed
            }
        } else if attr == "websocket" {
            vec!["WS".to_string()]
        } else {
            continue;
        };
        found.push((
            receiver.id.to_string(),
            methods,
            path.to_string(),
            func.name.to_string(),
            line,
        ));
    }
    found
}

/// Mount and register calls anywhere in the file, with their offsets.
struct CallReader<'t> {
    starts: &'t [usize],
    mounts: Vec<(usize, MountRow)>,
    registered: Vec<(usize, DeclRow)>,
}

impl CallReader<'_> {
    fn read(&mut self, call: &ExprCall) {
        let Expr::Attribute(attribute) = &*call.func else {
            return;
        };
        let Expr::Name(receiver) = &*attribute.value else {
            return;
        };
        let at = call.range().start().to_usize();
        let args = &call.arguments.args;
        let attr = attribute.attr.as_str();
        if (attr == "include_router" || attr == "register_blueprint") && !args.is_empty() {
            if let Some(target) = reference(&args[0]) {
                let prefix = keyword(call, &PREFIX_KEYWORDS)
                    .and_then(const_str)
                    .unwrap_or("");
                self.mounts
                    .push((at, (receiver.id.to_string(), target, prefix.to_string())));
            }
        } else if attr == "register" && args.len() >= 2 {
            let (Some(prefix), Some(view)) = (const_str(&args[0]), reference(&args[1])) else {
                return;
            };
            let handler = view.1.unwrap_or(view.0);
            let line = text::line_of(self.starts, at);
            self.registered.push((
                at,
                (
                    receiver.id.to_string(),
                    vec!["ANY".to_string()],
                    prefix.to_string(),
                    handler,
                    line,
                ),
            ));
        }
    }
}

impl<'a> Visitor<'a> for CallReader<'_> {
    fn visit_expr(&mut self, expr: &'a Expr) {
        if let Expr::Call(call) = expr {
            self.read(call);
        }
        visitor::walk_expr(self, expr);
    }
}

fn url_entries(items: &[Expr], starts: &[usize]) -> Vec<UrlRow> {
    let mut entries = Vec::new();
    for item in items {
        let Expr::Call(call) = item else { continue };
        if !matches!(call_name(call), "path" | "re_path" | "url") || call.arguments.args.len() < 2 {
            continue;
        }
        let pattern = const_str(&call.arguments.args[0]).unwrap_or(DYNAMIC);
        let target = &call.arguments.args[1];
        let (mut view, mut include, mut include_router) = (String::new(), None, None);
        match target {
            Expr::Call(inner)
                if call_name(inner) == "include" && !inner.arguments.args.is_empty() =>
            {
                let arg = &inner.arguments.args[0];
                include = const_str(arg).map(String::from);
                if let Expr::Attribute(attribute) = arg {
                    if let (true, Expr::Name(base)) =
                        (attribute.attr.as_str() == "urls", &*attribute.value)
                    {
                        include_router = Some(base.id.to_string());
                    }
                }
            }
            Expr::Call(inner) => view = expr_text(&inner.func),
            other => view = expr_text(other),
        }
        let line = text::line_of(starts, call.range().start().to_usize());
        entries.push((pattern.to_string(), view, include, include_router, line));
    }
    entries
}

fn list_items(expr: &Expr) -> Option<&[Expr]> {
    match expr {
        Expr::List(node) => Some(&node.elts),
        Expr::Tuple(node) => Some(&node.elts),
        _ => None,
    }
}

fn is_urlpatterns(expr: &Expr) -> bool {
    matches!(expr, Expr::Name(name) if name.id.as_str() == "urlpatterns")
}

/// Read the route facts of a parsed file.
pub fn read_routes(body: &[Stmt], starts: &[usize]) -> RawRoutes {
    let mut routes = RawRoutes::default();
    let mut hints = super::symbols::Ordered::new();
    let mut prefixes = super::symbols::Ordered::new();
    for (_, stmt) in tree::statements(body) {
        match stmt {
            Stmt::Assign(node) => {
                if let Expr::Call(call) = &*node.value {
                    if let Some(kind) = framework(call_name(call)) {
                        for target in &node.targets {
                            let Expr::Name(name) = target else { continue };
                            hints.insert(name.id.to_string(), kind.to_string());
                            let prefix = keyword(call, &PREFIX_KEYWORDS).and_then(const_str);
                            if let Some(prefix) = prefix.filter(|p| !p.is_empty()) {
                                prefixes.insert(name.id.to_string(), prefix.to_string());
                            }
                        }
                    }
                }
                if node.targets.iter().any(is_urlpatterns) {
                    if let Some(items) = list_items(&node.value) {
                        routes.urlpatterns.extend(url_entries(items, starts));
                    }
                }
            }
            Stmt::AugAssign(node) if is_urlpatterns(&node.target) => {
                if let Some(items) = list_items(&node.value) {
                    routes.urlpatterns.extend(url_entries(items, starts));
                }
            }
            Stmt::FunctionDef(node) => routes.decls.extend(decorator_decls(node, starts)),
            _ => {}
        }
    }
    routes.urlpatterns.sort_by_key(|entry| entry.4);
    routes.framework_hint = hints.items;
    routes.own_prefix = prefixes.items;
    let mut reader = CallReader {
        starts,
        mounts: Vec::new(),
        registered: Vec::new(),
    };
    reader.visit_body(body);
    reader.mounts.sort_by_key(|(at, _)| *at);
    reader.registered.sort_by_key(|(at, _)| *at);
    routes.mounts = reader.mounts.into_iter().map(|(_, row)| row).collect();
    routes.registered = reader.registered.into_iter().map(|(_, row)| row).collect();
    routes
}

#[cfg(test)]
mod tests {
    use super::*;

    fn read(source: &str) -> RawRoutes {
        let parsed = ruff_python_parser::parse_module(source).unwrap();
        read_routes(parsed.suite(), &text::line_starts(source))
    }

    #[test]
    fn decorators_and_mounts_are_read() {
        let routes = read(
            "app = FastAPI()\nr = APIRouter(prefix='/v1')\napp.include_router(r, prefix='/api')\n@r.get('/x')\nasync def x(): ...\n",
        );
        assert_eq!(routes.framework_hint.len(), 2);
        assert_eq!(routes.own_prefix, [("r".into(), "/v1".into())]);
        assert_eq!(routes.decls[0].1, ["GET"]);
        assert_eq!(routes.mounts[0].2, "/api");
    }

    #[test]
    fn urlpatterns_entries_are_read() {
        let routes = read("urlpatterns = [path('a/', V.as_view()), path(p, include('x.urls'))]\n");
        assert_eq!(routes.urlpatterns[0].1, "V.as_view");
        assert_eq!(routes.urlpatterns[1].0, "<dynamic>");
        assert_eq!(routes.urlpatterns[1].2.as_deref(), Some("x.urls"));
    }
}
