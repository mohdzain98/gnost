//! Counts of one stylesheet (CSS, SCSS, or the `<style>` of a component): custom properties, how colours
//! and lengths are written, `@apply`, and which flavour of Tailwind the file uses. Counts only.

use std::sync::LazyLock;

use regex::Regex;

use super::classes;
use crate::common::Groups;

const COLOR_PROPERTIES: &[&str] = &[
    "color",
    "background",
    "background-color",
    "border-color",
    "border",
    "outline-color",
    "fill",
    "stroke",
    "accent-color",
    "caret-color",
];
// A 1px border is px by habit, not a choice between units.
const FIXED_UNIT_PREFIXES: &[&str] = &[
    "border",
    "outline",
    "box-shadow",
    "text-shadow",
    "stroke",
    "filter",
    "backdrop-filter",
];

static COMMENT: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"(?s)/\*.*?\*/").unwrap());
static LINE_COMMENT: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"(?m)^\s*//.*$").unwrap());
static DECLARATION: LazyLock<Regex> = LazyLock::new(|| {
    Regex::new(r"(?m)(?:^|[;{\s])(-{0,2}[a-zA-Z][a-zA-Z0-9_-]*)\s*:\s*([^;{}\n]+)").unwrap()
});
static VAR_DEF: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"(?m)(?:^|[;{\s])--([a-zA-Z0-9_-]+)\s*:").unwrap());
static HEX: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"#[0-9a-fA-F]{3,8}\b").unwrap());
static COLOR_FUNCTION: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"\b(?:rgba?|hsla?|oklch|oklab|lab|lch|hwb|color)\(").unwrap());
static UNIT: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"(?:^|[\s(,/+*-])\d*\.?\d+(px|rem|em|vh|vw|%)").unwrap());
static APPLY: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"@apply\s+([^;}]+)").unwrap());
static TAILWIND_V4: LazyLock<Regex> = LazyLock::new(|| {
    Regex::new(r#"@import\s+["']tailwindcss|@theme\b|@source\b|@plugin\b|@utility\b"#).unwrap()
});
static TAILWIND_V3: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"@tailwind\s+(?:base|components|utilities)").unwrap());

fn count(groups: &mut Groups, group: &str, option: &str) {
    *groups
        .entry(group.to_string())
        .or_default()
        .entry(option.to_string())
        .or_insert(0) += 1;
}

fn flavor(path: &str, text: &str) -> &'static str {
    if TAILWIND_V4.is_match(text) {
        "tailwind_v4"
    } else if TAILWIND_V3.is_match(text) {
        "tailwind_v3"
    } else if path.contains(".module.") {
        "css_module"
    } else if path.ends_with(".scss") || path.ends_with(".sass") {
        "scss"
    } else {
        "plain"
    }
}

fn color_form(value: &str) -> Option<&'static str> {
    if value.contains("var(--") {
        Some("token")
    } else if HEX.is_match(value) {
        Some("hex")
    } else if COLOR_FUNCTION.is_match(value) {
        Some("function")
    } else {
        None
    }
}

fn unit_name(unit: &str) -> &'static str {
    match unit {
        "px" => "px",
        "rem" => "rem",
        "em" => "em",
        "%" => "percent",
        _ => "viewport",
    }
}

fn read_declarations(groups: &mut Groups, text: &str) {
    for found in DECLARATION.captures_iter(text) {
        let (property, value) = (found[1].to_ascii_lowercase(), found[2].trim());
        if property.starts_with("--") {
            continue; // a token definition, not a use
        }
        if COLOR_PROPERTIES.contains(&property.as_str()) {
            if let Some(form) = color_form(value) {
                count(groups, "ui.css.color", form);
            }
        }
        if FIXED_UNIT_PREFIXES.iter().any(|p| property.starts_with(p)) {
            continue;
        }
        for unit in UNIT.captures_iter(value) {
            count(groups, "ui.css.unit", unit_name(&unit[1]));
        }
    }
}

/// Count one stylesheet; `path` only decides the flavour (a module, SCSS).
pub fn read(groups: &mut Groups, path: &str, source: &str) {
    let text = COMMENT.replace_all(source, " ");
    let text = LINE_COMMENT.replace_all(&text, " ");
    count(groups, "ui.css.flavor", flavor(path, &text));
    for found in VAR_DEF.captures_iter(&text) {
        let name = found[1].to_ascii_lowercase();
        count(
            groups,
            "ui.css.var",
            name.split('-').next().unwrap_or(&name),
        );
    }
    let without_media: String = text
        .lines()
        .filter(|line| !line.trim_start().starts_with('@'))
        .collect::<Vec<_>>()
        .join("\n");
    read_declarations(groups, &without_media);
    for found in APPLY.captures_iter(&text) {
        count(groups, "ui.css.apply", "apply");
        let words: Vec<&str> = found[1].split_whitespace().collect();
        classes::read_list(groups, &words, false);
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn read_css(path: &str, source: &str) -> Groups {
        let mut groups = Groups::new();
        read(&mut groups, path, source);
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
    fn custom_properties_are_counted_by_their_first_word() {
        let g = read_css(
            "a.css",
            ":root { --color-brand: #fff; --color-ink: #000; --radius: 4px; }",
        );
        assert_eq!(get(&g, "ui.css.var", "color"), 2);
        assert_eq!(get(&g, "ui.css.var", "radius"), 1);
        assert_eq!(get(&g, "ui.css.color", "hex"), 0); // a definition is not a use
    }

    #[test]
    fn colours_are_tokens_hex_or_functions() {
        let g = read_css(
            "a.css",
            ".a { color: var(--ink); background: #fff; border-color: rgb(1 2 3); fill: none; }",
        );
        assert_eq!(get(&g, "ui.css.color", "token"), 1);
        assert_eq!(get(&g, "ui.css.color", "hex"), 1);
        assert_eq!(get(&g, "ui.css.color", "function"), 1);
    }

    #[test]
    fn units_skip_borders_and_media_queries() {
        let source = "@media (min-width: 768px) {\n.a { padding: 1rem 2px; margin: 0 auto; width: 50%; border: 1px solid red; }\n}";
        let g = read_css("a.css", source);
        assert_eq!(get(&g, "ui.css.unit", "rem"), 1);
        assert_eq!(get(&g, "ui.css.unit", "px"), 1);
        assert_eq!(get(&g, "ui.css.unit", "percent"), 1);
    }

    #[test]
    fn apply_counts_its_classes_too() {
        let g = read_css("a.css", ".btn { @apply flex p-4 text-sm; }");
        assert_eq!(get(&g, "ui.css.apply", "apply"), 1);
        assert_eq!(get(&g, "ui.family", "padding"), 1);
        assert!(!g.contains_key("ui.length"));
    }

    #[test]
    fn the_flavour_is_found_from_the_directives() {
        assert_eq!(
            get(
                &read_css("a.css", "@import \"tailwindcss\";"),
                "ui.css.flavor",
                "tailwind_v4"
            ),
            1
        );
        assert_eq!(
            get(
                &read_css("a.css", "@tailwind base;"),
                "ui.css.flavor",
                "tailwind_v3"
            ),
            1
        );
        assert_eq!(
            get(
                &read_css("a.module.css", ".a{}"),
                "ui.css.flavor",
                "css_module"
            ),
            1
        );
        assert_eq!(get(&read_css("a.scss", ".a{}"), "ui.css.flavor", "scss"), 1);
        assert_eq!(get(&read_css("a.css", ".a{}"), "ui.css.flavor", "plain"), 1);
    }

    #[test]
    fn comments_are_not_read() {
        let g = read_css(
            "a.css",
            "/* color: #fff; --x: 1; */\n// @apply flex;\n.a { color: var(--ink); }",
        );
        assert_eq!(get(&g, "ui.css.color", "hex"), 0);
        assert!(!g.contains_key("ui.css.var"));
        assert!(!g.contains_key("ui.css.apply"));
    }
}
