//! The import targets of a Go file. `path#Name`: a name used from an import. `path`: no use could be
//! matched to it. `path#init`: a blank import. `#Name`: a name that another file of the same package
//! may declare. `#` cannot occur in an import path.

use std::collections::BTreeSet;

use tree_sitter::Node;

use super::names::Names;
use crate::common::syntax::{children, Syntax};

const CGO: &str = "C"; // the pseudo-package of cgo, not a real import

// Names every Go file has without declaring them (https://go.dev/ref/spec#Predeclared_identifiers).
// `min`, `max` and `clear` are left out: they are new in Go 1.21 and many packages declare their own.
const PREDECLARED: [&str; 41] = [
    "any",
    "append",
    "bool",
    "byte",
    "cap",
    "close",
    "comparable",
    "complex",
    "complex128",
    "complex64",
    "copy",
    "delete",
    "error",
    "false",
    "float32",
    "float64",
    "imag",
    "int",
    "int16",
    "int32",
    "int64",
    "int8",
    "iota",
    "len",
    "make",
    "new",
    "nil",
    "panic",
    "print",
    "println",
    "real",
    "recover",
    "rune",
    "string",
    "true",
    "uint",
    "uint16",
    "uint32",
    "uint64",
    "uint8",
    "uintptr",
];

/// How the names of an import are reached in the file.
enum Access<'s> {
    Qualifier(&'s str),
    Versioned(&'s str, &'s str), // for `x/api/v1`: the package is `api` or, less often, `v1`
    Dot,
    Blank,
}

struct Import<'s> {
    path: &'s str,
    access: Access<'s>,
}

/// `v` and digits, as in `/v2` and `.v3`.
fn is_version(text: &str) -> bool {
    text.strip_prefix('v')
        .is_some_and(|n| !n.is_empty() && n.bytes().all(|b| b.is_ascii_digit()))
}

/// The last element of a path, without a `.v3` suffix.
fn last_name(path: &str) -> &str {
    let last = path.rsplit('/').next().unwrap_or(path);
    match last.rsplit_once('.') {
        Some((name, version)) if is_version(version) => name,
        _ => last,
    }
}

/// How the path of an import without an alias suggests it is reached.
fn suggested(path: &str) -> Access<'_> {
    match path.rsplit_once('/') {
        Some((parent, last)) if is_version(last) => Access::Versioned(last_name(parent), last),
        _ => Access::Qualifier(last_name(path)),
    }
}

fn import<'s>(syntax: &Syntax<'s>, spec: Node) -> Option<Import<'s>> {
    let literal = syntax.text(spec.child_by_field_name("path")?);
    let path = literal.trim_matches(|c| c == '"' || c == '`');
    if path.is_empty() || path.contains('#') {
        return None;
    }
    let access = match spec.child_by_field_name("name") {
        None => suggested(path),
        Some(name) => match name.kind() {
            "dot" => Access::Dot,
            "blank_identifier" => Access::Blank,
            _ => Access::Qualifier(syntax.text(name)),
        },
    };
    Some(Import { path, access })
}

/// The imports of the file in source order, grouped or not.
fn read_imports<'s>(syntax: &Syntax<'s>, items: &[Node]) -> Vec<Import<'s>> {
    let mut found = Vec::new();
    for item in items.iter().filter(|n| n.kind() == "import_declaration") {
        for child in children(*item) {
            let specs = match child.kind() {
                "import_spec_list" => children(child),
                _ => vec![child],
            };
            for spec in specs.into_iter().filter(|s| s.kind() == "import_spec") {
                found.extend(import(syntax, spec));
            }
        }
    }
    found
}

/// The qualifiers the file may reach an import by, the one it uses alone when there is one. `owned` are
/// the names that belong to an import without a doubt.
fn qualifiers<'s>(import: &Import<'s>, names: &Names, owned: &BTreeSet<&str>) -> Vec<&'s str> {
    match import.access {
        Access::Qualifier(name) => vec![name],
        Access::Versioned(name, version) => [name, version]
            .into_iter()
            .find(|q| names.qualified.contains_key(q) && !owned.contains(q))
            .map_or(vec![name, version], |used| vec![used]),
        Access::Dot | Access::Blank => Vec::new(),
    }
}

/// The targets of every import in source order, then the sorted `#Name` targets, each once.
pub fn targets(syntax: &Syntax, items: &[Node], names: &Names) -> Vec<String> {
    let imports = read_imports(syntax, items);
    let owned: BTreeSet<&str> = imports
        .iter()
        .filter_map(|import| match import.access {
            Access::Qualifier(name) => Some(name),
            _ => None,
        })
        .collect();
    let mut known = names.declares.clone();
    known.extend(PREDECLARED);
    let mut targets = Vec::new();
    for import in imports.iter() {
        let path = import.path;
        let reached = qualifiers(import, names, &owned);
        known.extend(&reached);
        if path == CGO {
            continue;
        }
        let used = match reached[..] {
            [qualifier] => names.qualified.get(qualifier),
            _ => None,
        };
        match (&import.access, used) {
            (Access::Blank, _) => targets.push(format!("{path}#init")),
            (_, Some(used)) => targets.extend(used.iter().map(|name| format!("{path}#{name}"))),
            (_, None) => targets.push(path.to_string()),
        }
    }
    targets.extend(names.free.difference(&known).map(|name| format!("#{name}")));
    let mut seen = BTreeSet::new();
    targets.retain(|t| seen.insert(t.clone()));
    targets
}

#[cfg(test)]
mod tests {
    use super::{suggested, Access};

    #[test]
    fn a_path_suggests_its_last_element_and_a_version_only_as_a_second_choice() {
        for (path, names) in [
            ("fmt", ("fmt", None)),
            ("net/http", ("http", None)),
            ("github.com/x/chi/v5", ("chi", Some("v5"))),
            ("x/api/v1", ("api", Some("v1"))),
            ("gopkg.in/yaml.v3", ("yaml", None)),
            ("x/go.uber", ("go.uber", None)),
            ("x/video", ("video", None)),
            ("x/v", ("v", None)),
            ("v2", ("v2", None)),
        ] {
            let found = match suggested(path) {
                Access::Qualifier(name) => (name, None),
                Access::Versioned(name, version) => (name, Some(version)),
                Access::Dot | Access::Blank => unreachable!("{path} has no alias"),
            };
            assert_eq!(found, names, "{path}");
        }
    }
}
