---
name: rust-style
paths:
  - "gnost_core/**/*.rs"
description: Rust code style and structure conventions for GNOST's core (gnost_core/), covering module layout, errors on untrusted input, memory, determinism, the Python boundary, tests and tooling. Apply whenever writing or editing any Rust file, not only when asked about style.
---

# Rust Style

Conventions for all Rust code in `gnost_core/`. Apply them automatically. The Python rules (`python-style.md`) cover
the Python side; the same ideas hold here: **choose the simplest design that meets today's requirement.**

What belongs in Rust, and what stays in Python, is decided in `CLAUDE.md` ("What is written in what"). This file
is only about how to write Rust.

## Layout

- One folder per language under `src/` (`python/`, `ecmascript/`, `java.rs`, later `go/`); what languages share is in
  `src/common/`; rules are in `src/rules/`. A new language is a new folder, and nothing else moves.
- Every file starts with a `//!` comment of at most 5 lines: what it holds and its role. Public items have a `///`
  line (at most 3 lines). Skip docs on obvious accessors and on tests with descriptive names.
- Aim for functions of about 40 lines and files of about 400. A file past that is split by behaviour.

## Types and errors

- Use a trait only when there are two or more real implementations (`Lang`).
- Input files are untrusted. Never panic on them: no `unwrap()`, `expect()`, indexing that can go out of range, or
  unchecked arithmetic on their content. Return `Option` or `Result`, and let a file that cannot be read come back
  flagged, not crash the batch. `unwrap()` is fine on a `Regex::new` of a constant, inside `LazyLock`, and in tests.
- Never run, load or execute anything from the files read.
- Walk trees with an explicit stack, not recursion: deeply nested code must not overflow the stack.
- No `unsafe` without a one-line reason beside it, as for `#[allow]`.

## Memory

- Read files in bounded batches, not all at once. Drop the file text and the parse tree as soon as the facts are
  taken; keep only the facts.
- Skip, or stream, a file above a size limit, and flag it as skipped. One huge file must not set the memory peak.

## Output

- Output must be reproducible: sort or use ordered maps before anything crosses to Python; never depend on
  `HashMap` iteration order.
- Counts only, never source text, in anything a profile or skill can keep.
- Match the Python behaviour the contract describes (Python's `splitlines`, `strip`, decoding of bad bytes) where
  results are compared; a test names the rule that needs it.

## The Python boundary

- Plain values cross it: tuples, `Vec`, `Option`, `HashMap`, and `#[pyclass(get_all)]` structs. No Python objects
  are held across calls.
- Release the GIL (`py.detach`) around work, and use one tree-sitter parser per thread (`map_init(Parser::new, ...)`).
- Changing the shape of what crosses means bumping `CONTRACT` in `src/lib.rs` and in `gnost/facts/native.py`.
- Pin grammar and parser versions in `Cargo.toml`; other versions give other trees. A new dependency or grammar counts
  against `scripts/check_binary_size.py`: check it.

## Tests

- Tests sit in the module (`#[cfg(test)] mod tests`) or in a `tests.rs` beside it. One behaviour per test, named for
  it (`a_nested_function_does_not_count_for_its_parent`), with the expected line, count or message written out.
- Rust integration tests live in `gnost_core/tests/`.
- A fact or a rule that Python also checks has a case in the golden files (`tests/fixtures/`) too.
- A bug fix starts with a test that fails for that bug.

## Tooling

Code must pass `cargo fmt --check`, `cargo clippy --all-targets -- -D warnings` and `cargo test` (run from
`gnost_core/`) before it is done; say so if they could not be run. Do not silence a lint with `#[allow]` without a
one-line reason.
