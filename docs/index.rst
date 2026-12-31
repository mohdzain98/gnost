GNOST — Codebase Knowledge
=======================================

GNOST explains a codebase, scores its quality, shows what a change touches, and gives your
coding agent the facts and rules, for Python, JavaScript, TypeScript, Java and Go (Go in ``onboard`` and
``changes``, not yet in ``analyze``). It identifies entry points, execution flow and core logic automatically.

It works on a folder **or straight from a repository address**
(``gnost onboard https://github.com/owner/repo``): the repository is cloned read only into a temporary
folder, nothing in it is run, and the clone is deleted afterwards.

It also supports code quality analysis through ``gnost analyze`` to score and flag
maintainability, robustness, observability, and readability issues.

It is designed for **first-day onboarding** as well as code quality triage and
continuous reporting, not just code statistics.

.. image:: ../assets/viewer_demo.gif
   :alt: The gnost flow explorer: folder overview, open a folder, open a file, hover for details
   :width: 100%

*The interactive flow explorer that* ``gnost onboard`` *and* ``gnost open flow``
*give you, shown here on GNOST's own source code.*

Usage
-----

Complete CLI usage::

    usage: gnost [command]

    options:
    -h, --help  show this help message and exit
    --version   show program's version number and exit

    Available Commands:
    command
        summary   Show a summary table
        stats     Show detailed stats per language
        folders   Show LOC grouped by folder
        files     Show the largest files by LOC
        version   Display gnost version
        onboard   Onboard a new codebase
        analyze   Analyze the codebase
        changes   What a change touches: blast radius, risk, new cycles
        open      Open a report or diagram in the browser
        show      Same as `open FILE` (shorter name)
        init      Write a complete .gnost.toml and optionally add GNOST to your build
        mcp       Serve this project's GNOST facts to coding agents (MCP over stdio, read-only)
        skill     Write skills that tell coding agents how to work in this project
        learn     Learn a repository's coding style (counts only) for the style skill
        agent     Choose the agent CLI GNOST may call (list, use NAME, off)

    Command Options:
    summary|stats|folders|files:
        --include               Comma-separated folder names to include
        --exclude               Comma-separated folder names to exclude
        --progress              Show a progress bar while scanning
        --git                   summary: languages as GitHub's language bar shows them

    onboard:
        --progress              Always show the progress bar (default: in a terminal only)
        --no-progress           Never show the progress bar
        --mermaid               Generate only Mermaid flow diagram (FLOW.mmd)
        --inject                Inject onboarding link into README.md files
        --3d                    Also write the 3D view of the flow (.gnost/flow-3d.html)
        --mindmap               Write the project map (.gnost/mindmap.svg); no README is changed
        --inject-mindmap        Write the project map and add it to the end of README.md
        --mindmap-format F      svg (default), gif (turning in 3D, needs gnost[media]) or mermaid
        --layered               Produce Layered mermaid as Entry -> Core -> Leaf
        --depth                 Limit execution flow depth (e.g. --depth 2)
        --json FILE             Write the insights JSON to FILE instead of .gnost/insights.json
        --no-html               Do not write the flow explorer page (.gnost/flow.html)
        --pages [FOLDER]        Also publish the explorer for GitHub Pages (docs/ or docs/gnost/)
        --insights-only         Write only the insights JSON
        --max-edges N           Largest diagram drawn file by file (default 80)
        --collapse [LEVEL]      Group diagrams by folder

    init:
        path                    Project folder (default: .)
        --print                 Print the default settings instead of writing .gnost.toml
        --force                 Overwrite files that already exist
        --dry-run               Show what would change, write nothing
        --pom                   Add gnost-maven-plugin to pom.xml
        --npm                   Add a "gnost" script to package.json
        --github-action         Write .github/workflows/gnost.yml
        --fork-comments         With --github-action: also write gnost-comment.yml (comments on PRs from forks)
        --agents                Write AGENTS.md and the GNOST skills (.claude/skills/) for coding agents

    mcp:
        path                    Project folder (default: .); needs `gnost onboard` run first

    skill:
        path                    Project folder (default: .)
        --kind KIND             all (default), quality, project, style or ui
        --writer NAME           Where to write it, repeatable (default: claude-skills and agents-skills;
                                all = claude-skills, claude-rules, cursor, agents-skills, agents-md, copilot)
        --language NAME         Languages to cover, repeatable (default: those found in the project)
        --dry-run               Show what would be written
        --agent [NAME]          Reword the skills with your agent (NAME, or the one set by `gnost agent use`)
        --user                  With --kind style: write it to your home folder, for every project

    learn:
        path                    Project folder or repository address (default: .)
        --as NAME               Keep it as a reference profile with this name
        --ref REF               For an address: the branch or tag to clone
        --list                  List what has been learned
        --forget NAME           Delete the profiles of this name
        --agent [NAME]          Also ask your agent for patterns the numbers miss
        --max-files N           With --agent: how many representative files to send (default 10)

    agent:
        action                  list, use or off
        name                    Agent name, for `use` (claude, codex or gemini)
        --yes                   Agree without asking (scripts)

    open|show:
        target                  report (default), flow, or a .mmd / .md / .html file
                                (`show` takes only a file)
        --path FILE             Custom report or diagram path
        --view MODE             auto|graph|mermaid: the explorer (default); mermaid draws one flat picture
        -o, --output FILE       Where to save the HTML page (default: a temp file)
        --no-open               Write the HTML but do not open a browser

    analyze:
        path                    File or directory to analyze (default: .)
        -a, --analyzer          Enable only specific analyzers
        --language NAME         Only python, javascript, typescript or java (default: all)
        --parallel              Run analyzers in parallel
        -o, --out               Write JSON and HTML report to .gnost/analysis/analysis.json|html
        -v, --verbose           Show traceback on failures
        --quiet                 Reduce logs; keep warnings/errors only
        --list-analyzers        List available analyzers and exit
        --timeout SECONDS       Analyzer timeout (default: 900)
        --compact               Write compact JSON when --out is used
        --no-progress           Hide progress updates
        --max-findings N        Per-analyzer findings limit (default: 1000)
        --fail-under SCORE      Exit with code 3 when the final score (0-10) is below SCORE
        --baseline [FILE]       Report only findings that are not in the baseline
        --write-baseline [FILE] Save today's findings as the baseline
        --fail-on-new           With a baseline, exit with code 3 on new findings
        --sarif [FILE]          Write the findings as SARIF (for GitHub code scanning)
        --sarif-min-level L     Only findings at this level or above go in the SARIF file (note, warning, error)
        --limit NAME=VALUE      Change a limit of the JavaScript, TypeScript and Java rules (repeatable)
        --badge [FILE]          Write a README badge with the final score (.gnost/badge.svg)

    files:
        --top                   Number of files to show (default: 5)
    Use `gnost <command> --help` for full command options.


Run GNOST commands from the root of a repository::

    gnost summary [path]
    gnost stats [path]
    gnost folders [path]
    gnost files [path] --top 10
    gnost onboard [path]
    gnost analyze [path] --parallel -o
    gnost changes origin/main
    gnost mcp [path]
    gnost onboard https://github.com/owner/repo
    gnost open report

Subcommand usage::

    gnost summary [path] [--include INCLUDE] [--exclude EXCLUDE] [--progress] [--git]
    gnost stats [path] [--include INCLUDE] [--exclude EXCLUDE] [--progress]
    gnost folders [path] [--include INCLUDE] [--exclude EXCLUDE] [--progress]
    gnost files [path] [--include INCLUDE] [--exclude EXCLUDE] [--progress] [--top TOP]
    gnost onboard [path] [--mermaid] [--progress] [--no-progress] [--inject] [--3d] [--mindmap] [--inject-mindmap] [--mindmap-format F] [--layered] [--depth DEPTH] [--json [FILE]] [--insights-only] [--no-html] [--pages [FOLDER]] [--max-edges N] [--collapse [LEVEL]]
    gnost analyze [path] [--parallel] [--out] [--language NAME] [--list-analyzers] [--no-progress]
    gnost changes BASE[..HEAD] [path] [--depth N] [--format text|markdown|json] [--findings] [--no-cycles] [--no-write] [--fail-on-violations]
    gnost init [path] [--print] [--force] [--dry-run] [--pom] [--npm] [--github-action [--fork-comments]] [--agents]
    gnost mcp [path]
    gnost skill [path] [--kind all|quality|project|style] [--writer NAME] [--language NAME] [--dry-run] [--agent [NAME]] [--user]
    gnost learn [path|address] [--as NAME] [--ref REF] [--list] [--forget NAME] [--agent [NAME]] [--max-files N]
    gnost agent list|use NAME|off [--yes]
    gnost open report|rpt
    gnost version

Key Commands
------------

``summary``
    Show a high-level project summary. ``--git`` shows the languages as GitHub's language bar does
    (bytes of committed files, without vendored, documentation or generated files).

``stats``
    Show detailed language statistics.

``folders``
    Show lines of code grouped by folder.

``files``
    Show the largest files by lines of code.

``onboard``
    Generate onboarding summary and execution flow outputs.

``analyze``
    Analyze code quality (Python, JavaScript, TypeScript, Java) and generate JSON/HTML findings report.

``changes``
    Show what a change touches: changed files, blast radius, risky files, routes, new cycles.

``mcp``
    Serve project facts to coding agents over MCP (read-only); see :doc:`agents`.

``skill``
    Write the quality skill for coding agents (what GNOST flags and how to avoid it); see :doc:`agents`.

``learn``
    Learn your coding style from your repositories (counts only); see :doc:`learn`.

``agent``
    Choose which of your own agent CLIs GNOST may call; see :doc:`agent`.

``open``
    Open the analysis report, the flow explorer or a diagram in the browser.

``init``
    Write a complete ``.gnost.toml`` and optionally add GNOST to your build.

``version``
    Display GNOST version.


Onboarding & Flow Analysis
--------------------------

Generate onboarding documentation::

    gnost onboard .

Onboard any public repository without cloning it yourself (read only; the results land in
``.gnost/<repo-name>/`` of the current folder, see :ref:`remote-repositories`)::

    gnost onboard https://github.com/owner/repo
    gnost analyze git@github.com:owner/repo.git --ref v1.2.0

Generate only a Mermaid flow diagram::

    gnost onboard . --mermaid

This produces:

- **.gnost/ONBOARD.md** — onboarding guide for new contributors
- **flow folder** — pure Mermaid execution flow diagrams

  - *flow-full.md* — Full Flow diagram
  - *flow-overview.mmd* — Overview Mermaid with entry and core nodes
  - *entry-paths.md* — Mermaid of different entry paths
  - *folder-paths.md* — Mermaid of all paths inside different folders


Code Analysis
-------------

Run quality analysis::

    gnost analyze .

Run with all analyzers and write report files::

    gnost analyze . --parallel -o

Available findings output:

- Terminal rich table with analyzer score and severity counts
- ``.gnost/analysis/analysis.json`` for CI or scripting
- ``.gnost/analysis/analysis.html`` for interactive inspection

Example report:

.. image:: ../assets/report_example.png
   :alt: GNOST Analysis Report
   :width: 95%

Open report::

    gnost open report

GitHub Actions
--------------

Run GNOST on every pull request: a quality gate, the onboarding guide, and one comment with what the change
touches (blast radius, risk, new cycles). Let ``gnost init`` write the workflow::

    gnost init --github-action                    # .github/workflows/gnost.yml
    gnost init --github-action --fork-comments    # also gnost-comment.yml, to comment on pull requests from forks

or add the action to a workflow yourself (it runs on pull requests into ``main`` or ``master``):

.. code-block:: yaml

   - uses: actions/checkout@v4
     with: { fetch-depth: 0 }      # full history, for hotspots and `gnost changes`
   - uses: mohdzain98/gnost@v0.11.0
     with: { comment: "true", fail-under: "7.5" }   # needs `pull-requests: write`

Pull requests from forks get a read-only token, so by default they get the report in the job summary instead
of a comment; ``--fork-comments`` adds a second workflow that posts it safely. See :doc:`ci` for every input,
the score gate, baselines, SARIF and how the fork comments work.

Use CLI docs
-------------

Use dedicated pages for details:

.. toctree::
   :maxdepth: 2
   :caption: Get Started

   Home <self>
   install
   configuration
   commands
   troubleshooting

.. toctree::
   :maxdepth: 2
   :caption: Understand a Codebase

   onboard
   folder
   changes
   gallery

.. toctree::
   :maxdepth: 2
   :caption: Code Quality

   analyze
   scoring
   analyzer_guide
   calibration
   performance

.. toctree::
   :maxdepth: 2
   :caption: Automate

   ci
   agents
   learn
   agent

Options
-------

``--include``
    Comma-separated folders to include.

``--exclude``
    Comma-separated folders to exclude.

``--top``
    Number of files to show with ``files``.

``--progress``
    Show a progress bar while scanning or onboarding. ``onboard`` also shows it by default in a terminal
    (never in CI or when output is piped); ``--no-progress`` turns it off.

``--mermaid``
    Generate only Mermaid flow diagram (FLOW.mmd) (onboard).

``--inject``
    Inject onboarding link into README.md (onboard). Not for a remote repository: GNOST does not edit the
    README of the folder you run it from.

``--3d``
    Also write ``.gnost/flow-3d.html``, the 3D view of the flow (onboard). ``gnost open flow --3d`` opens it,
    and builds it from ``.gnost/insights.json`` when it is missing.

``--mindmap``
    Write the project map, ``.gnost/mindmap.svg``, without changing any README (onboard).

``--inject-mindmap``
    Write the project map and put it at the end of README.md (onboard); for a remote repository only the map
    is written. ``--mindmap-format gif`` writes a rotating 3D image (``.gnost/mindmap.gif``, needs
    ``gnost[media]``) and ``mermaid`` a Mermaid diagram, instead of the ``.gnost/mindmap.svg`` image; on its
    own, ``--mindmap-format`` writes the map like ``--mindmap``.

``--layered``
    Produce Layered mermaid as Entry -> Core -> Leaf (onboard).

``--depth``
    Limit execution flow depth (onboard) (e.g. ``--depth 2``).

``--analyzer``
    Select analyzer(s) by name in analyze.

``-a``
    Alias for ``--analyzer``.

``-o``
    Save analysis results in ``.gnost/analysis`` (JSON + HTML).

``--timeout``
    Time limit for analyzer runs.

``--compact``
    Use compact JSON output with ``--out``.

``--max-findings``
    Limit per-analyzer findings to keep output bounded.

``--json``
    Write onboarding insights as JSON (onboard).

``--insights-only``
    Write only the insights JSON and skip ONBOARD.md and diagrams (onboard).

``--version``
    Show version and exit.

``--help``
    Show help information.


Examples
--------

Run GNOST on the current directory::

    gnost summary .
    gnost stats .
    gnost onboard .

Generate only a flow diagram::

    gnost onboard . --mermaid

Generate layered flow diagram::

    gnost onboard . --layered

Generate flow diagram with desired depth::

    gnost onboard . --depth N

Generate layered flow diagram with depth of 3::

    gnost onboard . --layered --depth 3

Show largest files::

    gnost files src --top 20

Analyze project::

    gnost analyze . --parallel -o
    gnost open report

Supported Languages
-------------------

- Python
- JavaScript
- TypeScript
- Java
- Go (``onboard`` and ``changes``; ``analyze`` does not cover it yet)

Jupyter notebooks (``.ipynb``), HTML and CSS are only counted, in ``gnost stats``, ``summary``, ``folders``,
``files`` and ``ONBOARD.md``: they get no graph, no flow and no ``analyze`` findings. Notebooks count code cells as
code and markdown cells as comments (outputs are ignored); minified files and the page GNOST writes for GitHub
Pages are left out.


Analyzer Guide
--------------

- :doc:`analyzer_guide`

Links
-----

- Source Code: https://github.com/mohdzain98/gnost
- Documentation: https://gnost.readthedocs.io
- PyPI: https://pypi.org/project/gnost/
- npm: https://www.npmjs.com/package/gnost-cli
- Maven Central: https://central.sonatype.com/artifact/io.github.mohdzain98/gnost-maven-plugin
- Docker: https://github.com/mohdzain98/gnost/pkgs/container/gnost
- Changelog: https://github.com/mohdzain98/gnost/blob/main/CHANGELOG.md
- Roadmap: https://github.com/mohdzain98/gnost/blob/main/project-docs/ROADMAP.md
- Ideas and votes: https://github.com/mohdzain98/gnost/discussions/27
