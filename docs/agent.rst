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

The agent reads the files closest to your typical style (10 by default, 150 lines each) and returns patterns
the numbers cannot show: how code is structured, how errors and tests are handled, how an API is shaped.
GNOST keeps an answer only when **all** of this holds, otherwise it keeps none of it:

* it is one JSON object, with at most 8 patterns of one plain sentence each (no code, links or markup);
* each pattern is in an allowed area (design, architecture, error-handling, testing, api, domain-naming)
  and says nothing about naming, type hints, docstrings or string formatting, which GNOST measures itself;
* each cites one to three ``file:line`` places that exist in the files that were sent.

The measured counts are saved in any case. Patterns are stored marked ``source: agent`` and appear in the
style skill under "Patterns your agent found", each with its first place of evidence.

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
