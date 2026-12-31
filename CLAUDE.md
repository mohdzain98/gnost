# GNOST

GNOST is a Python CLI that explains a codebase (`onboard`), scores its quality (`analyze`), reports what a
change touches (`changes`) and serves that to coding agents (`mcp`). It reads Python, JavaScript, TypeScript
and Java. Python 3.9+, a Rust core (tree-sitter), and mypy, bandit, radon and ruff as external tools. Also shipped as an npm
package, a Maven plugin, a Docker image and a GitHub Action.

## Commands
- Once: `make setup`, then `make install` (editable install, test and docs tools, pre-commit hook)
- Everything CI runs: `make check` (= `make lint format-check test`)
- One test file: `.venv/bin/python -m pytest tests/scan/test_facts.py -q` (add `-k name` for one test, or give a folder such as `tests/skills`)
- Lint and format by hand: `ruff check .` and `ruff format gnost tests scripts`. CI pins ruff 0.15.4; if yours
  differs, use `uvx ruff@0.15.4 ...`. mypy is not run in CI.
- Golden snapshots of `onboard`: `make snapshots`, then review the git diff
- Docs: `make docs`. GNOST on itself: `make onboard`, `make analyze`
- Maven plugin tests: `cd packaging/maven && ./mvnw -q -pl gnost-maven-plugin test`
- Go launcher tests: `cd go && go vet ./... && go test ./...`
- Some tests skip without `node` or `git`; the page-script and language-bar tests need them

## Structure
- `gnost/cli/` argument parser and the commands (`app.py`, `commands/`)
- `gnost/scanner/` and `gnost/languages/`: file walk and one adapter per language, producing a `ScanResult`
- `gnost/facts/`: what is learned about each Python file, read and parsed once per scan (`FactsStore`)
- `gnost/core/`: import graph, cycles, flow, call graph, caution and risk scoring, insights
- `gnost/analysis/`: the `analyze` engine. Python goes to the external tools; JS, TS and Java go to the rule
  engine in `analysis/rules/` (definitions in Python, checks in `gnost_core/src/rules/`)
- `gnost/ui/` the counts behind the `gnost-ui` skill (Tailwind classes, CSS, component libraries; read by the core)
- `gnost/ci/` scorecard, baseline, SARIF. `gnost/changes/` change reports. `gnost/mcp/` read-only MCP server
- `gnost/reporters/`: Markdown, Mermaid, HTML pages (their scripts are `templates/*.js`), mind map, 3D view
- `gnost/vcs/` git and the GitHub language bar. `gnost/config/` reads `.gnost.toml`
- `packaging/` npm, Maven plugin, binary build. `go/` the Go launcher (its own module). `docs/` Sphinx
- `scripts/` by job: `build/` (binary, npm, Maven), `check/` (size, macOS version), `smoke/`, `bench/`, `dev/` (setup,
  vendored JS), `release/`, `gallery.py`. A new script goes in the folder for its job.
- `tests/`: one folder per domain (`cli`, `scan`, `core`, `analysis`, `ci`, `changes`, `vcs`, `mcp`, `agents`, `learn`, `skills`, `reporters`, `onboard`, `packaging`, `config`, `benchmarks`), plus `fixtures/` and `snapshots/`; see `.claude/rules/tests.md`. `project-docs/`: `DOCUMENTATION.md` (architecture),
  `STATUS.md`, `RELEASE_CHECKLIST.md`. `project-docs/tasks/` is local planning and gitignored
- Layer: `gnost.facts` sits below the scanner and `core`: it imports only `gnost.languages.base`, and they import it,
  never the reverse. Keep it that way, or the imports become circular.

## What is written in what
GNOST is split by what a part does, not by taste. Do not write code in a language it does not need.
- **Rust** (`gnost_core/`): only work that reads source text file by file and gains from running on many files in
  parallel: parsing, facts, style counts, UI counts, rule checks, and the reader of each language. A new fact or a new
  language reader is Rust. Rust that does not change speed, size or correctness is not added, and never to raise the
  language percentage.
- **Python** (`gnost/`): everything across files or about policy: the import graph, resolver, cycles, ranking and
  scoring, reports, config, the CLI, skills, MCP, the rule definitions (ids, messages, fix text as data), language
  adapters and packaging scripts. These change often and are fast enough on facts that are already read. Do not write
  a new file reader or parser in Python, and do not parse a file a second time. The graph, resolver, cycles and call
  graph stay in Python until profiling shows a need.
- **Other languages** (JavaScript for npm, Java for Maven, Go if it ever gets a launcher): only packaging for their own
  ecosystem. The launcher starts the `gnost` binary; it holds no analysis logic.
- Adding a language: a Rust reader and rule checks, a thin Python adapter, rule definitions as data, fixtures and
  tests. See `project-docs/GO_PLAN.md`.
- If a change does not fit this split, ask before writing it.

## Rules
- Python style: follow `.claude/rules/python-style.md`, and read it before creating a new `.py` file. In this
  repo the import prefix is `gnost.`, not `src.`.
- Rust style: follow `.claude/rules/rust-style.md` for anything in `gnost_core/`. Before it is done run, from
  `gnost_core/`, `cargo fmt --check`, `cargo clippy --all-targets -- -D warnings` and `cargo test`.
- Every change has tests. A user-visible change also gets docs, a line in `CHANGELOG.md` and, for a command
  option, a Maven parameter (`packaging/maven/.../*Mojo.java` and its test).
- Commit, push and tag only when asked. Make small logical commits with a type prefix
  (`feat:`, `fix:`, `perf:`, `refactor:`, `test:`, `docs:`, `chore:`).
- Releases follow `project-docs/RELEASE_CHECKLIST.md`. The version lives in `gnost/__init__.py` only, plus
  `MAVEN_PLUGIN_VERSION` in `gnost/utils/integrations.py` for a final release.
- Never run, import or execute code from a project being analyzed. Remote repositories are cloned read-only
  (`GNOST_UNTRUSTED_REPO`).
- Scratch files, screenshots and test projects go in `.cache/<release>/` (gitignored), not in `/tmp`.

## Traps
- Python 3.9 is supported. Use `from __future__ import annotations` in any module with `X | None` or
  `dict[str, str]`, and avoid `match` and runtime `X | Y`.
- Output must be reproducible. Never write a `set` or `dict` built from one straight into a file; sort it.
  Python's hash seed changes set order between runs (this broke the Mermaid diagrams once).
- Do not parse a Python file again. Read facts with `scan.facts_store().get(path)`. A new fact is a new reader
  in `gnost_core/src/` (and its data class in `gnost/facts/`), not another `ast.parse` in a consumer.
- Never start one subprocess per file (Bandit and Radon were the slowest parts of `analyze` for that reason).
  Batch the files or call the tool as a library.
- The page scripts are `.js` files in `gnost/reporters/templates/` and are inlined when a page is written. No
  libraries from a CDN: they are vendored with `scripts/dev/vendor_js.py` (checksums in `vendor.json`).
- The binaries have a size budget (`scripts/check/binary_size.py`). A new dependency or grammar counts
  against it; Pillow stays optional (`gnost[media]`).
- `.venv` is installed editable from the main checkout. In a git worktree, make its own venv
  (`uv venv && uv pip install -e ".[test]"`) or the tests import the wrong code.
- Set `GNOST_NO_UPDATE_CHECK=1` when running GNOST from scripts and tests.
