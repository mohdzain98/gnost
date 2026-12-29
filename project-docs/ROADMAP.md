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
| 0.9.0 | GNOST for AI agents: skills that coding agents read (your coding style with `gnost learn`, GNOST's quality rules, how the project works), and bring your own agent |
| 0.9.1 | Configurable limits for `gnost analyze`, choice of skill folders, Jupyter notebooks, HTML and CSS counted, a smaller project map |
| 0.10.0 | Learn your style in JavaScript and TypeScript, a faster and more stable core, and a "blend" profile role |
| 0.10.1 | Release fix: a cancelled job can no longer let a release publish; macOS builds target macOS 11 or newer |

Details for every release are in the [CHANGELOG](../CHANGELOG.md).

## Next

| Version | Theme |
|---|---|
| **0.11.0** (release candidates) | **One engine, and a skill for Tailwind and CSS.** The older, slower code paths are removed, the JavaScript, TypeScript and Java rules of `analyze` run in the core (6 to 7 times faster), `onboard` is much faster on large folders, and the `gnost-ui` skill for Tailwind and CSS arrives. |
| **0.12.0** | **One new language** for the flow, the dependency graph and `analyze`: Go. |
| **0.13.0** | **Security checks in `analyze`.** Likely injection (SQL, shell commands, code evaluation, unsafe HTML), hard-coded secrets, weak cryptography and unsafe deserialization, for Python, JavaScript, TypeScript and Java. Every finding shows its CWE and OWASP category, appears in code scanning (SARIF) and carries a confidence level. |
| **0.14.0** | **Two more languages** for the flow, graph and `analyze`: Kotlin and C#. |
| **0.15.0** | **Performance checks in `analyze`.** Database, HTTP or file calls inside loops, nested loops over the same collection, a regex built inside a loop, blocking calls in async code, and strings built piece by piece in a loop. |
| **0.16.0** | **Compliance and supply chain.** Dependency licenses checked against a policy in `.gnost.toml`, an SBOM export (CycloneDX), known-vulnerable dependencies, and checks of your GitHub workflows and Dockerfiles (unpinned actions, broad permissions, running as root). |
| **0.17.0** | **Rust and PHP** for the flow, graph and `analyze`. |

## Later

- Test coverage import (lcov, coverage.xml), to flag files that are risky and untested.
- Dead code and unused exports.
- Duplicate-code detection for JavaScript, TypeScript and Java.
- Monorepo and multi-service detection, and an ownership map from CODEOWNERS and git blame.
- Score trend over time in the HTML report.
- Incremental analysis with a file-hash cache, for large repositories and CI.
- Ruby, Swift, C and C++, Dart, and SQL, dbt and Terraform files.
- Counts-only support (lines and folders) for any other language, by file extension.
- More CI examples (CircleCI and others) and more coding-agent integrations, as people ask.

## How the order is chosen

- Languages and analyzers alternate, so each release has one clear headline and a weak language release does not block
  an analyzer one.
- Security comes first because it is the most asked-for kind of check. Performance checks follow: they are harder to
  make precise, so they start from a short list of known database and HTTP calls.
- Security checks are pattern-based, not full data-flow tracking across files. They are reported as likely issues with
  a confidence level, from a small rule set kept good rather than a large one.
- GNOST gives checks and evidence (CWE and OWASP mapping, a license policy, an SBOM), not a claim of compliance.
- Each language has a tier: full (flow, graph, `analyze`, `learn`), flow and graph only, or counts only.

## Want to help?

Issues labelled [good first issue](https://github.com/mohdzain98/gnost/labels/good%20first%20issue) are small and
have steps. Read [CONTRIBUTING.md](../CONTRIBUTING.md) first.
