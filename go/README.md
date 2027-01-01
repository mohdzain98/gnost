# gnost for Go

[![Go Reference](https://pkg.go.dev/badge/github.com/mohdzain98/gnost/go.svg)](https://pkg.go.dev/github.com/mohdzain98/gnost/go)
[![License](https://img.shields.io/github/license/mohdzain98/gnost)](https://github.com/mohdzain98/gnost/blob/main/LICENSE)

GNOST is a static analysis CLI that turns an unfamiliar codebase into an onboarding guide in minutes. This module is the Go
way to get it: `go install` gives you a small `gnost` command that runs the standalone GNOST program, so **you do not need
Python or Node**. It reads Go, Python, JavaScript, TypeScript and Java projects.

## Install

Needs Go 1.21 or newer (only to install the launcher).

```bash
go install github.com/mohdzain98/gnost/go/cmd/gnost@latest
gnost onboard .
```

The long name is typed once: after `go install`, the command is just `gnost`. The first run downloads the standalone
program for your system (see "How the launcher works").

### Use without installing

```bash
go run github.com/mohdzain98/gnost/go/cmd/gnost@latest onboard .
```

`go run` builds the launcher once and keeps it, but it asks the Go proxy on every run (about two seconds, and it needs the
network). It also reports every exit code other than 0 as 1, so a CI step that relies on the exit code of `gnost analyze`
(3 when the score gate fails) should use the installed `gnost`. If you want to use `go run` every day, an alias hides the length:

```bash
alias gnost='go run github.com/mohdzain98/gnost/go/cmd/gnost@latest'
```

### Pin it in a project (Go 1.24 or newer)

```bash
go get -tool github.com/mohdzain98/gnost/go/cmd/gnost@latest
go tool gnost onboard .
```

The version is written to your `go.mod`, so everyone on the project runs the same one.

## What you get

- **Where execution starts:** entry points (`main` packages), and for Python, JavaScript, TypeScript and Java also HTTP routes.
- **How it flows:** Mermaid diagrams of the imports between files and folders. In Go the graph is built from `go.mod`
  modules and from the names each file declares.
- **What matters most:** hotspot files and caution areas (risky files to read carefully), and the change hotspots from git history.
- **`ONBOARD.md`:** a written guide to the repository, and the same facts as JSON for tools and AI, all saved in a `.gnost/` folder.
- **Quality report** (`gnost analyze`) for maintainability, robustness, observability and readability. For Go there are 15 rules
  (for example `defer` in a loop, `panic` in library code, a shell command built from a variable). GNOST's own rules do the work,
  so nothing else is needed: no Go toolchain for the analysis, no Node, no JDK.
- **A map of the project:** a mind map and a 3D view in the explorer, and a picture of it for your README (`--inject-mindmap`).
- **What a change touches:** `gnost changes origin/main`.
- **For coding agents:** `gnost mcp` (a read-only MCP server) and `gnost skill` (instruction files for Claude Code, Codex,
  Cursor, Copilot and others).
- **Any repository by address:** `gnost onboard https://github.com/owner/repo` clones it read only, writes the results to
  `.gnost/<repo-name>/` in your current folder and deletes the clone. Nothing in it is run.

See a real Go result in the [gin guide](https://github.com/mohdzain98/gnost/blob/main/docs/gallery/gin/ONBOARD.md) of the gallery.

## Commands

```bash
gnost onboard .                 # writes the .gnost/ folder: guide, diagrams, JSON, explorer
gnost summary .                 # languages, files and lines of code
gnost stats .                   # detailed stats per language
gnost folders .                 # lines of code by folder
gnost files .                   # largest files
gnost analyze .                 # quality report
gnost open flow                 # interactive flow explorer in your browser
gnost changes origin/main       # what your change touches
gnost mcp .                     # MCP server for coding agents
gnost skill .                   # skills for coding agents
gnost version
```

Settings (excludes, weights, thresholds) go in an optional `.gnost.toml` at the repository root. Every command, and
every option, is in the [documentation](https://gnost.readthedocs.io).

## What is not there for Go yet

- `gnost learn` and the style skill read only Python, JavaScript and TypeScript for now. Go is planned for 0.15.0.
- Import cycles are not reported for Go: Go forbids them between packages, and the files of one package use each other by design.
- There are no run commands for Go in the "Get it running" part of the guide yet.

## How the launcher works

The module is a small launcher without analysis logic. It starts the `gnost` program of its own version:

1. A `gnost` on your `PATH` (from pip, pipx or npm) of the same version. On Windows only a `gnost.exe` counts.
2. A copy in `~/.gnost/<version>/`.
3. Otherwise it downloads the archive for your system from the GitHub Release of that version, once (50 to 70 MB). It
   checks it against the release's `SHA256SUMS` before unpacking. This catches a damaged download; it cannot
   catch a release that was itself tampered with, because both files come from the same place.

There are binaries for macOS (Apple silicon), Linux (x86_64, glibc 2.35 or newer) and Windows (x86_64). `HTTPS_PROXY` is used if set.
On another system, use `pipx install gnost`, `uvx gnost onboard .` or the Docker image `ghcr.io/mohdzain98/gnost`.

An installed launcher always runs its own version, so `go install ...@v0.12.0` stays on 0.12.0 until you install another.
Several launchers starting together are safe: the first to finish puts the program in place and the others use it.

| Variable | Effect |
|---|---|
| `GNOST_VERBOSE=1` | Print which program is used, and why others were skipped |
| `GNOST_HOME` | The cache folder, instead of `~/.gnost` |
| `GNOST_VERSION` | The release to run, only for a launcher built from a checkout (an installed one runs its own version) |

## Other ways to get GNOST

`pip install gnost` or `uvx gnost`, `npx gnost-cli`, the Docker image `ghcr.io/mohdzain98/gnost`, and the Maven plugin
`io.github.mohdzain98:gnost-maven-plugin`. They run the same commands.

## Work on it

From this folder: `go vet ./...` and `go test ./...`. The tests use a fake release server and need no network. To try a
local build: `go build -o /tmp/gnost ./cmd/gnost && GNOST_VERSION=0.12.0 GNOST_VERBOSE=1 /tmp/gnost version`.

## Links

- Documentation: https://gnost.readthedocs.io
- Source: https://github.com/mohdzain98/gnost
- Issues: https://github.com/mohdzain98/gnost/issues
- Changelog: https://github.com/mohdzain98/gnost/blob/main/CHANGELOG.md
- Roadmap: https://github.com/mohdzain98/gnost/blob/main/project-docs/ROADMAP.md
- Ideas and votes: https://github.com/mohdzain98/gnost/discussions/27

MIT licensed.
