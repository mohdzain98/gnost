# GNOST roadmap

What has shipped and what is planned next. Plans are not promises: the order can change with feedback.
Ideas and votes go in [discussion #27](https://github.com/mohdzain98/gnost/discussions/27); a 👍 on a comment helps decide the order.

## Shipped

| Version | Highlights |
|---|---|
| 0.4.0 | Structural intelligence: circular dependencies, JSON export, route-to-handler mapping, caution scoring, `.gnost.toml` |
| 0.5.0 | Install from PyPI, npm, Docker and Maven |
| 0.6.0 | `gnost changes` (blast radius and risk of a change), remote repositories, the GitHub Action |
| 0.7.0 | `gnost analyze` for JavaScript, TypeScript and Java; architecture rules; "Get it running"; `gnost mcp` |
| 0.7.1 | Size-aware quality score, README badge, flow explorer on GitHub Pages, comments on pull requests from forks |
| 0.7.2 | SARIF upload fix for code scanning, line counts in `gnost changes`, troubleshooting page |
| 0.8.0 | A map of the whole project: mind map in the explorer, 3D view (`--3d`), project map for your README (SVG, rotating GIF or Mermaid); `summary --git` shows your GitHub language bar |

Details for every release are in the [CHANGELOG](CHANGELOG.md).

## Next

| Version | Theme |
|---|---|
| **0.9.0** | **GNOST for AI agents.** Skills that coding agents (Claude Code, Codex, Cursor, Copilot) read: your coding style (`gnost learn`, Python first), GNOST's quality rules with a check loop, and how this project works. Bring your own agent: GNOST can ask a coding agent you already use, with read-only access, and checks what it returns. No model or API key inside GNOST. |
| **0.9.1** | **Configurable limits, skill folders and more file types.** Set the limits of `gnost analyze` yourself (`[analyze.limits]`, `--limit NAME=VALUE`, `--sarif-min-level`). Choose which coding agents' skill folders `gnost skill` writes in `.gnost.toml` (`[skill] writers`). `[learn] agent = true` to use your chosen agent every time. Jupyter notebooks, HTML and CSS counted in `gnost stats` and the summary, a smaller 512 × 512 project map for READMEs, and a lighter quality loop for coding agents. |
| **0.10.0** | **Learn your style in JavaScript and TypeScript, on a faster, more stable core.** `gnost learn` and the style skill for JavaScript and TypeScript. Reading and parsing files gets faster and uses all your CPU cores, with the same results. A third profile role, "blend", to build your style skill from repositories you admire (a Google or a Microsoft codebase, by address) without calling them yours, with a weight you choose. |
| **0.11.0** | **One engine, and a skill for Tailwind and CSS.** The older, slower code paths are removed once the new core has matched them on real projects, and the `gnost-ui` skill for Tailwind and CSS arrives. |
| **0.12.0** | **One new language** for the flow, the dependency graph and `analyze`. Go first, then Kotlin, C# and Rust. |

## Later

- Duplicate-code detection for JavaScript, TypeScript and Java.
- The languages not picked for 0.12.0, and PHP.
- More CI examples (CircleCI and others) and more coding-agent integrations, as people ask.

## Want to help?

Issues labelled [good first issue](https://github.com/mohdzain98/gnost/labels/good%20first%20issue) are small and
have steps. Read [CONTRIBUTING.md](CONTRIBUTING.md) first.
