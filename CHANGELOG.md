# Changelog

All notable changes to this project will be documented in this file.

The format is inspired by [Keep a Changelog](https://keepachangelog.com/)
and this project adheres to [Semantic Versioning](https://semver.org/).

---

## [Unreleased]

### Documentation

- **`go run` for the Go launcher:** the install page shows how to run GNOST once without installing it, that `go run` asks the Go proxy each time and reports every failing exit code as 1, and an alias for people who use it daily.

---

## [0.12.0] — 2027-01-01

### Added

- **Go in `onboard`, `changes` and the line counts:** entry points, the import graph (by `go.mod` module and by the names each file declares, also inside a package), the framework from `go.mod`, and no cycle reports, because Go forbids them. `vendor/`, `testdata/` and `_test.go` files are left out. A Go package in a folder named `build`, `dist`, `out`, `target` or `env` is read unless it is gitignored; other languages still skip those folders. `gnost onboard` has no run commands for Go yet.
- **Go in `gnost analyze`:** `.go` files are checked with GNOST's own rules, so no Go toolchain is needed. The twelve core rules mean the same as in the other languages, and there are three more: `ROB-DEFER-IN-LOOP`, `ROB-PANIC` and `ROB-UNSAFE-EXEC` (a shell command built from a value). `--language go`, `[analyze.limits]`, `gnost changes --findings`, `gnost_check`, `gnost_rules` and the quality skill cover Go too. Generated files give no findings; `vendor/` and `testdata/` are skipped, and `_test.go` files are exempt from the rules that do not apply to tests. The thresholds were not calibrated on Go projects.
- **A Go launcher:** `go install github.com/mohdzain98/gnost/go/cmd/gnost@latest` installs a small `gnost` that starts the program of its own version: one on the `PATH`, a copy in `~/.gnost`, or a download from the GitHub Release, checked against `SHA256SUMS`. It needs no Python.
- **GitHub Copilot writer:** `gnost skill --writer copilot` writes skills to `.github/copilot-instructions.md`, with one marked section per skill; running it again reuses the markers and keeps user text. `copilot` also works in `.gnost.toml` via `writers = ["claude", "copilot"]`.

### Fixed

- **Change hotspots work for a repository given by address.** `gnost onboard https://github.com/owner/repo` cloned without file contents and then asked git for the lines added and removed, which fetched every file one commit at a time and failed ("could not fetch ... from promisor remote"), so flask, express and others showed "Not available". A partial clone is now read by names only: commits, authors and dates are counted, the "Lines changed" column is left out, and `lines_added` and `lines_removed` are `null` in `insights.json` (schema 1.7). Renamed files count as new files there.

- **Mixed import cycles:** report the real import-time groups separately from their larger deferred group. Deferred-only files no longer get an import-time circular dependency caution, and cycle examples and 3D flow links show the corresponding kind.

- **`make check`, `make test` and `make analyze` work without activating `.venv`**, as CONTRIBUTING.md says. The Makefile used the Python of `.venv` but did not put its tools (ruff, mypy, bandit, radon) on `PATH`, so 11 tests failed.

- **The macOS and binary builds of a release no longer wait for each other.** Both are called from `release.yml`, where `github.workflow` is "Release", so their concurrency groups were the same and one queued behind the other. Each group now has its own name.

### Documentation

- **Claude Code setup:** the agents page shows `claude mcp add gnost -s local -- /full/path/to/uvx gnost@VERSION mcp .` and explains the `local`, `project` and `user` scopes.

- **Go in the docs:** the commands page has a Go launcher column and tab, the gallery has a Go project (gin), and the links list the Go package page.

---

## [0.11.0] — 2026-12-29

### Removed

- **The Python readers are gone; the Rust core is the only reader of files.** The Python file reader (`PythonFactsExtractor` and the import, symbol, route, measure and style readers), the tree-sitter import queries for JavaScript, TypeScript and Java, and their text-based fallbacks are removed. `GNOST_CORE=python` and the install without Rust no longer exist. A GNOST without its core (or with a core of another version) stops with one line saying how to get it. The output of `onboard` and `learn` is unchanged. Python files that the Python reader could not read (one sympy file nested deeper than its recursion limit) are now read.
- `scripts/rust_facts_parity.py` and `scripts/rust_source_parity.py`, which compared the core with the Python readers. The facts of 83 edge-case files are saved in `tests/fixtures/facts/golden.json`, frozen from the Python readers, and a test compares the core with them (`GNOST_UPDATE_GOLDEN=1` rewrites them).

- **The Python tree-sitter packages** (`tree-sitter`, `tree-sitter-javascript`, `-typescript`, `-java`) are no longer dependencies, and `gnost.parsing` and `GNOST_PARSER=regex` are removed. The grammars are in the core. `insights.json` `project.parsers` says `ast` for Python and `tree-sitter` for the other languages (the value `regex` no longer occurs).

### Fixed

- **A Python file with absurdly deep nesting could stop a scan.** Brackets nested past the limit of Python itself (200) or an expression chain of tens of thousands of terms overflowed the stack of the parser, which ends the whole process. Such a file with deep brackets is now flagged as not parsed, and the files are read on threads with a larger stack.

### Changed

- **One wheel fewer:** no wheel for Linux musl on ARM (Alpine on aarch64); it builds from the source package, which needs Rust, or use the npm, Docker or Maven channel. The other six wheels stay.
- **The JavaScript, TypeScript and Java rules of `analyze` run in the Rust core.** Same rule ids, severities, messages, fix texts, categories, `[analyze.limits]`, `--limit`, SARIF levels and scores; the findings are equal to the Python engine's on two public and two private folders (about 100,000 findings). The rule step is 6 to 7 times faster (jsts 61 s to 10 s, java 31 s to 4 s on the benchmark folders). The definitions stay in Python (`gnost/analysis/rules/catalog.py`); a file the core cannot read is skipped with a shorter reason.
- `make install` requires Rust: it offers to install it and stops with a message when it is missing.
- `scripts/benchmark_core.py` times the core only and compares its output with an earlier run (`--baseline`); the saved hashes are in `docs/benchmarks/outputs-0.11.0.json`.
- **`onboard` is much faster on large folders.** Grouping file paths in the Mermaid diagrams no longer compares every pair of paths, and the keyword filter and the folder lookup do their work once. On the benchmark folders `onboard` takes 4.2 s on guava (was 35.9 s) and 5.0 s on django, sqlalchemy, sympy and pytest (was 31.7 s). The files it writes are byte for byte the same.
- **Python files are read by the core in groups of 512**, which lowers peak memory (252 MiB instead of 325 MiB on the benchmark folder) at no cost in time. `GNOST_READ_CHUNK` changes the group size (0 reads all at once). To cap memory for JavaScript, TypeScript and Java, set `RAYON_NUM_THREADS`.

### Added

- **The `gnost-ui` skill** (`gnost skill --kind ui`) says how a project writes its interface: Tailwind utility families, spacing, colours, variants, class helpers (`cn`, `cva`), CSS custom properties, units and `@apply`, and the component libraries it uses (shadcn/ui, Radix, MUI and others), read from JSX, TSX, HTML, Vue, Svelte, Astro, CSS and SCSS files and from `package.json`, `tailwind.config.*` and `components.json`. Only counts are kept, never class names or code. A convention needs 80% of 20 cases; what is only common is described. The counts are read from the project when the skill is written, so nothing is stored in `~/.gnost`. `--kind all` includes it when the project has Tailwind classes or CSS. The counts are read in the Rust core (`gnost_core/src/ui/`, 23 Rust tests; the contract of the core is now 9).
- 33 Rust tests of the rules (`gnost_core/src/rules/tests.rs`), run by `cargo test` in the `rust` CI job: each names the rule, the line and the message it expects.
- `tests/fixtures/rules/golden.json`: the findings of 32 edge-case files, frozen from the Python rule engine, compared with the core by `tests/analysis/test_golden_rules.py`.
- **Benchmark page and tools.** [Performance and quality of the Rust core](https://gnost.readthedocs.io/en/latest/performance.html) lists whole-command times, parity and memory, measured on four public folders that `scripts/benchmark_corpora.py` builds from pinned versions. `scripts/benchmark_core.py` times them and compares their output with saved hashes. A one-off run on Linux and Windows found the core equal to the Python readers on every file, apart from one file the Python reader cannot read.

---

## [0.10.1] — 2026-12-29

### Fixed

- **A cancelled job no longer lets a release publish.** In 0.10.0 the macOS job was cancelled while waiting for a runner, and the publish jobs started anyway, so PyPI got 0.10.0 without its macOS wheels. Use 0.10.1, which has them.

### Changed

- The binary size budget is 30 MiB over the 0.6.1 size (it was 15 MiB), for the Rust core and its grammars.
- macOS builds target macOS 11 (Big Sur) or newer whatever runner builds them, and a release build fails if a wheel or the binary needs more. The macOS runner is the repository variable `MACOS_RUNNER` (default `macos-15`).
- The macOS builds run in one job (tests, both wheels, the binary and its smoke test), and the release verify job no longer asks for macOS.

---

## [0.10.0] — 2026-12-28

### Added

- **A Rust core inside the package.** `onboard` and `gnost learn` read Python files in Rust, in parallel (imports, call graph, routes, complexity and style counts), with the same results as before; `onboard` on GNOST itself runs about 2x faster; `GNOST_CORE=python` turns it off. The wheels are now built per platform (Linux glibc and musl on x86_64 and aarch64, macOS arm64 and x86_64, Windows x64), still one `gnost` package on PyPI. Other platforms build it from the sdist, which needs Rust; npm and Docker need neither.
- **JavaScript, TypeScript and Java files are read by the Rust core too** (imports, same-package references, entry points), in parallel; the results are the same as the Python readers, which stay as the fallback.
- **`gnost learn` reads JavaScript and TypeScript.** It counts naming, imports and exports, types (`interface` or `type`, `any`, annotations), errors, `console` or a logger, strings, tests, libraries and sizes, in the Rust core, and writes rules such as "In TypeScript, use `unknown` instead of `any`". The style skill covers the languages you learned, and the Tooling section reads Prettier, `tsconfig.json` and `package.json`. Without the core it learns Python only and says so.
- **`gnost learn --blend`** keeps a repository as one you follow: its style is merged into your own, and the style skill says how many of each it learned from. Maven: `gnost.blend`.
- **Calls on one line are listed in the order they are written** in the call flows (they followed the order of Python's syntax tree, so `a(b()) + c()` listed `a`, `c`, `b`).

---

## [0.9.1] — 2026-12-28

### Added

- **A pre-commit hook for GNOST.** The CI page shows a `local` hook that runs `gnost analyze . --baseline --fail-on-new` and blocks a commit that adds a finding that is not in the baseline.
- **`gnost learn --agent` lists the files it sends, and `--dry-run` shows them without sending.** The path and line count of every file go to the screen before the agent is called, so you can check that nothing private leaves. `--dry-run` stops there and saves nothing. Maven: `gnost.dryRun`.
- **`gnost learn --patterns NAME` shows the agent patterns kept for a profile, and `--remove N` removes one.** Each is numbered, with its area and the places that show it; removing one leaves the counts alone. Maven: `gnost.patterns` and `gnost.remove`.
- **The project skill points at the project's own rules and shows its check commands.** `gnost skill` lists `CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, `.cursorrules`, `.claude/rules/`, `.cursor/rules/` and the project's own skills first (names only; GNOST's own `gnost-*` files are left out), then the commands. A new "Check the code" group in `ONBOARD.md`, `insights.json` (`schema_version` 1.6) and the skill holds lint, format and type-check commands from `package.json` scripts and Makefile targets (`lint`, `format`, `typecheck`); a Makefile `api` or `server` target counts as a run command, so `make api` comes before `docker run`. The skill body shows two commands per group, and says "1 file" instead of "1 files".
- **Fewer alerts in GitHub code scanning: `--sarif-min-level`.** Only findings at the level you choose or above go in the SARIF file: `warning` (medium and above) or `error` (high and critical); the default `note` keeps everything, as before. On the GitHub Action it is the `sarif-min-level` input, in `.gnost.toml` `[analyze] sarif_min_level`. The full report still lists every finding, and alerts that are no longer uploaded close by themselves on the next scan. On a real project this took 105 results to 30, and to 21 with two raised limits.
- **The limits of the JavaScript, TypeScript and Java rules can be changed.** "Function is too long (limit 60)" and the other limits (`max_function_lines`, `max_complexity`, `max_file_lines`, `max_nesting`, `max_parameters`, `max_class_methods`, `max_line_length`) are set in `.gnost.toml` under `[analyze.limits]`, with `--limit NAME=VALUE` (repeatable, wins over the file), or on the GitHub Action with the `limits` input (one `name=value` per line). A misspelled name is a warning that lists the valid names; a bad value stops the run with a message.
- **`[skill] writers` in `.gnost.toml` chooses where the skills are written.** `writers = ["claude"]` writes only `.claude/skills/`; a name is an agent (`claude`, `codex`, `gemini`, `cursor`) or a writer (`agents-md`, `claude-rules`, and the old `agent-skills`). `--writer` wins over the file, and the file over the default; it also covers `gnost init --agents` and the Maven goals (`gnost.writer` still wins). `--user` ignores it; an unknown name stops the run and lists the valid ones.
- **`[learn] agent = true` in `.gnost.toml` makes `gnost learn` use your agent.** It is a boolean, never an agent name, so a repository cannot choose which program runs: it uses the agent you chose with `gnost agent use`, says "using claude (from .gnost.toml)", and with no agent chosen learns without one and says why. `--no-agent` turns it off for one run (Maven `gnost.noAgent`); a remote address still needs `--agent NAME`.
- **Maven:** `gnost.sarifMinLevel` and `gnost.limit`.
- **The CI page has a new section, "Too many alerts in code scanning?"**, with every way to reduce them.

### Changed

- **The check commands CI runs come first.** The "Check the code" group (and the project skill) now lists the lint, format and type-check commands from `.github/workflows/` (`ruff check`, `black --check`, `mypy`, `eslint`, `tsc`, `cargo clippy` and similar) before those from the Makefile or `package.json`, each naming its workflow file. Before, CI files were only read for install and test, so a project whose CI runs `black` and `ruff` showed `make lint` instead.
- **The README files (GitHub, PyPI and npm) describe 0.9.** They now cover the MCP server, skills, `gnost learn` and the agent, the benchmark, the 512 × 512 project map and the counting of notebooks, HTML and CSS; the PyPI and npm pages no longer say `analyze` is for Python only.
- **`gnost learn --agent` prints each pattern on its own, numbered and wrapped.** The header says "The agent proposed 8 patterns: 7 kept, 1 dropped."; each pattern shows its text, then "seen at:" with the evidence, and a dropped one says why. On a terminal each area has its own colour (green for kept, red for dropped); `NO_COLOR` or a pipe turns the colour off. The style skill heading "Patterns your agent found" is now "Patterns found across the code", because the patterns are about the code, not the agent.
- **Notebooks, HTML and CSS are counted in `stats`, `summary`, `folders`, `files` and `ONBOARD.md`.** A notebook counts its code cells as code and its markdown cells as comments (outputs are ignored; one that is not valid JSON counts as a file with no lines). Minified files and the Pages page GNOST wrote are left out. They get no graph, no flow and no `analyze` findings, and the score does not change.
- **The project map is 512 × 512.** The SVG and GIF were 900 and 600 wide, which filled a README. Both are now square and 512 pixels, the text stays readable (about 8 px), and a project of more than 45 files names only its folders, entry files and main files.
- **`gnost_changes` and the pull request comment say what they cut.** Each list (risky files, routes, blast radius, findings, changed files) was cut at 15 or 60 without saying so; now each ends with "… and N more". The agent tool was already bounded (about 7 KB for a 254-file change); only the count was not clear.
- **`gnost_file` says what it does not count.** Test files are not in the dependency graph, and neither are files that read this one by path, so the answer ends with a line saying to search the code for those.
- **`gnost skill` prints an MCP command that works when `gnost` is old or off the PATH.** It used to print `claude mcp add gnost -- gnost mcp .`, which failed with "Executable not found" when the `gnost` on the PATH was an old install or the editor did not see the shell's PATH. When GNOST runs through `uvx`, it now prints the full path to `uvx`, a pinned `gnost@VERSION` and the full project path, says to run it inside the project (the entry is saved per folder), and to check `/mcp` in a new session.
- **The quality skill's loop is lighter.** It says to call `gnost_check` once on each changed file when the task is done, not after every edit (the rule loaded on every Python edit and each check cost a tool call). It adds `full` when your last `analyze` shows type errors costing the most, says what to do when the agent has no GNOST tools (fix mypy errors, split complex functions), allows `# type: ignore` with a reason, and leaves out the docstring-and-style line when the project has its own style rules.
- **A project learned as a reference now gets a style skill.** `gnost learn . --as NAME` marks a repository as a reference, and the style skill used to ignore it and write nothing. Now the project's own profile (its habits, libraries and agent patterns) makes its style skill, without mixing in your habits from other repositories.
- **The writer `agent-skills` is now `claude-skills`**, next to `agents-skills` (`.agents/skills/`) and `claude-rules`. The old name still works everywhere (`--writer`, `-Dgnost.writer`), and `--help` shows the folders: `claude-skills = .claude/skills`, `agents-skills = .agents/skills`.
- **`gnost learn --agent` rejects evidence on a blank or comment-only line.** Such a line cannot show a pattern, so the pattern is dropped with that reason.
- **The style skill's Tooling section comes from the project's own config.** It used to vanish when the repositories you had learned used different line lengths or formatters. `gnost skill --kind style` now reads the project's `pyproject.toml` or `ruff.toml` (line length, formatter, mypy strict) and uses that.
- **The project skill puts the app's entry point first and the scripts on one line.** Files with only a `__main__` guard (like `scripts/manage_admins.py`) were crowding out the real entry; now they are one line: "2 scripts run directly (`__main__` guard): ...".

### Fixed

- **`gnost analyze FILE` works.** It crashed with `NotADirectoryError` when given one file instead of a folder, although `--help` and the quality skill say to run `gnost analyze <file>`. It now analyzes that one file.
- **`gnost_check` no longer reports folder-wide findings for one file.** `LOW_OBSERVABILITY_COVERAGE`, `POOR_OBSERVABILITY` and `FAIR_OBSERVABILITY` are measured over a whole folder, so for one file they said "Overall Folder Logging coverage is 0.0%" as a high finding and sorted first. They still count in `gnost analyze`.

## [0.9.0] — 2026-12-27

### Added

- **`gnost skill` writes skills that tell coding agents how to work in your project.** Each is a short file (at most 60 lines, plus a reference with the full lists):
  - **Quality skill:** how the score works, the loop to follow after each edit (`gnost_check`), the limits, the rules that cost the most in each language, and, once you have run `gnost analyze -o`, the rules *this* project breaks most.
  - **Project skill** (needs `gnost onboard`): run and test commands, entry points, `[architecture]` rules, the files everything imports, and the files that need care. `gnost onboard` refreshes it wherever it was written.
  - **Targets** (`--writer`): Agent Skills in `.claude/skills/` (Claude Code) and `.agents/skills/` (Codex; Gemini CLI accepts it as an alias), both by default; Claude Code rules `.claude/rules/`, Cursor, or one marked section per skill in `AGENTS.md`. Also `--kind`, `--language` and `--dry-run`. Files are rewritten only when they change, and every file says it is generated.
  - **Elsewhere:** `gnost init --agents` writes them too, and the Maven goal is `gnost:skill`.
- **`gnost learn` and the style skill: coding agents write the way you do.** `gnost learn .` reads your Python repositories and keeps counts only (naming, type hints, docstrings, errors, output, strings, imports, test and library choices, sizes), never code, in `~/.gnost/.learn/`. `gnost skill --kind style` writes the conventions that at least 80% of 20 or more cases agree on, each with its evidence, and lists your habits that GNOST's quality rules flag apart ("quality wins"). `gnost learn URL` learns someone else's repository as a reference; `--list` and `--forget NAME` manage profiles; a profile is weighted by the repository's last `analyze` score. `--user` writes the skill to your home folder; `--kind all` never includes it. Maven goal `gnost:learn` and `gnost.user`. See [Learn Your Coding Style](https://gnost.readthedocs.io/en/latest/learn.html).
- **Bring your own agent: `gnost agent`, `gnost learn --agent`, `gnost skill --agent`.** GNOST ships no model and no key; with your consent it calls your own Claude Code, Codex or Gemini CLI, headless, with its tools off and in an empty folder. `gnost agent use NAME` shows what the agent may do and saves your choice only after "y". `learn --agent` sends a few representative files (secrets never; secret values masked; the size is shown first) and keeps the patterns it finds only when the answer is JSON, in an allowed area, outside what GNOST measures, with `file:line` evidence that exists; they appear in the style skill. `skill --agent` lets the agent reword a skill without adding, dropping or reordering a line or losing a number, code span or the precedence line. A remote repository needs `--agent NAME` on every command. Maven goal `gnost:agent`, and `gnost.agent` on `gnost:learn` and `gnost:skill`. See [Use Your Own Agent](https://gnost.readthedocs.io/en/latest/agent.html).
- **`gnost skill` also writes Gemini CLI and Codex skills.** `.agents/skills/` is written beside `.claude/skills/` by default (writer `agents-skills`, which replaces the unreleased `agents-folder`), with a note about Gemini's trusted folders.
- **`gnost_check` and `gnost_rules` for coding agents** (`gnost mcp`). `gnost_check` checks one Python, JavaScript, TypeScript or Java file and returns its findings, worst first, with the fix for each, so an agent can check its own edit. It is quick by default (about 0.2 s for a Python file; `full=true` adds the mypy type check, about 0.7 s), needs no `gnost onboard`, and answers an unchanged file from a cache. `gnost_rules` lists what GNOST checks per language, with severity and fix, so the agent can write code that passes. Both are read-only and refuse paths outside the project. See [Use GNOST with Coding Agents](https://gnost.readthedocs.io/en/latest/agents.html).

- **A benchmark of the skills** (`benchmarks/`, a test tool that is not shipped). Claude Code does 6 small tasks on a sample app, with and without the GNOST skills and `gnost_check`, and `gnost analyze` measures what it added. Over 36 runs it added 3.17 new findings per run without GNOST and 0.22 with it (15 of 18 runs added none), with every test passing, for about 15% more cost. One small app, and GNOST grades with its own rules. See [Use GNOST with Coding Agents](https://gnost.readthedocs.io/en/latest/agents.html).

### Changed

- **`gnost learn --agent` keeps the good patterns and shows each verdict.** A pattern with a weak area, a topic GNOST measures itself or evidence that does not exist is now dropped with its reason; the others are kept, where one weak pattern used to discard the whole answer. The word "optional" alone no longer counts as a type-hint topic. Text with a link, code or markup, or an answer that is not one JSON object, still refuses the whole answer. The docs now say that `skill` and `learn` work with and without an agent.
- **The help text lists every command.** `gnost --help` and the usage page now show the options of `mcp`, `skill`, `learn` and `agent`, and the `analyze` options for `--language`, `--fail-under`, the baseline and SARIF.
- **The score formulas are typeset** on the [How the Score Works](https://gnost.readthedocs.io/en/latest/scoring.html) page (density, score and the worked example), instead of plain text.
- **`gnost onboard` reads and parses each Python file once instead of six times**, and is about 15 to 40% faster (GNOST's own code 1.79 s to 1.11 s, Flask 0.48 s to 0.33 s, FastAPI 3.72 s to 3.18 s). The entry points, imports, routes, call graph and caution scores now come from one shared set of file facts (new package `gnost.facts`); the output is byte-for-byte the same on GNOST, Flask and FastAPI.
- **The pages' JavaScript lives in its own files** (`graph_viewer.js`, `flow_3d.js`, `analysis_report.js` in `gnost/reporters/templates/`), still inlined into each page so they stay single self-contained files. Every script is checked with Node in the tests. Nothing changes in the pages themselves.

### Fixed

- **The style skill no longer mixes repositories.** When you had learned two repositories, each project's skill listed the other's agent patterns (with evidence in files that do not exist there) and its library choices ("For http, use httpx" in a project that does not use httpx). A project's skill now has only its own patterns and the libraries it uses; the personal skill (`--user`) has no patterns.
- **`gnost learn --agent` no longer drops a pattern for the word "docstring".** Only patterns about docstring style, format, sections or length are dropped, since GNOST measures those; "each exception has a docstring saying when it is raised" is kept.
- **The quality skill's "costing the most" list skips `import-not-found` and `import-untyped`.** They mean a missing virtual environment, not code to change.
- **`gnost onboard` writes the same files every time.** The folder boxes in the Mermaid diagrams (`flow/*.mmd`, `flow/FLOW-full.md` and the diagram inside `ONBOARD.md`) came out in a different order from run to run, because they followed set order. A guide committed to a repository, or the gallery, changed on every rebuild for no reason. They are now sorted.

## [0.8.2] — 2026-11-30

### Changed

- **`gnost analyze` is 2.6 to 4.5 times faster on Python projects**, with the same findings and scores. Full runs, before → after:

  | Project | Python files | Before | After | Faster |
  |---|---|---|---|---|
  | GNOST | 238 | 47.8 s | 10.6 s | 4.5× |
  | Flask | 83 | 18.2 s | 4.2 s | 4.4× |
  | FastAPI | 1,233 | 266 s | 104 s | 2.6× |

  The reports were compared finding by finding on all three: identical. On FastAPI the Bandit step alone went from 151 s to 3.6 s (42×). Larger projects gain less overall, because more of their time is in the steps this does not change (mypy, ruff, Radon's scan of every file).
  - **Bandit runs once per batch of files** instead of once per file, and only the two checks GNOST reports (B110, B113). A batch with no readable report is retried file by file. A file Bandit cannot parse now gets a warning, like the other analyzers already give.
  - **The per-file maintainability diagnostics use Radon in-process** instead of starting four Radon commands per low-scoring file. Each file is read once. This step now uses Radon's defaults, not a `radon.cfg`.

## [0.8.1] — 2026-11-29

### Fixed

- **`onboard` on a remote repository no longer edits the README of the folder you run it from** (#44). The output of `gnost onboard https://github.com/owner/repo` lands in the current folder, so `--inject` and `--inject-mindmap` used to change *your* `README.md`. Now GNOST says so and leaves it alone; the map is still written.
- **`--mindmap-format` on its own now writes the map** instead of doing nothing silently.

### Added

- **`--mindmap`: only the project map file, no README change** (`.gnost/mindmap.svg`, or `.gif` / `.mmd` with `--mindmap-format`). The right flag for a remote repository and for the docs gallery. `--mindmap-format mermaid` now also writes `.gnost/mindmap.mmd`. Maven: `gnost.mindmap`.

## [0.8.0] — 2026-11-28

### Added

- **Mind map view in the flow explorer** (`flow.html`, "Mind map" button). The whole project as a tree: folders as branches, files on the outer ring, entry points and the most imported files highlighted. Imports are hidden except those of the entry points and of the file you click, so it stays readable on projects with hundreds of files. Deep or large folders start closed.
- **3D view of the flow: `gnost onboard . --3d`** writes `.gnost/flow-3d.html` and adds a "3D view" button to the explorer; `gnost open flow --3d` opens it (building it from `insights.json` if needed). It turns slowly by default (untick "Rotate" to stop). Folders are clusters; click a file to fly to it and see its imports and importers by name; isolate a folder, search, or show only circular imports. The 3D library (3d-force-graph 1.80.2, MIT) is bundled into this page only, so `flow.html` stays the same size. Maven: `gnost.threeD`.
- **`gnost summary --git`: your repository's GitHub language bar, before you push.** Counts like GitHub's Linguist: bytes of the files in the last commit, only programming and markup languages, without vendored (`vendor/`, `node_modules/`, `fixtures/`, `*.min.js`...), documentation (`docs/`, `README`...) or generated files, and with `.gitattributes` overrides (`linguist-vendored`, `linguist-language`...). Prints a bar in GitHub's colours, then each language's share. On GNOST's own repository it matches GitHub byte for byte. Plain `gnost summary` is unchanged. Maven: `gnost.git`.
- **The project map in your README: `gnost onboard . --inject-mindmap`.** Writes `.gnost/mindmap.svg` (the same map as a static image that follows the reader's light or dark theme) and adds it at the end of `README.md`; re-running replaces it. `--mindmap-format gif` writes `.gnost/mindmap.gif`, the same tree turning in 3D (one turn every 6.6 s, drawn by GNOST, deterministic, about 1 to 2.5 MB); it needs Pillow, the new optional extra `gnost[media]`, which the binaries and the Docker image include. `--mindmap-format mermaid` writes a Mermaid `mindmap` block instead, with no image file to commit. Maven: `gnost.injectMindmap`, `gnost.mindmapFormat`.

### Fixed

- `onboard --inject` no longer adds a blank line after the onboarding block each time it runs.

### Removed

- **The old score formula, `[analyze] score = "average"`.** It was kept for one release after the size-aware score in 0.7.1. A `.gnost.toml` that still sets it gets a warning, and the density score is used.

## [0.7.2] — 2026-11-28

### Added
- **`gnost changes` shows how big each change is:** `+12 -3` next to every changed file in the Markdown report and the terminal, `binary` for binary files, and `added` / `removed` per file in `changes.json` (`null` for binary files). Thanks to @playlikeboy (#24).
- **Troubleshooting page** in the docs: shallow clones, git missing from `PATH`, the npm package on an unsupported platform, private repositories, and what each exit code means. Thanks to @playlikeboy (#22).

### Fixed
- **SARIF uploads to GitHub code scanning no longer fail** with "expected at least one location". Findings about the whole project (such as the observability coverage summaries) had no file, and code scanning rejects the whole SARIF file for one such result. They are now notifications of the run (`invocations[].toolExecutionNotifications`), so the upload succeeds; they are still in the JSON and HTML reports.
- The action uploads SARIF with `github/codeql-action/upload-sarif@v4` (v3 is deprecated in December 2026).
- The release workflow caches Maven for the plugin jobs, since Maven Central rate-limited the download (429) during the 0.7.1 release.
- `gnost init --maven` suggests the current plugin version (0.7.2); it still suggested 0.7.0 in 0.7.1. A test now ties it to the version of a final release.
- The install check retries `uvx` while the package index catches up with a fresh release (0.7.2rc1's Ubuntu check failed on that once).

## [0.7.1] — 2026-11-27

### Added
- **Comments on pull requests from forks.** GitHub runs a fork's pull request with a read-only token, so the action's comment failed with `403 Resource not accessible by integration`. Now every pull request gets the change report in the job summary. On a fork's pull request the action skips the comment with a notice that says where the report is, instead of an error. `gnost init --github-action --fork-comments` (Maven: `-Dgnost.forkComments=true`) also writes `.github/workflows/gnost-comment.yml`. That second workflow runs after "GNOST" in your repository with `pull-requests: write`, takes the report from the new `gnost-comment` artifact and posts it. It never checks out or runs the fork's code. It accepts only a pull request number that is open, from the same fork and at the analyzed commit, and posts the report as plain text. New action input `fork-comments`, and a "Comments on pull requests from forks" section in the CI docs. `--fork-comments` without `--github-action` is an error (exit code 2).
- The docs home page has a "GitHub Actions" section.
- **README badge: `gnost analyze --badge`** writes the final score as a small, self-contained SVG badge (`.gnost/badge.svg`, green from 8, yellow from 6, red below) and prints the Markdown line for the README. `--badge FILE` chooses the file; `[analyze] badge = true` (or a path) writes it on every run; Maven: `-Dgnost.badge`.
- **Light theme for the analysis report.** `analysis.html` has the same Light/Dark switch as the flow explorer, and the two pages share the remembered choice.
- **Finding Density card in the analysis report**, next to the final score: the weighted findings per 1,000 lines and the lines analyzed (the number the score is computed from). It shows n/a for reports scored with `score = "average"`.
- **CI docs for GitLab CI, Jenkins and Gradle:** a GitLab merge request job, a Jenkins declarative pipeline (with SARIF through the Warnings NG plugin), and Gradle `Exec` tasks using `npx` or `uvx`. Using the Docker image inside those jobs needs the entrypoint cleared and the checkout folder allowed for git; the docs show both.
- **`gnost onboard --pages` publishes the flow explorer on GitHub Pages.** Pages only serves the repository root or `docs/`, and `.gnost/flow.html` is not committed, so `--pages` also writes the explorer as `docs/index.html`. When `docs/` already holds a site (its own `index.html`, `index.md` or `README.md`, Sphinx, MkDocs, Jekyll or Docusaurus), the explorer goes to `docs/gnost/index.html` instead, so it is served next to that site without touching it. GNOST never overwrites a page it did not write: it marks its own and stops with exit code 2 before doing any work. It moves the page (with a warning) when a site appears later. It prints the Pages address from the `origin` remote and the setting to turn on. The first time, it adds `/index.html linguist-generated=true` to a `.gitattributes` in that folder, so the page does not show up as HTML in GitHub's language bar; delete the line to count it. `--pages FOLDER` or `[onboard] pages = "docs/gnost"` (or `true`) in `.gnost.toml` chooses the folder or refreshes the page on every run. New "Publish the explorer on GitHub Pages" section in the onboard docs.

### Changed
- **`gnost init --github-action` writes a workflow that runs on pull requests into `main` or `master` only** (`pull_request: branches: [main, master]`). It used to also run on every push to `main`, which ran GNOST a second time after each merge. A commented-out `push` trigger is left in the file for people who upload SARIF to code scanning, which needs scans of the main branch. Existing workflows are not changed; run `gnost init --github-action --force` to get the new one, or edit the `on:` block.
- **The `analyze` score now depends on how many findings there are for the size of the code.** Each finding weighs by severity (critical 1.0, high 0.6, medium 0.3, low 0.1, info 0.05). The weights are summed per 1,000 non-blank analyzed lines (at least 1,000), and that density becomes a score with `10 − 2 × ln(1 + density)`. Analyzer scores and the final score use the same formula, and the final score counts all findings together. Before, a score was the average severity of the findings, so ten thousand info findings scored better than one critical one. **Scores move:** JavaScript, TypeScript and Java projects usually go up by 0.5 to 1.2, Python projects down by 0.8 to 1.3. If you gate CI on `--fail-under`, run once and adjust the threshold. `[analyze] score = "average"` in `.gnost.toml` keeps the old formula until 0.8.0. New docs page "How the Score Works", with the curve and a worked example. The calibration page has new tables for twelve projects (JS/TS, Java, Python).
- Findings over `--max-findings` are no longer listed but still count in the score. Their number per severity is in the JSON (`analysis_metrics[].capped_by_severity`), so lowering the cap cannot raise a score.
- The JSON report has `summary.final_score` and `summary.score` (method, analyzed lines, density, analyzer scores), the numbers the terminal prints. The HTML report shows those same numbers and the density under the final score.

### Fixed
- `onboard --pages` prints its lines with "Pages:" in green (warnings in yellow) so they stand out, and the hint without a GitHub remote reads "open your Pages site's home page".
- The Docker image build retries the install for a few minutes when the package index does not list a fresh release yet (rc2's image failed on that once).
- **Python type checks use the project's own packages.** mypy ran inside GNOST's environment (uvx, pipx, the binary), which does not have the project's dependencies, so every `import pandas` or `import streamlit` was reported as "module not found" (high) or "untyped" (medium). In a Streamlit project that was 127 of 318 findings and two thirds of the score's weight. mypy now uses the project's virtual environment (`.venv/` or `venv/` in the analyzed folder or up to the repository root, or an activated `$VIRTUAL_ENV`), never for a remote repository. Import findings that remain (no environment, for example in CI) are `info`: they describe where GNOST ran, not the code.
- **mypy no longer stops before checking anything.** When a file could be named two ways (a `tests/` folder without `__init__.py` whose helpers are imported as `tests.helpers`), mypy stopped with "Source file found twice under different module names" and only the import errors came through, so the project's type errors were never reported. GNOST now runs mypy again with module names counted from the project root (`--explicit-package-bases`, `src/` included for src layouts), and logs a warning if it is still blocked.
- The action's pull request comment is only ever GNOST's own (`github-actions[bot]`). Before, it updated the first comment containing GNOST's marker, which could be someone else's.
- The HTML report's final score is coloured again (green, yellow, red). A placeholder was filled in the wrong order, so the colour class was lost.
- **`gnost analyze` checks the whole folder you give it.** When a project had no code files at its top level, `analyze` picked the sub-folder with the most code files, which in many projects is `tests/`, so the source code was skipped (flask, fastapi, GNOST itself; jsoup and commons-lang were analyzed from `src/test`). It now analyzes the folder given, and only steps into a folder when it is the single folder inside (an unzipped archive). Scores and finding counts change for affected projects, and a baseline written before may report findings in the source code as new.

## [0.7.0] — 2026-11-22

### Changed
- **JavaScript, TypeScript and Java are now read with tree-sitter** instead of text patterns. An `import` in a comment or a string is no longer counted, `require()` and dynamic `import()` are read exactly, `import type` and imports of only `type` names are deferred, and a syntax error in one place no longer hides the rest of the file. The old reader is kept as a fallback when a grammar cannot be loaded (`GNOST_PARSER=regex` forces it).
- **Java: same-package references are now edges** (issue #26). A class in the same package needs no import, so spring-petclinic had 10 edges for 30 files and thin diagrams; it now has 40. Static imports are attributed to their class, wildcard imports are skipped, and an import of a nested class points to its outer class's file. Larger Java projects can now show circular dependencies that were invisible before.
- `insights.json` has `project.parsers` (how each language was read: `ast`, `tree-sitter` or `regex`).
- The binary build fails when an archive grows more than 15 MiB over the 0.6.1 size (`scripts/check_binary_size.py`, baseline in `packaging/binary-size-baseline.json`). tree-sitter adds about 0.5 MiB.

### Added
- **Architecture rules.** An `[architecture]` section in `.gnost.toml` declares layers (`layers = ["api", "service", "db"]`: a layer must not import one above it) and forbidden imports (`[[architecture.rules]]` with `from`, `must_not_import` and `allow`). They are checked on the import graph, so they work for every language `onboard` reads. `ONBOARD.md` and `insights.json` (`architecture`) list the violations, and `gnost changes` reports only the ones a change adds or fixes (renames are followed). `gnost changes --fail-on-violations`, or `fail = true`, exits with code 3 when a change adds one (Maven: `-Dgnost.failOnViolations`).
- **`gnost analyze` for JavaScript, TypeScript and Java.** `.js .jsx .mjs .cjs .ts .tsx .mts .cts` and `.java` files are now analyzed with GNOST's own rules (listed in the analyze docs), on top of tree-sitter, so nothing else has to be installed (no Node, no JDK). Twelve core rules mean the same in every language and have the same id and severity; each language adds a few of its own. The same four analyzers and the same score cover them, Python still uses mypy, bandit, radon and ruff and its results do not change, and mixed projects are scored together. Every finding has a rule id shared across languages (`ROB-EMPTY-CATCH`, `MNT-COMPLEXITY`, ...), so baselines, `--fail-under` and SARIF work as for Python. `node_modules`, build output, minified files and `.d.ts` are skipped; tests are exempt from rules that do not apply to them. New `--language` option and `[analyze] languages` setting (Maven: `-Dgnost.language`).
- **"Get it running" section.** `ONBOARD.md`, the terminal summary and `insights.json` (`quickstart`, schema 1.5) say how to install, build, run and test the project and which environment variables it needs. It is read from `package.json`, `pyproject.toml`, `requirements.txt`, `pom.xml`, `build.gradle`, `Makefile`, `Dockerfile`, `docker-compose.yml`, `.env.example` and, as a last resort, GitHub Actions workflows. Every line names its source file; nothing is guessed, and `.env.example` values are never copied.
- **`gnost mcp`: GNOST for coding agents.** A read-only Model Context Protocol server over stdio (no new dependency, no network). It answers from `.gnost/insights.json` with six tools: `gnost_overview`, `gnost_entry_points`, `gnost_hotspots`, `gnost_risk`, `gnost_file` (what a file imports and who imports it) and `gnost_changes` (impact of a change, computed from git, nothing written). Paths are kept inside the project and nothing in the repository is run. See the new "Use GNOST with coding agents" page.
- **Progress feedback by default.** `gnost onboard` shows a progress bar with the step it is on (and a start line) when run in a terminal, so a long run is no longer a blank screen. It stays quiet in CI and pipes; `--progress` forces it and `--no-progress` (or `GNOST_NO_PROGRESS=1`) turns it off. Everything goes to stderr. Maven: `-Dgnost.noProgress`.

---

## [0.6.1] — 2026-11-22

### Changed
- **The flow explorer is always interactive.** `flow.html` and `gnost open flow` used to show a flat Mermaid picture for diagrams under about 150 arrows, which is hard to use. Every `.mmd` diagram now opens as the interactive explorer, whatever its size (`--view mermaid` still draws the flat picture).
- **Results for a repository address go to `.gnost/<repo-name>/`** instead of `.gnost/`, so several repositories never overwrite each other. The end of the run prints the exact `gnost open` command.
- `ONBOARD.md` now names `flow-complete.mmd` and says how it relates to `FLOW-full.md` (the same for a small project).

### Added
- A **download button** in the explorer saves the diagram on screen as a PNG (with a margin and the theme's background).
- The explorer's **legend** is pinned at the top of the right panel, so it no longer scrolls out of view.

### Fixed
- The `git log` window used a date without a time, which git completes with the current time of day. A very large `[history] days` could return no history at some hours. It is now an exact timestamp (and no limit for a huge window).

---

## [0.6.0] — 2026-11-21

### Added
- **`gnost init`** writes a complete `.gnost.toml` with every setting at its default and a comment on each, so you never need the docs to start (`--print` shows it, `--force` overwrites). It can also wire GNOST into the build with small edits that keep your formatting and comments: `--pom` adds `gnost-maven-plugin` to `pom.xml`, `--npm` adds a `gnost` script to `package.json`, `--github-action` writes `.github/workflows/gnost.yml` (it runs the GNOST action: pull request comment, the `.gnost/` guide as an artifact, optional quality gate and code scanning). `--dry-run` shows what would change.
- **Update notice.** `gnost --version` and `gnost version` say on stderr when a newer release exists (checked at most once a day, against pypi.org). It prints nothing when offline, in scripts and pipes, or in CI, never changes the exit code, and can be switched off with `check_updates = false` or `GNOST_NO_UPDATE_CHECK=1`.
- **Change hotspots.** When the project is a git repository, `ONBOARD.md` has a "Change Hotspots" table (also in the terminal summary) and `insights.json` has `change_history`: the files that change most often, with commits, distinct authors, recent commits, lines added and removed and the last change, ranked by a 0 to 100 score. One `git log` call reads the history (365 days, 5,000 commits by default); renames are followed, `.mailmap` is honoured, bots and mass-reformat commits are ignored. Settings are in a new `[history]` section of `.gnost.toml`. With no usable history (not a repository, a shallow CI checkout, no git) the table is left out and the JSON says why. The insights schema is now 1.4 (the field is additive).
- **`gnost changes BASE[..HEAD]`** shows what a change touches, the way a reviewer would ask: the changed files (added, modified, deleted, renamed), the **blast radius** (files that import them, up to `--depth`, including importers of deleted files), the risky files among them, routes added, removed or touched, and **new or fixed circular dependencies** (the base commit is exported with `git archive` into a temporary folder; your working tree is never touched). `--findings` runs the analyzers on the changed Python files only. Output: terminal, `--format markdown|json`, and `.gnost/changes/changes.md` and `changes.json`.
- **Remote repositories.** `gnost onboard`, `analyze` and `changes` accept an `https://` or `ssh` repository address (and `--ref BRANCH`). GNOST makes a partial clone in a temporary folder, writes the results to the current folder and deletes the clone, also on Ctrl+C. Nothing from the repository runs: hooks, submodules and symlinks are off, the analyzers ignore the repository's own mypy and ruff configuration, and its `.gnost.toml` is not read. Limits: 10 minutes and 500 MB. Plain `http://`, `git://` and `file://` addresses are refused.
- **Maven goals for every command.** `gnost:changes`, `gnost:stats`, `gnost:folders`, `gnost:files`, `gnost:open` (`-Dgnost.open=false` for CI), `gnost:init` and `gnost:version` join `onboard`, `analyze` and `summary`. `onboard`, `analyze` and `changes` take `-Dgnost.ref` for repository addresses. Plugin release: 0.6.0.
- **Footer and `AGENTS.md`.** Generated Markdown files end with a "Generated by GNOST" line (the command suggested fits the main language: `uvx`, `npx` or `mvn`; switch it off with `footer = false`). `gnost init --agents` writes an `AGENTS.md` that points coding agents to `.gnost/ONBOARD.md` and `.gnost/insights.json`. A new docs page, "The GNOST folder", documents the layout and which parts are stable.
- **Pull request comment.** The GitHub Action has a new input `comment: "true"` that posts the `gnost changes` report as one comment per pull request and updates it on every push.
- **Risky and Changing.** `ONBOARD.md` (and the terminal summary and `insights.json`, under `risk`) lists the files that are both fragile to change and changing often: the caution score scaled by the change activity, with both scores, the number of commits and authors, and a plain-words reason such as "large file, complex code". A fragile file nobody touches, or a busy but simple one, is not listed. Needs git history. Settings are in a new `[risk]` section of `.gnost.toml` (`threshold`, `limit`, `churn_weight`). The existing caution score and its output are unchanged.
- **CI features for `gnost analyze`** (see the new "Use GNOST in CI" page). `--fail-under SCORE` fails the run when the final score (0 to 10) is lower. `--write-baseline` saves today's findings and `--baseline` then reports only new ones (matched by analyzer, rule, title, file and function, not by line number, and counted so a new finding is never hidden by a fixed one); `--fail-on-new` fails on any new finding. `--sarif` writes SARIF 2.1.0 with repository-relative paths and stable fingerprints for GitHub code scanning. `fail_under` and `baseline` can be set in `[analyze]` of `.gnost.toml`. The Maven `analyze` goal has the same options (`gnost.failUnder`, `gnost.baseline`, `gnost.writeBaseline`, `gnost.failOnNew`, `gnost.sarif`).
- **Exit codes** are now documented and consistent: 0 success, 1 error, 2 mistake in the command or config, **3 quality gate failed**, 130 interrupted.
- **GitHub Action.** `uses: mohdzain98/gnost@v0.6.0` runs the Docker image, uploads the findings to code scanning and fails the job when the gate fails (inputs: `path`, `fail-under`, `baseline`, `fail-on-new`, `sarif`, `onboard`, `version`).
- **Git layer** (internal, for the change features coming in this release): one safe place that runs `git`, with clear messages when git is missing, the folder is not a repository, the history is empty or the clone is shallow.

### Changed (breaking: where the files go)
- **The GNOST folder.** `gnost onboard` and `gnost analyze -o` now write everything into one folder in your project, `.gnost/`, instead of `ONBOARD.md` at the root and `docs/flow`, `docs/insights`, `docs/analysis`:

  | Before 0.6.0 | Now |
  |---|---|
  | `ONBOARD.md` | `.gnost/ONBOARD.md` |
  | `docs/flow/` | `.gnost/flow/` |
  | `docs/insights/gnost_insights.json` (only with `--json`) | `.gnost/insights.json` (always written) |
  | `docs/analysis/gnost_analysis.json` and `.html` | `.gnost/analysis/analysis.json` and `analysis.html` |
  | (none) | `.gnost/flow.html`, the flow explorer as one page that works offline |

  The folder has a `README.md` that says what it is, and a `.gitignore` for the large `.html` pages; the rest is safe to commit. Choose another folder with `output_dir` in `.gnost.toml`.
- **Nothing is moved or deleted for you.** `gnost open` still finds the old files when `.gnost/` does not exist yet, and tells you about the move. Run `gnost onboard .`, then delete the old files when you like. The scanners never read GNOST's own output (the new folder or the old locations). If you publish the Markdown with GitHub Pages (Jekyll), add `include: [".gnost"]` to `_config.yml`, because Jekyll skips folders that start with a dot.
- `gnost onboard` writes the insights JSON and the explorer page by default. `--mermaid` still writes only the diagram, `--insights-only` only the JSON, `--no-html` skips the page, and `--json FILE` now means "put the JSON at FILE instead". `gnost open flow` opens the saved page straight away.
- The README link added by `--inject` points to `.gnost/ONBOARD.md`, and the Maven plugin reports files written to `.gnost/`.

### Fixed
- The GitHub Action now has a unique name (`GNOST Codebase Onboarding and Quality Gate`), which the GitHub Marketplace requires. Use it as before: `uses: mohdzain98/gnost@v0.6.0`.
- Temporary clones were not deleted on Windows, because git marks its object files read-only. They are now removed.
- A very large `[history] days` crashed `gnost onboard` on Windows (a date before 1970).
- The Maven plugin's project and source-control URLs on Maven Central ended in `/gnost-maven-plugin` (Maven appends the module name to inherited URLs), which is a 404 on GitHub. The plugin POM now states them explicitly.
- Flow diagrams were empty for projects whose entry point imports nothing from the project, such as Spring Boot applications (components are found by scanning). When the entry points reach less than half of the connected files, GNOST now also walks from the files nobody imports.
- Exclude patterns that start with a dot (such as `.gnost`) lost the dot, so `.gnost` also excluded any folder named `gnost`. Only a leading `./` is removed now.
- **The standalone binary always exited with code 0**, even when a command failed (a missing path, a bad config, a failed gate). The `pip` and Docker commands were not affected, but the npm and Maven channels (which run the binary) could not fail a build. The binary now returns the real exit code.
- **Analysis score table:** findings of critical severity were counted under "info"; they are counted as high now.
- **Scan accuracy.** `gnost summary`, `stats`, `folders` and `files` skip vendored and minified JavaScript (a `vendor/` folder, `*.min.js`), as `onboard` always did; GNOST's own `vendor/` libraries had made up 12.3k of its 12.5k lines of JavaScript. `.gitignore` rules such as `test/` now match at any depth, like git does, and a folder-only rule no longer matches a file of that name. The summary shows one row per language (`JavaScript`, `TypeScript`) instead of one per file extension (`JavaScript.js`, `TypeScript.tsx`).
- **Help text.** `gnost --help` had an old `open:` block next to the docs' full `open|show:` block; there is one correct block now.

---
## [0.5.3] — Smaller Maven plugin — 2026-11-19

### Changed
- **Maven plugin:** it is now small (about 0.1 MB instead of 146 MB per release, because Maven Central limits how much each month's releases may total). It no longer carries the binaries. It uses `-Dgnost.binary`, then a `gnost` on `PATH` of the same version (a different version is ignored with a warning), then a copy in `~/.gnost`, which it downloads once from the GitHub Release of the same version after checking a SHA-256 built into the plugin. `-Dgnost.home` and `-Dgnost.downloadUrl` (a mirror) are new. If the download fails, the error tells you to install gnost with `pipx` or `npm` so it is found on `PATH`.
- **Maven plugin output:** every run prints the cache folder, the exact `gnost` command with its working directory, and the files it wrote.
- **Release pipeline:** release candidates never upload to Maven Central; they build the plugin, run its tests and smoke-test it against the real GitHub pre-release. Final tags upload and validate, and you publish in the Portal.

### Added
- **Maven `help` goal:** `mvn gnost:help` lists the goals and options. The README and the docs map each `mvn gnost:<goal>` to its `gnost <command>`.

### Fixed
- **Tests:** the Maven plugin's unit tests were never committed (a `.gitignore` rule for `test/` hid `src/test`), so CI compiled the plugin without running them. They are committed now and run on JDK 8, 11, 17 and 21.

The 0.5.0 plugin and its binaries stay on Maven Central. Use 0.5.3 or newer: 0.5.0 still has the `--progress` crash fixed in 0.5.2.

---
## [0.5.2] — Fixes — 2026-11-19

### Changed
- **Docs:** a "Commands by channel" page lists which commands run with pip, npm, Docker and the Maven plugin, with every Maven goal and option; the sidebar has a Home entry; the docs build without warnings.
- **npm page:** the flow explorer demo is shown in the `gnost-cli` README.

### Fixed
- **Standalone binary (npm, Maven, GitHub Release):** `gnost onboard . --progress` on macOS printed "resource_tracker: process died unexpectedly" and a usage error after finishing. The progress bar library created a multiprocessing lock, which relaunched the binary with arguments it did not understand. The bar now uses a thread lock, and the binary runs such helper launches instead of rejecting them. The binary smoke test now covers `--progress`.
- **`gnost analyze -o`:** in a project with no `.git` or `pyproject.toml` above it, the report was written to `/docs/analysis` and failed on a read-only root. It now goes to `docs/analysis` inside the project, like `gnost onboard`.

---
## [0.5.1] — Distribution fixes — 2026-11-19

### Changed
- **npm:** the platform binaries moved to the `@gnost-cli` scope (`@gnost-cli/darwin-arm64`, `@gnost-cli/linux-x64`, `@gnost-cli/windows-x64`). `npx gnost-cli` is unchanged. The old `gnost-cli-<platform>` packages are deprecated.
- **npm and PyPI pages:** `gnost-cli` has its own README, keywords and links; the PyPI page uses a pip/pipx/uvx README.

### Fixed
- **Scanner:** a project that sits inside a folder named `build`, `out`, `dist`, `env` or similar is no longer skipped; ignored folders are matched below the scan root only.
- **Release tooling:** archive extraction uses the `data` filter where Python provides it.

---
## [0.5.0] — Distribution — 2026-11-18

GNOST is now installable without Python and without a global tool: from PyPI, npm, Maven and Docker.

### Added
- **npm:** `npx gnost-cli onboard .` runs a standalone binary (macOS Apple silicon, Linux x86_64, Windows x86_64). The `gnost-cli` package picks the matching platform package and checks its checksum before running.
- **Maven:** `mvn io.github.mohdzain98:gnost-maven-plugin:0.5.0:onboard` (also `analyze` and `summary`) runs the standalone binary for your platform from Maven Central, no Python or Node needed. Targets Java 8+ and Maven 3.6.3+; options are `-Dgnost.*` properties and output goes to the project folder. The binaries are the `gnost-binary` artifact with `darwin-arm64`, `linux-x64` and `windows-x64` classifiers.
- **Docker:** `ghcr.io/mohdzain98/gnost`, built from the exact PyPI release for amd64 and arm64. It includes git for the change analysis planned in 0.6.0.
- **Standalone binaries** built with PyInstaller and attached to each GitHub Release with `SHA256SUMS`. The analyzers (bandit, radon, mypy, ruff) run from inside the binary, so `gnost analyze` needs no other installation.
- **Offline `gnost open` pages:** the browser libraries are embedded in the page, so it works without internet and can be sent as a file.
- **Install guide** in the docs, with a tab per channel.
- **Release pipeline:** one workflow publishes to PyPI (trusted publishing), GHCR, npm and the Maven Central Portal; release candidates go to TestPyPI and npm `next`. A separate workflow installs every channel and checks the version, after each release and weekly.

### Fixed
- **Standalone binaries:** the Linux binary is built on Ubuntu 22.04 so it starts on Debian 12 and newer systems, and the macOS binary keeps its Python library in the npm and Maven packages (symlinks are replaced by real files).
- **Windows:** the console no longer crashes on non-ASCII characters (it used cp1252), and reports show project-relative paths with forward slashes. Windows is now tested in CI.

### Changed
- The version is written in one place (`gnost/__init__.py`); packaging and the docs read it from there.
- The old PyPI-token workflow is replaced by `release.yml`.

---
## [0.4.0] — Structural Intelligence — 2026-11-15

Onboard now builds a correct dependency graph, understands frameworks, routes, cycles and risky files, and ships an interactive flow explorer.

### Fixed (`gnost onboard` correctness)
- **Dependency graph:** Python imports are now parsed with `ast` and resolved by exact module name. Packages (`__init__.py`), `from pkg import submodule`, relative imports, `src/` layouts and imports inside functions now produce edges. Before, `from app.api.v1 import chat, ...` produced none, so whole parts of an application were missing from the flow. Matching by file-name suffix (which could pick the wrong file) is gone.
- Java imports now resolve to files by package path; `.jsx`, `.tsx`, `.mjs` and `.cjs` files are scanned and resolved.
- **JS/TS imports:** `tsconfig.json` / `jsconfig.json` `paths` and `baseUrl` (JSON with comments, `extends` and `references` followed) are honored, with `@/` falling back to `src/`. Multi-line `import { ... } from`, `export ... from`, side-effect imports and dynamic `import()` (React `lazy` routes) are now detected, `?raw`-style query suffixes are ignored, and `index` files resolve. On a 380-file React app, 1,333 imports now resolve (743 aliased imports resolved none before).
- **Entry points:** `Hub.listen(...)` and similar calls are no longer a "Server listen() call"; only `app/server/http.listen` or `createServer` count. `index`/`main`/`app` files are entry points only at the project root or in `src`, `server`, `app` or `bin`, so barrel files are not. An entry point that another entry point imports (`main.tsx` -> `App.tsx`) no longer starts a second traversal.
- **Frameworks:** JS/TS projects are now identified from `package.json` dependencies (root and sub-folders such as `web/`, `api/`, skipping `node_modules`): Next.js, Nuxt, SvelteKit, NestJS, Angular, Remix, Astro, React Native, React, Vue, Svelte, Solid, Express, Fastify and Koa, with the bundler named for UI libraries ("React (Vite)"). A repo with several stacks lists each one ("FastAPI, React (Vite)").
- **Python and Java frameworks:** read from `pyproject.toml` (project, optional and Poetry dependencies), `requirements*.txt`, `Pipfile`, `pom.xml` and `build.gradle(.kts)`: Django, FastAPI, Flask, Litestar, Sanic, Tornado, aiohttp, Starlette, Streamlit, Gradio, Spring Boot, Spring Framework, Quarkus, Micronaut, Android. When a project declares dependencies but none is a known framework, no framework is reported instead of guessing from source. Without a manifest, Python is detected from real imports and app construction, and `__main__` guards, `FastAPI(`, `Flask(` and `uvicorn.run` entry points from the syntax tree, so strings and regexes that mention them (gnost scanning itself was reported as Django) no longer match. "Plain Java" is dropped when another framework is found.
- **Hotspots:** files outside the flow no longer get scores around -400; the starting file is no longer counted in every path.
- **Entry points:** test files, vendored folders (JS) and minified, bundled or `.d.ts` files are no longer scanned. Helper scripts with only a `__main__` guard are secondary entry points and start the flow only when nothing else does. A real `if __name__ == "__main__"` is required, not just the words in the file.
- **Flow:** each file is expanded once per entry point, so path count is bounded by the number of files instead of exploding (1,620 paths and a 268 KB `folder-paths.md` on a 250-file project, now about 100 paths). Flows that pass through an import cycle are no longer dropped. Mermaid diagrams still draw every dependency edge.
- Reading lists show the 15 files closest to an entry point instead of every file; file paths are shown relative to the project root everywhere; the "Execution chain" under feature paths no longer prints an unrelated path.
- `onboard` output is deterministic.

### Improved (Mermaid diagrams)
- **Size-aware diagrams:** a diagram that would be too big to read (GitHub refuses Mermaid over about 50 000 characters or 500 edges) is grouped by folder, using the deepest folder level that fits; arrows show how many file-level imports they stand for. If even that is too coarse a detailed level is kept and the least important edges dropped (cycles first), and a character-limit guard trims further. On a 380-file React app the full flow went from 107 KB and 1,333 edges to 9 KB and 150 edges.
- **Drill-down:** when `FLOW-full.md` had to be grouped, it adds a detailed file-level diagram for each of the biggest folders.
- **Cycle highlighting:** import-time circular imports are thick red, cycles that only close through a deferred import are orange, and imports that do not run at load time are dotted; a legend line explains what is shown.
- **Readable nodes:** boxes are labelled with the file path (or folder and file count) instead of the mangled id.
- `gnost open flow` / `gnost open FILE` (and `gnost show FILE`, the same command): opens a `.mmd`, `.md` or `.html` file in the browser with diagrams rendered. Big diagrams open as an interactive explorer: a folder overview first, click a folder to open its files, click a file (or pick it from the list) to see what it imports and what imports it. Dark theme by default (light on a button), outlined folder boxes, and a hint line at the bottom that describes whatever you hover over, hover focus (everything not connected fades) and zoom +/- buttons. Needs internet for the scripts (offline since 0.5.0).
- `docs/flow/flow-complete.mmd`: every file and every import, ungrouped, for tools and AI (too big to read or render on GitHub for large projects).
- Shared folders (imported by most others, e.g. utilities or db) are no longer drawn as arrows in grouped diagrams; they are listed in a note, so large projects stay readable.
- New `onboard` options: `--max-edges N` (default 80; the overview uses at most 60) and `--collapse [LEVEL]` to force folder grouping. `--depth` now limits every diagram consistently.
- `folder-paths.md` is capped at the 12 biggest features and draws smaller per-feature diagrams (69 KB to 132 KB on a real project before, about 79 KB after with many more labels).

### Added
- **Function-level flow (Python):** `gnost onboard` now follows calls function by function, not just file by file. For the program's main entry points and its routes it lists what each one calls and what those call, in a "Function-level Flow" section of `ONBOARD.md`, in `docs/flow/function-flow.md` (one Mermaid diagram per entry) and in the insights JSON (schema `1.3`: `flows` with full call trees, `callgraph` counts and any files that could not be parsed). Calls are resolved through the syntax tree and imports: same-file functions, `from x import f`, `module.f()`, classes (to their `__init__`, `Class.method()`), `self.method()` including base classes in the same file, and Celery-style `task.delay()` / `.apply_async()`. Calls through other objects (`self.client.send()`) are not followed. On a real FastAPI project it traces `POST /v1/ingest` through the Celery task into both ingestion pipelines.
- **Caution scoring:** "Caution Areas" now come from a 0-100 score per file that combines cycles (import-time or deferred), size, how many files import it, how many it imports, cyclomatic complexity (exact for Python via radon, an estimate for other languages) and `except` blocks that neither log nor re-raise (Python). Signals combine like independent risks, so one strong signal flags a file; unmeasurable signals are left out and the score is marked partial. Generated files are never listed. Entries carry the score and the factors behind it in `ONBOARD.md` and the insights JSON (schema `1.2`: `score`, `partial`, `factors`; new categories `high_complexity` and `low_observability`).
- **`.gnost.toml` configuration:** `exclude` patterns (onboard and analyze), onboard diagram options, caution `threshold`, `limit`, `weights` and `ranges`, and analyze `analyzers`, `timeout`, `max_findings` and `parallel`. Precedence is command-line flags, then the file, then defaults; unknown keys warn and bad values stop the command with exit code 2 and a message naming the setting. See the new Configuration page in the docs. Adds a `tomli` dependency on Python below 3.11.
- **Route-to-handler mapping:** `gnost onboard` lists the HTTP endpoints of a project and the function behind each one, in a "Routes" table in `ONBOARD.md`, the terminal summary and the insights JSON (schema `1.1`: new `routes` array and `stats.routes`). Supported: Flask (routes, `Blueprint` and `url_prefix`), FastAPI/Starlette (`APIRouter`, `include_router(prefix=...)`, websockets), Django (`urlpatterns`, `include()`, DRF `router.register`), Express/Fastify/Hono (`app.get`, `router.use` mounts across files), NestJS controllers and Spring MVC/Boot controllers. URL prefixes are combined across files and router nesting; paths that are not literal strings are shown as `<dynamic>`. Verified on a real FastAPI project: all 33 endpoints found with the right prefixes.
- **Circular dependency detection** in `gnost onboard`: strongly connected components of the file graph (iterative Tarjan, safe on very deep graphs) with a concrete example loop per group. Each cycle is classified as *import-time* (the files import each other as modules load) or *deferred* (every loop goes through an import inside a function, under `TYPE_CHECKING`, a dynamic `import()` or `import type`). Reported in `ONBOARD.md`, the terminal summary and the JSON; import-time cycles also appear under Caution Areas.
- **Insights JSON export:** `gnost onboard --json [FILE]` writes `docs/insights/gnost_insights.json` next to the normal output; `--insights-only` writes only the JSON. Schema version `1.0`, described by `gnost/schemas/insights.schema.json` (shipped with the package): entry points, layers, first files, hotspots, caution areas, cycles, the dependency graph (with deferred edges flagged) and stats. Paths are relative and output is deterministic.
- Test suite for the scanner, import resolver, dependency graph, flow builder and language adapters.
- Test suite for the scanner, dependency graph, flow builder and language adapters.
- Golden-file snapshot tests of `gnost onboard` on Python, JavaScript, TypeScript, Java and cyclic fixtures (`UPDATE_SNAPSHOTS=1` regenerates them).

### Fixed
- `gnost analyze`: the robustness analyzer ran `mypy --config-file mypy.ini`, which only worked when that file existed in the working directory, so type findings were silently missing. A strict default config is now bundled with the package.
- The analyzer guide templates for the HTML report were missing from the published wheel; they are now included as package data.
- `gnost onboard` output is now deterministic (stable ordering of flow paths, Mermaid edges and hotspot ranking).

### Removed
- Unused code: plugin stub, `core/counter.py`, `LANG_EXTENSIONS`, unused external tools in `ToolRunner` (pylint, semgrep, gitleaks, pip-audit, pip-licenses, safety), `find_duplicate_code`, and commented-out blocks.

### Changed
- `requires-python` is now `>=3.9`, matching CI and the classifiers.

## [0.3.0] — Static Analysis & Reporting Improvements

### Added
- `gnost analyze`
  - Maintainers now get code quality scoring with findings and analyzer-level summaries.
  - Added JSON output and HTML report generation in `docs/analysis/`.
  - Added command guide coverage under Read the Docs (`analyze`, `analyzer guide` pages).
- `gnost open report`
  - Added report-opening helper command (and shorthand `gnost open rpt`).
  - Added usage hints with OS-specific shell command fallback.

### Changed
- Standardized analyzer result reporting in terminal and HTML output with severity breakdowns.
- Added `open report` flow guidance in post-analysis completion message.
- Updated README to concise usage-focused reference content.

### Fixed
- Updated changelog/versioning metadata and release documentation to `0.3.0`.

### Notes
- `gnost analyze` is currently Python-only.
- JavaScript/TypeScript and Java analyzers are planned in follow-up releases.

## [0.2.1] — Onboarding Output & Documentation Hardening

### Added
- **ONBOARD.md Tables**
  - Added a Summary table (Language, Files, LOC)
  - Added a Stats table (Language, Files, Code, Comments, Blanks, LOC)

- **Security Policy**
  - Added `SECURITY.md` with vulnerability reporting guidance

### Changed
- **Flow Output Location**
  - `gnost onboard` now writes flow artifacts to `docs/flow` at repository root
  - Automatically creates `docs/` when it does not exist
  - `ONBOARD.md` links now point to `docs/flow/*`

### Fixed
- **Repository Root Output Resolution**
  - Running `gnost onboard` from subdirectories (for example `gnost/`) now writes outputs to repo root (`<repo>/docs` and `<repo>/ONBOARD.md`)
- **Correctly map of JSX and TSX**
  - Now js is mapped as JavaScript.js and JSX is mapped as JavaScript.jsx
  - Same mapping for ts

## [0.2.0] — Human-First Onboarding Insights

### Added
- **Languages**
  - Support for JSX and TSX as JavaScript and TypeScript respectively

- **First Files to Read**
  - Automatically highlights the most important files to start with
  - Based on entry points, execution flow, and dependency influence

- **Caution Areas**
  - Identifies high-impact and tightly coupled files
  - Warns about areas that require extra care when modifying

- **Onboarding Insights Engine**
  - New analysis layer (InsightBuilder) producing structured onboarding insights
  - Decouples analysis from rendering for future extensibility

- **Improved Mermaid Flow Diagrams**
  - Added layered diagrams (Entry / Core / Leaf)
  - Support for execution depth limiting
  - Support for combined path diagrams for grouped execution flows
  - Cleaner node naming and reduced visual noise

### Improved
- Onboarding Output Quality
- Cleaner, more readable terminal summaries
- Shortened file paths for better CLI readability

### Markdown Onboarding Documentation
- ONBOARD.md now includes human-readable onboarding guidance
- Structured sections for reading order, architecture, and risks


## [0.1.1] – Metadata & Packaging Fixes

### Fixed
- Added Python version classifiers for PyPI
- Declared project license metadata
- Added project URLs (Homepage, Documentation, Source, Issues)

### Notes
- No functional changes

---

## [0.1.0] – Initial Public Release
**Release name:** Codebase Onboarding Intelligence

### Added
- Language-agnostic core architecture for codebase analysis
- `gnost onboard` command for first-time repository onboarding
- Entry point detection for:
  - Python
  - JavaScript
  - TypeScript
  - Java
- Execution flow inference based on static dependency graphs
- Hotspot ranking to identify the most important files
- Mermaid flowchart generation for visual execution paths
- Markdown onboarding document generation (`ONBOARD.md`)
- Diagram-only mode:
  ```bash
  gnost onboard --mermaid
  ```
    which outputs a pure Mermaid file (FLOW.mmd)
- Framework detection (heuristic-based):
  - FastAPI, Flask
  - Express, NestJS
  - Spring Boot

- Clean CLI output designed for developer onboarding
- Modular adapter system for adding new languages

### Supported Languages
- Python (.py)
- JavaScript (.js, .jsx)
- TypeScript (.ts, .tsx)
- Java (.java)

### Known Limitations
- Static analysis only (no runtime execution tracing)
- Heuristic-based parsing (no AST / Tree-sitter yet)
- Limited framework awareness for frontend-heavy projects (e.g., React, Next.js)
- No method-level call graph (file-level only)

### Stability Notes
- APIs and CLI flags may change before v1.0.0
- Output format is considered stable for 0.x usage
- Designed for onboarding and exploration, not security auditing

## Planned

See `project-docs/tasks/ROADMAP.md` in the repository for the full plan. Planned for 0.4.0: circular dependency detection, insights JSON export and `--insights-only`, improved Mermaid output, route-to-handler mapping, caution scoring, a `.gnost.toml` config file and AST-aware flow for Python.

```GNOST is in early development (v0.4.0 in progress). APIs and behavior may evolve.```
