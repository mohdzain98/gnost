//! The UI counts of Tailwind classes and stylesheets, read from files on disk.

mod common;

use _core::ui::read_ui;
use tree_sitter::Parser;

fn count(counts: &_core::common::Groups, group: &str, key: &str) -> u64 {
    counts
        .get(group)
        .and_then(|g| g.get(key))
        .copied()
        .unwrap_or(0)
}

#[test]
fn tailwind_classes_in_jsx_are_counted_by_family_and_variant() {
    let src = b"export const C = () => <div className=\"flex p-4 md:p-6 bg-blue-500 text-white\">hi</div>;\n";
    let ui = read_ui(&common::write("ui", "card.tsx", src), &mut Parser::new());
    assert!(!ui.has_error && !ui.generated);
    assert_eq!(count(&ui.counts, "ui.family", "padding"), 2);
    assert_eq!(count(&ui.counts, "ui.color.palette", "blue"), 1);
    assert_eq!(count(&ui.counts, "ui.variant", "md"), 1);
    assert_eq!(count(&ui.counts, "ui.layout", "flex"), 1);
}

#[test]
fn a_stylesheet_counts_variables_apply_and_units() {
    let src =
        b":root { --brand: #fff; }\n.a { @apply flex p-2; color: var(--brand); padding: 1rem; }\n";
    let ui = read_ui(&common::write("ui", "site.css", src), &mut Parser::new());
    assert_eq!(count(&ui.counts, "ui.css.var", "brand"), 1);
    assert_eq!(count(&ui.counts, "ui.css.apply", "apply"), 1);
    assert_eq!(count(&ui.counts, "ui.css.unit", "rem"), 1);
}

#[test]
fn the_counts_hold_names_and_numbers_never_source_text() {
    let src = b"const secret = 'sk-live-1234'; export const C = () => <p className=\"mt-2\">{secret}</p>;\n";
    let ui = read_ui(&common::write("ui", "secret.tsx", src), &mut Parser::new());
    let kept = format!("{:?}", ui.counts);
    assert!(!kept.contains("sk-live-1234"));
}

#[test]
fn a_file_of_another_kind_or_a_missing_one_is_flagged() {
    let mut parser = Parser::new();
    let text = common::write("ui", "notes.txt", b"p-4 flex");
    assert!(read_ui(&text, &mut parser).has_error);
    assert!(read_ui("/no/such/folder/a.css", &mut parser).has_error);
}

#[test]
fn a_minified_file_is_left_out() {
    let path = common::write("ui", "app.min.js", b"var a=\"flex p-4\";");
    assert!(read_ui(&path, &mut Parser::new()).has_error);
}

#[test]
fn a_file_over_the_size_limit_is_skipped_not_read() {
    let big = vec![b'a'; 1_100_000];
    let path = common::write("ui", "huge.css", &big);
    assert!(read_ui(&path, &mut Parser::new()).has_error);
}
