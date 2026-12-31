//! Tests of the rules on small sources: each one names the rule, the line and the message it expects.

use tree_sitter::Parser;

use super::context::Limits;
use super::run_rules;
use crate::source::Grammar;

fn limits() -> Limits {
    Limits {
        max_complexity: 10,
        max_function_lines: 60,
        max_file_lines: 500,
        max_nesting: 4,
        max_parameters: 5,
        max_class_methods: 30,
        max_line_length: 120,
    }
}

fn tight() -> Limits {
    Limits {
        max_complexity: 2,
        max_function_lines: 4,
        max_file_lines: 6,
        max_nesting: 1,
        max_parameters: 2,
        max_class_methods: 2,
        max_line_length: 40,
    }
}

/// (line, message) of every hit of one rule on a source, in the order the rule reports them.
fn found(path: &str, source: &str, rule: &str, limits: &Limits) -> Vec<(usize, String)> {
    let grammar = Grammar::of(path).unwrap();
    let ids = vec![rule.to_string()];
    let mut parser = Parser::new();
    let hits = run_rules(path, source.as_bytes(), grammar, &ids, limits, &mut parser).unwrap();
    assert!(hits.iter().all(|h| h.rule == rule));
    hits.into_iter().map(|h| (h.line, h.message)).collect()
}

fn js(source: &str, rule: &str) -> Vec<(usize, String)> {
    found("a.js", source, rule, &limits())
}

fn java(source: &str, rule: &str) -> Vec<(usize, String)> {
    found("A.java", source, rule, &limits())
}

fn lines(hits: &[(usize, String)]) -> Vec<usize> {
    hits.iter().map(|(line, _)| *line).collect()
}

#[test]
fn an_empty_catch_is_found_but_a_commented_one_is_not() {
    let source = "try { a(); } catch (e) {}\ntry { a(); } catch (e) { /* why */ }\n";
    assert_eq!(
        js(source, "ROB-EMPTY-CATCH"),
        vec![(1, "The catch block is empty".to_string())]
    );
}

#[test]
fn an_empty_promise_catch_is_found() {
    let source = "p.catch(() => {});\np.catch(function () {});\np.catch(() => { log(1); });\np.catch(handler);\n";
    let hits = js(source, "ROB-EMPTY-CATCH");
    assert_eq!(lines(&hits), vec![1, 2]);
    assert_eq!(hits[0].1, "The `.catch()` handler is empty");
}

#[test]
fn loose_equality_ignores_a_comparison_with_null() {
    let source = "a == b;\na != c;\na == null;\nundefined != a;\n";
    let hits = js(source, "ROB-LOOSE-EQUALITY");
    assert_eq!(
        hits,
        vec![
            (1, "`==` compares with type conversion".to_string()),
            (2, "`!=` compares with type conversion".to_string()),
        ]
    );
}

#[test]
fn eval_and_new_function_are_found() {
    let hits = js(
        "eval(x);\nnew Function('return 1');\nother(x);\n",
        "ROB-UNSAFE-EVAL",
    );
    assert_eq!(
        hits,
        vec![
            (1, "`eval()` runs a string as code".to_string()),
            (2, "`new Function()` builds code from a string".to_string()),
        ]
    );
}

#[test]
fn inner_html_from_a_literal_is_allowed() {
    let source = "el.innerHTML = 'a';\nel.innerHTML = x;\nel.outerHTML = `a${x}`;\nel.title = x;\n";
    let hits = js(source, "ROB-UNSAFE-HTML");
    assert_eq!(lines(&hits), vec![2, 3]);
    assert_eq!(
        hits[0].1,
        "`innerHTML` is set from a value that is not a literal"
    );
}

#[test]
fn dangerously_set_inner_html_needs_a_literal_value() {
    let source = "const a = <p dangerouslySetInnerHTML={{ __html: x }} />;\nconst b = <p dangerouslySetInnerHTML={{ __html: 'ok' }} />;\n";
    let hits = found("a.jsx", source, "ROB-UNSAFE-HTML", &limits());
    assert_eq!(lines(&hits), vec![1]);
}

#[test]
fn any_is_found_in_typescript_but_not_in_declaration_files() {
    let source = "let a: any = 1;\nlet b: number = 2;\n";
    assert_eq!(
        lines(&found("a.ts", source, "ROB-UNTYPED-ANY", &limits())),
        vec![1]
    );
    assert!(found("a.d.ts", source, "ROB-UNTYPED-ANY", &limits()).is_empty());
}

#[test]
fn ts_suppress_comments_are_found() {
    let source = "// @ts-ignore\n// @ts-expect-error\n/* @ts-nocheck */\n";
    let hits = found("a.ts", source, "ROB-TS-SUPPRESS", &limits());
    assert_eq!(hits[0].1, "`@ts-ignore` hides type errors");
    assert_eq!(lines(&hits), vec![1, 3]);
}

#[test]
fn complexity_counts_branches_and_short_circuits() {
    let source = "function f(a, b) {\n  if (a && b) { return a ? 1 : 2; }\n  return b ?? 3;\n}\n";
    let hits = found("a.js", source, "MNT-COMPLEXITY", &tight());
    assert_eq!(
        hits,
        vec![(
            1,
            "`f` has a cyclomatic complexity of 5 (limit 2)".to_string()
        )]
    );
}

#[test]
fn complexity_severity_grows_with_the_score() {
    let grammar = Grammar::of("a.js").unwrap();
    let source = "function f(a) { if (a) {} if (a) {} if (a) {} if (a) {} }\n";
    let ids = vec!["MNT-COMPLEXITY".to_string()];
    let hit = |max: usize| {
        let mut limits = limits();
        limits.max_complexity = max;
        let mut parser = Parser::new();
        run_rules(
            "a.js",
            source.as_bytes(),
            grammar,
            &ids,
            &limits,
            &mut parser,
        )
        .unwrap()
    };
    assert_eq!(hit(4)[0].severity, Some("low")); // score 5
    assert_eq!(hit(3)[0].severity, Some("medium")); // 5 > 3 + 1
    assert_eq!(hit(2)[0].severity, Some("high")); // 5 > 4
    assert!(hit(5).is_empty());
}

#[test]
fn a_nested_function_does_not_count_for_its_parent() {
    let source = "function f(a) {\n  const g = () => { if (a) {} if (a) {} };\n  return g;\n}\n";
    let hits = found("a.js", source, "MNT-COMPLEXITY", &tight());
    assert_eq!(lines(&hits), vec![2]);
    assert!(hits[0].1.starts_with("`g` has"));
}

#[test]
fn a_long_function_is_found_with_its_name() {
    let source = "const run = () => {\n  a();\n  b();\n  c();\n  d();\n};\n";
    let hits = found("a.js", source, "MNT-LONG-FUNCTION", &tight());
    assert_eq!(
        hits,
        vec![(1, "`run` is 6 lines long (limit 4)".to_string())]
    );
}

#[test]
fn a_long_file_is_reported_on_line_one() {
    let hits = found("a.js", &"a();\n".repeat(7), "MNT-LONG-FILE", &tight());
    assert_eq!(
        hits,
        vec![(1, "The file has 7 lines (limit 6)".to_string())]
    );
    assert!(found("a.js", &"a();\n".repeat(6), "MNT-LONG-FILE", &tight()).is_empty());
}

#[test]
fn nesting_stops_at_a_callback() {
    let source =
        "function f(a) {\n  if (a) { if (a) { x(); } }\n  run(() => { if (a) { y(); } });\n}\n";
    let hits = found("a.js", source, "MNT-DEEP-NESTING", &tight());
    assert_eq!(
        hits,
        vec![(1, "`f` nests blocks 2 levels deep (limit 1)".to_string())]
    );
}

#[test]
fn parameters_are_counted_and_a_typescript_this_is_not() {
    let source = "function f(a, b, c) {}\nfunction g(this: X, a: number, b: number) {}\n";
    let hits = found("a.ts", source, "MNT-MANY-PARAMS", &tight());
    assert_eq!(
        hits,
        vec![(1, "`f` takes 3 parameters (limit 2)".to_string())]
    );
}

#[test]
fn a_catch_that_logs_throws_or_uses_the_error_is_not_swallowed() {
    let source = "try {} catch (e) { return null; }\ntry {} catch (e) { console.error(e); }\ntry {} catch (e) { throw e; }\ntry {} catch (e) { handle(e); }\ntry {} catch (e) { show(1); }\ntry {} catch (e) {}\n";
    assert_eq!(lines(&js(source, "OBS-SWALLOWED-ERROR")), vec![1, 5]);
}

#[test]
fn console_output_is_found() {
    let hits = js(
        "console.log(1);\nconsole.warn(2);\nlogger.log(3);\nconsole.log.bind(x);\n",
        "OBS-PRINT-LOGGING",
    );
    assert_eq!(
        hits,
        vec![(1, "`console.log` is used for output".to_string())]
    );
}

#[test]
fn snake_case_names_are_found() {
    let source = "function do_work() {}\nconst my_var = 1;\nconst goodName = 2;\nclass lower {}\nclass _hidden {}\n";
    let hits = js(source, "RDB-NAMING");
    assert_eq!(
        hits,
        vec![
            (1, "Function `do_work` is in snake_case".to_string()),
            (2, "`my_var` is in snake_case".to_string()),
            (
                4,
                "Class `lower` should start with a capital letter".to_string()
            ),
        ]
    );
}

#[test]
fn long_lines_count_characters_and_skip_links() {
    let source = format!(
        "const s = '{}';\n// see https://example.com/{}\n",
        "é".repeat(40),
        "x".repeat(60)
    );
    let hits = found("a.js", &source, "RDB-LONG-LINE", &tight());
    assert_eq!(
        hits,
        vec![(1, "The line is 53 characters (limit 40)".to_string())]
    );
}

#[test]
fn lines_split_on_every_break_python_knows() {
    let source = format!("a();\u{2028}{}\r\nb();\n", "x".repeat(50));
    assert_eq!(
        lines(&found("a.js", &source, "RDB-LONG-LINE", &tight())),
        vec![2]
    );
}

#[test]
fn commented_out_code_needs_two_code_lines() {
    let source = "// const a = 1;\n// run(a);\n\n// just words\n// more words\n\n/** const b = 2;\n * const c = 3; */\n";
    assert_eq!(lines(&js(source, "RDB-COMMENTED-CODE")), vec![1]);
}

#[test]
fn todo_comments_are_found_unless_part_of_a_longer_word() {
    let source = "// TODO: later\n// pre-TODO\n// TODOS\n/* x FIXME */\n";
    let hits = js(source, "RDB-TODO");
    assert_eq!(
        hits,
        vec![
            (1, "A `TODO` comment is left in the code".to_string()),
            (4, "A `FIXME` comment is left in the code".to_string()),
        ]
    );
}

#[test]
fn a_file_with_bad_bytes_still_gets_its_hits() {
    let grammar = Grammar::of("a.js").unwrap();
    let ids = vec!["ROB-LOOSE-EQUALITY".to_string()];
    let mut parser = Parser::new();
    let bytes = b"// caf\xe9\nif (a == b) {}\n";
    let hits = run_rules("a.js", bytes, grammar, &ids, &limits(), &mut parser).unwrap();
    assert_eq!(hits.len(), 1);
    assert_eq!(hits[0].line, 2);
}

#[test]
fn an_unknown_rule_id_is_ignored() {
    assert!(js("a == b;\n", "ROB-NOT-A-RULE").is_empty());
}

// ---------------------------------------------------------------- Java

#[test]
fn a_generic_java_catch_is_found() {
    let source = "class A { void f() { try {} catch (Exception e) {} try {} catch (IOException | Throwable t) {} try {} catch (IOException e) {} } }\n";
    let hits = java(source, "ROB-CATCH-GENERIC");
    assert_eq!(hits.len(), 2);
    assert_eq!(hits[0].1, "`catch (Exception ...)` is too broad");
    assert_eq!(hits[1].1, "`catch (Throwable ...)` is too broad");
}

#[test]
fn strings_compared_with_double_equals_are_found() {
    let source = "class A { void f() { if (s == \"x\" || \"y\" != s || a == b) {} } }\n";
    assert_eq!(java(source, "ROB-STRING-EQUALITY").len(), 2);
}

#[test]
fn runtime_exec_of_a_variable_is_found() {
    let source = "class A { void f() {\n Runtime.getRuntime().exec(cmd);\n Runtime.getRuntime().exec(\"ls\");\n other.exec(cmd);\n} }\n";
    let hits = java(source, "ROB-UNSAFE-EXEC");
    assert_eq!(
        hits,
        vec![(
            2,
            "`Runtime.exec` runs a command that is not a literal".to_string()
        )]
    );
}

#[test]
fn a_default_label_adds_no_path() {
    let source = "class A { int f(int c) {\n switch (c) { case 1: return 1; case 2: return 2; default: return 3; }\n} }\n";
    let hits = found(
        "A.java",
        source,
        "MNT-COMPLEXITY",
        &Limits {
            max_complexity: 2,
            ..limits()
        },
    );
    assert_eq!(
        hits,
        vec![(
            1,
            "`f` has a cyclomatic complexity of 3 (limit 2)".to_string()
        )]
    );
}

#[test]
fn a_lambda_is_named_after_its_variable() {
    let source = "class A { void f() {\n Function<Integer, Integer> inc = (a, b, c) -> a;\n} }\n";
    let hits = found("A.java", source, "MNT-MANY-PARAMS", &tight());
    assert_eq!(
        hits,
        vec![(2, "`inc` takes 3 parameters (limit 2)".to_string())]
    );
}

#[test]
fn a_class_with_many_methods_is_a_god_class() {
    let source =
        "class God {\n void a() {} void b() {} void c() {}\n}\nclass Small { void a() {} }\n";
    let hits = found("A.java", source, "MNT-GOD-CLASS", &tight());
    assert_eq!(hits, vec![(1, "`God` has 3 methods (limit 2)".to_string())]);
}

#[test]
fn system_out_and_print_stack_trace_are_found() {
    let source = "class A { void f() { System.out.println(1); System.err.printf(2); System.out.write(3); e.printStackTrace(); } }\n";
    assert_eq!(java(source, "OBS-PRINT-LOGGING").len(), 2);
    assert_eq!(java(source, "OBS-PRINT-STACKTRACE").len(), 1);
}

#[test]
fn a_java_catch_that_logs_is_not_swallowed() {
    let source = "class A { void f() {\n try {} catch (Exception e) { return; }\n try {} catch (Exception e) { LOG.warn(\"x\"); }\n try {} catch (Exception e) { audit(e); }\n} }\n";
    assert_eq!(lines(&java(source, "OBS-SWALLOWED-ERROR")), vec![2]);
}

#[test]
fn java_names_are_checked() {
    let source = "class lower {\n void Bad() {}\n void snake_name() {}\n void fine() {}\n int snake_var = 1;\n}\n";
    let hits = java(source, "RDB-NAMING");
    assert_eq!(
        hits,
        vec![
            (
                1,
                "Class `lower` should start with a capital letter".to_string()
            ),
            (2, "Method `Bad` should be camelCase".to_string()),
            (3, "Method `snake_name` should be camelCase".to_string()),
            (5, "`snake_var` is in snake_case".to_string()),
        ]
    );
}

#[test]
fn a_go_file_is_skipped_because_go_has_no_rules_yet() {
    let ids = vec!["ROB-EMPTY-CATCH".to_string()];
    let path = std::env::temp_dir().join(format!("gnost_rules_{}.go", std::process::id()));
    std::fs::write(&path, "package a\nfunc f() {}\n").unwrap();
    let raw = super::check_file(&path.to_string_lossy(), &ids, &limits(), &mut Parser::new());
    std::fs::remove_file(&path).unwrap();
    assert_eq!(raw.error.as_deref(), Some("no rules for this language"));
    assert!(raw.hits.is_empty());
}
