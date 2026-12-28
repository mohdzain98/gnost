# The Rust core

GNOST's Rust core is the module `gnost._core`, built into the `gnost` wheel by maturin (`pyproject.toml`
sets `manifest-path = "rust/Cargo.toml"` and `module-name = "gnost._core"`). `gnost` uses it when it
imports and `CONTRACT` matches, and falls back to its Python readers otherwise; `GNOST_CORE=python` turns
it off. Today it reads the text facts, imports, entry reasons, framework signals, the call-graph symbols, route facts, complexity measures and the `gnost learn` style
counts of Python files. With the core, Python no longer parses a file it read.

## The contract

`extract(paths: list[str], want_style: bool) -> list[RawFacts]`, in the order of the paths. A `RawFacts` holds
plain values: `path`, `has_error`, `loc`, `generated`, `complexity`, `imports` (`(target, names, level,
deferred)` tuples, sorted by target), `entry_reasons`, `imported` and `called` (sorted names, or `None`), `symbols` (`RawSymbols`: functions with their calls, classes
and imports, or `None`), `routes` (`RawRoutes`: decorators, mounts, `urlpatterns`; its imports are the symbols'), `measures` (highest complexity, silent handlers) and `style` (`{group: {option: count}}`, or `None`). `gnost/facts/native.py` turns it into `NativeFacts`.

- Files are read in parallel with the GIL released; only plain values cross to Python.
- `has_error` means the file did not parse (or could not be read): `imports` and `entry_reasons` then come
  from text patterns, and `imported`, `called`, `symbols`, `routes`, `measures` and `style` are `None`. Python still reads such a file itself
  until the Python readers are removed.
- `CONTRACT` is bumped whenever this shape changes. `gnost/facts/native.py` holds the same number and
  ignores a core with another one.

## Code map

- `src/lib.rs`: `extract` and the module. `src/python.rs`: one parse, every fact of a file. `src/text.rs`: reads
  a file like the Python side (bad UTF-8 dropped, newlines folded), counts lines, the generated check and the
  rough complexity. `src/imports.rs`: imports, entry reasons and framework signals, and their text-pattern
  fallback. `src/symbols.rs`: functions, classes, imports and calls for the call graph. `src/routes.rs`: decorators, mounts and `urlpatterns`. `src/measures.rs`: complexity as radon counts it and silent `except` blocks. `src/tree.rs`: statements in `ast.walk` order. `src/style.rs`: the same groups and options as `gnost/facts/style.py`.
- Parser: [`ruff_python_parser`](https://github.com/astral-sh/ruff), pinned to one revision in `Cargo.toml`.
  It is not on crates.io and its API changes, so update the revision on purpose, then run the parity test.
- The Rust version is pinned in `rust-toolchain.toml` at the repository root.

## Build and test

```bash
cargo fmt --check && cargo clippy --all-targets -- -D warnings && cargo test   # in rust/
make core                                  # maturin develop --release: builds gnost/_core into .venv
pytest tests/learn/test_rust_parity.py tests/facts
python scripts/rust_facts_parity.py path/to/a/project --style   # both readers on real code, with timings
```

The parity test requires identical counts from both readers on edge-case snippets and on GNOST itself.
The version in `rust/Cargo.toml` must equal `gnost.__version__` (`tests/packaging/test_core_version.py`).
