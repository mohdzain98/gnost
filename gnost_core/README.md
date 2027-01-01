# The Rust core

GNOST's Rust core is the module `gnost._core`, built into the `gnost` wheel by maturin (`pyproject.toml`
sets `manifest-path = "gnost_core/Cargo.toml"` and `module-name = "gnost._core"`). `gnost` stops with
a clear message when it does not import or its `CONTRACT` does not match. It is the only reader of files. It reads the text facts, imports, entry reasons, framework signals, the call-graph symbols, route facts, complexity measures and the `gnost learn` style
counts of Python files, and the imports and entry reasons of JavaScript, TypeScript, Java and Go files. With the core, Python no longer parses a file it read.

## The contract

`extract(paths: list[str], want_style: bool) -> list[RawFacts]`, in the order of the paths. A `RawFacts` holds
plain values: `path`, `has_error`, `loc`, `generated`, `complexity`, `imports` (`(target, names, level,
deferred)` tuples, sorted by target), `entry_reasons`, `imported` and `called` (sorted names, or `None`), `symbols` (`RawSymbols`: functions with their calls, classes
and imports, or `None`), `routes` (`RawRoutes`: decorators, mounts, `urlpatterns`; its imports are the symbols'), `measures` (highest complexity, silent handlers) and `style` (`{group: {option: count}}`, or `None`). `gnost/facts/native.py` turns it into `NativeFacts`.

- Files are read in parallel with the GIL released; only plain values cross to Python.
- `has_error` means the file did not parse (or could not be read): `imports` and `entry_reasons` then come
  from text patterns, and `imported`, `called`, `symbols`, `routes`, `measures` and `style` are `None`.
- `CONTRACT` is bumped whenever this shape changes. `gnost/facts/native.py` holds the same number and
  refuses a core with another one.

`extract_source(paths, want_style) -> list[RawSource]` reads JavaScript, TypeScript, TSX, Java and Go files with tree-sitter, at the
grammar versions pinned in `Cargo.toml` (`tree-sitter-javascript 0.23.1`, `-typescript 0.23.2`, `-java 0.23.5`, `-go 0.23.4`):
`path`, `has_error`, `imports` (`(target, deferred)` in source order), `declares` (Go only), `entry_reasons`, `generated` and, with `want_style`, `style` (the `es.` counts of `src/es_style.rs`, JS and TS only). Package manifests and
framework detection stay in Python.

For a Go file `declares` holds its package-level names (functions, types, constants, variables; not methods), sorted.
Its import targets say which names are used, so Python can find the file of a package that declares them:

| Target | Meaning |
|---|---|
| `path#Name` | the file uses `Name` of that import |
| `path` | a dot import, or an import no use could be matched to |
| `path#init` | a blank import (`import _ "path"`) |
| `#Name` | a name used and not declared here, which another file of the package may declare |

`import "C"` is left out. A `#Name` is a candidate, not a fact: the resolver drops the ones no file declares.

`check_rules(jobs, limits) -> list[RawRules]` runs the JavaScript, TypeScript, Java and Go rules of `gnost analyze`. A job is
a path and the rule ids to run on it (Python picks them from `gnost/analysis/rules/catalog.py` and leaves out the rules
that stay quiet in test files); `limits` holds the seven `RuleSettings` values. Each `RawRules` has `path`, `error`
(`file too large`, `cannot be read`, `cannot parse`, else None) and `hits`: `(rule id, line, message, function, severity)`.
Python folds aggregated rules into one finding and builds the `UnifiedFinding`s. A generated Go file has no hits and no
`error`, whatever its size.

`extract_ui(paths) -> list[RawUi]` counts how CSS, SCSS, HTML-like files (HTML, Vue, Svelte, Astro) and JavaScript or
TypeScript files write their UI, for the `gnost-ui` skill: `path`, `has_error`, `generated` and `counts`, groups named
`ui.<question>` (`ui.family`, `ui.spacing.kind`, `ui.color.source`, `ui.css.unit`, ...) holding counts only.

## Code map

One folder per language; a new language is a new folder, and nothing else moves.

- `src/lib.rs`: `extract`, `extract_source`, `check_rules`, `extract_ui` and the module. `src/source.rs`: reads one JavaScript, TypeScript,
  Java or Go file and hands it to the right language.
- `src/common/`: what every language shares. `text.rs` reads a file like the Python side (bad UTF-8 dropped,
  newlines folded), counts lines, the generated check and the rough complexity. `syntax.rs` wraps tree-sitter.
  `mod.rs` holds `Groups`, the style counts that merge by adding.
- `src/python/`: one parse, every fact of a Python file (`mod.rs`). `imports.rs`: imports, entry reasons and
  framework signals, and their text-pattern fallback. `symbols.rs`: functions, classes, imports and calls for the
  call graph. `routes.rs`: decorators, mounts and `urlpatterns`. `measures.rs`: complexity as radon counts it and
  silent `except` blocks. `tree.rs`: statements in `ast.walk` order. `style.rs`: the style groups and options.
- `src/ecmascript/`: imports and entry points of JavaScript, TypeScript and TSX (`mod.rs`), and their style
  counts (`style.rs`). `src/java.rs`: imports and entry points of Java.
- `src/go/`: what a Go file imports, uses and declares (`mod.rs`). `imports.rs`: the import targets. `names.rs`: one
  walk that collects declared and used names. `scopes.rs`: which names are local, and where.
- `src/rules/`: the `analyze` rules. `mod.rs` reads and parses each file and runs the requested rules in parallel.
  `context.rs`: the file as the rules see it (`Ctx`) and `Hit`. `lang.rs`: the `Lang` trait, what differs between
  languages. `shared.rs`: the rules that mean the same everywhere. `ecmascript.rs` and `java.rs`: a language's node
  names, its own rules and its rule table. `go/`: the same for Go (`mod.rs`), with error checks (`errors.rs`), `defer`,
  `panic`, shells and prints (`calls.rs`), MixedCaps (`naming.rs`) and the reads and writes of each name (`names.rs`).
- Parser: [`ruff_python_parser`](https://github.com/astral-sh/ruff), pinned to one revision in `Cargo.toml`.
  It is not on crates.io and its API changes, so update the revision on purpose, then run the parity test.
- The Rust version is pinned in `rust-toolchain.toml` at the repository root.

## Build and test

```bash
cargo fmt --check && cargo clippy --all-targets -- -D warnings && cargo test   # in gnost_core/
make core                                  # maturin develop --release: builds gnost/_core into .venv
pytest tests/facts                         # the golden tests (tests/fixtures/facts/golden.json)
python scripts/bench/core.py --gnost "$(which gnost)" --corpus NAME=DIR --baseline FILE.json   # real code
```

Unit tests sit in the modules. `gnost_core/tests/` holds integration tests that call the public readers from outside the crate: facts, UI counts, and files that are not valid (bad bytes, deep nesting, missing).

The golden test requires the saved facts of every edge-case snippet; they were frozen from the Python readers
that 0.11.0 removed. `GNOST_UPDATE_GOLDEN=1 pytest tests/facts/test_golden_facts.py` rewrites them: review the diff.
The version in `gnost_core/Cargo.toml` must equal `gnost.__version__` (`tests/packaging/test_core_version.py`).
- `src/ui/`: the `gnost-ui` counts. `classes.rs`: one list of Tailwind classes (families, spacing, colour source,
  variants, order). `css.rs`: stylesheets. `markup.rs`: HTML-like files. `script.rs`: `className`, class helpers and
  imported UI libraries in JavaScript and TypeScript. `mod.rs`: picks the reader by extension.
