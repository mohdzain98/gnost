# GNOST: Codebase Knowledge

[![PyPI](https://img.shields.io/pypi/v/gnost)](https://pypi.org/project/gnost/)
[![Python](https://img.shields.io/pypi/pyversions/gnost)](https://pypi.org/project/gnost/)
[![License](https://img.shields.io/github/license/mohdzain98/gnost)](https://github.com/mohdzain98/gnost/blob/main/LICENSE)

GNOST is a lightweight static analysis CLI that helps you understand an unfamiliar codebase in minutes. It finds where execution starts, maps how it flows, points out the files that matter most, and writes onboarding documentation and Mermaid diagrams. `gnost analyze` adds a quality score with prioritized findings.

Good for first-day onboarding, audits and exploring code you did not write.

## What you get

- **Entry points and routes:** where execution starts, and HTTP endpoints for Flask, FastAPI, Django, Express, NestJS and Spring.
- **Execution flow:** Mermaid diagrams of imports, plus function-level flow for Python.
- **How to get it running:** install, run and test commands and the environment variable names, read from the project's own files (nothing guessed).
- **Hotspot files and caution areas:** the files most worth reading first, and the risky ones to read carefully.
- **Circular imports**, listed and drawn.
- **`ONBOARD.md`:** a written guide to the repository, plus the same facts as JSON for tools and AI, all saved in a `.gnost/` folder.
- **Quality analysis:** maintainability, robustness, observability and readability, with a score and prioritized findings for Python, JavaScript, TypeScript and Java. Gate CI on the score, send SARIF to GitHub code scanning, and tune the rule limits in `.gnost.toml`.
- **A map of the project:** a mind map and a 3D view in the explorer, and a 512 × 512 picture of it (SVG or turning GIF) for your README (`--inject-mindmap`).
- **For coding agents:** an MCP server, skills and your own style (see below).
- **Any repository by address:** `gnost onboard https://github.com/owner/repo` clones it read only, writes the results to `.gnost/<repo-name>/` in your current folder and deletes the clone. Nothing in the repository is run.
- **Languages:** Python, JavaScript, TypeScript and Java. Notebooks, HTML and CSS are counted in the line tables.

## Install

```bash
pip install gnost
```

Or install it as an isolated tool:

```bash
pipx install gnost
```

Or run it once without installing:

```bash
pipx run gnost onboard .
uvx gnost onboard .
```

Requires Python 3.9 or newer.

## Usage

```bash
gnost onboard .                  # writes the .gnost/ folder: guide, diagrams, JSON, explorer
gnost onboard . --layered --depth 3
gnost summary .                  # languages, files and lines of code
gnost stats .                    # detailed stats per language
gnost folders .                  # lines of code by folder
gnost files .                    # largest files
gnost analyze .                  # quality report
gnost analyze . --parallel -o    # run analyzers in parallel and open the report
gnost open flow                  # interactive flow explorer in your browser
gnost changes origin/main        # what your change touches: blast radius, risk, new cycles
gnost mcp .                      # MCP server for coding agents
gnost skill .                    # skills that tell an agent the rules before it writes code
gnost learn .                    # learn how you write Python, for the style skill
gnost onboard https://github.com/owner/repo   # any public repository (read only)
gnost init                       # write a complete .gnost.toml
gnost init --github-action       # GitHub workflow: quality gate and a comment on each pull request
gnost init --github-action --fork-comments   # also comment on pull requests from forks
```

Add an optional `.gnost.toml` at the repository root for excludes, weights and thresholds. Command-line flags win over the file.

## Explore the flow in your browser

`gnost open flow` opens the diagrams as an interactive explorer: a folder overview first, click a folder to see its files, click a file to see what it imports and what imports it. It works offline.

![GNOST flow explorer](https://raw.githubusercontent.com/mohdzain98/gnost/main/assets/viewer_demo.gif)

## For coding agents

GNOST also works as a helper for AI coding agents (Claude Code, Codex, Gemini CLI, Cursor and others):

- **`gnost mcp`** is a read-only [MCP](https://modelcontextprotocol.io) server. An agent asks it where execution starts, what a change touches, and `gnost_check` checks one file right after an edit.
- **`gnost skill`** writes short instruction files (`.claude/skills/`, `.agents/skills/`, Cursor rules, `AGENTS.md`) that tell the agent the rules before it writes code. Choose where in `.gnost.toml` with `[skill] writers`.
- **`gnost learn`** keeps counts of how you write Python (never source text) so the style skill makes an agent write the way you do. `gnost agent use claude` lets it also ask your own Claude Code, Codex or Gemini CLI for patterns; GNOST ships no model and no key.

In a small benchmark (36 runs of Claude Code, with and without the skills and `gnost_check`) the agent added 0.22 new findings per run instead of 3.17, and the tests passed every time. It is one small app and GNOST grades with its own rules, so read it as a first signal ([method](https://github.com/mohdzain98/gnost/blob/main/benchmarks/README.md)).

Setup and details: [Use GNOST with coding agents](https://gnost.readthedocs.io/en/latest/agents.html).

## The analysis report

![GNOST analysis report](https://raw.githubusercontent.com/mohdzain98/gnost/main/assets/report_example.png)

## Links

- Documentation: https://gnost.readthedocs.io
- Source: https://github.com/mohdzain98/gnost
- Issues: https://github.com/mohdzain98/gnost/issues
- Changelog: https://github.com/mohdzain98/gnost/blob/main/CHANGELOG.md
- Roadmap: https://github.com/mohdzain98/gnost/blob/main/project-docs/ROADMAP.md
- Ideas and votes: https://github.com/mohdzain98/gnost/discussions/27

MIT licensed.
