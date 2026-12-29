//! Counts of one list of Tailwind classes (one element, one `cn(...)` call, one `@apply`): the utility
//! families, spacing, colour sources, variants, layout and the order of variants. Counts only, never the
//! class names themselves.

use crate::common::Groups;

const MAX_TOKEN: usize = 80;
const LENGTH_CAP: usize = 60; // longer lists share one bucket
const PALETTES: &[&str] = &[
    "slate", "gray", "zinc", "neutral", "stone", "red", "orange", "amber", "yellow", "lime",
    "green", "emerald", "teal", "cyan", "sky", "blue", "indigo", "violet", "purple", "fuchsia",
    "pink", "rose",
];
const COLOR_KEYWORDS: &[&str] = &["white", "black", "transparent", "current", "inherit"];
const TEXT_SIZES: &[&str] = &[
    "xs", "sm", "base", "lg", "xl", "2xl", "3xl", "4xl", "5xl", "6xl", "7xl", "8xl", "9xl",
];
const FONT_WEIGHTS: &[&str] = &[
    "thin",
    "extralight",
    "light",
    "normal",
    "medium",
    "semibold",
    "bold",
    "extrabold",
    "black",
];
const BREAKPOINTS: &[&str] = &["sm", "md", "lg", "xl", "2xl"];
// Longest first, so `gap-x` wins over `gap` and `min-w` over `m`.
const PREFIXES: &[&str] = &[
    "pointer-events",
    "line-clamp",
    "grid-cols",
    "grid-rows",
    "space-x",
    "space-y",
    "backdrop",
    "whitespace",
    "translate",
    "transition",
    "decoration",
    "min-w",
    "min-h",
    "max-w",
    "max-h",
    "gap-x",
    "gap-y",
    "tracking",
    "duration",
    "overflow",
    "justify",
    "leading",
    "outline",
    "opacity",
    "rounded",
    "content",
    "columns",
    "animate",
    "basis",
    "shrink",
    "shadow",
    "border",
    "divide",
    "inset",
    "bottom",
    "cursor",
    "select",
    "stroke",
    "object",
    "aspect",
    "rotate",
    "scale",
    "skew",
    "place",
    "items",
    "right",
    "float",
    "clear",
    "break",
    "order",
    "delay",
    "fill",
    "list",
    "grow",
    "self",
    "font",
    "text",
    "ring",
    "flex",
    "left",
    "from",
    "size",
    "ease",
    "gap",
    "col",
    "row",
    "top",
    "via",
    "sr",
    "not",
    "bg",
    "px",
    "py",
    "pt",
    "pr",
    "pb",
    "pl",
    "ps",
    "pe",
    "mx",
    "my",
    "mt",
    "mr",
    "mb",
    "ml",
    "ms",
    "me",
    "to",
    "p",
    "m",
    "w",
    "h",
    "z",
];
const DISPLAY: &[&str] = &[
    "block",
    "inline",
    "inline-block",
    "hidden",
    "table",
    "contents",
    "flow-root",
    "inline-flex",
    "inline-grid",
    "grid",
];
const POSITION: &[&str] = &["absolute", "relative", "fixed", "sticky", "static"];
const TEXT_STYLE: &[&str] = &[
    "uppercase",
    "lowercase",
    "capitalize",
    "normal-case",
    "italic",
    "not-italic",
    "underline",
    "line-through",
    "no-underline",
    "truncate",
];

/// A class split into its variants (`md:hover:`) and the utility (`-mt-2`, `!p-4`).
struct Token<'a> {
    variants: Vec<&'a str>,
    base: &'a str,
}

/// What one utility is: its family, and for spacing and colour the facts the counts need.
struct Utility<'a> {
    family: &'static str,
    value: &'a str,
}

fn split_token(token: &str) -> Option<Token<'_>> {
    if token.is_empty() || token.len() > MAX_TOKEN {
        return None;
    }
    let allowed = |c: char| c.is_ascii_alphanumeric() || "-_[]:/.%#(),&>*='\"@+~!$^".contains(c);
    if !token.chars().all(allowed) {
        return None;
    }
    let mut parts = Vec::new();
    let (mut depth, mut start) = (0i32, 0);
    for (at, c) in token.char_indices() {
        match c {
            '[' | '(' => depth += 1,
            ']' | ')' => depth -= 1,
            ':' if depth == 0 => {
                parts.push(&token[start..at]);
                start = at + 1;
            }
            _ => {}
        }
    }
    let base = token[start..]
        .trim_start_matches(['!', '-'])
        .trim_end_matches('!');
    if base.ends_with('-') {
        return None;
    }
    let first = base.chars().next()?;
    if !(first.is_ascii_lowercase() || first == '[') {
        return None; // `2xl` alone, `${x}`, or a word that is not a class
    }
    Some(Token {
        variants: parts,
        base,
    })
}

fn prefix_of(base: &str) -> Option<(&'static str, &str)> {
    PREFIXES.iter().find_map(|prefix| {
        if base == *prefix {
            Some((*prefix, ""))
        } else {
            base.strip_prefix(prefix)
                .and_then(|rest| rest.strip_prefix('-'))
                .map(|value| (*prefix, value))
        }
    })
}

fn is_number(value: &str) -> bool {
    !value.is_empty() && value.parse::<f64>().is_ok()
}

fn is_color_word(value: &str) -> bool {
    !(is_number(value) || value.is_empty())
}

fn text_family(value: &str) -> &'static str {
    let size = value.split('/').next().unwrap_or("");
    if TEXT_SIZES.contains(&size)
        || (size.starts_with('[') && size.contains(['p', 'r', 'e', '%'])) && !size.contains('#')
    {
        "text-size"
    } else if matches!(
        value,
        "left" | "center" | "right" | "justify" | "start" | "end"
    ) {
        "text-align"
    } else if matches!(
        value,
        "ellipsis" | "clip" | "wrap" | "nowrap" | "balance" | "pretty"
    ) {
        "text-wrap"
    } else {
        "text-color"
    }
}

fn border_family(value: &str) -> &'static str {
    let rest = value
        .split_once('-')
        .filter(|(side, _)| matches!(*side, "t" | "r" | "b" | "l" | "x" | "y" | "s" | "e"))
        .map(|(_, rest)| rest)
        .unwrap_or(value);
    let side = matches!(value, "t" | "r" | "b" | "l" | "x" | "y" | "s" | "e");
    if value.is_empty()
        || side
        || is_number(rest)
        || (rest.starts_with('[') && rest.ends_with("px]"))
    {
        "border-width"
    } else if matches!(
        rest,
        "solid" | "dashed" | "dotted" | "double" | "hidden" | "none"
    ) {
        "border-style"
    } else if matches!(rest, "collapse" | "separate" | "spacing") {
        "border-table"
    } else {
        "border-color"
    }
}

/// The family of a utility with the value it was given (`""` when it has none).
fn classify(base: &str) -> Utility<'_> {
    if base.starts_with('[') {
        return Utility {
            family: "arbitrary-property",
            value: "",
        };
    }
    let simple = |family: &'static str| Utility { family, value: "" };
    if DISPLAY.contains(&base) {
        return simple("display");
    }
    if POSITION.contains(&base) {
        return simple("position");
    }
    if TEXT_STYLE.contains(&base) {
        return simple("text-style");
    }
    if base == "container" {
        return simple("container");
    }
    let Some((prefix, value)) = prefix_of(base) else {
        return simple("other");
    };
    let family = match prefix {
        "p" | "px" | "py" | "pt" | "pr" | "pb" | "pl" | "ps" | "pe" => "padding",
        "m" | "mx" | "my" | "mt" | "mr" | "mb" | "ml" | "ms" | "me" => "margin",
        "gap" | "gap-x" | "gap-y" | "space-x" | "space-y" => "gap",
        "w" | "h" | "size" | "min-w" | "min-h" | "max-w" | "max-h" => "size",
        "text" => text_family(value),
        "font" if FONT_WEIGHTS.contains(&value) => "font-weight",
        "font" => "font-family",
        "leading" => "line-height",
        "tracking" => "letter-spacing",
        "bg" if value.starts_with("gradient")
            || value.starts_with("linear")
            || value.starts_with("radial") =>
        {
            "gradient"
        }
        "bg" if value.starts_with("opacity") => "opacity",
        "bg" if matches!(
            value,
            "cover"
                | "contain"
                | "center"
                | "top"
                | "bottom"
                | "left"
                | "right"
                | "repeat"
                | "no-repeat"
                | "fixed"
                | "local"
                | "scroll"
        ) || value.starts_with("clip")
            || value.starts_with("origin")
            || value.starts_with("blend") =>
        {
            "background-layout"
        }
        "bg" => "background",
        "from" | "via" | "to" => "gradient",
        "border" => border_family(value),
        "divide" => "divide",
        "ring"
            if value.is_empty()
                || is_number(value)
                || value.starts_with("inset")
                || value.starts_with("offset") =>
        {
            "ring"
        }
        "ring" => "ring-color",
        "outline"
            if value.is_empty()
                || is_number(value)
                || matches!(value, "none" | "dashed" | "dotted" | "double" | "offset")
                || value.starts_with("offset") =>
        {
            "outline"
        }
        "outline" => "outline-color",
        "shadow"
            if value.is_empty()
                || matches!(value, "sm" | "md" | "lg" | "xl" | "2xl" | "inner" | "none") =>
        {
            "shadow"
        }
        "shadow" => "shadow-color",
        "rounded" => "radius",
        "opacity" => "opacity",
        "flex" if value.is_empty() => "display",
        "flex"
            if matches!(
                value,
                "col" | "row" | "wrap" | "nowrap" | "col-reverse" | "row-reverse" | "wrap-reverse"
            ) =>
        {
            "flex-layout"
        }
        "flex" | "grow" | "shrink" | "basis" => "flex-item",
        "grid-cols" | "grid-rows" | "col" | "row" => "grid-layout",
        "justify" | "items" | "content" | "self" | "place" => "alignment",
        "top" | "right" | "bottom" | "left" | "inset" | "z" => "position",
        "overflow" => "overflow",
        "transition" | "duration" | "ease" | "delay" | "animate" => "motion",
        "scale" | "rotate" | "translate" | "skew" => "transform",
        "cursor" | "select" | "pointer-events" => "interaction",
        "object" | "aspect" => "media",
        "fill" | "stroke" => "svg",
        "list" | "whitespace" | "break" | "line-clamp" => "text-flow",
        "sr" | "not" => "accessibility",
        _ => "other",
    };
    Utility { family, value }
}

fn spacing_step(value: &str) -> String {
    if is_number(value) {
        value.to_string()
    } else if value.contains('/') {
        "fraction".to_string()
    } else if matches!(value, "px" | "auto" | "full" | "screen") {
        value.to_string()
    } else {
        "other".to_string()
    }
}

/// The colour source of a value: `palette` (with its name), `keyword`, `arbitrary` or `semantic`.
fn color_source(value: &str) -> (&'static str, Option<&str>) {
    let value = value.split('/').next().unwrap_or(value);
    if value.starts_with('[') {
        return ("arbitrary", None);
    }
    if COLOR_KEYWORDS.contains(&value) {
        return ("keyword", None);
    }
    if let Some((head, shade)) = value.split_once('-') {
        if PALETTES.contains(&head) && is_number(shade) {
            return ("palette", Some(head));
        }
    }
    ("semantic", None)
}

fn variant_name(variant: &str) -> &'static str {
    if BREAKPOINTS.contains(&variant) {
        return BREAKPOINTS.iter().find(|b| **b == variant).unwrap();
    }
    match variant {
        "dark" => "dark",
        "hover" => "hover",
        "focus" | "focus-visible" | "focus-within" => "focus",
        "active" => "active",
        "disabled" => "disabled",
        "first" | "last" | "odd" | "even" | "only" => "child",
        "before" | "after" | "placeholder" | "file" | "marker" | "selection" => "pseudo",
        "motion-safe" | "motion-reduce" | "print" | "portrait" | "landscape" => "media",
        v if v.starts_with("max-") || v.starts_with("min-") => "range",
        v if v.starts_with("group") => "group",
        v if v.starts_with("peer") => "peer",
        v if v.starts_with("aria-") || v.starts_with("data-") => "state",
        _ => "other",
    }
}

fn count(groups: &mut Groups, group: &str, option: &str) {
    *groups
        .entry(group.to_string())
        .or_default()
        .entry(option.to_string())
        .or_insert(0) += 1;
}

fn read_token(groups: &mut Groups, token: &Token) {
    let utility = classify(token.base);
    count(groups, "ui.family", utility.family);
    match utility.family {
        "padding" | "margin" | "gap" => {
            let arbitrary = utility.value.starts_with('[');
            count(
                groups,
                "ui.spacing.kind",
                if arbitrary { "arbitrary" } else { "scale" },
            );
            if !arbitrary {
                count(groups, "ui.spacing.step", &spacing_step(utility.value));
            }
        }
        "text-color" | "background" | "border-color" | "ring-color" | "outline-color"
        | "shadow-color" | "svg" | "gradient" => {
            let value = prefix_of(token.base).map_or("", |(_, v)| v);
            if is_color_word(value) && !value.starts_with("none") {
                let (source, palette) = color_source(value);
                count(groups, "ui.color.source", source);
                if let Some(name) = palette {
                    count(groups, "ui.color.palette", name);
                }
            }
        }
        _ => {}
    }
    for variant in &token.variants {
        count(groups, "ui.variant", variant_name(variant));
    }
    if token.variants.is_empty() {
        match token.base {
            "flex" | "inline-flex" => count(groups, "ui.layout", "flex"),
            "grid" | "inline-grid" => count(groups, "ui.layout", "grid"),
            _ => {}
        }
    }
}

/// Count the classes of one list; `length` also counts how many classes the list has.
pub fn read_list(groups: &mut Groups, words: &[&str], length: bool) {
    let tokens: Vec<Token> = words.iter().filter_map(|w| split_token(w)).collect();
    if tokens.is_empty() {
        return;
    }
    for token in &tokens {
        read_token(groups, token);
    }
    if length {
        count(
            groups,
            "ui.length",
            &tokens.len().min(LENGTH_CAP).to_string(),
        );
    }
    let first_variant = tokens.iter().position(|t| !t.variants.is_empty());
    if let Some(at) = first_variant {
        if tokens[at..].iter().any(|t| t.variants.is_empty()) {
            count(groups, "ui.order", "variants_mixed");
        } else if tokens[..at].iter().any(|t| t.variants.is_empty()) {
            count(groups, "ui.order", "variants_last");
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn read(classes: &str) -> Groups {
        let words: Vec<&str> = classes.split_whitespace().collect();
        let mut groups = Groups::new();
        read_list(&mut groups, &words, true);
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
    fn families_are_named_by_what_they_do() {
        let g = read("flex gap-x-4 p-2 text-lg text-center text-gray-500 bg-primary border border-t-2 border-red-500 rounded-md");
        for (family, n) in [
            ("display", 1),
            ("gap", 1),
            ("padding", 1),
            ("text-size", 1),
            ("text-align", 1),
            ("text-color", 1),
            ("background", 1),
            ("border-width", 2),
            ("border-color", 1),
            ("radius", 1),
        ] {
            assert_eq!(get(&g, "ui.family", family), n, "{family}");
        }
    }

    #[test]
    fn spacing_is_a_scale_step_or_arbitrary() {
        let g = read("p-4 mt-0.5 -mx-2 gap-[13px] px-1/2 m-auto");
        assert_eq!(get(&g, "ui.spacing.kind", "scale"), 5);
        assert_eq!(get(&g, "ui.spacing.kind", "arbitrary"), 1);
        assert_eq!(get(&g, "ui.spacing.step", "4"), 1);
        assert_eq!(get(&g, "ui.spacing.step", "0.5"), 1);
        assert_eq!(get(&g, "ui.spacing.step", "fraction"), 1);
        assert_eq!(get(&g, "ui.spacing.step", "auto"), 1);
    }

    #[test]
    fn colours_come_from_a_palette_a_token_a_keyword_or_a_value() {
        let g = read("text-blue-500 bg-primary border-white bg-[#fff] text-slate-900/50 ring-2");
        assert_eq!(get(&g, "ui.color.source", "palette"), 2);
        assert_eq!(get(&g, "ui.color.source", "semantic"), 1);
        assert_eq!(get(&g, "ui.color.source", "keyword"), 1);
        assert_eq!(get(&g, "ui.color.source", "arbitrary"), 1);
        assert_eq!(get(&g, "ui.color.palette", "blue"), 1);
        assert_eq!(get(&g, "ui.color.palette", "slate"), 1);
    }

    #[test]
    fn variants_are_counted_by_kind() {
        let g =
            read("md:flex lg:hover:bg-red-500 dark:text-white group-hover:block aria-expanded:p-2");
        assert_eq!(get(&g, "ui.variant", "md"), 1);
        assert_eq!(get(&g, "ui.variant", "lg"), 1);
        assert_eq!(get(&g, "ui.variant", "hover"), 1);
        assert_eq!(get(&g, "ui.variant", "dark"), 1);
        assert_eq!(get(&g, "ui.variant", "group"), 1);
        assert_eq!(get(&g, "ui.variant", "state"), 1);
        assert_eq!(get(&g, "ui.layout", "flex"), 0); // `md:flex` has a variant
    }

    #[test]
    fn variants_after_the_base_classes_are_ordered() {
        assert_eq!(
            get(
                &read("p-2 flex md:p-4 hover:bg-red-500"),
                "ui.order",
                "variants_last"
            ),
            1
        );
        assert_eq!(get(&read("md:p-4 p-2"), "ui.order", "variants_mixed"), 1);
        assert!(!read("p-2 flex").contains_key("ui.order"));
    }

    #[test]
    fn the_length_of_a_list_is_counted_once() {
        let g = read("flex p-2 text-sm");
        assert_eq!(get(&g, "ui.length", "3"), 1);
        assert_eq!(get(&g, "ui.layout", "flex"), 1);
    }

    #[test]
    fn words_that_are_not_classes_are_ignored() {
        let g = read("${x} {a} 2xl bg-");
        assert!(!g.contains_key("ui.length"));
    }
}
