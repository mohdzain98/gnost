# Go (planned for 0.12.0)

A new language is a folder in `gnost_core/src/`, and nothing else moves. This page says what goes where, so that Go support is not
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
| The Go channel: a launcher that finds or downloads the `gnost` binary and nothing more, like `packaging/npm` and `packaging/maven` | `go/` (its own module; see below) | Go |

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
6. The Go launcher in `go/`, with its tests and README, `/go/` in `CODEOWNERS`, a `go` job in `tests.yml` (working directory `go/`, run only when `go/**` changes), `SHA256SUMS` on the release, and the release job that pushes the `go/vX.Y.Z` tag (final releases only).

## The Go channel

Go has no upload registry. Publishing a module is pushing a git tag; `proxy.golang.org` serves it, so there is no
publish step and no token.

| Ecosystem | Published to | What the user runs |
|---|---|---|
| Python | PyPI | `pipx install gnost`, `uvx gnost` |
| Node | npm | `npx gnost-cli` |
| Java | Maven Central | `mvn io.github.mohdzain98:gnost-maven-plugin:X:onboard` |
| Go | a git tag, served by the Go module proxy | `go install github.com/mohdzain98/gnost/go/cmd/gnost@latest` |
| Rust (later) | crates.io | `cargo binstall gnost` |
| C# (later) | NuGet | `dotnet tool` |

**Go has no short run command like `uvx gnost`.** PyPI and npm are central registries where a package gets one flat
name. Go has none: a module is named by its repository address, so `go run` always needs the full path. That is a
choice of Go, not something to fix here. The docs therefore lead with the short commands that need no Go:
`npx gnost-cli onboard .` or `uvx gnost onboard .` for a one-off run, or Docker, or the binary of the GitHub Release.
Then, for people who want it as a Go tool:

- once, as Go developers install tools: `go install github.com/mohdzain98/gnost/go/cmd/gnost@latest`, then
  `gnost onboard .` every time (the folder is named `gnost`, so the binary is too);
- pinned per project, with Go 1.24 or newer: `go get -tool github.com/mohdzain98/gnost/go/cmd/gnost@latest` once,
  then `go tool gnost onboard .`;
- a one-off: `go run github.com/mohdzain98/gnost/go/cmd/gnost@latest onboard .`.

The Go module is a convenience for installing and pinning, not the main way a Go developer runs GNOST.

**Layout.** The module is in `go/` with the path `github.com/mohdzain98/gnost/go`, not at the repository root, so the
Go files stay out of the way of the Python, Rust and docs files:

```
go/go.mod                    module github.com/mohdzain98/gnost/go
go/cmd/gnost/main.go         a few lines that call the launcher (the folder is named gnost for the binary name)
go/internal/launcher/        the code, its tests and a README.md
```

A module in a subfolder is tagged `go/vX.Y.Z`, so every final release also pushes that tag, at the same commit as
`vX.Y.Z` (see the release job below). `/go/` is owned in `CODEOWNERS` by the maintainer.

**The launcher** does what the Maven plugin does: use `gnost` from the `PATH` if its version equals the launcher's,
otherwise download the archive of the launcher's own version for this OS and architecture from the GitHub Release,
verify it and cache it under `~/.gnost/<version>/`. It reads its version from `runtime/debug.ReadBuildInfo`; for
`(devel)` it needs `GNOST_VERSION` or a `gnost` on the `PATH`. It passes arguments and the three streams through and
returns the exit code of `gnost`. Nothing runs before the checksum matches, and `GNOST_VERBOSE=1` prints the cache
path and the command. On an unsupported platform it names the channels that work (`npx gnost-cli`, `uvx gnost`,
Docker) and exits non-zero.

**Checksums.** Go compiles the launcher from source at the tag, so a checksum cannot be written into it after the
binaries are built (the Maven jar can, because it is built last). The launcher downloads `SHA256SUMS` from the same
release and checks the archive against it. That catches a damaged download, not a compromised release; consider GitHub
artifact attestations as well.

**At release:** build the binaries as today and attach them, with `SHA256SUMS`, to the GitHub Release. A last job of
`release.yml` then creates and pushes the tag `go/vX.Y.Z` at the commit of `vX.Y.Z`, only for a final release and only
after the verify jobs pass; it needs `contents: write`, and its text is shown to the maintainer before it is added.
Nothing else is published. Optionally warm the proxy so `pkg.go.dev` shows the version at once:
`GOPROXY=https://proxy.golang.org go list -m github.com/mohdzain98/gnost/go@vX.Y.Z`.

**Things to know**
- A version is permanent: the proxy keeps a tag forever, even if it is deleted or moved. A bad version is answered by
  a newer one and a `retract` line in `go.mod`.
- Our release candidate tags (`v0.12.0rc1`) are not valid Go versions, and the job that pushes `go/vX.Y.Z` skips them,
  so a release candidate never reaches the Go proxy. The launcher is tested with a fake release server and then
  released as a final version: test it well.
- `@latest` ignores prereleases. The launcher module has its own `go/vX.Y.Z` tags; the plain `vX.Y.Z` tags do not
  version it.
- A Go developer can already use `npx`, `uvx`, Docker or the release binary, so the module is a convenience.
- The GitHub language bar settings are not changed for it.

## Do not

- Write a reader, a rule check or a parser in Python or in Go; the launcher stays about 100 lines and has no analysis logic. A new fact is a new reader in Rust.
- Move graph, scoring or report code to Rust to look consistent: it changes often and is fast enough.
- Add a dependency or a grammar without checking `scripts/check/binary_size.py`.
- Name this work as a conversion in public text; the public line is "a faster, more stable core".
