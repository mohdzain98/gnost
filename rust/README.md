# gnost_core (Rust)

GNOST's first Rust code. In 0.9.0 it only reads the style counts of Python files for `gnost learn`.
It is **not shipped**: no wheel, binary, npm package, Docker image or Maven plugin includes it, and
`gnost learn` always uses the Python reader. CI builds and tests it so 0.10.0 can switch it on.

- `src/style.rs`: the same groups and options as `gnost/facts/style.py`.
- `src/text.rs`: reads a file like the Python side (bad UTF-8 dropped, newlines folded) and counts lines.
- Parser: [`ruff_python_parser`](https://github.com/astral-sh/ruff), pinned to one revision in `Cargo.toml`.
  It is not on crates.io and its API changes, so update the revision on purpose, then run the parity test.
- A file Rust cannot read cleanly returns `has_error`; the Python numbers are used for it.

## Build and test

```bash
cd rust
cargo fmt --check && cargo clippy --all-targets -- -D warnings && cargo test
maturin develop --release          # installs gnost_core into the active virtualenv
cd .. && pytest tests/learn/test_rust_parity.py
python scripts/rust_style_parity.py path/to/a/project   # compare both on real code, with timings
```

The parity test requires identical counts from both readers on edge-case snippets and on GNOST itself.
