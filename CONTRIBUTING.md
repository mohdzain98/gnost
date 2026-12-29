# Contributing to GNOST

Thanks for your interest in contributing! This guide outlines a simple workflow and expectations.

## Quick Start
1. Fork the repo and create a feature branch.
2. Set up your environment.
3. Make focused changes with tests or examples when possible.
4. Open a PR with a clear description and context.

## What to Contribute
We welcome contributions in the following areas:
- Bug fixes and stability improvements
- Onboarding insights and analysis logic
- Documentation improvements (ReadTheDocs, examples)
- CLI usability enhancements
- Language adapters and scanners

If you’re unsure where to start, open a discussion or issue first.

## Setup
You need Python 3.9 or newer, git and `make` (on Windows use Git Bash or WSL). [Rust](https://rustup.rs) is
optional: `make install` looks for it, and if it is missing it asks `Install Rust now? [y/N]`. Yes runs the official
rustup installer for your system and builds the Rust core in `gnost_core/` (`rust-toolchain.toml` pins the version);
no installs GNOST from the source tree, and the Python readers do the work, as `GNOST_CORE=python` does. Run
`make install` again after installing Rust to build the core. Set `GNOST_SETUP_RUST=y` or `n` to answer in scripts.

```bash
git clone https://github.com/<your-username>/gnost.git   # your fork
cd gnost
make setup      # once: creates .venv and installs the git pre-commit hook
make install    # installs GNOST (editable) and every development tool into .venv
make check      # lint, formatting and tests: the same as CI
```

`make setup` also installs a git hook, so from then on every `git commit` runs the style checks
(ruff, whitespace, YAML and so on) and fixes what it can. If a commit is stopped, look at what the
hook changed, `git add` it and commit again.

The Makefile finds `.venv` by itself, so you do not need to activate it. If you want to, run
`source .venv/bin/activate` (`.venv\Scripts\activate` on Windows).

### Useful commands
Run `make help` to see them all.

| Command | What it does |
|---|---|
| `make setup` | One time: create `.venv` and install the pre-commit hook |
| `make install` | Install GNOST and all development tools |
| `make check` | Everything CI runs: lint, format check, tests |
| `make test` | Only the tests |
| `make lint` | Lint with ruff |
| `make format` | Format the code with ruff (it replaces black) |
| `make pre-commit` | Run every pre-commit check on all files |
| `make snapshots` | Regenerate the onboard golden files (review the git diff afterwards) |
| `make docs` / `make docs-open` | Build the documentation (and open it) |
| `make onboard` / `make analyze` | Run GNOST on this repository (`PATH_ARG=some/folder` to change it) |
| `make build` | Build the sdist and wheel |
| `make clean` | Remove build artifacts and caches |

## Development Guidelines
- Keep changes scoped and well-described.
- Maintain a professional, open-source friendly tone in code and docs.
- Prefer small, reviewable commits.
- Avoid formatting churn unrelated to your change.
- Follow core design principles in contribution code:
  - OOP practices (mainly encapsulation),
  - the Open/Closed Principle, and
  - DRY (Don't Repeat Yourself) Principle.

## Architecture Notes
GNOST follows a clear separation of concerns:
- Scanners analyze code
- Core logic builds flow and insights
- Reporters render output (terminal, markdown, diagrams)

`Please avoid mixing analysis logic into reporters or CLI commands.`

## Testing and style
If you add behavior, add or update tests when possible. Run `make check` before you push.
`make format` fixes formatting for you; the formatter is `ruff format` (it is Black-compatible,
so there is no separate black step).

CI uses ruff 0.15.4 (the same version as `.pre-commit-config.yaml`, and what `make install` installs).
A newer ruff on your machine can report different lint results, so if CI disagrees with you, run
`make install` again.

## The Rust core
`gnost_core/` holds `gnost._core`, which reads files in parallel (Python, JavaScript, TypeScript and Java facts, and the
style counts of `gnost learn`). Its map and its contract with Python are in `gnost_core/README.md`. The rule: per-file work
is in Rust, work across files stays in Python, and `FileFacts` is all that crosses.

```bash
cd gnost_core && cargo fmt && cargo clippy --all-targets -- -D warnings && cargo test   # what CI runs on the crate
make core                                          # maturin develop --release: rebuilds gnost/_core into .venv
pytest tests/facts                                 # the parity tests: Rust must equal the Python readers
python scripts/rust_facts_parity.py path/to/code   # Python files, both readers, with timings
python scripts/rust_source_parity.py path/to/code  # JS, TS and Java files, both readers
```

- Rebuild with `make core` after every change in `gnost_core/`, or Python keeps using the old build.
- The Python readers (`gnost/facts/`, the adapters) are the oracle until 0.11.0: a Rust change is correct when the
  parity tests and the parity scripts show 0 differences on real code, not only on snippets.
- Changing what crosses the boundary means bumping `CONTRACT` in `gnost_core/src/lib.rs` and in `gnost/facts/native.py`.
- The grammar versions (`tree-sitter-*`) must equal the ones pinned in `pyproject.toml`; other versions give other
  trees. The Ruff parser is pinned to one git revision on purpose.
- `GNOST_CORE=python` turns the core off, which is also how to check the Python side alone.

## Binary size
The standalone binary (npm and Maven download it) must stay small. CI fails a build whose archive is more than
30 MiB larger than the 0.6.1 size in `packaging/binary-size-baseline.json`. A new dependency that grows it needs a
reason in the pull request; raising the baseline is a deliberate, reviewed change.

## Documentation
- User-facing changes should update docs or README when needed.
- Longer docs belong in ReadTheDocs instead of README.

## Submitting a PR
- Describe what changed and why.
- Link related issues or discussions if applicable.
- Note any follow-up work or limitations.
- The pull request form asks for these and lists the checks to run (`make check`).

## Code of Conduct
This project follows the [Contributor Covenant](CODE_OF_CONDUCT.md). By taking part you agree to it.
Be respectful and constructive in all interactions.
