//! Tests of the Go rules on small sources. `body` wraps statements in a function of a library package,
//! so its first statement is on line 3.

use tree_sitter::Parser;

use super::super::context::Limits;
use super::super::run_rules;
use super::super::tests::{found, limits, lines, tight};
use super::RULES;
use crate::source::Grammar;

mod errors;

type Hits = Vec<(usize, String)>;

fn go(source: &str, rule: &str) -> Hits {
    found("a.go", source, rule, &limits())
}

fn go_tight(source: &str, rule: &str) -> Hits {
    found("a.go", source, rule, &tight())
}

fn body(statements: &str) -> String {
    format!("package a\nfunc f() error {{\n{statements}\n}}\n")
}

/// The lines of the hits for statements in a function body.
fn at(statements: &str, rule: &str) -> Vec<usize> {
    lines(&go(&body(statements), rule))
}

/// Every rule on raw bytes; the lines are not checked, only that the file is read.
fn all_rules(bytes: &[u8]) -> usize {
    let ids: Vec<String> = RULES.iter().map(|(id, _)| id.to_string()).collect();
    let limits: Limits = tight();
    let mut parser = Parser::new();
    let hits = run_rules("a.go", bytes, Grammar::Go, &ids, &limits, &mut parser);
    hits.unwrap().len()
}

// ---------------------------------------------------------------- defer, panic, shells, prints

#[test]
fn a_defer_in_a_loop_is_found_but_not_in_a_function_literal() {
    let source = "for {\nif x { defer a() }\nfunc() { defer b() }()\n}\ndefer c()\nfunc() { for { defer d() } }()";
    let hits = go(&body(source), "ROB-DEFER-IN-LOOP");
    assert_eq!(lines(&hits), vec![4, 8]);
    assert_eq!(
        hits[0].1,
        "`defer` in a loop runs only when the function returns"
    );
}

#[test]
fn a_defer_that_runs_once_in_its_loop_is_allowed() {
    for statements in [
        "for { defer a(); return nil }",
        "for { defer a(); b(); break }",
        "for { if x { defer a(); panic(1) } }",
        "for { switch x { case 1: defer a(); return nil } }",
        "for { for { defer a(); return nil } }",
    ] {
        assert!(
            at(statements, "ROB-DEFER-IN-LOOP").is_empty(),
            "{statements}"
        );
    }
}

#[test]
fn a_defer_that_can_run_again_is_found() {
    for statements in [
        "for { defer a(); if x { return nil } }",
        "for { defer a(); func() { return }() }",
        "for { switch x { case 1: defer a(); break } }",
        "for { select { case <-c: { defer a(); break } } }",
        "out: for { for { defer a(); break out } }",
        "for { for { defer a(); break } }", // the outer loop comes back
        "for { if x { return nil }; defer a() }",
        "for { return nil; defer a() }",
    ] {
        assert_eq!(at(statements, "ROB-DEFER-IN-LOOP"), vec![3], "{statements}");
    }
}

#[test]
fn a_panic_in_a_library_is_found() {
    let source = "package a\nfunc f() { panic(1) }\nfunc (T) g() { run(func() { panic(x) }) }\nvar h = func() { panic(2) }\n";
    let hits = go(source, "ROB-PANIC");
    assert_eq!(lines(&hits), vec![2, 3, 4]);
    assert_eq!(
        hits[0].1,
        "`panic` in library code stops the caller's program"
    );
}

#[test]
fn a_panic_is_allowed_where_go_code_expects_it() {
    for source in [
        "package main\nfunc f() { panic(1) }\n",
        "package a\nfunc init() { panic(1) }\n",
        "package a\nfunc MustGet() { panic(1) }\n",
        "package a\nfunc (T) must() { run(func() { panic(1) }) }\n",
        "package a\nfunc f() { defer func() { if r := recover(); r != nil { panic(r) } }() }\n",
        "package a\nfunc f() { panic(\"Unreachable code\") }\n",
        "package a\nfunc f() { x.panic(1) }\n",
    ] {
        assert!(go(source, "ROB-PANIC").is_empty(), "{source}");
    }
}

#[test]
fn an_exception_for_panic_covers_only_its_own_declaration() {
    let source = "package a\nfunc Mustard() { panic(1) }\nfunc (T) init() { panic(1) }\nfunc f() { recover() }\nfunc g() { panic(fmt.Sprint(\"unreachable\")) }\n";
    assert_eq!(lines(&go(source, "ROB-PANIC")), vec![2, 3, 5]);
}

fn exec(import: &str, statements: &str) -> Vec<usize> {
    let source = format!(
        "package a\nimport {import}\nconst dir = \"/x\"\nfunc f(v string) {{\n{statements}\n}}\n"
    );
    lines(&go(&source, "ROB-UNSAFE-EXEC"))
}

#[test]
fn a_shell_command_built_from_a_value_is_found() {
    let source = "exec.Command(\"sh\", \"-c\", v)\nexec.CommandContext(ctx, \"/bin/bash\", \"-lc\", \"ls \"+v)\nexec.Command(\"cmd.exe\", \"/C\", v)\nexec.Command(\"powershell\", \"-NoProfile\", \"-Command\", fmt.Sprint(v))";
    assert_eq!(exec("\"os/exec\"", source), vec![5, 6, 7, 8]);
    let hits = go(
        "package a\nimport \"os/exec\"\nfunc f(v string) { exec.Command(`sh`, `-c`, v) }\n",
        "ROB-UNSAFE-EXEC",
    );
    assert_eq!(
        hits[0].1,
        "A shell command is built from a value that is not a literal"
    );
}

#[test]
fn a_constant_command_or_another_program_is_allowed() {
    let source = "exec.Command(\"sh\", \"-c\", \"ls \" + (dir + `/y`))\nexec.Command(\"git\", \"-c\", v)\nexec.Command(\"sh\", v)\nexec.Command(\"sh\", \"-x\", v)\nexec.Command(v, \"-c\", \"ls\")";
    assert!(exec("\"os/exec\"", source).is_empty());
}

#[test]
fn the_import_of_os_exec_decides_the_name() {
    let source = "exec.Command(\"sh\", \"-c\", v)\nrun.Command(\"sh\", \"-c\", v)";
    assert_eq!(exec("run \"os/exec\"", source), vec![6]);
    assert!(exec("\"other/exec\"", source).is_empty());
}

#[test]
fn positional_parameters_of_a_posix_shell_are_safe() {
    let quiet = "exec.Command(\"sh\", \"-c\", \"echo \\\"$1\\\"\", \"sh\", v)\nexec.CommandContext(ctx, \"/bin/bash\", \"-lc\", dir, v)";
    assert!(exec("\"os/exec\"", quiet).is_empty());
    let built = "exec.Command(\"sh\", \"-c\", \"echo \"+v, \"sh\", \"x\")";
    assert_eq!(exec("\"os/exec\"", built), vec![5]);
}

#[test]
fn every_argument_counts_for_cmd_and_powershell() {
    let source = "exec.Command(\"cmd\", \"/c\", \"dir\", v)\nexec.Command(\"pwsh\", \"-Command\", \"ls\", v)";
    assert_eq!(exec("\"os/exec\"", source), vec![5, 6]);
}

#[test]
fn both_names_of_a_double_import_are_checked() {
    let source = "exec.Command(\"sh\", \"-c\", v)\nrun.Command(\"sh\", \"-c\", v)";
    let imports = "(\n\"os/exec\"\nrun \"os/exec\"\n)";
    assert_eq!(exec(imports, source), vec![8, 9]);
}

#[test]
fn a_variable_that_hides_a_constant_is_not_constant() {
    let source = "dir := v\nexec.Command(\"sh\", \"-c\", dir)";
    assert_eq!(exec("\"os/exec\"", source), vec![6]);
}

#[test]
fn a_function_in_a_package_variable_has_its_own_names() {
    let head = "package a\nimport \"os/exec\"\nconst dir = \"/x\"\n";
    let run = "exec.Command(\"sh\", \"-c\", dir)";
    let hidden = format!("{head}var f = func(v string) {{\ndir := v\n{run}\n}}\n");
    assert_eq!(lines(&go(&hidden, "ROB-UNSAFE-EXEC")), vec![6]);
    let after =
        format!("{head}func g(v string) {{ dir := v; use(dir) }}\nvar f = func() {{ {run} }}\n");
    assert!(go(&after, "ROB-UNSAFE-EXEC").is_empty());
}

#[test]
fn a_variable_in_a_function_does_not_end_the_function() {
    let source =
        "dir := v\nvar err = exec.Command(\"sh\", \"-c\", dir)\nexec.Command(\"sh\", \"-c\", dir)";
    assert_eq!(exec("\"os/exec\"", source), vec![6, 7]);
}

#[test]
fn prints_are_found_except_in_a_command() {
    let calls = "fmt.Println(1)\nfmt.Printf(\"x\")\nfmt.Print()\nprintln(1)\nprint(1)\nfmt.Sprint(1)\nfmt.Fprintln(w, 1)\nx.print(1)";
    let hits = go(&body(calls), "OBS-PRINT-LOGGING");
    assert_eq!(lines(&hits), vec![3, 4, 5, 6, 7]);
    assert_eq!(hits[0].1, "`fmt.Println` is used for output");
    let command = body(calls).replace("package a", "package main");
    assert!(go(&command, "OBS-PRINT-LOGGING").is_empty());
}

#[test]
fn a_function_of_the_file_named_print_is_not_the_builtin() {
    let source = "package a\nfunc print(n int) {}\nfunc f() { print(1); println(2) }\n";
    let hits = go(source, "OBS-PRINT-LOGGING");
    assert_eq!(hits, vec![(3, "`println` is used for output".to_string())]);
}

// ---------------------------------------------------------------- functions

#[test]
fn complexity_counts_cases_but_not_default() {
    let source = "package a\nfunc (T) f(a, b bool) {\nif a && b || a { }\nfor { }\nswitch { case a, b: \n default: }\nswitch x.(type) { case int: }\nselect { case <-c: \n default: }\n}\n";
    let hits = go_tight(source, "MNT-COMPLEXITY");
    let message = "`f` has a cyclomatic complexity of 8 (limit 2)";
    assert_eq!(hits, vec![(2, message.to_string())]);
}

#[test]
fn an_else_if_is_not_a_level_deeper() {
    let chain = body("if a { } else if b { } else if c { x() } else { y() }");
    assert!(go_tight(&chain, "MNT-DEEP-NESTING").is_empty());
    let nested = body("if a { } else if b { for { } } else { select { } }");
    assert_eq!(
        go_tight(&nested, "MNT-DEEP-NESTING"),
        vec![(2, "`f` nests blocks 2 levels deep (limit 1)".to_string())]
    );
}

#[test]
fn nesting_starts_again_in_a_function_literal() {
    let source = body("if a { run(func() { if b { } }) }");
    assert!(go_tight(&source, "MNT-DEEP-NESTING").is_empty());
}

#[test]
fn parameters_are_counted_by_name_without_the_receiver() {
    let counts = |signature: &str| {
        let hits = go_tight(
            &format!("package a\nfunc {signature} {{}}\n"),
            "MNT-MANY-PARAMS",
        );
        hits.into_iter().map(|h| h.1).next()
    };
    let hit = |n: usize| Some(format!("`f` takes {n} parameters (limit 2)"));
    assert_eq!(counts("f(a, b int, c string)"), hit(3));
    assert_eq!(counts("f(int, string, ...bool)"), hit(3));
    assert_eq!(counts("f(a, b, c int, d ...int)"), hit(4));
    assert_eq!(counts("(t T) f(a, b int)"), None);
    assert_eq!(counts("f[K, V, W any](a K)"), None);
}

#[test]
fn a_function_literal_is_named_after_its_variable() {
    let literal = "func(a, b, c int) { }";
    let source = body(&format!(
        "x, g := 1, {literal}\nvar h = {literal}\ns.i = {literal}\nrun({literal})"
    ));
    let names: Vec<String> = go_tight(&source, "MNT-MANY-PARAMS")
        .into_iter()
        .map(|h| h.1.split('`').nth(1).unwrap().to_string())
        .collect();
    assert_eq!(names, vec!["g", "h", "s.i", "<func>"]);
}

#[test]
fn long_functions_and_files_are_found() {
    let source = body("a()\nb()\nc()\nd()");
    assert_eq!(
        go_tight(&source, "MNT-LONG-FUNCTION"),
        vec![(2, "`f` is 6 lines long (limit 4)".to_string())]
    );
    assert_eq!(
        go_tight(&source, "MNT-LONG-FILE"),
        vec![(1, "The file has 7 lines (limit 6)".to_string())]
    );
}

// ---------------------------------------------------------------- readability

#[test]
fn names_with_an_inner_underscore_are_found() {
    let source = "package a\nconst A_B = 1\nvar c_d, ok int\ntype e_f struct { g_h int }\nfunc i_j(k_l int) {\nm_n, _ := 1, 2\nvar o_p int\n}\nfunc (T) q_r() {}\n";
    let hits = go(source, "RDB-NAMING");
    assert_eq!(lines(&hits), vec![2, 3, 4, 5, 6, 7, 9]);
    assert_eq!(hits[0].1, "`A_B` has an underscore; Go uses MixedCaps");
}

#[test]
fn outer_underscores_uses_and_cgo_names_are_allowed() {
    let source = "package a\nvar _ T = 1\nvar _x, y_ int\nfunc f() { a_b = 1; c.d_e() }\n";
    assert!(go(source, "RDB-NAMING").is_empty());
    let cgo = "package a\nimport \"C\"\nvar a_b int\n";
    assert!(go(cgo, "RDB-NAMING").is_empty());
}

#[test]
fn long_lines_that_cannot_be_broken_are_allowed() {
    let long = "x".repeat(50);
    let source = format!(
        "package a\nimport \"{long}\"\nimport (\n\t\"{long}\"\n\tb \"{long}\" // {long}\n)\n//go:generate {long}\ntype T struct {{\n\tA func(a int) B `json:\"{long}\"`\n\tC int // {long}\n}}\n// https://{long}\nvar d = \"{long}\"\nvar e = `json:\"{long}\"`\n"
    );
    assert_eq!(lines(&go_tight(&source, "RDB-LONG-LINE")), vec![10, 13, 14]);
}

fn comment(text: &str) -> Vec<usize> {
    at(&format!("{text}\n\nx()"), "RDB-COMMENTED-CODE")
}

#[test]
fn commented_out_go_code_is_found() {
    for text in [
        "// x := 1\n// run(x)",
        "// if err != nil {\n// \treturn err\n// }",
        "// for _, v := range list {\n// v.n++\n// }",
        "/*\nx, err := f()\ndefer x.Close()\n*/",
        "// var a int\n// a = 2",
        "// case 1, 2:\n// return a, nil",
        "// go func() {\n// c <- 1\n// }()",
    ] {
        assert_eq!(comment(text), vec![3], "{text}");
    }
}

#[test]
fn prose_is_not_code() {
    for text in [
        "// return the value\n// if the file is missing",
        "// for each of the files, close it\n// var is a keyword (see below)",
        "// return value\n// go to the next step",
        "// case in point: this one\n// switch to the other mode",
        "// The default is 5 (see f)\n// otherwise call close()",
        "// {\n//   \"a\": 1\n// }",
        "//go:noinline\n//nolint:errcheck // f(x)",
        "// a == b\n// c == d",
        "// MODE=auto looks in PATH and then downloads.\n// MODE=path only looks in PATH.",
        "// path = example.com/foo/bar\n// root = example.com/foo",
        "// n = the number of items (at most 5)\n// m = the rest of them",
    ] {
        assert!(comment(text).is_empty(), "{text}");
    }
}

#[test]
fn a_comment_behind_code_explains_it() {
    let behind = "n++ // n = 1\ng() // m = f(n)";
    assert!(at(behind, "RDB-COMMENTED-CODE").is_empty());
    let below = format!("{behind}\n// x := 1\n// run(x)");
    assert_eq!(at(&below, "RDB-COMMENTED-CODE"), vec![5]);
}

#[test]
fn documentation_can_hold_an_example() {
    let example = "// x := 1\n// run(x)";
    let source = format!("{example}\npackage a\n\n{example}\nfunc f() {{\n{example}\nvar y int\n}}\n\n{example}\ntype T struct {{\n{example}\nA int\n}}\n\ntype I interface {{\n{example}\nM()\n}}\n\n{example}\n\nvar z int\n");
    assert_eq!(lines(&go(&source, "RDB-COMMENTED-CODE")), vec![8, 27]);
}

#[test]
fn todo_comments_are_found_in_go() {
    let source = "package a\n\n// TODO(x): later\nvar b = \"TODO\"\n";
    assert_eq!(
        go(source, "RDB-TODO"),
        vec![(3, "A `TODO` comment is left in the code".to_string())]
    );
}

// ---------------------------------------------------------------- generated and broken files

#[test]
fn a_generated_file_has_no_hits() {
    let code = "package a\nvar a_b int\n";
    let license = "// License\n".repeat(20);
    let marker = "// Code generated by x. DO NOT EDIT.";
    for head in [
        format!("{license}\n{marker}\n\n"),
        format!("{license}\r\n{marker}\r\n\r\n"),
        "// @generated\n".to_string(),
    ] {
        assert!(go(&format!("{head}{code}"), "RDB-NAMING").is_empty());
    }
    let after = format!("{license}{code}{marker}\n");
    assert_eq!(go(&after, "RDB-NAMING").len(), 1);
}

#[test]
fn a_folder_above_the_project_does_not_make_a_file_generated() {
    let naming = |path: &str, head: &str| {
        let source = format!("{head}package store\nvar a_b int\n");
        found(path, &source, "RDB-NAMING", &limits()).len()
    };
    for path in ["/home/me/gen/app/store.go", "/home/me/generated/store.go"] {
        assert_eq!(naming(path, ""), 1, "{path}");
        assert_eq!(naming(path, "// Code generated by x. DO NOT EDIT.\n"), 0);
    }
}

#[test]
fn a_generated_file_is_not_reported_as_skipped() {
    let path = std::env::temp_dir().join(format!("gnost_rules_{}.go", std::process::id()));
    std::fs::write(
        &path,
        "// Code generated by x. DO NOT EDIT.\npackage a\nvar a_b int\n",
    )
    .unwrap();
    let ids = vec!["RDB-NAMING".to_string()];
    let raw =
        super::super::check_file(&path.to_string_lossy(), &ids, &limits(), &mut Parser::new());
    std::fs::remove_file(&path).unwrap();
    assert_eq!(raw.error, None);
    assert!(raw.hits.is_empty());
}

#[test]
fn a_huge_generated_file_is_not_reported_as_skipped() {
    let error_of = |name: &str, head: &str| {
        let path = std::env::temp_dir().join(format!("gnost_{name}_{}.go", std::process::id()));
        let filler = "// x\n".repeat(500_000);
        std::fs::write(&path, format!("{head}package a\n{filler}")).unwrap();
        let text = path.to_string_lossy();
        let raw = super::super::check_file(&text, &[], &limits(), &mut Parser::new());
        std::fs::remove_file(&path).unwrap();
        raw.error
    };
    assert_eq!(
        error_of("made", "// Code generated by x. DO NOT EDIT.\n"),
        None
    );
    let written = error_of("written", "// By hand\n");
    assert_eq!(written.as_deref(), Some("file too large"));
}

#[test]
fn a_broken_or_empty_file_is_read_without_a_panic() {
    assert_eq!(all_rules(b""), 0);
    for bytes in [
        &b"package"[..],
        b"package a\nfunc f( {\nif err != nil {\n",
        b"if err != nil { x }",
        b"package a\nfunc f() { exec.Command( }",
        b"package a\nimport \"os/exec\"\nfunc f() { exec.Command(\"sh\", ",
        b"\xff\xfe\x00",
        b"package a\n// caf\xe9 \xff\nvar a_\xe9b, c_d = \"\xff\", 1\n",
    ] {
        all_rules(bytes);
    }
}

#[test]
fn a_file_with_bad_bytes_or_a_syntax_error_still_gets_its_hits() {
    let ids = vec!["RDB-NAMING".to_string()];
    let mut parser = Parser::new();
    let bytes = b"package a\n// caf\xe9\nvar a_b int\nfunc f( {\n";
    let hits = run_rules("a.go", bytes, Grammar::Go, &ids, &limits(), &mut parser).unwrap();
    assert_eq!(hits.iter().map(|h| h.line).collect::<Vec<_>>(), vec![3]);
}

#[test]
fn deeply_nested_code_does_not_overflow_the_stack() {
    let depth = 3_000;
    let nested = |open: &str, close: &str| {
        let source = format!(
            "package a\nfunc f() {{\n{}{}\n}}\n",
            open.repeat(depth),
            close.repeat(depth)
        );
        all_rules(source.as_bytes())
    };
    nested("if err != nil { n++; ", "}");
    nested("run(func() { for { ", "} })");
    nested("(", ")");
}
