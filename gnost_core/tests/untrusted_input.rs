//! Files are untrusted: whatever they hold, no reader may panic, and a file it cannot read is flagged.

mod common;

use _core::python::{read_many, read_python};
use _core::{source::read_source, ui::read_ui};
use tree_sitter::Parser;

const BAD_BYTES: &[u8] = b"import os\n\xff\xfe\x00\x80 caf\xc3\xa9 = 1\n";

/// Run `body` on a thread with a small stack, the size of a default test thread.
fn on_small_stack(body: impl FnOnce() + Send + 'static) {
    std::thread::Builder::new()
        .stack_size(2 * 1024 * 1024)
        .spawn(body)
        .expect("the thread starts")
        .join()
        .expect("the reader did not panic or overflow the stack");
}

#[test]
fn bytes_that_are_not_text_do_not_panic_any_reader() {
    for (name, kind) in [
        ("bad.py", 0),
        ("bad.ts", 1),
        ("Bad.java", 1),
        ("bad.go", 1),
        ("bad.css", 2),
    ] {
        let path = common::write("untrusted", name, BAD_BYTES);
        match kind {
            0 => drop(read_python(&path, true)),
            1 => drop(read_source(&path, &mut Parser::new(), true)),
            _ => drop(read_ui(&path, &mut Parser::new())),
        }
    }
}

#[test]
fn an_empty_file_and_a_file_of_only_a_byte_order_mark_are_read() {
    for (name, bytes) in [
        ("empty.py", &b""[..]),
        ("bom.py", &b"\xef\xbb\xbfimport os\r\n"[..]),
    ] {
        let facts = read_python(&common::write("untrusted", name, bytes), false);
        assert!(!facts.has_error, "{name} is valid Python");
    }
    let bom = read_python(
        &common::write("untrusted", "bom2.py", b"\xef\xbb\xbfimport os\r\n"),
        false,
    );
    assert_eq!(bom.imports[0].0, "os");
}

#[test]
fn a_null_byte_in_python_is_flagged_not_a_crash() {
    let facts = read_python(
        &common::write("untrusted", "nul.py", b"import os\0\n"),
        false,
    );
    assert!(facts.has_error);
}

#[test]
fn deeply_nested_javascript_does_not_overflow_the_stack() {
    let depth = 20_000;
    let src = format!("const a = {}1{};\n", "[".repeat(depth), "]".repeat(depth));
    let path = common::write("untrusted", "deep.ts", src.as_bytes());
    on_small_stack(move || drop(read_source(&path, &mut Parser::new(), true)));
}

#[test]
fn deeply_nested_java_does_not_overflow_the_stack() {
    let depth = 20_000;
    let src = format!(
        "class A {{ int f() {{ return {}1{}; }} }}\n",
        "(".repeat(depth),
        ")".repeat(depth)
    );
    let path = common::write("untrusted", "Deep.java", src.as_bytes());
    on_small_stack(move || drop(read_source(&path, &mut Parser::new(), true)));
}

#[test]
fn deeply_nested_go_does_not_overflow_the_stack() {
    let depth = 20_000;
    let nested = |open: &str, middle: &str, close: &str| {
        format!("{}{middle}{}", open.repeat(depth), close.repeat(depth))
    };
    let src = format!(
        "package a\nvar x = {}\ntype T {}\nfunc f() {}\nfunc (r {}) g() {{}}\n",
        nested("(", "1", ")"),
        nested("[]", "int", ""),
        nested("{", "", "}"),
        nested("*", "R[K]", ""),
    );
    let path = common::write("untrusted", "deep.go", src.as_bytes());
    on_small_stack(move || drop(read_source(&path, &mut Parser::new(), true)));
}

#[test]
fn a_go_file_cut_at_any_byte_is_read_without_a_panic() {
    let src =
        "package a\nimport (\n\tu \"net/url\"\n\t_ \"b\"\n)\nfunc (s *S[T]) F(a int) error {\n\
               \tif x, err := u.Parse(`é`); err != nil { return G{K: x} }\n\
               \tfor i := range a { switch v := i.(type) { case int: _ = v } }\n\
               \tselect { case m := <-c: _ = m }\n}\nconst A, B = iota, `z`\n";
    let mut parser = Parser::new();
    for end in 0..=src.len() {
        let path = common::write("untrusted", "cut.go", &src.as_bytes()[..end]);
        assert!(!read_source(&path, &mut parser, false).has_error);
    }
}

#[test]
fn deeply_nested_markup_does_not_overflow_the_stack() {
    let depth = 20_000;
    let src = format!("{}x{}", "<div>".repeat(depth), "</div>".repeat(depth));
    let path = common::write("untrusted", "deep.html", src.as_bytes());
    on_small_stack(move || drop(read_ui(&path, &mut Parser::new())));
}

#[test]
fn python_brackets_nested_past_the_limit_of_python_are_flagged_not_parsed() {
    let depth = 5_000;
    let src = format!("x = {}1{}\n", "[".repeat(depth), "]".repeat(depth));
    let path = common::write("untrusted", "deep.py", src.as_bytes());
    let facts = read_many(&[path], true);
    assert!(facts[0].has_error, "Python itself refuses this file");
}

#[test]
fn a_very_long_python_chain_is_read_on_the_large_stack_of_the_pool() {
    let chain = vec!["1"; 20_000].join(" + ");
    let path = common::write("untrusted", "chain.py", format!("x = {chain}\n").as_bytes());
    let facts = read_many(&[path], true);
    assert!(!facts[0].has_error);
}

#[test]
fn a_missing_file_is_flagged_by_every_reader() {
    assert!(read_python("/no/such/a.py", false).has_error);
    assert!(read_source("/no/such/a.ts", &mut Parser::new(), false).has_error);
    assert!(read_ui("/no/such/a.css", &mut Parser::new()).has_error);
}

#[test]
fn a_go_file_has_no_ui_to_count() {
    let path = common::write("untrusted", "ui.go", b"package a\n");
    assert!(read_ui(&path, &mut Parser::new()).has_error);
}
