# GNOST for Go tools

This Go module installs `gnost`, which explains a codebase, scores its quality and shows what a change touches.
It reads Go, Python, JavaScript, TypeScript and Java. Documentation: <https://gnost.readthedocs.io>.

```bash
go install github.com/mohdzain98/gnost/go/cmd/gnost@latest
gnost onboard .
```

To pin it in a project (Go 1.24 or newer):

```bash
go get -tool github.com/mohdzain98/gnost/go/cmd/gnost@latest
go tool gnost onboard .
```

You do not need Go to run GNOST: `npx gnost-cli onboard .` and `uvx gnost onboard .` do the same.

## What it does

The module is a small launcher without analysis logic. It starts the `gnost` program of its own version:

1. A `gnost` on your `PATH` (from pip, pipx or npm) of the same version. On Windows only a `gnost.exe` counts.
2. A copy in `~/.gnost/<version>/`.
3. Otherwise it downloads the archive for your system from the GitHub Release of that version, once (50 to 70 MB). It
   checks it against the release's `SHA256SUMS` before unpacking. This catches a damaged download; it cannot
   catch a release that was itself tampered with, because both files come from the same place.

There are binaries for macOS (Apple silicon), Linux (x86_64, glibc 2.35 or newer) and Windows (x86_64). `HTTPS_PROXY` is used if set.

| Variable | Effect |
|---|---|
| `GNOST_VERBOSE=1` | Print which program is used, and why others were skipped |
| `GNOST_HOME` | The cache folder, instead of `~/.gnost` |
| `GNOST_VERSION` | The release to run, only for a launcher built from a checkout (an installed one runs its own version) |

## Work on it

From this folder: `go vet ./...` and `go test ./...`. The tests use a fake release server and need no network. To try a
local build: `go build -o /tmp/gnost ./cmd/gnost && GNOST_VERSION=0.12.0 GNOST_VERBOSE=1 /tmp/gnost version`.
