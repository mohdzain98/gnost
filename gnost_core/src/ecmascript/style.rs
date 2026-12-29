//! Style counts of one JavaScript or TypeScript file, like `style.rs` does for Python: a count per
//! choice in groups named `es.<question>`. Only counts are produced, never source text.

use std::collections::HashMap;
use std::path::Path;
use std::sync::LazyLock;

use regex::Regex;
use tree_sitter::Node;

use crate::common::syntax::{children, Syntax};
use crate::common::{text, Groups};

const LENGTH_CAP: usize = 200; // longer functions share one bucket
const FILE_BUCKET: usize = 50; // file lengths are counted in steps of this many lines
const CONSOLE_METHODS: [&str; 6] = ["log", "info", "warn", "error", "debug", "trace"];
const LOGGERS: [&str; 6] = ["logger", "log", "winston", "pino", "bunyan", "LOGGER"];
const LOGGER_METHODS: [&str; 7] = ["debug", "info", "warn", "error", "fatal", "trace", "log"];
const TEST_FRAMEWORKS: [(&str, &str); 6] = [
    ("jest", "jest"),
    ("@jest/globals", "jest"),
    ("vitest", "vitest"),
    ("mocha", "mocha"),
    ("node:test", "node_test"),
    ("ava", "ava"),
];
const LIBRARIES: [(&str, &str, &str); 24] = [
    ("http", "axios", "axios"),
    ("http", "got", "got"),
    ("http", "node-fetch", "node-fetch"),
    ("http", "ky", "ky"),
    ("http", "undici", "undici"),
    ("http", "superagent", "superagent"),
    ("validation", "zod", "zod"),
    ("validation", "yup", "yup"),
    ("validation", "joi", "joi"),
    ("validation", "ajv", "ajv"),
    ("validation", "valibot", "valibot"),
    ("web", "express", "express"),
    ("web", "fastify", "fastify"),
    ("web", "koa", "koa"),
    ("web", "hono", "hono"),
    ("web", "@nestjs/core", "nestjs"),
    ("orm", "@prisma/client", "prisma"),
    ("orm", "typeorm", "typeorm"),
    ("orm", "sequelize", "sequelize"),
    ("orm", "mongoose", "mongoose"),
    ("orm", "drizzle-orm", "drizzle"),
    ("state", "redux", "redux"),
    ("state", "zustand", "zustand"),
    ("state", "mobx", "mobx"),
];

static SNAKE: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"^[a-z][a-z0-9]*(_[a-z0-9]+)+$").unwrap());
static CAMEL: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"^[a-z]+([A-Z][a-z0-9]*)+$").unwrap());
static PASCAL: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"^[A-Z][a-zA-Z0-9]*$").unwrap());
static UPPER: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"^[A-Z][A-Z0-9]*(_[A-Z0-9]+)*$").unwrap());
static KEBAB: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"^[a-z][a-z0-9]*(-[a-z0-9]+)+$").unwrap());
static PASCAL_FILE: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"^[A-Z][a-z0-9]+([A-Z][a-z0-9]*)*$").unwrap());

/// The style counts of a parsed file; `typescript` turns on the groups that need type syntax.
pub fn style_of(syntax: &Syntax, path: &str, content: &str, typescript: bool) -> Groups {
    let mut reader = Reader {
        syntax,
        typescript,
        groups: HashMap::new(),
        fetch: false,
    };
    reader.read_file_name(path);
    let loc = text::count_lines(content);
    reader.count(
        "es.file.lines",
        &(loc / FILE_BUCKET * FILE_BUCKET).to_string(),
    );
    reader.read_constants();
    for node in syntax.walk() {
        reader.read(node);
    }
    if reader.fetch {
        reader.count("es.libs.http", "fetch");
    }
    reader.groups
}

struct Reader<'a> {
    syntax: &'a Syntax<'a>,
    typescript: bool,
    groups: Groups,
    fetch: bool, // counted once per file, not per call
}

impl Reader<'_> {
    fn count(&mut self, group: &str, option: &str) {
        *self
            .groups
            .entry(group.to_string())
            .or_default()
            .entry(option.to_string())
            .or_insert(0) += 1;
    }

    fn text(&self, node: Node) -> &str {
        self.syntax.text(node)
    }

    fn read(&mut self, node: Node) {
        match node.kind() {
            "function_declaration" | "generator_function_declaration" | "method_definition" => {
                self.function(node, node);
            }
            "variable_declarator" => {
                if let Some(value) = node.child_by_field_name("value") {
                    if is_function_value(value) {
                        self.function(value, node);
                    }
                }
            }
            "public_field_definition" | "field_definition" => {
                if let Some(value) = node.child_by_field_name("value") {
                    if is_function_value(value) {
                        self.function(value, node);
                    }
                }
            }
            "class_declaration" => self.class(node),
            "import_statement" => self.import(node),
            "export_statement" => {
                let default = children(node)
                    .iter()
                    .any(|c| c.kind() == "default" && !c.is_named());
                self.count("es.exports", if default { "default" } else { "named" });
            }
            "call_expression" => self.call(node),
            "catch_clause" => self.catch(node),
            "throw_statement" => self.throw(node),
            "template_string" => {
                if children(node)
                    .iter()
                    .any(|c| c.kind() == "template_substitution")
                {
                    self.count("es.strings.format", "template");
                }
            }
            "binary_expression" => self.binary(node),
            "interface_declaration" if self.typescript => {
                self.count("es.types.declaration", "interface");
            }
            "type_alias_declaration" if self.typescript => {
                let object = node
                    .child_by_field_name("value")
                    .is_some_and(|v| v.kind() == "object_type");
                if object {
                    self.count("es.types.declaration", "type");
                }
            }
            "predefined_type" if self.typescript => match self.text(node) {
                "any" => self.count("es.types.any", "any"),
                "unknown" => self.count("es.types.any", "unknown"),
                _ => {}
            },
            _ => {}
        }
    }

    // ------------------------------------------------------------ names

    fn read_file_name(&mut self, path: &str) {
        let stem = Path::new(path)
            .file_name()
            .and_then(|n| n.to_str())
            .and_then(|n| n.split('.').next())
            .unwrap_or("");
        let style = if KEBAB.is_match(stem) {
            "kebab"
        } else if SNAKE.is_match(stem) {
            "snake"
        } else if CAMEL.is_match(stem) {
            "camel"
        } else if PASCAL_FILE.is_match(stem) {
            "pascal"
        } else {
            return; // a lone lowercase word says nothing
        };
        self.count("es.naming.file", style);
    }

    fn case(&mut self, group: &str, name: &str) {
        let name = name.trim_start_matches(['_', '$', '#']);
        if SNAKE.is_match(name) {
            self.count(group, "snake");
        } else if CAMEL.is_match(name) {
            self.count(group, "camel");
        }
    }

    fn class(&mut self, node: Node) {
        let Some(name) = node.child_by_field_name("name") else {
            return;
        };
        let name = self.text(name).to_string();
        if PASCAL.is_match(&name) {
            self.count("es.naming.class", "pascal");
        } else if name.contains('_') || name.chars().all(|c| !c.is_uppercase()) {
            self.count("es.naming.class", "other");
        }
    }

    /// Top-level `const NAME = <literal>`, bare or exported.
    fn read_constants(&mut self) {
        for statement in children(self.syntax.root()) {
            let declaration = if statement.kind() == "export_statement" {
                children(statement)
                    .into_iter()
                    .find(|c| c.kind() == "lexical_declaration")
            } else {
                Some(statement)
            };
            let Some(declaration) = declaration.filter(|d| d.kind() == "lexical_declaration")
            else {
                continue;
            };
            if !children(declaration).iter().any(|c| c.kind() == "const") {
                continue;
            }
            for declarator in children(declaration) {
                let literal = declarator
                    .child_by_field_name("value")
                    .is_some_and(is_literal);
                let name = declarator
                    .child_by_field_name("name")
                    .filter(|n| n.kind() == "identifier");
                if let (true, Some(name)) = (literal, name) {
                    let name = self.text(name).trim_start_matches(['_', '$']).to_string();
                    if UPPER.is_match(&name) {
                        self.count("es.naming.constant", "upper");
                    } else if CAMEL.is_match(&name) {
                        self.count("es.naming.constant", "camel");
                    }
                }
            }
        }
    }

    // -------------------------------------------------------- functions

    /// A named function: `function` is the node that has the parameters and body, `owner` the one with the name.
    fn function(&mut self, function: Node, owner: Node) {
        let Some(name) = owner
            .child_by_field_name("name")
            .or_else(|| owner.child_by_field_name("property"))
        else {
            return;
        };
        let name = self.text(name).to_string();
        if name == "constructor" {
            return;
        }
        if matches!(owner.kind(), "variable_declarator") && function.kind() == "function" {
            return;
        }
        self.case("es.naming.function", &name);
        let params = self.parameters(function);
        self.count("es.function.params", &params.min(LENGTH_CAP).to_string());
        let lines = function.end_position().row - function.start_position().row + 1;
        self.count("es.function.lines", &lines.min(LENGTH_CAP).to_string());
        if self.typescript {
            let returns = function.child_by_field_name("return_type").is_some();
            self.count(
                "es.types.returns",
                if returns { "annotated" } else { "bare" },
            );
        }
    }

    /// The number of parameters (not `this`); in TypeScript each is counted as typed or bare.
    fn parameters(&mut self, function: Node) -> usize {
        let Some(list) = function.child_by_field_name("parameters") else {
            return usize::from(function.child_by_field_name("parameter").is_some());
        };
        let mut count = 0;
        for param in children(list).into_iter().filter(|p| p.is_named()) {
            if param.kind() == "comment" {
                continue;
            }
            if let Some(pattern) = param.child_by_field_name("pattern") {
                if self.text(pattern) == "this" {
                    continue;
                }
            }
            count += 1;
            if self.typescript {
                let typed = param.child_by_field_name("type").is_some();
                self.count("es.types.params", if typed { "annotated" } else { "bare" });
            }
        }
        count
    }

    // ---------------------------------------------------------- imports

    fn import(&mut self, node: Node) {
        self.count("es.imports.module", "esm");
        if let Some(source) = node.child_by_field_name("source") {
            let module = self.module_of(source);
            self.module(&module);
        }
        if !self.typescript {
            return;
        }
        let statement_level = children(node)
            .iter()
            .any(|c| c.kind() == "type" && !c.is_named());
        let inline = children(node)
            .into_iter()
            .flat_map(children)
            .flat_map(children)
            .any(|spec| {
                spec.kind() == "import_specifier"
                    && children(spec)
                        .iter()
                        .any(|c| c.kind() == "type" && !c.is_named())
            });
        if statement_level {
            self.count("es.imports.type_only", "statement");
        } else if inline {
            self.count("es.imports.type_only", "inline");
        }
    }

    fn module_of(&self, string: Node) -> String {
        children(string)
            .iter()
            .filter(|c| c.kind() == "string_fragment")
            .map(|c| self.text(*c))
            .collect()
    }

    /// Where a module comes from, which test framework it is and which library family it serves.
    fn module(&mut self, module: &str) {
        if module.is_empty() {
            return;
        }
        let relative = module.starts_with('.');
        self.count(
            "es.imports.relative",
            if relative { "relative" } else { "package" },
        );
        if relative {
            return;
        }
        let root = package_name(module);
        if let Some((_, framework)) = TEST_FRAMEWORKS
            .iter()
            .find(|(name, _)| *name == root || *name == module)
        {
            self.count("es.tests.framework", framework);
        }
        if let Some((family, _, label)) = LIBRARIES.iter().find(|(_, name, _)| *name == root) {
            self.count(&format!("es.libs.{family}"), label);
        }
    }

    // ------------------------------------------------------- statements

    fn call(&mut self, node: Node) {
        let Some(function) = node.child_by_field_name("function") else {
            return;
        };
        match function.kind() {
            "identifier" => match self.text(function) {
                "require" => self.require(node),
                "fetch" => self.fetch = true,
                _ => {}
            },
            "member_expression" => {
                let (Some(object), Some(property)) = (
                    function.child_by_field_name("object"),
                    function.child_by_field_name("property"),
                ) else {
                    return;
                };
                let (object, property) = (self.text(object), self.text(property));
                if object == "console" && CONSOLE_METHODS.contains(&property) {
                    self.count("es.output.channel", "console");
                } else if LOGGERS.contains(&object) && LOGGER_METHODS.contains(&property) {
                    self.count("es.output.channel", "logger");
                }
            }
            _ => {}
        }
    }

    fn require(&mut self, node: Node) {
        let first = node
            .child_by_field_name("arguments")
            .and_then(|a| children(a).into_iter().find(|c| c.is_named()));
        if let Some(arg) = first.filter(|a| a.kind() == "string") {
            self.count("es.imports.module", "require");
            let module = self.module_of(arg);
            self.module(&module);
        }
    }

    fn catch(&mut self, node: Node) {
        let empty = node.child_by_field_name("body").is_some_and(|body| {
            children(body)
                .iter()
                .all(|c| !c.is_named() || c.kind() == "comment")
        });
        let option = if empty {
            "empty"
        } else if node.child_by_field_name("type").is_some() {
            "typed"
        } else {
            "untyped"
        };
        self.count("es.errors.catch", option);
    }

    fn throw(&mut self, node: Node) {
        let Some(thrown) = children(node).into_iter().find(|c| c.is_named()) else {
            return;
        };
        let option = match thrown.kind() {
            "new_expression" => {
                let constructor = thrown
                    .child_by_field_name("constructor")
                    .map(|c| self.text(c))
                    .unwrap_or("");
                if constructor.ends_with("Error") || constructor.ends_with("Exception") {
                    "error_class"
                } else {
                    "other"
                }
            }
            "string" | "template_string" => "string",
            _ => "other",
        };
        self.count("es.errors.throw", option);
    }

    fn binary(&mut self, node: Node) {
        let plus = node
            .child_by_field_name("operator")
            .is_some_and(|op| self.text(op) == "+");
        let text_operand = ["left", "right"].iter().any(|side| {
            node.child_by_field_name(side)
                .is_some_and(|n| matches!(n.kind(), "string" | "template_string"))
        });
        if plus && text_operand {
            self.count("es.strings.format", "concat");
        }
    }
}

fn is_function_value(node: Node) -> bool {
    matches!(node.kind(), "arrow_function" | "function_expression")
}

fn is_literal(node: Node) -> bool {
    matches!(
        node.kind(),
        "number"
            | "string"
            | "template_string"
            | "array"
            | "object"
            | "true"
            | "false"
            | "null"
            | "regex"
    )
}

/// `axios` for `axios/lib/x`, `@nestjs/core` for `@nestjs/core/y`, `node:test` unchanged.
fn package_name(module: &str) -> &str {
    if module.starts_with("node:") {
        return module;
    }
    let mut parts = module.splitn(3, '/');
    let first = parts.next().unwrap_or("");
    if first.starts_with('@') {
        let end = first.len() + 1 + parts.next().map_or(0, str::len);
        &module[..end.min(module.len())]
    } else {
        first
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use tree_sitter::Parser;

    fn groups(path: &str, source: &str) -> Groups {
        let typescript = path.ends_with(".ts");
        let language = if typescript {
            tree_sitter_typescript::LANGUAGE_TYPESCRIPT.into()
        } else {
            tree_sitter_javascript::LANGUAGE.into()
        };
        let mut parser = Parser::new();
        let syntax = Syntax::parse(&mut parser, &language, source).unwrap();
        style_of(&syntax, path, source, typescript)
    }

    fn count(groups: &Groups, group: &str, option: &str) -> u64 {
        groups
            .get(group)
            .and_then(|g| g.get(option))
            .copied()
            .unwrap_or(0)
    }

    #[test]
    fn names_are_counted_by_case() {
        let g = groups(
            "user-store.js",
            "const MAX_SIZE = 3;\nconst retryCount = 1;\nfunction fetchUser() {}\nconst load_all = () => 1;\nclass UserStore {}\n",
        );
        assert_eq!(count(&g, "es.naming.constant", "upper"), 1);
        assert_eq!(count(&g, "es.naming.constant", "camel"), 1);
        assert_eq!(count(&g, "es.naming.function", "camel"), 1);
        assert_eq!(count(&g, "es.naming.function", "snake"), 1);
        assert_eq!(count(&g, "es.naming.class", "pascal"), 1);
        assert_eq!(count(&g, "es.naming.file", "kebab"), 1);
    }

    #[test]
    fn imports_modules_and_libraries_are_counted() {
        let g = groups(
            "a.js",
            "import axios from 'axios';\nimport { x } from './x';\nconst z = require('zod');\nfetch('/a'); fetch('/b');\n",
        );
        assert_eq!(count(&g, "es.imports.module", "esm"), 2);
        assert_eq!(count(&g, "es.imports.module", "require"), 1);
        assert_eq!(count(&g, "es.imports.relative", "relative"), 1);
        assert_eq!(count(&g, "es.libs.http", "axios"), 1);
        assert_eq!(count(&g, "es.libs.http", "fetch"), 1);
        assert_eq!(count(&g, "es.libs.validation", "zod"), 1);
    }

    #[test]
    fn typescript_types_are_counted() {
        let g = groups(
            "a.ts",
            "import type { A } from './a';\nimport { type B, C } from './b';\ninterface I { x: number }\ntype T = { y: any };\nfunction f(a: string, b): void {}\nfunction g(c: unknown) { return 1 }\n",
        );
        assert_eq!(count(&g, "es.imports.type_only", "statement"), 1);
        assert_eq!(count(&g, "es.imports.type_only", "inline"), 1);
        assert_eq!(count(&g, "es.types.declaration", "interface"), 1);
        assert_eq!(count(&g, "es.types.declaration", "type"), 1);
        assert_eq!(count(&g, "es.types.any", "any"), 1);
        assert_eq!(count(&g, "es.types.params", "annotated"), 2);
        assert_eq!(count(&g, "es.types.params", "bare"), 1);
        assert_eq!(count(&g, "es.types.returns", "annotated"), 1);
        assert_eq!(count(&g, "es.types.returns", "bare"), 1);
    }

    #[test]
    fn errors_output_and_strings_are_counted() {
        let g = groups(
            "a.js",
            "try { a() } catch (e) { console.error(e) }\ntry { b() } catch (e) {}\nthrow new TypeError('x');\nthrow 'bad';\nlogger.info('x');\nconst s = `a${b}` + 'c';\n",
        );
        assert_eq!(count(&g, "es.errors.catch", "untyped"), 1);
        assert_eq!(count(&g, "es.errors.catch", "empty"), 1);
        assert_eq!(count(&g, "es.errors.throw", "error_class"), 1);
        assert_eq!(count(&g, "es.errors.throw", "string"), 1);
        assert_eq!(count(&g, "es.output.channel", "console"), 1);
        assert_eq!(count(&g, "es.output.channel", "logger"), 1);
        assert_eq!(count(&g, "es.strings.format", "template"), 1);
        assert_eq!(count(&g, "es.strings.format", "concat"), 1);
    }

    #[test]
    fn exports_tests_and_sizes_are_counted() {
        let g = groups(
            "a.js",
            "import { it } from 'vitest';\nexport default function main() {}\nexport const x = 1;\n",
        );
        assert_eq!(count(&g, "es.exports", "default"), 1);
        assert_eq!(count(&g, "es.exports", "named"), 1);
        assert_eq!(count(&g, "es.tests.framework", "vitest"), 1);
        assert_eq!(count(&g, "es.file.lines", "0"), 1);
        assert_eq!(count(&g, "es.function.params", "0"), 1);
    }

    #[test]
    fn scoped_package_names_are_kept_whole() {
        assert_eq!(package_name("@nestjs/core/x"), "@nestjs/core");
        assert_eq!(package_name("axios/lib/a"), "axios");
        assert_eq!(package_name("node:test"), "node:test");
    }
}
