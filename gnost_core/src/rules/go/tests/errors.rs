//! Tests of the two rules about error checks, `ROB-EMPTY-CATCH` and `OBS-SWALLOWED-ERROR`.

use super::{at, body, go};

fn swallowed(statements: &str) -> bool {
    !at(statements, "OBS-SWALLOWED-ERROR").is_empty()
}

#[test]
fn an_empty_error_check_is_found() {
    let hits = go(&body("err := g()\nif err != nil {\n}"), "ROB-EMPTY-CATCH");
    assert_eq!(
        hits,
        vec![(4, "The error check has an empty block".to_string())]
    );
}

#[test]
fn an_empty_check_with_a_reason_or_of_another_value_is_allowed() {
    let quiet = "if err != nil {\n// best effort\n}\nif x != nil {\n}\nif err == nil {\n}\nif errs != nil {\n}";
    assert!(at(quiet, "ROB-EMPTY-CATCH").is_empty());
}

#[test]
fn an_error_check_is_known_by_the_name_of_what_it_compares() {
    for name in [
        "err",
        "err2",
        "errFoo",
        "readErr",
        "parseError",
        "s.err",
        "a.b.Err",
        "err_x",
    ] {
        let source = format!("if {name} != nil {{ }}");
        assert_eq!(at(&source, "ROB-EMPTY-CATCH"), vec![3], "{name}");
    }
    for name in ["terror", "errand", "errs", "g()", "err.x", "node"] {
        let source = format!("if {name} != nil {{ }}");
        assert!(at(&source, "ROB-EMPTY-CATCH").is_empty(), "{name}");
    }
}

#[test]
fn an_error_check_can_be_part_of_a_condition() {
    let source = "if ok && (n > 1 || err != nil) { }\nif nil != err { }\nif g(err != nil) { }";
    assert_eq!(at(source, "ROB-EMPTY-CATCH"), vec![3, 4]);
}

#[test]
fn an_error_that_is_dropped_is_swallowed() {
    let hits = go(
        &body("err := g()\nif err != nil {\nn++\n}\nreturn nil"),
        "OBS-SWALLOWED-ERROR",
    );
    let message = "The error is checked but not returned, logged or used";
    assert_eq!(hits, vec![(4, message.to_string())]);
}

#[test]
fn a_block_that_handles_the_error_is_quiet() {
    for statement in [
        "return nil",
        "panic(1)",
        "os.Exit(1)",
        "log.Fatal(1)",
        "runtime.Goexit()",
        "base.Fatalf(1)",
        "s.logger.Info(1)",
        "t.Fail()",
        "metrics.reportBad()",
        "n = \"failed\"",
        "last = err",
        "if n > 1 { return nil }",
    ] {
        let source = format!("err := g()\nif err != nil {{ {statement} }}");
        assert!(!swallowed(&source), "{statement}");
    }
}

#[test]
fn a_loop_jump_a_comment_or_a_nested_return_does_not_handle_it() {
    for statement in [
        "continue",
        "break",
        "n++ // the error is not important",
        "run(func() int { return 1 })",
    ] {
        let source = format!("for {{\nerr := g()\nif err != nil {{ {statement}\n }}\n}}");
        assert!(swallowed(&source), "{statement}");
    }
}

#[test]
fn a_block_without_statements_is_left_to_the_empty_check() {
    assert!(!swallowed("if err != nil { }"));
    assert!(!swallowed("if err != nil {\n// fine\n}"));
}

#[test]
fn a_condition_that_inspects_the_error_is_quiet() {
    assert!(!swallowed(
        "if err != nil && !errors.Is(err, io.EOF) { n++ }"
    ));
    assert!(!swallowed("if err != nil && err != io.EOF { n++ }"));
    assert!(swallowed("if err != nil && n > 1 { n++ }"));
}

#[test]
fn an_error_read_after_the_check_is_quiet_and_an_overwritten_one_is_not() {
    assert!(!swallowed("if err != nil { n++ }\nreturn err"));
    assert!(!swallowed("if err != nil { n++ }\nerr = wrap(err)"));
    assert!(!swallowed("if s.err != nil { n++ }\nreturn s.err"));
    assert!(swallowed("if err != nil { n++ }\nerr = g()\nreturn err"));
    assert!(swallowed(
        "if err != nil { n++ }\nx, err := g()\nreturn err"
    ));
}

#[test]
fn an_error_of_the_initializer_can_only_be_used_in_the_else() {
    assert!(swallowed("if err := g(); err != nil { n++ }\nreturn err"));
    assert!(!swallowed(
        "if err := g(); err != nil { n++ } else { use(err) }"
    ));
    assert!(!swallowed("if err = g(); err != nil { n++ }\nreturn err"));
}

#[test]
fn code_that_does_not_run_after_the_check_is_stepped_over() {
    // the write is in the `else`, in another case, and in the `else` of an outer `if`
    assert!(!swallowed(
        "if err != nil { n++ } else { err = g() }\nreturn err"
    ));
    assert!(!swallowed(
        "switch n {\ncase 1:\nif err != nil { n++ }\ncase 2:\nerr = g()\n}\nreturn err"
    ));
    assert!(!swallowed(
        "if n > 1 {\nif err != nil { n++ }\n} else {\nerr = g()\n}\nreturn err"
    ));
}

#[test]
fn a_goto_continues_at_its_label() {
    let after = |label: &str| {
        format!("if err != nil {{ goto end }}\nerr = g()\nreturn nil\nend:\n{label}\nreturn nil")
    };
    assert!(!swallowed(&after("use(err)")));
    assert!(swallowed(&after("n++")));
}

#[test]
fn a_value_that_carries_the_error_hands_it_on() {
    assert!(!swallowed("if p.Error != nil { bad = p }"));
    assert!(!swallowed("if p.Error != nil { n++ }\nreturn p"));
    assert!(swallowed("if p.Error != nil { p = nil }"));
    assert!(swallowed("if p.Error != nil { p.n++ }\np.close()"));
}

#[test]
fn a_named_result_is_returned_by_the_function() {
    let source =
        "package a\nfunc f() (n int, err error) {\nif err != nil { n++ }\nerr = g()\nreturn\n}\n";
    assert!(go(source, "OBS-SWALLOWED-ERROR").is_empty());
    let deferred =
        "package a\nfunc f() (err error) {\ndefer func() { if err != nil { undo() } }()\nerr = g()\nreturn\n}\n";
    assert!(go(deferred, "OBS-SWALLOWED-ERROR").is_empty());
}

#[test]
fn a_closure_shares_the_error_of_its_function() {
    assert!(!swallowed(
        "var err error\ndefer func() { if err != nil { undo() } }()\nerr = g()\nreturn err"
    ));
    assert!(swallowed(
        "var err error\nrun(func() { err := g(); if err != nil { undo() } })\nreturn err"
    ));
}
