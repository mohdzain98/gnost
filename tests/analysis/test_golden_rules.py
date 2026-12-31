"""The core's rule hits must equal the saved ones in `fixtures/rules/golden.json`.

The golden file was frozen from the Python rule engine before it was removed: every snippet below, run with
the default limits and with tight ones, through all four analyzers (Go never had a Python engine: its rows
were frozen from the core and reviewed by hand). If the core changes a finding on purpose,
rerun with `GNOST_UPDATE_GOLDEN=1`, then review the diff of the JSON file.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Dict, List, Union

import pytest

from gnost.analysis.languages import AnalysisLanguages
from gnost.analysis.rules import RuleRunner, RuleSettings

pytest.importorskip("gnost._core")

GOLDEN_PATH = Path(__file__).resolve().parents[1] / "fixtures" / "rules" / "golden.json"
GOLDEN = (
    json.loads(GOLDEN_PATH.read_text(encoding="utf-8")) if GOLDEN_PATH.exists() else {}
)
UPDATE = bool(os.environ.get("GNOST_UPDATE_GOLDEN"))
ANALYZERS = ("robustness", "maintainability", "observability", "readability")
LIMITS = {
    "default": RuleSettings(),
    "tight": RuleSettings(3, 8, 40, 2, 2, 3, 60),
}
LONG = "x" * 130

ES_BUSY = """
// TODO: split this -- not a todo: pre-TODO
/* FIXME and XXX */
function busy_function(a, b, c, d, e, f) {
  if (a && b || c ?? d) {
    for (const x of a) {
      while (b) {
        try {
          switch (c) {
            case 1: return a ? b : c;
            default: break;
          }
        } catch (err) {
        }
      }
    }
  }
  const handler = () => { if (a) { if (b) { if (c) { return 1; } } } };
  return handler;
}
const snake_case = 1;
class lowerClass {}
console.log("hi"); console.debug(a); console.info(b); console.warn(c);
if (a == b || a != c || a == null || undefined != a) {}
eval("1"); new Function("return 1");
el.innerHTML = userInput; el.outerHTML = "<b>fixed</b>"; el.innerHTML = `a${b}`;
promise.catch(() => {}); promise.catch(function () {}); promise.catch(() => { log(1); });
promise.catch(/* why */ () => {}); promise.catch(handler); promise.catch();
// const old = compute(1);
// old.run();
// return old;
/** const a = 1;
 *  const b = 2; */
"""
ES_CATCHES = """
function f() {
  try { a(); } catch (e) {}
  try { a(); } catch {}
  try { a(); } catch (e) { /* ignored on purpose */ }
  try { a(); } catch (e) { return null; }
  try { a(); } catch (e) { console.error(e); }
  try { a(); } catch (e) { throw e; }
  try { a(); } catch (e) { handle(e); }
  try { a(); } catch ({ message }) { return 1; }
  try { a(); } catch (e) { showToast("failed"); }
  try { a(); } catch (e) { Sentry.captureException(1); }
  try { a(); } catch (e) { winston.warn(1); }
  try { a(); } catch (e) { notAHandler(1); }
}
"""
ES_NAMES = """
function do_work() {}
function* gen_work() {}
const obj = { make_thing: function () {}, other: () => 1 };
var my_var = 1, goodName = 2, [a_b] = [1];
let { c_d } = x;
x.handler = function () {};
class _hidden {}
class Fine {}
class $dollar {}
"""
ES_UNICODE = (
    "const s = '" + "é" * 70 + "';\nconst t = '" + "漢" * 40 + "';\n// ünïcode TODO\n"
)
TS_FILE = """
export function f(this: Window, a: any, b?: any, ...rest: any[]): any { return a as any; }
// @ts-ignore
const x: any = 1;
// @ts-nocheck
// @ts-expect-error fine
interface I { m(this: I, a: number): void }
abstract class A { constructor(private a: number, public b: string) {} get v(): number { return 1; } }
const arrow = <T,>(a: T, b: T, c: T) => a;
"""
TSX_FILE = """
export const C = ({ html }: { html: string }) => (
  <div>
    <p dangerouslySetInnerHTML={{ __html: html }} />
    <p dangerouslySetInnerHTML={{ __html: "<b>ok</b>" }} />
    <p dangerouslySetInnerHTML={{ __html: `<b>${html}</b>` }} />
    <p dangerouslySetInnerHTML={{ other: 1, __html: "a" }} />
    <p dangerouslySetInnerHTML={props} />
  </div>
);
"""
JAVA_BUSY = """
package a.b;
import java.io.IOException;
// TODO: remove - not a TODO: pre-FIXME
public class Busy {
  public void snake_case_method(int a, int b, int c, int d) {
    if (a > 1 && b > 2 || c > 3) {
      for (int i = 0; i < a; i++) {
        for (String s : list) {
          while (b > 0) {
            try {
              switch (c) {
                case 1: return;
                default: break;
              }
              int r = a > b ? a : b;
              String z = switch (c) { case 1 -> "a"; default -> "b"; };
            } catch (Exception e) {
            } catch (IOException | RuntimeException e) {
              e.printStackTrace();
            } catch (Throwable t) {
              log.error("x", t);
            }
          }
        }
      }
    }
    System.out.println("a"); System.err.printf("b"); System.out.write(1);
    if (s == "x" || "y" != s || a == b) {}
    Runtime.getRuntime().exec(cmd); Runtime.getRuntime().exec("ls"); other.exec(cmd);
    Runnable r = () -> { if (a > 1) { if (b > 2) { if (c > 3) { run(); } } } };
    java.util.function.BiFunction<Integer, Integer, Integer> add = (x, y) -> x + y;
    java.util.function.Function<Integer, Integer> one = x -> x;
  }
  public void M1() {} public void m2() {} public void m3() {} public void m4() {} public void m5() {}
  Busy(int a, int b, int c, int d) {}
  record P(int a, int b) { P { if (a < 0) throw new IllegalArgumentException(); } }
  private int snake_var = 1;
  // int old = compute(1);
  // old.run();
  /** {@code a;} */
}
class lowerclass {}
"""
JAVA_CATCHES = """
class C {
  void f() {
    try { a(); } catch (Exception e) {}
    try { a(); } catch (Exception e) { /* why */ }
    try { a(); } catch (Exception e) { return; }
    try { a(); } catch (Exception e) { LOG.warn("x"); }
    try { a(); } catch (Exception e) { throw new RuntimeException(e); }
    try { a(); } catch (Exception e) { System.err.println("x"); }
    try { a(); } catch (Exception e) { Logger.getLogger("x"); }
    try { a(); } catch (Exception e) { audit(e); }
  }
}
"""
JAVA_GOD = "class God {\n" + "".join(f"  void m{i}() {{}}\n" for i in range(12)) + "}\n"
GO_BUSY = """
package busy
import (
	"fmt"
	"os/exec"
)
// TODO: split this -- not a todo: pre-TODO
func busy_func(a, b, c int, d string, rest ...string) {
	if a > 1 && b > 2 || c > 3 {
		for i := 0; i < a; i++ {
			switch c {
			case 1:
				select {
				default:
					if b > 0 { defer done() }
				}
			default:
			}
		}
	} else if a > 0 {
	} else if b > 0 {
	}
	fmt.Println("a"); fmt.Printf("b"); println("c")
	exec.Command("sh", "-c", d); exec.Command("sh", "-c", "ls"); exec.Command("git", d)
	handler := func(x, y, z int) { if x > 1 { if y > 2 { for { panic(d) } } } }
	handler(1, 2, 3)
	// old := compute(1)
	// old.run()
	// return old
}
// Good documents an example:
//
//	x := compute(1)
//	x.run()
func Good() {}
const MAX_SIZE = 1
"""
GO_ERRORS = """
package errs
func f(c *counter) (n int) {
	err := a()
	if err != nil {}
	if err != nil { /* why */ }
	if err != nil { n = 1 }
	err = a()
	if err != nil { n = 2 }
	if err := a(); err != nil { c.failed() }
	if err := a(); err != nil { c.last = err }
	if err := a(); err != nil { slog.Info("x") }
	for { if _, readErr := b(); readErr != nil { continue } }
	return
}
func g() error { err := a(); if err != nil { n++ }; return err }
func MustG() { if err := g(); err != nil { panic(err) } }
"""

SNIPPETS: Dict[str, Union[str, bytes]] = {
    "busy.js": ES_BUSY,
    "busy.ts": ES_BUSY,
    "catches.js": ES_CATCHES,
    "names.js": ES_NAMES,
    "unicode.js": ES_UNICODE,
    "file.ts": TS_FILE,
    "types.d.ts": TS_FILE,
    "view.tsx": TSX_FILE,
    "view.jsx": TSX_FILE.replace(": { html: string }", ""),
    "__tests__/busy.test.js": ES_BUSY,
    "src/busy.spec.ts": ES_BUSY,
    "modules.mjs": "export const a = () => { if (x) {} };\n",
    "modules.cjs": "module.exports = function () { eval(x); };\n",
    "crlf.js": "// TODO a\r\nconst a = 1;\r\n" + f"const b = '{LONG}';\r\n",
    "cr_only.js": "const a = 1;\rconst b = 2;\r" + f"const c = '{LONG}';\r",
    "breaks.js": f"const a = '{LONG}';\x0c\n\u2028const b = 1;\x0b// TODO x\n",
    "bom.js": "\ufeff// FIXME\nconst a = 1;\n",
    "bad_bytes.js": b"// TODO caf\xe9 \xff\xfe\nconst a = '"
    + LONG.encode()
    + b"';\nif (a == b) {}\n",
    "empty.js": "",
    "comments_only.js": "// one\n// two\n",
    "broken.js": "function (( { if else }\nconst a = ;\n// TODO\n",
    "broken.ts": "interface { a: any\nconst x: any = ;\n",
    "no_newline.js": "if (a == b) { eval(a) }",
    "Busy.java": JAVA_BUSY,
    "catches.java": JAVA_CATCHES,
    "God.java": JAVA_GOD,
    "src/test/BusyTest.java": JAVA_BUSY,
    "BusyIT.java": JAVA_BUSY,
    "crlf.java": "// TODO a\r\nclass A {}\r\n" + f"// {LONG}\r\n",
    "bad_bytes.java": b"// FIXME caf\xe9 \xff\nclass A { void f() { try {} catch (Exception e) {} } }\n",
    "broken.java": "class { void f( { if else }\n// TODO\n",
    "empty.java": "",
    "busy.go": GO_BUSY,
    "errors.go": GO_ERRORS,
    "busy_test.go": GO_BUSY,
    "main.go": GO_BUSY.replace("package busy", "package main"),
    "generated.go": "// Code generated by x. DO NOT EDIT.\n" + GO_BUSY,
    "crlf.go": "package a\r\n// TODO a\r\n" + f"// {LONG}\r\n",
    "bad_bytes.go": b"package a\n// FIXME caf\xe9 \xff\nfunc f() { if err != nil {} }\n",
    "broken.go": "package a\nfunc ( { if else }\n// TODO\n",
    "empty.go": "",
}


def findings_of(root: Path, settings: RuleSettings) -> List[List[Any]]:
    """Every finding of the snippets in `root`, per analyzer, as plain values in the engine's order."""
    files = sorted(str(p) for p in root.rglob("*") if p.is_file())
    runner = RuleRunner(languages=AnalysisLanguages(), settings=settings)
    rows: List[List[Any]] = []
    for analyzer in ANALYZERS:
        run = runner.run(files, analyzer, str(root))
        rows.extend(
            [
                analyzer,
                f.rule_id,
                f.location.file_path,
                f.location.line_number,
                f.location.function_name,
                f.severity.value,
                f.description,
            ]
            for f in run.findings
        )
        rows.extend(
            [analyzer, "skipped", s.replace(str(root) + os.sep, "")]
            for s in run.skipped
        )
    return rows


def write_snippets(root: Path) -> None:
    for name, content in SNIPPETS.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(
            content if isinstance(content, bytes) else content.encode("utf-8")
        )


@pytest.mark.parametrize("limits", sorted(LIMITS))
def test_the_core_finds_what_the_python_rules_found(
    tmp_path: Path, limits: str
) -> None:
    root = tmp_path.resolve()
    write_snippets(root)
    found = findings_of(root, LIMITS[limits])
    if UPDATE:
        GOLDEN[limits] = found
        GOLDEN_PATH.write_text(
            json.dumps(GOLDEN, indent=0, sort_keys=True) + "\n", encoding="utf-8"
        )
    assert found == GOLDEN[limits]


def test_the_snippets_make_every_rule_fire() -> None:
    from gnost.analysis.rules import default_registry

    fired = {row[1] for rows in GOLDEN.values() for row in rows}
    every = {
        rule_id
        for ids in default_registry().ids_by_language().values()
        for rule_id in ids
    }
    assert every - fired == set()
