//! Counts of the classes in HTML-like files (HTML, Vue, Svelte, Astro): the static `class="..."` values,
//! and the stylesheets in their `<style>` blocks. Counts only.

use std::sync::LazyLock;

use regex::Regex;

use super::{classes, css};
use crate::common::Groups;

static CLASS_ATTR: LazyLock<Regex> = LazyLock::new(|| {
    Regex::new(r#"(?s)(?:^|[\s<"'])(?:class|className)\s*=\s*(?:"([^"]*)"|'([^']*)')"#).unwrap()
});
static DYNAMIC: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"(?s)\{\{.*?\}\}|\{[^}]*\}").unwrap());
static STYLE: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"(?is)<style[^>]*>(.*?)</style>").unwrap());

/// Count every static class list and style block of one file.
pub fn read(groups: &mut Groups, path: &str, source: &str) {
    for found in CLASS_ATTR.captures_iter(source) {
        let value = found
            .get(1)
            .or_else(|| found.get(2))
            .map_or("", |m| m.as_str());
        let value = DYNAMIC.replace_all(value, " ");
        let words: Vec<&str> = value.split_whitespace().collect();
        classes::read_list(groups, &words, true);
    }
    for found in STYLE.captures_iter(source) {
        css::read(groups, path, &found[1]);
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn get(groups: &Groups, group: &str, option: &str) -> u64 {
        groups
            .get(group)
            .and_then(|g| g.get(option))
            .copied()
            .unwrap_or(0)
    }

    #[test]
    fn each_class_attribute_is_one_list() {
        let mut g = Groups::new();
        read(
            &mut g,
            "a.html",
            "<div class=\"flex p-4\"><p class='text-sm'></p></div>",
        );
        assert_eq!(get(&g, "ui.length", "2"), 1);
        assert_eq!(get(&g, "ui.length", "1"), 1);
        assert_eq!(get(&g, "ui.layout", "flex"), 1);
    }

    #[test]
    fn dynamic_parts_are_dropped() {
        let mut g = Groups::new();
        read(
            &mut g,
            "a.svelte",
            "<div class=\"flex {active ? 'a' : 'b'} p-2\"></div>",
        );
        assert_eq!(get(&g, "ui.length", "2"), 1);
    }

    #[test]
    fn style_blocks_are_read_as_css() {
        let mut g = Groups::new();
        read(
            &mut g,
            "a.vue",
            "<template></template><style>.a { color: #fff; }</style>",
        );
        assert_eq!(get(&g, "ui.css.color", "hex"), 1);
    }

    #[test]
    fn data_class_attributes_are_not_class_lists() {
        let mut g = Groups::new();
        read(
            &mut g,
            "a.html",
            "<div data-class=\"flex\" subclass=\"grid\"></div>",
        );
        assert!(!g.contains_key("ui.length"));
    }
}
