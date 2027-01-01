//! The contract of the Go reader, one behaviour per test.

use tree_sitter::Parser;

use super::{read, GoFacts};
use crate::common::syntax::Syntax;
use crate::source::Grammar;

fn facts(source: &str) -> GoFacts {
    let syntax = Syntax::parse(&mut Parser::new(), &Grammar::Go.language(), source).unwrap();
    read(&syntax)
}

fn imports(source: &str) -> Vec<String> {
    facts(source).imports
}

/// The `#Name` targets of a file, without the `#`.
fn package_names(source: &str) -> Vec<String> {
    imports(source)
        .iter()
        .filter_map(|t| t.strip_prefix('#').map(str::to_string))
        .collect()
}

#[test]
fn an_import_gives_one_target_per_name_used_sorted() {
    let src = r#"package a
import "net/http"
func f(r *http.Request) { http.Get("x"); http.Error(nil, "", 1); http.Get("y") }
"#;
    assert_eq!(
        imports(src),
        ["net/http#Error", "net/http#Get", "net/http#Request"]
    );
}

#[test]
fn grouped_imports_keep_source_order_and_package_names_come_last() {
    let src = r#"package a
import (
    "z/zed"
    "b/bee"
)
import "a/ant"
var x = Zoo(ant.A, bee.B, zed.Z, Apple)
"#;
    assert_eq!(
        imports(src),
        ["z/zed#Z", "b/bee#B", "a/ant#A", "#Apple", "#Zoo"]
    );
}

#[test]
fn an_alias_is_the_qualifier() {
    let src = "package a\nimport mux \"net/http\"\nvar x = mux.Get\nvar y = http.Post\n";
    assert_eq!(imports(src), ["net/http#Get", "#http"]);
}

#[test]
fn a_raw_string_import_path_is_read() {
    let src = "package a\nimport `x/y`\nvar x = y.Z\n";
    assert_eq!(imports(src), ["x/y#Z"]);
}

#[test]
fn a_blank_import_names_init() {
    assert_eq!(
        imports("package a\nimport _ \"x/driver\"\n"),
        ["x/driver#init"]
    );
}

#[test]
fn a_dot_import_gives_the_bare_path() {
    let src = "package a\nimport . \"x/dsl\"\nvar x = Describe\n";
    assert_eq!(imports(src), ["x/dsl", "#Describe"]);
}

#[test]
fn an_import_without_a_matching_use_gives_the_bare_path() {
    let src = "package a\nimport \"x/go-bar\"\nvar x = bar.New()\n";
    assert_eq!(imports(src), ["x/go-bar", "#bar"]);
}

#[test]
fn version_suffixes_are_not_the_qualifier() {
    let src = r#"package a
import (
    "github.com/x/chi/v5"
    "gopkg.in/yaml.v3"
    "v2"
)
var x = f(chi.New, yaml.Node, v2.A)
"#;
    assert_eq!(
        imports(src),
        [
            "github.com/x/chi/v5#New",
            "gopkg.in/yaml.v3#Node",
            "v2#A",
            "#f"
        ]
    );
}

#[test]
fn the_c_pseudo_package_is_left_out() {
    let src = "package a\n// #include <a.h>\nimport \"C\"\nvar x C.int = C.f()\n";
    assert!(imports(src).is_empty());
}

#[test]
fn an_import_written_twice_is_listed_once() {
    let src = "package a\nimport \"x/y\"\nimport z \"x/y\"\nvar a, b = y.A, z.A\n";
    assert_eq!(imports(src), ["x/y#A"]);
}

#[test]
fn qualified_types_count_and_their_name_is_not_a_package_name() {
    let src = r#"package a
import "x/y"
type T struct { y.Embedded; m map[y.K][]*y.V }
func f() any { return y.Lit{y.Key: 1} }
var g = y.G[y.Arg]{}
"#;
    assert_eq!(
        imports(src),
        [
            "x/y#Arg",
            "x/y#Embedded",
            "x/y#G",
            "x/y#K",
            "x/y#Key",
            "x/y#Lit",
            "x/y#V"
        ]
    );
}

#[test]
fn a_local_that_shadows_an_import_is_not_a_use_of_it() {
    let src = r#"package a
import "net/url"
func f(s string) string {
    url, err := url.Parse(s)
    if err != nil { return "" }
    return url.Host
}
func g() { _ = url.Values{} }
"#;
    assert_eq!(imports(src), ["net/url#Parse", "net/url#Values"]);
}

#[test]
fn a_shadow_ends_with_its_block() {
    let src = r#"package a
import "x/y"
func f(c chan int) {
    if y := 1; y.InIf() {}
    y.AfterIf()
    for _, y := range y.Range { y.InFor() }
    switch y := y.Value.(type) { case int: y.InSwitch() }
    select { case y := <-y.Chan: y.InCase() }
    func(y *y.Param) { y.InLiteral() }(nil)
    { var y = y.Init; y.InBlock() }
    y.Last()
}
"#;
    assert_eq!(
        imports(src),
        [
            "x/y#AfterIf",
            "x/y#Chan",
            "x/y#Init",
            "x/y#Last",
            "x/y#Param",
            "x/y#Range",
            "x/y#Value"
        ]
    );
}

#[test]
fn a_local_that_shadows_a_package_name_hides_it_in_that_declaration_only() {
    let hidden = "package a\nfunc f() { config := 1; use(config) }\n";
    assert_eq!(package_names(hidden), ["use"]);
    let used = format!("{hidden}func g() {{ _ = config }}\n");
    assert_eq!(package_names(&used), ["config", "use"]);
}

#[test]
fn every_kind_of_local_binding_is_left_out() {
    let src = r#"package a
func (recv R) f(p, q P, rest ...V) (res error) {
    a, b := p, q
    var c, d D = a, b
    const e = 1
    type T struct{}
    type U = T
    for i, j := range rest { _, _ = i, j }
    switch k := res.(type) { case T, U: _ = k }
    select { case m, ok := <-ch: _, _ = m, ok }
    _ = func(n int) (o int) { return n + o + c + d + e + recv }
    return res
}
"#;
    assert_eq!(package_names(src), ["D", "P", "R", "V", "ch"]);
}

#[test]
fn assigning_or_ranging_without_a_declaration_uses_the_name() {
    let src = "package a\nfunc f() { x = 1; for y = range zs {}; select { case z = <-c: } }\n";
    assert_eq!(package_names(src), ["c", "x", "y", "z", "zs"]);
}

#[test]
fn type_parameters_are_local_and_their_constraints_are_used() {
    let src = r#"package a
type Set[K Key, V any] struct { m map[K]Item[V] }
func (s *Set[A, B]) Get(a A) (b B) { return }
func Map[T Number | ~int](t T) T { return Conv[T](t) }
"#;
    let found = facts(src);
    assert_eq!(found.declares, ["Map", "Set"]);
    assert_eq!(found.imports, ["#Conv", "#Item", "#Key", "#Number"]);
}

#[test]
fn literal_keys_fields_labels_and_predeclared_names_are_left_out() {
    let src = r#"package a
func f(v any) error {
Loop:
    for { break Loop }
    _ = Opts{Name: Default, Inner: {Deep: Value}, (Paren): 1}
    _ = append(make([]string, 0), string(v.Field.Other(nil, true, iota)))
    return nil
}
"#;
    assert_eq!(
        package_names(src),
        ["Default", "Opts", "Paren", "Value"],
        "a key in parentheses is an expression"
    );
}

#[test]
fn package_level_names_are_declared_sorted_without_methods() {
    let src = r#"package a
var z, y = 1, 2
var ( w int; _ = z )
type ( T struct { F int }; U = T )
type I interface { M(arg T) }
func (t T) Method() {}
func g() { var local int; const alsoLocal = 1; type Inner int }
func init() {}
func init() {}
func main() {}
var h = func() { var deep int }
"#;
    assert_eq!(
        facts(src).declares,
        ["I", "T", "U", "g", "h", "init", "main", "w", "y", "z"]
    );
}

#[test]
fn iota_constants_are_declared_and_iota_is_not_a_name() {
    let src = "package a\nconst (\n\tA Kind = iota\n\t_\n\tB, C = iota, base << iota\n\tD, E\n)\n";
    let found = facts(src);
    assert_eq!(found.declares, ["A", "B", "C", "D", "E"]);
    assert_eq!(found.imports, ["#Kind", "#base"]);
}

#[test]
fn only_func_main_of_package_main_is_an_entry() {
    let reasons = |src: &str| facts(src).entry_reasons;
    assert_eq!(
        reasons("package main\nfunc main() {}\n"),
        ["func main in package main"]
    );
    assert!(reasons("package a\nfunc main() {}\n").is_empty());
    assert!(reasons("package main\nfunc run() {}\n").is_empty());
    assert!(reasons("package main\nfunc (t T) main() {}\n").is_empty());
}

#[test]
fn a_main_the_build_ignores_is_not_an_entry() {
    let reasons = |head: &str| {
        let src = format!("{head}package main\nfunc main() {{}}\n");
        facts(&src).entry_reasons.len()
    };
    assert_eq!(reasons("// Copyright\n\n//go:build ignore\n\n"), 0);
    assert_eq!(reasons("// +build ignore\n\n"), 0);
    assert_eq!(reasons("//go:build linux\n\n"), 1);
    let after = "package main\n//go:build ignore\nfunc main() {}\n";
    assert_eq!(facts(after).entry_reasons.len(), 1);
}

#[test]
fn a_generated_marker_is_found_after_a_long_license_header() {
    let license = "// License line.\n".repeat(30);
    let marker = "// Code generated by protoc-gen-go. DO NOT EDIT.\n";
    assert!(facts(&format!("{license}\n{marker}\npackage a\n")).generated);
    assert!(!facts(&format!("{license}\npackage a\n{marker}")).generated);
    assert!(!facts(&format!("{license}// See: {marker}package a\n")).generated);
}

#[test]
fn a_file_with_syntax_errors_gives_what_the_tree_holds() {
    let src = r#"package main
import "x/y"
func good() { y.Use(Other) }
func broken( { ???
func main() {}
"#;
    let found = facts(src);
    assert!(found.declares.contains(&"good".to_string()));
    assert_eq!(found.imports[0], "x/y#Use");
    assert!(found.imports.contains(&"#Other".to_string()));
}

#[test]
fn an_empty_file_gives_nothing() {
    for src in ["", "\n", "// only a comment\n"] {
        let found = facts(src);
        assert!(found.imports.is_empty() && found.declares.is_empty());
        assert!(found.entry_reasons.is_empty() && !found.generated);
    }
}

#[test]
fn a_package_named_like_a_version_is_matched_by_its_last_element() {
    let src = r#"package a
import (
    "x/api/v1"
    "x/chi/v5"
    "x/other/v2"
)
var p = v1.Pod{Name: v1.Default()}
var r = chi.New()
"#;
    assert_eq!(
        imports(src),
        [
            "x/api/v1#Default",
            "x/api/v1#Pod",
            "x/chi/v5#New",
            "x/other/v2"
        ]
    );
}

#[test]
fn a_versioned_import_does_not_take_the_uses_of_the_import_that_owns_the_name() {
    for (first, second) in [("x/api", "x/api/v1"), ("x/api/v1", "x/api")] {
        let src = format!(
            "package a\nimport \"{first}\"\nimport \"{second}\"\nvar x = f(api.Open, v1.Pod)\n"
        );
        let mut found = imports(&src);
        found.sort();
        assert_eq!(found, ["#f", "x/api#Open", "x/api/v1#Pod"]);
    }
}

#[test]
fn a_package_name_that_a_version_import_only_suggests_is_kept() {
    let src = "package a\nimport \"x/api/v1\"\nvar x = api(v1.Pod)\n";
    assert_eq!(imports(src), ["x/api/v1#Pod", "#api"]);
}

#[test]
fn a_parameter_named_like_its_type_does_not_hide_the_type() {
    let src = r#"package a
func f(config config) { config.run() }
func (s *server) x(store *store) (err err) { store.get(); return err }
"#;
    assert_eq!(package_names(src), ["config", "err", "server", "store"]);
}

#[test]
fn a_binding_site_is_not_a_use() {
    let src = r#"package a
type F func(named int)
type I interface { M(arg int) (res int) }
func f(p int) { a := 1; var b int; const c = 1; for d := range 3 {} }
"#;
    assert_eq!(package_names(src), Vec::<String>::new());
}

#[test]
fn a_name_is_the_package_one_before_and_after_the_local() {
    let src = r#"package a
func before() { load(); load := 1; _ = load }
func value() { conf := conf(); _ = conf }
func after() { { deep := 1; _ = deep }; deep() }
func only() { hidden := 1; { _ = hidden } }
"#;
    assert_eq!(package_names(src), ["conf", "deep", "load"]);
}

#[test]
fn the_types_of_a_type_switch_are_not_hidden_by_its_variable() {
    let src = r#"package a
func f(v any) {
    switch node := v.(type) {
    case *node: node.visit()
    default: _ = node
    }
}
"#;
    assert_eq!(package_names(src), ["node"]);
    let hidden = src.replace("*node", "int");
    assert_eq!(package_names(&hidden), Vec::<String>::new());
}

#[test]
fn a_local_type_is_visible_in_its_own_definition() {
    let src = "package a\nfunc f() { type list struct { next *list }; _ = list{} }\n";
    assert_eq!(package_names(src), Vec::<String>::new());
}

#[test]
fn a_type_parameter_is_local_to_its_own_type_in_a_group() {
    let src = "package a\ntype ( A[T any] struct { x T }; B struct { y T } )\n";
    assert_eq!(package_names(src), ["T"]);
    let alone = "package a\ntype ( A[T any] struct { x T }; B struct{} )\n";
    assert_eq!(package_names(alone), Vec::<String>::new());
}

#[test]
fn min_max_and_clear_may_come_from_the_package() {
    let src = "package a\nfunc f(m map[int]int) { clear(m); _ = min(1, max(2, len(m))) }\n";
    assert_eq!(package_names(src), ["clear", "max", "min"]);
}
