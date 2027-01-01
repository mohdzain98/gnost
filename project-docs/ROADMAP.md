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
| 0.11.0 | One engine: the older, slower code paths are removed; the JavaScript, TypeScript and Java rules of `analyze` run in the core (6 to 7 times faster); `onboard` is much faster on large folders; the `gnost-ui` skill for Tailwind and CSS |
| 0.12.0 | Go: the flow, the dependency graph and `analyze` read Go, with a small Go launcher (`go install github.com/mohdzain98/gnost/go/cmd/gnost@latest`); import-time and deferred cycles are reported apart; change hotspots work for repositories given by address; a GitHub Copilot writer for skills |

Details for every release are in the [CHANGELOG](../CHANGELOG.md).

## Next

| Version | Theme |
|---|---|
| **0.13.0** | **`gnost ask`: tell GNOST what to do in plain words.** `gnost ask "analyze this project and add a badge"` turns a sentence into one GNOST command, shows it and runs it only after you answer `y`. It needs no model and no account: a built-in grammar maps the words to the commands and flags GNOST really has. If the grammar cannot map a sentence, your own agent (Claude Code, Codex or Gemini CLI, the one you chose with `gnost agent use`) can pick the command; that is opt-in and sends only the sentence. Only `summary`, `stats`, `folders`, `files`, `onboard`, `analyze`, `changes` and `skill` can run. |
| **0.14.0** | **`gnost voice`: say it instead of typing it.** The same flow as `gnost ask`, from a WAV file or push-to-talk (Enter starts, Enter stops). The microphone and speech code is a separate, optional package, `gnost-voice`, so the main install gains no new dependency. GNOST never downloads it by itself, audio stays in memory, and you confirm every command with the keyboard. Later: a listen loop. 0.14.0 ships when the `gnost-voice` helper is ready; if it is not, this release moves to the next one and everything below it moves up. |
| **0.15.0** | **Skills for any project.** GNOST detects your framework (Django, FastAPI, Spring, Express, Next.js, React and others) and writes the matching skill. It also writes short task playbooks from your own project ("add a route", "add a test", "run and check") that point at a real example file to follow, one skill per service or module in a monorepo, and `gnost skill --check` to flag skills that are out of date. `gnost learn` and the style skill, which read only Python, JavaScript and TypeScript today, also learn Go (and Java). |
| **0.16.0** | **Security checks in `analyze`.** Likely injection (SQL, shell commands, code evaluation, unsafe HTML), hard-coded secrets, weak cryptography and unsafe deserialization, for Python, JavaScript, TypeScript and Java. Every finding shows its CWE and OWASP category, appears in code scanning (SARIF) and carries a confidence level. |
| **0.17.0** | **Two more languages.** Kotlin and C# for the flow, graph and `analyze`. |
| **0.18.0** | **Performance checks in `analyze`.** Database, HTTP or file calls inside loops, nested loops over the same collection, a regex built inside a loop, blocking calls in async code, and strings built piece by piece in a loop. |
| **0.19.0** | **Compliance and supply chain.** Dependency licenses checked against a policy in `.gnost.toml`, an SBOM export (CycloneDX), known-vulnerable dependencies, and checks of your GitHub workflows and Dockerfiles (unpinned actions, broad permissions, running as root). |
| **0.20.0** | **Rust and PHP.** For the flow, graph and `analyze`. |

## Later

- Test coverage import (lcov, coverage.xml), to flag files that are risky and untested.
- Dead code and unused exports.
- Duplicate-code detection for JavaScript, TypeScript and Java.
- Monorepo and multi-service detection, and an ownership map from CODEOWNERS and git blame.
- Score trend over time in the HTML report.
- Incremental analysis with a file-hash cache, for large repositories and CI.
- Ruby, Swift, C and C++, Dart, and SQL, dbt and Terraform files.
- Counts-only support (lines and folders) for any other language, by file extension.
- Install with Homebrew (macOS and Linux) and Scoop (Windows), from a formula or bucket that points at the release binaries. winget (built into Windows 10 and 11; every release is a pull request to Microsoft's `winget-pkgs`) and apt come only if people ask.
- More CI examples (CircleCI and others) and more coding-agent integrations, as people ask.

## How the order is chosen

- `gnost ask` and `gnost voice` come first because they change how people use every command, and they need no new
  analysis. `gnost voice` follows `gnost ask`, since it reuses its grammar and checks.
- After that, languages and analyzers alternate, so each release has one clear headline and a weak language release
  does not block an analyzer one.
- Security comes first among the analyzers because it is the most asked-for kind of check. Performance checks follow:
  they are harder to make precise, so they start from a short list of known database and HTTP calls.
- `gnost voice` depends on the separate `gnost-voice` helper. If the helper is not ready, 0.14.0 moves to the next
  release and the versions below it move up by one.
- `gnost ask` and `gnost voice` never run a command without your `y`. Typed or spoken text is treated as untrusted and
  checked against GNOST's own list of commands. The voice helper is optional and is found on your `PATH` only.
- Security checks are pattern-based, not full data-flow tracking across files. They are reported as likely issues with
  a confidence level, from a small rule set kept good rather than a large one.
- GNOST gives checks and evidence (CWE and OWASP mapping, a license policy, an SBOM), not a claim of compliance.
- Skills are built from facts, since GNOST has no model inside: accurate, but less rich than one written by hand.
  "Bring your own agent" can polish them, and its answers are checked. Generated skills keep the `gnost-` prefix, so a
  skill you wrote yourself is never overwritten. Task playbooks hold paths and names only, never source text.
- Each language has a tier: full (flow, graph, `analyze`, `learn`), flow and graph only, or counts only.

## Want to help?

Issues labelled [good first issue](https://github.com/mohdzain98/gnost/labels/good%20first%20issue) are small and
have steps. Read [CONTRIBUTING.md](../CONTRIBUTING.md) first.
