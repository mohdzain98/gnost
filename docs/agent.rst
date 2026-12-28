Use Your Own Agent
==================

GNOST ships no model and holds no API key. With your consent it can call **your own** agent CLI
(Claude Code, Codex or Gemini CLI) for two jobs the numbers cannot do: finding design patterns for
``gnost learn``, and rewording a skill so it reads better. It is off until you turn it on.

::

   gnost agent list          # which CLIs are found, their versions and the exact headless command
   gnost agent use claude    # shows what the agent may do, saves your choice only after "y"
   gnost agent off           # forget the choice

What the agent may do
---------------------

* It gets **only a prompt**: measured counts and a few representative files (``gnost learn``), or the text
  of a skill (``gnost skill``). Its tools are off and it runs in an empty folder, so it cannot read other
  files, edit anything or run commands.
* The code you send goes to the agent's provider, under your own account and its terms. Files that look like
  secrets are never sent, and secret values are masked. ``gnost learn`` shows the size before it sends.
* A **remote repository** is sent only when you write ``--agent NAME`` on that command, every time: its files
  could hold instructions meant for the agent.
* GNOST writes every file itself. The answer is data and is checked first.

Find patterns: ``gnost learn --agent``
---------------------------------------

::

   gnost learn . --agent               # the agent chosen with `gnost agent use`
   gnost learn . --agent claude --max-files 5
   gnost learn . --agent --dry-run     # list the files that would be sent; send and save nothing

GNOST prints the path of every file it sends before it calls the agent. The agent reads the files closest to your typical style (10 by default, 150 lines each) and returns patterns
the numbers cannot show: how code is structured, how errors and tests are handled, how an API is shaped.
GNOST checks the answer one pattern at a time and shows you each verdict, so you can see what the agent
proposed and why a pattern was dropped. A pattern is **kept** when all of this holds:

* it is one plain sentence (no code, links or markup);
* it is in an allowed area (design, architecture, error-handling, testing, api, domain-naming, other) and says
  nothing about naming, type hints, docstrings or string formatting, which GNOST measures itself;
* it cites one to three ``file:line`` places that exist in the files that were sent.

A pattern that fails one of these is **dropped** with the reason; the others are kept (at most 8 in all).
The whole answer is refused only when it is not one JSON object or when a pattern's text is unsafe (a link,
code or markup), because that points to an answer someone tampered with. ``gnost learn`` prints it in colour on a terminal (one colour per area, green for kept, red for dropped; ``NO_COLOR``
turns it off)::

   The agent proposed 8 patterns: 7 kept, 1 dropped.

   1. kept [architecture]
      Navigation is driven by a central page registry from which the entry
      point builds pages, tabs and page-specific behaviour.
      seen at: src/app.py:49, src/app.py:52

   2. dropped
      Uses snake_case names everywhere.
      because it is about something GNOST measures itself

The measured counts are saved in any case. Patterns are stored marked ``source: agent`` and appear in the
style skill under "Patterns found across the code", each with its first place of evidence.

With and without an agent
-------------------------

``gnost learn`` and ``gnost skill`` work both ways. Without an agent they use only the counts, which are exact
for what GNOST measures (naming, type hints, docstrings, sizes, library choices). With an agent the skill
also gets the patterns above, because the agent reads the code and can describe how it is structured, which
counts cannot do. GNOST has not measured whether an agent writes better code with those extra lines, so
treat them as extra context, not as a promise of accuracy.

Reword a skill: ``gnost skill --agent``
----------------------------------------

::

   gnost skill . --agent
   gnost skill --kind style --user --agent claude

The agent may reword a line, never add, drop or reorder one. Headings, blank lines and the precedence line
stay as written, every number, backtick code span and ``file:line`` of a line must survive in it, and the line
count (so the 60-line limit) cannot change. A skill whose rewording is refused keeps the generated text, and
the command says so. ``gnost onboard`` refreshes a skill from the generated text, not the reworded one.

Maven: ``mvn gnost:agent -Dgnost.action=use -Dgnost.name=claude -Dgnost.yes=true`` (a build cannot answer the
question), ``mvn gnost:learn -Dgnost.agent=claude`` and ``mvn gnost:skill -Dgnost.agent=claude``.
