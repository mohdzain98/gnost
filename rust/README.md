# The Rust core

GNOST's Rust core is the module `gnost._core`, built into the `gnost` wheel by maturin (`pyproject.toml`
sets `manifest-path = "rust/Cargo.toml"` and `module-name = "gnost._core"`). `gnost` uses it when it
imports and `CONTRACT` matches, and falls back to its Python readers otherwise; `GNOST_CORE=python` turns
it off. Today it reads the line count and the `gnost learn` style counts of Python files.

## The contract

`extract(paths: list[str], want_style: bool) -> list[tuple]`, in the order of the paths:
`(path, has_error, loc, style)`, where `style` is `{group: {option: count}}` or `None`.

- Files are read in parallel with the GIL released; only plain values cross to Python.
- `has_error` means the core could not read the file cleanly (missing, null byte, syntax error): Python
  reads that file itself.
- `CONTRACT` is bumped whenever this shape changes. `gnost/facts/native.py` holds the same number and
  ignores a core with another one.

## Code map

- `src/lib.rs`: `extract` and the module. `src/text.rs`: reads a file like the Python side (bad UTF-8
  dropped, newlines folded) and counts lines. `src/style.rs`: the same groups and options as
  `gnost/facts/style.py`.
- Parser: [`ruff_python_parser`](https://github.com/astral-sh/ruff), pinned to one revision in `Cargo.toml`.
  It is not on crates.io and its API changes, so update the revision on purpose, then run the parity test.
- The Rust version is pinned in `rust-toolchain.toml` at the repository root.

## Build and test

```bash
cargo fmt --check && cargo clippy --all-targets -- -D warnings && cargo test   # in rust/
make core                                  # maturin develop --release: builds gnost/_core into .venv
pytest tests/learn/test_rust_parity.py tests/facts
python scripts/rust_style_parity.py path/to/a/project   # both readers on real code, with timings
```

The parity test requires identical counts from both readers on edge-case snippets and on GNOST itself.
The version in `rust/Cargo.toml` must equal `gnost.__version__` (`tests/packaging/test_core_version.py`).
