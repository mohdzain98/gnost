# GNOST — Codebase Knowledge
[![PyPI](https://img.shields.io/pypi/v/gnost?label=PyPI)](https://pypi.org/project/gnost/)
[![npm](https://img.shields.io/npm/v/gnost-cli?label=npm)](https://www.npmjs.com/package/gnost-cli)
[![Docker](https://img.shields.io/badge/docker-ghcr.io-2496ED?logo=docker&logoColor=white)](https://github.com/mohdzain98/gnost/pkgs/container/gnost)
[![Maven](https://img.shields.io/maven-central/v/io.github.mohdzain98/gnost-maven-plugin?label=Maven)](https://central.sonatype.com/artifact/io.github.mohdzain98/gnost-maven-plugin)
[![Go](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fproxy.golang.org%2Fgithub.com%2Fmohdzain98%2Fgnost%2Fgo%2F%40latest&query=%24.Version&label=Go&logo=go&logoColor=white&color=00ADD8)](https://pkg.go.dev/github.com/mohdzain98/gnost/go)
[![Tests](https://github.com/mohdzain98/gnost/actions/workflows/tests.yml/badge.svg)](https://github.com/mohdzain98/gnost/actions/workflows/tests.yml)
[![GitHub Action](https://img.shields.io/badge/GitHub_Action-GNOST-2088FF?logo=githubactions&logoColor=white)](https://github.com/marketplace/actions/gnost-codebase-onboarding-and-quality-gate)
[![Website](https://img.shields.io/badge/website-GitHub_Pages-222222?logo=github&logoColor=white)](https://mohdzain98.github.io/gnost/)
[![License](https://img.shields.io/github/license/mohdzain98/gnost)](./LICENSE)

GNOST explains a codebase, scores its quality, shows what a change touches, and gives your coding agent the facts and rules, for Python, JavaScript, TypeScript, Java and Go.<br>
It detects entry points, maps execution flow, identifies critical files, and generates onboarding documentation and Mermaid diagrams.  

It also performs quality analysis (`gnost analyze`) for maintainability, robustness, observability, and readability to provide a fast quality score and prioritized findings.

Perfect for first-day onboarding, audits, and codebase exploration.

![GNOST flow explorer: folder overview, open a folder, open a file, hover for details](https://raw.githubusercontent.com/mohdzain98/gnost/main/assets/viewer_demo.gif)

**See real output before you install anything:** the [gallery](https://gnost.readthedocs.io/en/latest/gallery.html) has guides for flask, fastapi, express, spring-petclinic and gin (Go).

## 🚀 Why GNOST?
- Quickly build a mental model of a new codebase, **even from a repository address** (`gnost onboard https://github.com/owner/repo`)
- See how execution flows without reading everything
- Generate onboarding docs and Mermaid diagrams with one command

## 🧠 What GNOST Does
- Works on a folder **or a repository address** (`gnost onboard https://github.com/owner/repo`): read-only clone, nothing in it is run, deleted afterwards
- Writes a **"Get it running"** section: how to install, run and test the project and which environment variables it needs, read from its own files (`package.json`, `pyproject.toml`, `Makefile`, `Dockerfile`, `.env.example`, ...)
- Detects **where execution starts**
- Infers **high-level execution flow**
- Identifies **hotspot files** (most important code)
- Generates **onboarding documentation**
- Produces **Mermaid flow diagrams**, plus an interactive **browser explorer** (`gnost open flow`)
- Draws the whole project as a **mind map**, a **3D view** (`--3d`) and a **map for your README** (SVG, rotating GIF or Mermaid, `--inject-mindmap`)
- Finds **HTTP routes** (Flask, FastAPI, Django, Express, NestJS, Spring), **circular imports** and **caution areas** (risky files to read carefully)
- Traces **function-level flows** for Python, and exports everything as **JSON** for tools and AI
- Reads an optional **`.gnost.toml`** for excludes, weights, thresholds and rule limits
- Runs code **quality analysis** for maintainability, robustness, observability, and readability, with a score you can gate CI on (SARIF for GitHub code scanning, a baseline, a pre-commit hook)
- Helps **coding agents** (MCP server, skills, your own style): see [For coding agents](#for-coding-agents-since-090)
- Counts **Jupyter notebooks, HTML and CSS** in `summary`, `stats` and the guide (counted only, not analyzed)

## Install

Pick the channel you already use. The same version is published to all of them.

| Channel | Command | Needs |
|---|---|---|
| pip | `pip install gnost` | Python 3.9+ (macOS 11+) |
| uv / pipx | `uvx gnost onboard .` or `pipx run gnost onboard .` | Python 3.9+ |
| npm | `npx gnost-cli onboard .` | Node 18+ (no Python) |
| Docker | `docker run --rm --user "$(id -u):$(id -g)" -v "$PWD":/repo ghcr.io/mohdzain98/gnost onboard /repo` | Docker (no Python) |
| Maven | `mvn io.github.mohdzain98:gnost-maven-plugin:0.12.0:onboard` | Java 8+, Maven 3.6.3+ (no Python) |
| Go | `go install github.com/mohdzain98/gnost/go/cmd/gnost@latest`, then `gnost onboard .` (once: `go run github.com/mohdzain98/gnost/go/cmd/gnost@latest onboard .`) | Go 1.21+ (no Python), from 0.12.0 |

The npm package carries a standalone binary for macOS (Apple silicon), Linux (x86_64) and Windows (x86_64).
The Maven plugin is small: it uses a matching `gnost` found on your `PATH`, or downloads the same binary once from the
GitHub Release (checked against a SHA-256 built into the plugin) and keeps it in `~/.gnost`. The Go launcher does the same,
and checks the download against the `SHA256SUMS` of the release.

The Maven goals run the same commands as the CLI:

| Maven goal | Runs |
|---|---|
| `mvn gnost:onboard` | `gnost onboard` |
| `mvn gnost:analyze` | `gnost analyze` |
| `mvn gnost:summary`, `gnost:stats`, `gnost:folders`, `gnost:files` | the same commands |
| `mvn gnost:changes -Dgnost.refs=origin/main` | `gnost changes` |
| `mvn gnost:skill` | `gnost skill` |
| `mvn gnost:learn` | `gnost learn` |
| `mvn gnost:agent` | `gnost agent` |
| `mvn gnost:open`, `gnost:init`, `gnost:version` | the same commands |
| `mvn gnost:help` | lists the goals and their options |

Options are `-Dgnost.*` properties, for example `mvn gnost:analyze -Dgnost.out=true`.
See the [install guide](https://gnost.readthedocs.io/en/latest/install.html) for details.

Run the onboarding scan:

```bash
gnost onboard .
```

## Explore the flow in your browser (since 0.4.0)

`gnost onboard .` saves everything in a `.gnost/` folder in your project: the guide (`ONBOARD.md`),
`insights.json`, Mermaid diagrams in `flow/` and the explorer page. For big projects,
`gnost open` opens them as an interactive explorer instead of one tangled picture:

```bash
gnost open flow
# or any file: gnost open .gnost/flow/flow-complete.mmd   (gnost show FILE does the same)
```

- **Folder overview first.** Each outlined box is a folder; arrows show how many imports go between them.
- **Click a folder** to see its files and the files it touches, with one arrow per neighbouring folder.
- **Click a file** (or pick it from the list) to see what it imports and what imports it.
- **Hover anything** and everything not connected to it fades, so its boxes and arrows stand out; the line at the bottom
  tells you its connections (for example `gnost/core/resolver.py: imports 2 files · imported by 6 files`).
- **Zoom** with the magnifier `+` / `-` buttons, the mouse wheel, or the Fit button.
- **Download** what is drawn as a PNG with the arrow button under the zoom buttons.
- Dark by default, with a light theme button. Circular imports are red and orange.

| Folder overview (hovering a folder) | A file and what connects to it |
| --- | --- |
| ![Folder overview](https://raw.githubusercontent.com/mohdzain98/gnost/main/assets/viewer_folders.png) | ![File view with hover](https://raw.githubusercontent.com/mohdzain98/gnost/main/assets/viewer_file_hover.png) |

The example above is GNOST analysing its own source code.

## A map of the whole project (since 0.8.0)

Big projects turn the full import graph into a hairball. 0.8.0 adds three ways to see the whole project at once:

- **Mind map** (the "Mind map" button in the explorer). The project in the middle, folders as branches, every file on
  the outer ring. Entry points are green, the most imported files amber, and bigger dots are imported by more files.
  Imports stay hidden until you click a file. Deep or crowded folders start closed; click one to open it.
- **3D view**: `gnost onboard . --3d`, then the "3D view" button (or `gnost open flow --3d`). Every folder is a
  cluster you can rotate and fly through; click a file to see what it imports and what imports it, by name.
- **A map in your README**: `gnost onboard . --inject-mindmap` adds the map as an image at the end of `README.md`
  (`.gnost/mindmap.svg`, light or dark with the reader's theme). `--mindmap-format gif` makes it turn in 3D
  (needs `pip install "gnost[media]"`; the npm, Maven and Docker builds include it), `mermaid` writes a Mermaid block.
  `--mindmap` writes only the map file, without touching any README.

| Mind map (a file clicked) | 3D view (a file clicked) |
| --- | --- |
| ![Mind map](https://raw.githubusercontent.com/mohdzain98/gnost/main/assets/viewer_mindmap.png) | ![3D view](https://raw.githubusercontent.com/mohdzain98/gnost/main/assets/viewer_3d.png) |

The README map of GNOST itself, as the GIF:

![GNOST's own project map, turning in 3D](https://raw.githubusercontent.com/mohdzain98/gnost/main/assets/mindmap.gif)

## Minimal usage examples

```bash
gnost summary .
gnost stats .
```

## Analysis (since 0.3.0)

```bash
gnost analyze .
gnost analyze . --parallel -o
gnost open report
```

### Analysis report preview

![GNOST analysis report](https://raw.githubusercontent.com/mohdzain98/gnost/main/assets/report_example.png)

## What does my change touch? (since 0.6.0)

```bash
gnost changes origin/main                      # files, blast radius, risky files, routes, new cycles
gnost analyze . --fail-under 7.5 --sarif       # quality gate for CI, SARIF for GitHub code scanning
gnost onboard https://github.com/owner/repo    # a repository by address; nothing in it is run
```

Run it on every pull request with the GitHub Action (a comment with the blast radius and risk, plus a quality gate):

```yaml
- uses: actions/checkout@v4
  with: { fetch-depth: 0 }        # full history, for hotspots and `gnost changes`
- uses: mohdzain98/gnost@v0.12.0
  with: { comment: "true", fail-under: "7.5" }   # needs `pull-requests: write`
```

See [Use GNOST in CI](https://gnost.readthedocs.io/en/latest/ci.html), or run `gnost init --github-action` to write the workflow for you. Pull requests from forks get the report in the job summary (GitHub gives them a read-only token); `gnost init --github-action --fork-comments` adds a second workflow that comments on them too ([how it works](https://gnost.readthedocs.io/en/latest/ci.html#comments-on-pull-requests-from-forks)).

### Analysis scope

- `gnost analyze` checks **Python, JavaScript, TypeScript, Java and Go** (Go since 0.12.0, the others since 0.7.0). Python uses mypy, bandit, radon and ruff; the other languages use GNOST's own rules, so nothing else needs to be installed (no Node, no JDK, no Go toolchain).

## For coding agents (since 0.9.0)

GNOST also works as a helper for AI coding agents (Claude Code, Codex, Gemini CLI, Cursor and others):

- **`gnost mcp`** is a read-only [MCP](https://modelcontextprotocol.io) server. An agent asks it where execution starts, what a change touches, and `gnost_check` checks one file right after an edit.
- **`gnost skill`** writes short instruction files (`.claude/skills/`, `.agents/skills/`, Cursor rules, `AGENTS.md`) that tell the agent the rules before it writes code. Choose where in `.gnost.toml` with `[skill] writers`.
- **`gnost learn`** keeps counts of how you write Python (never source text) so the style skill makes an agent write the way you do. `gnost agent use claude` lets it also ask your own Claude Code, Codex or Gemini CLI for patterns; GNOST ships no model and no key.

In a small benchmark (36 runs of Claude Code, with and without the skills and `gnost_check`) the agent added 0.22 new findings per run instead of 3.17, and the tests passed every time. It is one small app and GNOST grades with its own rules, so read it as a first signal ([method](https://github.com/mohdzain98/gnost/blob/main/benchmarks/README.md)).

Setup and details: [Use GNOST with coding agents](https://gnost.readthedocs.io/en/latest/agents.html).

## 🌍 Supported Languages
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)
![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white)
![Java](https://img.shields.io/badge/Java-ED8B00?style=for-the-badge&logo=openjdk&logoColor=white)
![Go](https://img.shields.io/badge/Go-00ADD8?style=for-the-badge&logo=go&logoColor=white)

GNOST reads Python with `ast` and JavaScript, TypeScript, Java and Go with tree-sitter, so imports in comments and strings are never counted and the same-package references of Java and Go show up in the graph. Jupyter notebooks, HTML and CSS are counted in the line tables only.

## Does it help coding agents? (benchmark)

Details of the benchmark mentioned above.

We gave Claude Code the same 6 small feature tasks twice, once without GNOST and once with the GNOST skill and
`gnost_check`, then ran `gnost analyze` on what it wrote. 36 runs, 3 per task and arm:

| | Without GNOST | With GNOST |
|---|---|---|
| New findings per run (missing docstrings, missing logging) | 3.17 | 0.22 |
| Runs with no new finding | 0 of 18 | 15 of 18 |
| Tests passed | 18 of 18 | 18 of 18 |
| Cost per run | $0.19 | $0.22 |

It is one small subject app and GNOST grades with its own rules, so read it as a first signal, not proof. Method,
raw numbers and limits: [benchmarks/](benchmarks/README.md).

## 🎯 Who Is This For?
- Developers joining a new team
- Engineers reviewing legacy code
- Startup founders auditing repos
- Tech leads onboarding new hires
- Open-source contributors

## 📊 Example Use Cases
- First-day onboarding automation
- Codebase documentation generation
- Architecture visualization
- Legacy system analysis
- Rapid technical due diligence

## ⚡ Speed and roadmap
- **Speed:** on public folders of 2,700 Python and 3,200 Java files `onboard` takes **about 5 s**, down from 32 to 50 s before the Rust core (Apple M1). Method, numbers and how to repeat them: [docs: performance](https://gnost.readthedocs.io/en/latest/performance.html).
- **Roadmap:** where GNOST is going: [roadmap](project-docs/ROADMAP.md).

## 📦 Details
![Python](https://img.shields.io/pypi/pyversions/gnost?label=pip%3A%20Python)
![Node](https://img.shields.io/node/v/gnost-cli?label=npm%3A%20Node)
[![PyPI downloads](https://static.pepy.tech/badge/gnost)](https://pepy.tech/project/gnost)
[![npm downloads](https://img.shields.io/npm/dt/gnost-cli?label=npm%20downloads)](https://www.npmjs.com/package/gnost-cli)

Install commands for every channel are in the [Install](#install) table above.

## 📚 Documentation:
[![Docs](https://img.shields.io/readthedocs/gnost?label=docs)](https://gnost.readthedocs.io)

## 📜 Changelog:
[![Changelog](https://img.shields.io/badge/changelog-CHANGELOG.md-blue)](./CHANGELOG.md)

## 🤝 Contributing

Contributions are welcome. Start with the issues labelled
[good first issue](https://github.com/mohdzain98/gnost/labels/good%20first%20issue).

```bash
make setup      # once: .venv and the pre-commit hook
make install    # GNOST and the development tools
make check      # lint, formatting and tests (what CI runs)
```

`make help` lists every command. See [CONTRIBUTING.md](./CONTRIBUTING.md) for the full guide.
By taking part you agree to the [Code of Conduct](./CODE_OF_CONDUCT.md).

## 🧩 Philosophy
GNOST prioritizes:
- Fast insights over deep AST complexity
- Practical developer onboarding
- Clear summaries over raw metrics
- Zero-config usage

It is designed to be simple, fast, and immediately useful.

## License

MIT License
