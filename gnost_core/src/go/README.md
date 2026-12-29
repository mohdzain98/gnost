# Go (planned for 0.12.0)

A new language is a folder here, and nothing else moves. This page says what goes where, so that Go support is not
written in Go, and the Rust and Python parts stay as small as they can be.

## What is written in what

| Part | Where | Language |
|---|---|---|
| Reading `.go` files: imports, entry points, symbols, style counts | `gnost_core/src/go/` (tree-sitter grammar pinned in `Cargo.toml`) | Rust |
| The checks of the Go rules (the 12 core rules and Go's own) | `gnost_core/src/rules/go.rs`, a `Lang` implementation beside `ecmascript.rs` and `java.rs` | Rust |
| The adapter: extensions, entry-point names, how an import path becomes a file (`go.mod` module path) | `gnost/languages/go.py`, and one line in `gnost/analysis/languages.py` | Python |
| Rule definitions: ids, titles, severities, fix text | `gnost/analysis/rules/catalog.py`, as data | Python |
| Graph, resolver, cycles, ranking, scoring, reports, skills, MCP, config | where they are today | Python (unchanged) |
| Tests | Rust tests beside the code, `tests/fixtures/rules/go/` bad and good pairs, a golden file, adapter tests | Rust and Python |
| A Go channel, only if wanted (for example `go install`) | `packaging/go/`: it downloads or starts the `gnost` binary and nothing more, like `packaging/npm` and `packaging/maven` | Go |

Go is the language of the files being read and, at most, of a small launcher. No analysis logic is written in Go,
and nothing is ported from Python to Rust that does not read files.

## Steps

1. The reader: `gnost_core/src/go/` returns the facts of a file as plain values; bump `CONTRACT` in `lib.rs` and in
   `gnost/facts/native.py`.
2. The Python adapter and the import resolver, so `onboard` draws the graph.
3. The rules: the 12 core ids with the same ids and severities as in every language, then Go's own. Every rule needs a
   bad and a good fixture (`tests/analysis/test_rules.py` enforces it).
4. A golden file of edge cases, frozen before the code is trusted, and Rust tests for each rule.
5. Docs, `CHANGELOG.md`, the language bar and the supported-languages line in `README.md`.
6. The Go launcher, only if there is a reason for it.

## Do not

- Write a reader, a rule check or a parser in Python or in Go. A new fact is a new reader in Rust.
- Move graph, scoring or report code to Rust to look consistent: it changes often and is fast enough.
- Add a dependency or a grammar without checking `scripts/check/binary_size.py`.
- Name this work as a conversion in public text; the public line is "a faster, more stable core".
