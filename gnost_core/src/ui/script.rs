//! Counts of the classes in JavaScript and TypeScript files (React and the like): `className` attributes,
//! calls to class helpers (`cn`, `clsx`, `cva`), and the UI libraries a file imports. Counts only.

use std::collections::BTreeSet;

use tree_sitter::Node;

use super::classes;
use crate::common::syntax::{children, Syntax};
use crate::common::Groups;
use crate::ecmascript;

const HELPERS: &[&str] = &[
    "cn",
    "clsx",
    "classnames",
    "classNames",
    "cx",
    "cva",
    "twMerge",
    "twJoin",
    "tv",
];
const CLASS_ATTRIBUTES: &[&str] = &["className", "class"];
const LIBRARIES: &[(&str, &str)] = &[
    ("@radix-ui/", "radix"),
    ("@headlessui/", "headlessui"),
    ("@mui/", "mui"),
    ("@chakra-ui/", "chakra"),
    ("@mantine/", "mantine"),
    ("react-aria", "react-aria"),
    ("@ark-ui/", "ark"),
    ("flowbite", "flowbite"),
    ("@nextui-org/", "nextui"),
    ("@heroui/", "heroui"),
];

fn count(groups: &mut Groups, group: &str, option: &str) {
    *groups
        .entry(group.to_string())
        .or_default()
        .entry(option.to_string())
        .or_insert(0) += 1;
}

/// The words of a template's static parts; a word touching a `${}` is only part of a class, so it goes.
fn template_words<'s>(syntax: &Syntax<'s>, node: Node, lists: &mut Vec<Vec<&'s str>>) {
    let kids = children(node);
    let mut words: Vec<&'s str> = Vec::new();
    for (at, kid) in kids.iter().enumerate() {
        match kid.kind() {
            "string_fragment" => {
                let text = syntax.text(*kid);
                let mut part: Vec<&'s str> = text.split_whitespace().collect();
                let after = at > 0 && kids[at - 1].kind() == "template_substitution";
                let before = kids
                    .get(at + 1)
                    .is_some_and(|k| k.kind() == "template_substitution");
                if after && !text.starts_with(char::is_whitespace) && !part.is_empty() {
                    part.remove(0);
                }
                if before && !text.ends_with(char::is_whitespace) {
                    part.pop();
                }
                words.extend(part);
            }
            "template_substitution" => string_lists(syntax, *kid, lists),
            _ => {}
        }
    }
    lists.push(words);
}

/// Every string literal under a node as its own list of words, in source order.
fn string_lists<'s>(syntax: &Syntax<'s>, node: Node, lists: &mut Vec<Vec<&'s str>>) {
    let mut stack = vec![node];
    while let Some(current) = stack.pop() {
        match current.kind() {
            "string" => {
                let words = children(current)
                    .into_iter()
                    .filter(|c| c.kind() == "string_fragment")
                    .flat_map(|c| syntax.text(c).split_whitespace())
                    .collect();
                lists.push(words);
            }
            "template_string" => template_words(syntax, current, lists),
            _ => stack.extend(children(current).into_iter().rev()),
        }
    }
}

/// The words of a `className="..."` or `className={...}` attribute, as one list.
fn attribute_words<'s>(syntax: &Syntax<'s>, node: Node) -> Option<Vec<&'s str>> {
    let kids = children(node);
    let name = kids.first().filter(|k| k.kind() == "property_identifier")?;
    if !CLASS_ATTRIBUTES.contains(&syntax.text(*name)) {
        return None;
    }
    let mut lists = Vec::new();
    string_lists(syntax, *kids.last()?, &mut lists);
    let words: Vec<&str> = lists.into_iter().flatten().collect();
    (!words.is_empty()).then_some(words)
}

fn helper_name<'s>(syntax: &Syntax<'s>, node: Node) -> Option<&'s str> {
    let function = node.child_by_field_name("function")?;
    let name = syntax.text(function);
    (function.kind() == "identifier" && HELPERS.contains(&name)).then_some(name)
}

fn library_of(target: &str) -> Option<&'static str> {
    if target == "antd" || target.starts_with("antd/") {
        return Some("antd");
    }
    if target.contains("components/ui/") {
        return Some("shadcn");
    }
    LIBRARIES
        .iter()
        .find(|(prefix, _)| target.starts_with(prefix))
        .map(|(_, name)| *name)
}

/// Count the classes, helpers and libraries of one parsed file.
pub fn read(groups: &mut Groups, syntax: &Syntax) {
    let mut covered = 0; // end of the last className attribute: helpers inside it are not read twice
    for node in syntax.walk() {
        match node.kind() {
            "jsx_attribute" => {
                if let Some(words) = attribute_words(syntax, node) {
                    classes::read_list(groups, &words, true);
                    covered = node.end_byte();
                }
            }
            "call_expression" => {
                let Some(name) = helper_name(syntax, node) else {
                    continue;
                };
                count(groups, "ui.helper", name);
                if node.start_byte() >= covered {
                    let mut lists = Vec::new();
                    if let Some(arguments) = node.child_by_field_name("arguments") {
                        string_lists(syntax, arguments, &mut lists);
                    }
                    for words in lists {
                        classes::read_list(groups, &words, false);
                    }
                }
            }
            _ => {}
        }
    }
    let used: BTreeSet<&str> = ecmascript::imports(syntax)
        .iter()
        .filter_map(|(target, _)| library_of(target))
        .collect();
    for library in used {
        count(groups, "ui.library", library);
    }
}

#[cfg(test)]
mod tests {
    use tree_sitter::Parser;

    use super::*;
    use crate::source::Grammar;

    fn read_source(path: &str, source: &str) -> Groups {
        let grammar = Grammar::of(path).unwrap();
        let mut parser = Parser::new();
        let syntax = Syntax::parse(&mut parser, &grammar.language(), source).unwrap();
        let mut groups = Groups::new();
        read(&mut groups, &syntax);
        groups
    }

    fn get(groups: &Groups, group: &str, option: &str) -> u64 {
        groups
            .get(group)
            .and_then(|g| g.get(option))
            .copied()
            .unwrap_or(0)
    }

    #[test]
    fn class_name_strings_are_one_list_each() {
        let g = read_source(
            "a.jsx",
            "const a = <div className=\"flex p-4\"><p className={'text-sm'} /></div>;",
        );
        assert_eq!(get(&g, "ui.length", "2"), 1);
        assert_eq!(get(&g, "ui.length", "1"), 1);
    }

    #[test]
    fn a_helper_inside_class_name_is_one_list() {
        let source = "const a = <div className={cn('flex p-4', active && 'bg-red-500', { 'text-sm': big })} />;";
        let g = read_source("a.tsx", source);
        assert_eq!(get(&g, "ui.length", "4"), 1);
        assert_eq!(get(&g, "ui.helper", "cn"), 1);
    }

    #[test]
    fn a_helper_outside_class_name_reads_each_string() {
        let source = "const button = cva('inline-flex p-2', { variants: { size: { sm: 'text-sm', lg: 'text-lg' } } });";
        let g = read_source("a.ts", source);
        assert_eq!(get(&g, "ui.helper", "cva"), 1);
        assert_eq!(get(&g, "ui.family", "text-size"), 2);
        assert!(!g.contains_key("ui.length"));
    }

    #[test]
    fn a_class_touching_a_substitution_is_dropped() {
        let g = read_source(
            "a.jsx",
            "const a = <div className={`flex bg-${color}-500 p-4`} />;",
        );
        assert_eq!(get(&g, "ui.length", "2"), 1);
        assert_eq!(get(&g, "ui.family", "background"), 0);
    }

    #[test]
    fn libraries_are_counted_once_per_file() {
        let source = "import * as D from '@radix-ui/react-dialog';\nimport * as P from '@radix-ui/react-popover';\nimport { Button } from '@/components/ui/button';\nimport x from 'antd';\n";
        let g = read_source("a.tsx", source);
        assert_eq!(get(&g, "ui.library", "radix"), 1);
        assert_eq!(get(&g, "ui.library", "shadcn"), 1);
        assert_eq!(get(&g, "ui.library", "antd"), 1);
    }

    #[test]
    fn other_attributes_are_not_classes() {
        let g = read_source(
            "a.jsx",
            "const a = <div id=\"flex p-4\" data-class=\"grid\" />;",
        );
        assert!(!g.contains_key("ui.length"));
    }
}
