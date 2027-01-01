Analyze
=======

``gnost analyze`` runs quality analyzers and reports scores plus findings.

Current implementation target
-----------------------------

- **Python**, checked with mypy, bandit, radon and ruff.
- **JavaScript and TypeScript** (``.js .jsx .mjs .cjs .ts .tsx .mts .cts``), checked with GNOST's own rules
  (since 0.7.0). Nothing else has to be installed: no Node, no ESLint, no JDK.
- **Java** (``.java``), checked with the same kind of rules (since 0.7.0).
- **Go** (``.go``), checked with the same kind of rules (since 0.12.0). No Go toolchain is needed.

A project can mix languages. The same four analyzers (robustness, maintainability, observability, readability)
and the same score cover all of them. ``node_modules``, build output (``dist``, ``build``, ``.next``, ``coverage``),
minified files, ``.d.ts`` files and Maven or Gradle output (``target``, ``.gradle``) are skipped, and test files are exempt from the rules that do not apply to
tests (for example ``console.log`` and long functions).

In Go, a folder named ``build``, ``dist``, ``out``, ``target`` or ``env`` is an ordinary package, so its ``.go`` files are
analyzed unless ``.gitignore`` lists them. ``vendor/`` and ``testdata/`` are skipped, ``_test.go`` files count as test
files, and generated files (``// Code generated ... DO NOT EDIT.``) give no findings.

JavaScript and TypeScript rules
-------------------------------

Every finding carries a rule id. The same id is used for the same idea in every language, so a baseline or a
SARIF alert keeps its meaning. Findings marked *per file* are one finding with a count, so a few hundred long
lines are one remark and not hundreds.

.. list-table::
   :header-rows: 1
   :widths: 22 14 14 50

   * - Rule
     - Analyzer
     - Severity
     - What it flags
   * - ``ROB-EMPTY-CATCH``
     - robustness
     - medium
     - A ``catch`` block or ``.catch()`` handler with nothing in it (a comment counts as a reason)
   * - ``ROB-LOOSE-EQUALITY``
     - robustness
     - low
     - ``==`` and ``!=`` (comparing with ``null`` is accepted). Per file
   * - ``ROB-UNSAFE-EVAL``
     - robustness
     - high
     - ``eval()`` and ``new Function()``. Not in test files
   * - ``ROB-UNSAFE-HTML``
     - robustness
     - high
     - ``innerHTML`` or ``dangerouslySetInnerHTML`` set from a value that is not a literal. Not in test files
   * - ``ROB-UNTYPED-ANY``
     - robustness
     - low
     - An explicit ``any`` (TypeScript). Per file
   * - ``ROB-TS-SUPPRESS``
     - robustness
     - low
     - ``@ts-ignore`` and ``@ts-nocheck`` (TypeScript). Per file
   * - ``MNT-COMPLEXITY``
     - maintainability
     - low to high
     - Cyclomatic complexity above 10 (above 15 medium, above 20 high)
   * - ``MNT-LONG-FUNCTION``
     - maintainability
     - low, medium
     - A function longer than 60 lines (120 medium). Not in test files
   * - ``MNT-LONG-FILE``
     - maintainability
     - low, medium
     - A file longer than 500 lines (1000 medium)
   * - ``MNT-DEEP-NESTING``
     - maintainability
     - low
     - Control statements nested more than 4 levels deep
   * - ``MNT-MANY-PARAMS``
     - maintainability
     - low
     - More than 5 parameters
   * - ``OBS-SWALLOWED-ERROR``
     - observability
     - low
     - A ``catch`` that does not log, rethrow, use or report the error. Not in test files
   * - ``OBS-PRINT-LOGGING``
     - observability
     - info
     - ``console.log``, ``debug``, ``info`` and ``trace`` instead of a logger. Per file, not in test files
   * - ``RDB-NAMING``
     - readability
     - info
     - snake_case functions and variables, lowercase class names. Per file
   * - ``RDB-LONG-LINE``
     - readability
     - info
     - Lines over 120 characters (links and imports are exempt). Per file
   * - ``RDB-COMMENTED-CODE``
     - readability
     - info
     - Comments that are mostly code. Per file
   * - ``RDB-TODO``
     - readability
     - info
     - ``TODO``, ``FIXME``, ``XXX`` and ``HACK`` comments. Per file

Change the limits
-----------------

The numbers in the rules above ("longer than 60 lines", "over 120 characters"...) are defaults, and you can
change them for your project. They apply to **JavaScript, TypeScript, Java and Go**; Python is checked by mypy,
bandit, radon and ruff, which have their own scales.

.. list-table::
   :header-rows: 1
   :widths: 28 12 60

   * - Limit
     - Default
     - Used by
   * - ``max_function_lines``
     - 60
     - ``MNT-LONG-FUNCTION`` ("Function is too long")
   * - ``max_complexity``
     - 10
     - ``MNT-COMPLEXITY`` (cyclomatic complexity of one function)
   * - ``max_file_lines``
     - 500
     - ``MNT-LONG-FILE``
   * - ``max_nesting``
     - 4
     - ``MNT-DEEP-NESTING`` (nested blocks in one function)
   * - ``max_parameters``
     - 5
     - ``MNT-MANY-PARAMS``
   * - ``max_class_methods``
     - 30
     - Java: a class with too many methods
   * - ``max_line_length``
     - 120
     - ``RDB-LONG-LINE``

Put them in ``.gnost.toml``, which ``gnost analyze`` reads from the project folder (and which the GitHub Action
reads too, since it analyzes your checked-out repository):

.. code-block:: toml

   [analyze.limits]
   max_function_lines = 100
   max_complexity = 15

or give them on the command line, which wins over the file:

.. code-block:: bash

   gnost analyze . --limit max_function_lines=100 --limit max_complexity=15

A limit is a whole number of 1 or more. A misspelled name in ``.gnost.toml`` is a warning that lists the names
that exist; a bad value, or a bad ``--limit``, stops the run with a message. Findings are also graded by how far
over the limit they are (twice the limit is a higher severity than just over it), so changing a limit moves the
severities too. A higher limit also raises the score: fewer findings per 1,000 lines. See :doc:`ci` for the
GitHub Action.

Java rules
----------

Java has the same twelve core rules as JavaScript and TypeScript (``ROB-EMPTY-CATCH``, ``MNT-COMPLEXITY``,
``MNT-LONG-FUNCTION``, ``MNT-LONG-FILE``, ``MNT-DEEP-NESTING``, ``MNT-MANY-PARAMS``, ``OBS-SWALLOWED-ERROR``,
``OBS-PRINT-LOGGING``, ``RDB-NAMING``, ``RDB-LONG-LINE``, ``RDB-COMMENTED-CODE``, ``RDB-TODO``), with the same
severity, and these of its own:

.. list-table::
   :header-rows: 1
   :widths: 26 16 12 46

   * - Rule
     - Analyzer
     - Severity
     - What it flags
   * - ``ROB-CATCH-GENERIC``
     - robustness
     - low
     - ``catch (Exception e)`` or ``catch (Throwable t)``
   * - ``ROB-STRING-EQUALITY``
     - robustness
     - medium
     - A string literal compared with ``==`` or ``!=``
   * - ``ROB-UNSAFE-EXEC``
     - robustness
     - high
     - ``Runtime.getRuntime().exec(...)`` with a command that is not a literal. Not in test files
   * - ``OBS-PRINT-STACKTRACE``
     - observability
     - low
     - ``printStackTrace()`` instead of logging. Per file, not in test files
   * - ``MNT-GOD-CLASS``
     - maintainability
     - low, medium
     - A class with more than 30 methods (60 medium). Not in test files

``OBS-PRINT-LOGGING`` means ``System.out`` and ``System.err`` in Java. Classes named ``*Test``, ``*Tests`` or ``*IT``
and anything under a ``test`` folder count as test files.

Go rules
--------

Go has the same twelve core rules, with the same analyzer and severity, and three more. This is what they mean in Go:

.. list-table::
   :header-rows: 1
   :widths: 26 16 12 46

   * - Rule
     - Analyzer
     - Severity
     - What it flags
   * - ``ROB-EMPTY-CATCH``
     - robustness
     - medium
     - ``if err != nil { }`` with nothing in it (a comment counts as a reason). Not in test files
   * - ``ROB-DEFER-IN-LOOP``
     - robustness
     - low
     - ``defer`` directly in a ``for``: it runs when the function returns, not after each pass. Not when the loop is left
       right after it (``return``, ``break``), or in test files
   * - ``ROB-PANIC``
     - robustness
     - low
     - ``panic`` in library code. Not in ``package main``, ``init``, ``Must...`` functions, functions that call
       ``recover``, for "unreachable" code, or in test files
   * - ``ROB-UNSAFE-EXEC``
     - robustness
     - high
     - ``exec.Command`` with a shell and ``-c`` (or ``/c``, ``-Command``) whose command text is not a constant. Values
       passed after the text of ``sh -c`` are fine. Not in test files
   * - ``MNT-COMPLEXITY``
     - maintainability
     - low to high
     - Cyclomatic complexity above 10: ``if``, ``for``, each ``case``, ``&&`` and ``||``
   * - ``MNT-LONG-FUNCTION``
     - maintainability
     - low, medium
     - A function longer than 60 lines (120 medium). Not in test files
   * - ``MNT-LONG-FILE``
     - maintainability
     - low, medium
     - A file longer than 500 lines (1000 medium). Not in test files
   * - ``MNT-DEEP-NESTING``
     - maintainability
     - low
     - ``if``, ``for``, ``switch`` and ``select`` nested more than 4 levels deep; ``else if`` adds no level
   * - ``MNT-MANY-PARAMS``
     - maintainability
     - low
     - More than 5 parameters (``a, b int`` is two; the receiver is not counted)
   * - ``OBS-SWALLOWED-ERROR``
     - observability
     - low
     - An ``if err != nil`` that does not return, log, report or use the error, there or later. ``continue`` alone does
       not count as handling. Not in test files
   * - ``OBS-PRINT-LOGGING``
     - observability
     - info
     - ``fmt.Print``, ``fmt.Printf``, ``fmt.Println``, ``print`` and ``println``. Per file, not in ``package main`` or
       test files
   * - ``RDB-NAMING``
     - readability
     - info
     - An underscore inside the name of a function, type, constant or variable. Per file, not in cgo or test files
   * - ``RDB-LONG-LINE``
     - readability
     - info
     - Lines over 120 characters (links, imports, ``//go:`` lines and struct tags are exempt). Per file
   * - ``RDB-COMMENTED-CODE``
     - readability
     - info
     - Comments that are mostly code; doc comments with examples are fine. Per file
   * - ``RDB-TODO``
     - readability
     - info
     - ``TODO``, ``FIXME``, ``XXX`` and ``HACK`` comments. Per file

The thresholds were chosen on other languages and are not calibrated on Go projects (see :doc:`calibration`).

Limit the languages
-------------------

Limit the languages with ``--language`` (repeatable) or ``languages = [...]`` in
the ``[analyze]`` section of ``.gnost.toml``.

Command reference
-----------------

.. code-block:: bash

   gnost analyze [path]

Key options
-----------

- ``-a`` / ``--analyzer``
  Run only selected analyzers (repeatable).
- ``--language``
  Analyze only these languages (repeatable): ``python``, ``javascript``, ``typescript``, ``java``, ``go``.
- ``--parallel``
  Run analyzers in parallel.
- ``-o`` / ``--out``
  Write artifacts to:

  - ``.gnost/analysis/analysis.json``
  - ``.gnost/analysis/analysis.html``

- ``--limit NAME=VALUE``
  Change a limit of the JavaScript, TypeScript, Java and Go rules (repeatable); see `Change the limits`_.
- ``--max-findings N``
  Limit the findings listed per analyzer (default 1000). The score still counts the ones left out
  (see :doc:`scoring`).
- ``--compact``
  Emit compact JSON when ``-o`` is enabled.
- ``--timeout SECONDS``
  Analyzer timeout for each analyzer.
- ``--no-progress``
  Hide progress bar.
- ``--quiet``
  Reduce logs to warnings/errors only.
- ``--verbose``
  Print tracebacks for failures.
- ``--list-analyzers``
  Print analyzer names and exit.

Score
-----

Every analyzer gets a score from 0 to 10, and the project a final score. The score comes from the finding
*density*: the severity weights of the findings per 1,000 analyzed lines, on the curve
``10 − 2 × ln(1 + density)``. More findings, or more severe ones, lower it, and a bigger project carries the same
findings more easily. :doc:`scoring` has the weights, the curve, a worked example and how to compare scores;
:doc:`calibration` shows where well-known projects land.

CI options
----------

``--badge [FILE]`` writes the final score as a README badge (``.gnost/badge.svg``); see :doc:`scoring`.

``--fail-under SCORE``, ``--baseline`` / ``--write-baseline`` / ``--fail-on-new`` and ``--sarif`` make
``analyze`` usable as a quality gate and a code scanning source. ``--sarif-min-level warning`` sends only the more
serious findings to code scanning. See :doc:`ci`.

Output behavior
---------------

- Terminal: table with analyzer scores and severity counts, and the final score. :doc:`scoring` explains how
  the scores are computed (finding density on a log curve).
- JSON: machine-readable results for CI or pipelines.
- HTML: interactive report for human review.

Open the report
---------------

After analysis output, use:

- ``gnost open report``
- ``gnost open rpt`` (alias)

If needed, also use OS command directly:

- macOS: ``open .gnost/analysis/analysis.html``
- Linux: ``xdg-open .gnost/analysis/analysis.html``
- Windows: ``start "" .gnost\analysis\analysis.html``

Example
-------

.. code-block:: bash

   gnost analyze . --parallel -o
   gnost open report
