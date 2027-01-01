Use GNOST with Coding Agents
============================

``gnost mcp`` starts a small `Model Context Protocol <https://modelcontextprotocol.io>`_ server so an AI
coding agent (Claude Code, Codex, Cursor, VS Code, Windsurf and others) can ask GNOST about your project instead of
reading hundreds of files to find the entry point.

It is **read-only**: it reads ``.gnost/insights.json``, your git history (``gnost_changes``) and the one file
an agent asks ``gnost_check`` to check. It never writes files, never runs project code and never uses the
network. Paths an agent asks about must stay inside the project.

What GNOST gives an agent
-------------------------

* **Facts and checks** over MCP (this page): the project's entry points, imports, risky files and what a change
  touches, and ``gnost_check`` to check one file right after an edit.
* **Skills** (below): short instruction files that tell the agent the rules before it writes code, so it avoids
  the findings ``gnost analyze`` would report.
* **Your own style** (:doc:`learn`): ``gnost learn`` keeps counts of how you write Python, and
  ``gnost skill --kind style`` turns them into a skill, so an agent writes the way you do.
* **Your own agent** (:doc:`agent`): GNOST can call your Claude Code, Codex or Gemini CLI, with your consent, to
  find patterns the numbers cannot show and to reword a skill, checking every answer.

Does it help?
-------------

We gave Claude Code 6 small feature tasks, each twice: once with nothing from GNOST, and once with the quality
and project skills and ``gnost_check``. Then ``gnost analyze`` measured what it wrote. Over 36 runs (3 per task
and arm) the tests passed every time, and the findings the agent added were:

========================== =============== ==============
\                          Without GNOST   With GNOST
========================== =============== ==============
New findings per run       3.17            0.22
Runs with no new finding   0 of 18         15 of 18
Cost per run               $0.19           $0.22
========================== =============== ==============

The agent added findings such as missing docstrings and missing logging. It is one small app and GNOST grades
with its own rules, so read this as a first signal. The method, the raw numbers and the limits are in
``benchmarks/`` in the repository.

Set it up
---------

1. Create the facts once (and again after big changes)::

      gnost onboard .

2. Register the server in your agent. Most clients take a command and arguments:

   .. code-block:: json

      {
        "mcpServers": {
          "gnost": { "command": "gnost", "args": ["mcp", "/path/to/project"] }
        }
      }

   Without a global install use ``"command": "npx", "args": ["gnost-cli", "mcp", "."]`` or
   ``"command": "uvx", "args": ["gnost", "mcp", "."]``.

   In Claude Code, run this **inside the project** (the entry is saved per folder), then check ``/mcp`` in a new
   session. ``gnost skill`` prints the exact line for your machine: with ``uvx`` it gives the full path to ``uvx``, a
   pinned ``gnost@VERSION`` and the full project path, which works when the ``gnost`` on your PATH is an old install
   or your editor does not see your shell's PATH::

      claude mcp add gnost -- /full/path/to/uvx gnost@0.12.0 mcp /full/path/to/project

   With an up-to-date ``gnost`` on the PATH it is ``claude mcp add gnost -- gnost mcp .``.

   Claude Code saves the entry in one of three scopes, set with ``-s``. ``local`` (the default) is private to you and
   this project. ``project`` writes a shared ``.mcp.json`` that you can commit. ``user`` applies to all your
   projects. With ``-s local`` the server starts in the project folder, so ``.`` is enough for the path::

      claude mcp add gnost -s local -- /full/path/to/uvx gnost@0.12.0 mcp .

Tools
-----

.. list-table::
   :header-rows: 1

   * - Tool
     - What the agent gets
   * - ``gnost_overview``
     - Languages, framework, size, how to install, run and test, architecture rule status
   * - ``gnost_entry_points``
     - Where the program starts, and HTTP routes
   * - ``gnost_hotspots``
     - The files everything depends on (read these first)
   * - ``gnost_risk``
     - Files that are fragile and change often, and caution areas
   * - ``gnost_file``
     - One file: what it imports, who imports it, its layer, caution areas. Test files are not in the graph, and
       neither are files that read it by path, so search the code for those too
   * - ``gnost_changes``
     - Impact of a change (``main`` or ``main..HEAD``): changed files with risk, dependents, routes, cycles. Each list is cut
       at 15 (60 for changed files) and says how many it left out
   * - ``gnost_check``
     - Findings for one Python, JavaScript, TypeScript, Java or Go file, worst first, with the fix for each. Quick
       by default (about 0.2 s for a Python file: ruff, bandit, radon and GNOST's rules); ``full=true`` adds the
       slower mypy type check. Folder-wide findings such as logging coverage are left out, because for one file they
       would be measured over that file alone. Needs no ``onboard``, and an unchanged file is answered from a cache
   * - ``gnost_rules``
     - What GNOST checks, per language (``language`` and ``analyzer`` narrow it): rule ids, severity and how to fix
       each, so an agent can write code that passes ``gnost_check``

If ``insights.json`` is missing the tools that read it say to run ``gnost onboard`` (the server does not create
it); ``gnost_check`` and ``gnost_rules`` work without it. It is
read again when the file changes, so an agent sees fresh facts after you re-run ``onboard``.

Skills: tell the agent the rules before it writes code
-------------------------------------------------------

``gnost skill`` writes short instruction files that agents read on their own, so they avoid the findings
``gnost analyze`` would report instead of learning them from a failed check::

   gnost skill .                        # .claude/skills/ (Claude Code) and .agents/skills/ (Codex, Gemini CLI)
   gnost skill . --writer all           # every target below
   gnost skill . --language python      # only these languages (default: those found in the project)
   gnost skill . --dry-run              # show what would be written

The **quality skill** says how the score works (a high finding costs six times a low one), the loop to follow
(when the task is done, call ``gnost_check`` once on each file you changed, with ``full`` when type errors cost the most
in your project, or run ``gnost analyze <file>``, and fix new findings; without GNOST tools the skill says to fix mypy errors and
split complex functions), the limits (function
length, complexity, nesting) and the rules that cost the most in each language, taken from the same rule list
``analyze`` uses. The full list goes in a reference file. Each body stays under 60 lines.

The **project skill** (after ``gnost onboard``) is the map of the codebase: the project's own agent files first
(``CLAUDE.md``, ``AGENTS.md``, ``.claude/rules/``, and the skills in ``.claude/skills/`` and ``.agents/skills/``, listed by
name only, never copied), then the commands read from its own files (install, run, test, and lint, format or type check),
where it starts, the files that matter and the files that need care. GNOST's own ``gnost-*`` files are not listed.

The **ui skill** (``gnost skill --kind ui``) says how the project writes its interface. GNOST counts, in the project's own
files, the Tailwind utility classes (JSX, TSX, HTML, Vue, Svelte and Astro), calls to class helpers such as ``cn`` and
``cva``, CSS and SCSS (custom properties, how colours and lengths are written, ``@apply``) and the component libraries it
imports. It reads ``package.json``, ``tailwind.config.*`` and ``components.json`` for the stack. Only counts are kept,
never class names or code. A choice becomes a convention only when at least 80% of its cases agree over at least 20
cases (for example "space with the Tailwind scale, not arbitrary values"); what is only common, such as the most used
utilities, the breakpoints and the spacing steps, is described and not required. The counts come from the project being
read, so nothing is stored in ``~/.gnost``. ``--kind all`` includes the ui skill when the project has Tailwind classes
or CSS, and leaves it out without a note when it has none; ``--kind ui`` on a project without any is an error.

.. list-table::
   :header-rows: 1

   * - ``--writer``
     - Writes
   * - ``claude-skills`` (default; ``agent-skills`` is its old name and still works)
     - ``.claude/skills/gnost-quality/SKILL.md`` and ``reference.md``
   * - ``claude-rules``
     - ``.claude/rules/gnost-quality.md``, limited to the project's source files
   * - ``cursor``
     - ``.cursor/rules/gnost-quality.mdc``
   * - ``agents-skills`` (default, with ``claude-skills``)
     - ``.agents/skills/gnost-quality/SKILL.md`` and ``reference.md``: the folder Codex reads and Gemini CLI
       accepts
   * - ``agents-md``
     - One section per skill in ``AGENTS.md``, between ``<!-- GNOST:SKILL:<name>:START -->`` and ``...:END -->``
       markers; the rest of the file is yours
   * - ``copilot``
     - ``.github/copilot-instructions.md``, one section per skill between ``<!-- GNOST:SKILL:<name>:START -->`` and ``...:END -->``
       markers; the rest of the file is yours

To write to the same places every time, list them in ``.gnost.toml``. A name is an agent (``claude``,
``codex``, ``gemini``, ``cursor``) or a writer from the table (``all`` too)::

   [skill]
   writers = ["claude"]      # only .claude/skills/

``--writer`` wins over the file, and the file wins over the default. It also applies to ``gnost init --agents``
and the Maven goals. ``--user`` ignores it, and an unknown name is an error that lists the valid ones.

Gemini CLI loads project skills only in a trusted folder (run ``/trust`` in it), and ``gnost skill`` says so
when it writes ``.agents/skills/``. Codex may list only the skill names to the model, so GNOST's names
(``gnost-quality``, ``gnost-project``, ``gnost-style``, ``gnost-ui``) say what each is for.

Every file says it is generated and which command refreshes it. A file is rewritten only when its text
changes, so running the command again is safe.

Notes
-----

* The server is a long-running process on stdio, so there is no Maven goal for it.
* Messages are one JSON object per line (JSON-RPC 2.0); diagnostics go to stderr, never stdout.
