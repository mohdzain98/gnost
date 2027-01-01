Learn Your Coding Style
=======================

``gnost learn`` reads your Python, JavaScript and TypeScript repositories and keeps what it finds as **counts**: how often you
name things in snake_case, write ``X | None`` or ``Optional[X]``, use f-strings, and so on. No code
and no names are stored. ``gnost skill --kind style`` then turns the counts into a short skill, so a
coding agent writes the way you do in every project.

For now, ``gnost learn`` and the style skill cover only Python, JavaScript and TypeScript, not Java or Go.
``gnost onboard``, ``changes``, ``analyze`` and the quality and project skills do read Java and Go.

Files are parsed, never run. JavaScript and TypeScript (``.js``, ``.jsx``, ``.mjs``, ``.cjs``, ``.ts``, ``.tsx``;
declaration files are skipped) are read by GNOST's Rust core only: on a platform where the core is not in use,
``gnost learn`` says so and learns from the Python files alone.

For JavaScript and TypeScript it counts names (functions, classes, constants, file names), ES modules against
``require``, ``import type``, named against default exports, ``interface`` against ``type``, ``any`` against
``unknown``, typed parameters and return types, how ``catch`` blocks and ``throw`` are written, ``console`` against
a logger, template literals, the test framework, the libraries you choose for HTTP, validation, web, ORM and
state, and the sizes of functions and files. Their counts are kept under ``es.`` groups next to the Python ones,
and the rules say "In JavaScript and TypeScript" or "In TypeScript". The Tooling section also reads Prettier
(``printWidth``, ``semi``, ``singleQuote``), ``tsconfig.json`` ``strict`` and ``"type": "module"`` from the project.

Learn
-----

::

   gnost learn .                 # a repository of yours (your own style, named by its folder)
   gnost learn . --as work       # keep it as a reference under this name
   gnost learn https://github.com/pallets/flask --blend   # a repository you follow: merged into your style
   gnost learn https://github.com/pallets/flask     # someone else's: a reference, named flask
   gnost learn --list            # what has been learned
   gnost learn --forget work     # remove a profile
   gnost learn --patterns work   # the agent patterns kept for it, numbered, with their evidence
   gnost learn --patterns work --remove 3   # remove pattern 3 (the counts stay)

To use the agent every time, set ``agent = true`` under ``[learn]`` in ``.gnost.toml``. It is a switch, never a
name: the agent is the one you chose with ``gnost agent use`` (so you have already agreed to it), and GNOST says
"using claude (from .gnost.toml)" before it runs. With no agent chosen it says so and learns without one.
``--no-agent`` turns it off for one run. A remote address ignores the file and still needs ``--agent NAME``.

A profile has one of three roles. ``me`` is your own code (a folder learned without ``--as``). ``blend`` is a
repository you chose to follow with ``--blend``: its counts are merged with yours, weighted by its score like any other,
and the skill says how many of each it learned from ("from 2 of your repositories and 1 you chose to follow").
``reference`` (an address, or ``--as NAME``) is kept for comparison and never merged. A project that you learned as
``blend`` or ``reference`` gets a style skill from its own profile alone. To change a role, learn the repository again
with or without ``--blend``.

Learning the same repository again replaces its profile. Files that ``.gitignore`` covers and
generated files are left out. If you ran ``gnost analyze -o`` in the repository first, the profile is
weighted by its score (a clean repository counts more than a messy one); otherwise it counts half.

Profiles are kept in ``~/.gnost/.learn/profiles/`` (set ``GNOST_LEARN_DIR`` to move them), one file per
repository named by a 12-character id, as JSON that follows ``style-profile.schema.json``: the repository name,
its file count and score, the counts per habit, the tooling it found (such as the ruff line length) and, with
``--agent``, the validated patterns. It never holds source code. A cloned repository's own ``.gnost.toml`` is never read.

Write the skill
---------------

::

   gnost skill --kind style              # into this project: .claude/skills/gnost-style/
   gnost skill --kind style --user       # into your home folder: every project's agent reads it

Patterns found by your agent belong to the repository they came from: a project's style skill lists only its own,
and the personal skill written with ``--user`` lists none. A library choice ("For http, use httpx") is written only
when that project uses that kind of library.
A project you learned as a reference (``--as NAME``) gets a style skill from its own profile alone, so the skill
follows that project's conventions and not your habits from other repositories.
The Tooling section (line length, formatter, mypy strict) is read from the project's own ``pyproject.toml`` or
``ruff.toml``, not from what your learned repositories have in common.

``--user`` accepts ``--writer claude-skills`` (default) or ``claude-rules``. ``--kind all`` never
includes the style skill, so your habits are not committed into a team's repository unless you ask for it.

A convention is written only when at least 80% of its cases agree over at least 20 cases (5 for a
library choice); each line shows its evidence, such as ``(97% of 1,204)``. Only your own profiles
count; references are for comparison. Habits that GNOST's quality rules flag, such as ``print`` for
output, are listed apart with the note that quality wins. Function and file sizes are given as a
typical value and a 90% limit. The formatter, line length and strict mypy are read from
``pyproject.toml`` or ``ruff.toml`` and kept only where your repositories agree.

Maven: ``mvn gnost:learn -Dgnost.as=flask`` (also ``-Dgnost.list=true``, ``-Dgnost.forget=NAME``, ``-Dgnost.patterns=NAME`` and ``-Dgnost.remove=N``) and
``mvn gnost:skill -Dgnost.kind=style -Dgnost.user=true``.
