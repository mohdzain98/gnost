Performance and quality of the Rust core
========================================

What the Rust core (new in 0.10.0) changes, and what 0.11.0 changes on top of it. The Python readers that the core
replaced were removed in 0.11.0; every comparison with them below was made while they still existed. The numbers come from
`the benchmark script <https://github.com/mohdzain/gnost/blob/main/scripts/benchmark_core.py>`__ run on four public
folders anyone can rebuild (see "Repeat it" below); the
`raw results <https://github.com/mohdzain/gnost/blob/main/docs/benchmarks/core-0.11.0.json>`__ are on GitHub.

Method
------

*Core* is the normal run; *Python* is the same package with ``GNOST_CORE=python``, which makes GNOST use its Python
readers. *0.10.1* is the published package; *0.11* is this release. Each time is the median of 2 to 3 runs with a
warm file cache, on an Apple M1 (8 cores, 16 GiB, macOS 26, Python 3.12), with the machine otherwise idle.
The four folders are built from pinned versions by
`one script <https://github.com/mohdzain/gnost/blob/main/scripts/benchmark_corpora.py>`__:

- **py-small**: GNOST's own package, 195 Python files.
- **py-large**: django, sqlalchemy, sympy and pytest, 2,723 Python files.
- **jsts**: typescript, rxjs, lodash-es, three, zod and the Node type definitions, 2,479 JavaScript and 687 TypeScript files.
- **java**: guava, 3,226 Java files.

Whole commands
--------------

``gnost onboard`` is the command people run, so it comes first (seconds, whole command):

.. list-table::
   :header-rows: 1
   :widths: 16 17 17 17 17 16

   * - Folder
     - 0.10.1, Python
     - 0.10.1, core
     - 0.11, Python
     - 0.11, core
     - Core vs Python
   * - py-small
     - 1.22
     - 0.35
     - 1.21
     - 0.42
     - 2.9x
   * - java
     - 32.39
     - 35.87
     - 6.74
     - 4.17
     - 1.6x
   * - py-large
     - 49.72
     - 31.72
     - 22.62
     - 4.99
     - 4.5x
   * - jsts
     - 13.51
     - 7.47
     - 11.49
     - 5.57
     - 2.1x

- In 0.10.1 the core only sped up reading, and on large folders most of ``onboard`` was somewhere else: a quadratic
  grouping of file paths in `the Mermaid diagram code <https://github.com/mohdzain/gnost/blob/main/gnost/reporters/mermaid.py>`__
  (it compared paths about 120 million times on a large folder) and a slow folder lookup. 0.11 fixes both, which is
  why java is 8.6x and py-large 6.4x faster than 0.10.1 with the core, and why the Python column improves too.
- The py-small difference (0.35 s and 0.42 s) is run-to-run noise.
- The output of ``onboard`` did not change: every file it writes is byte for byte the same before and after.

``gnost learn`` (seconds, whole command), 0.11:

.. list-table::
   :header-rows: 1
   :widths: 25 25 25 25

   * - Folder
     - Python
     - Core
     - Note
   * - py-small
     - 1.21
     - 0.32
     - 3.8x faster
   * - py-large
     - stops after 32.6 s
     - 1.82
     - the Python reader fails
   * - jsts
     - no Python files
     - 2.78
     - JavaScript and TypeScript need the core
   * - java
     - not supported
     - 0.32
     - Java needs the core

On py-large the Python reader stops with a ``RecursionError``: one sympy file holds a very deeply nested arithmetic
expression. The core reads it.

Starting GNOST (``gnost version``) takes 0.20 s with the core and 0.21 s without it. For Python files ``gnost analyze``
is not faster: they go to mypy, bandit, radon and ruff, which the core does not replace. The rules for JavaScript,
TypeScript and Java run in the core since 0.11.0 (see "The rules of analyze" below).

The rules of ``analyze``
------------------------

The checks of the JavaScript, TypeScript and Java rules (``ROB-EMPTY-CATCH``, ``MNT-COMPLEXITY`` and the others) moved
from Python to the core in 0.11.0. The time below is the rule step of all four analyzers (robustness,
maintainability, observability, readability) on the public folders, in seconds, with the default limits.

.. list-table::
   :header-rows: 1
   :widths: 25 25 25 25

   * - Folder
     - Files
     - Python rules
     - Core rules
   * - jsts
     - 3,166
     - 61.4
     - 9.8
   * - java
     - 3,228
     - 30.6
     - 4.4

The findings are the same. Before the Python rules were removed, both engines ran on the two public folders and on two
larger private ones (17,631 JavaScript and TypeScript files, 3,054 Java files), with the default limits and with tight
ones: about 100,000 findings, equal in rule, file, line, function, severity and message, in the same order. This was
checked on macOS only. The findings of 32 edge-case files (CRLF and lone ``\r`` line ends, bad bytes, a byte-order mark,
non-ASCII long lines, test files, broken syntax) are saved in ``tests/fixtures/rules/golden.json``, so a change of a
rule in the core shows up in the tests.

Is the result the same?
-----------------------

Yes, with one difference that favours the core. The core is meant to give exactly the results of the Python readers.

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Check
     - Result
   * - Facts of every file (imports, symbols, routes, measures, entry reasons)
     - 0 differences in 3,166 JavaScript and TypeScript, 3,226 Java and 195 Python files. In 2,723 py-large files there
       is 1: the sympy file above, where the Python reader gives up on its complexity and the core computes it.
   * - ``gnost onboard`` output
     - ``insights.json`` is byte for byte identical on all four folders, with 0.10.1 and with 0.11.
   * - ``gnost learn`` (Python)
     - Identical counts on py-small, the folder where both sides finish. The core adds the JavaScript counts.
   * - Earlier runs on other real code
     - 0 differences in 24,243 files (a ``node_modules`` folder, the JDK 17 sources, a ``site-packages`` folder and this
       package), 89,079 more JavaScript and TypeScript files, and 3,104 Java files

Reading files
-------------

The facts layer alone (read and parse every file, one process): the part the core replaces. It was measured with
the parity scripts of release 0.10.1 for `Python <https://github.com/mohdzain/gnost/blob/v0.10.1/scripts/rust_facts_parity.py>`__ and for
`JavaScript, TypeScript and Java <https://github.com/mohdzain/gnost/blob/v0.10.1/scripts/rust_source_parity.py>`__, which
also compare every file.

.. list-table::
   :header-rows: 1
   :widths: 24 16 20 20 20

   * - Folder
     - Files
     - Python (s)
     - Core (s)
     - Faster
   * - py-small
     - 195
     - 0.80
     - 0.02
     - 40x
   * - py-large
     - 2,723
     - 31.76
     - 1.06
     - 30x
   * - JavaScript
     - 2,479
     - 10.86
     - 2.57
     - 4.2x
   * - TypeScript
     - 687
     - 1.00
     - 0.21
     - 4.8x
   * - Java
     - 3,226
     - 6.66
     - 1.16
     - 5.7x

Python gains most, because Python's own parser is slow; JavaScript, TypeScript and Java were already read by a
compiled parser, so the core gains less. Whole commands gain less still, because reading is only part of ``onboard``.

Threads and memory
------------------

The core reads files on all cores. ``onboard`` on jsts, by threads (seconds):

.. list-table::
   :header-rows: 1
   :widths: 25 25 25 25

   * - 1 thread
     - 2 threads
     - 4 threads
     - 8 threads
   * - 8.0
     - 6.3
     - 6.0
     - 5.4

Peak memory is higher with the core, because it reads many files at once (MiB, whole ``onboard``):

.. list-table::
   :header-rows: 1
   :widths: 30 35 35

   * - Folder
     - Python
     - Core
   * - py-small
     - 50.5
     - 55.9
   * - java
     - 96.3
     - 121.9
   * - py-large
     - 165.0
     - 213.8
   * - jsts
     - 516.3
     - 622.0

Two things lower it, measured on the reading step alone:

- **Python files** are read in groups of 512 (0.11). On py-large this lowers the peak from 325 to 252 MiB at no cost in
  time (0.93 s and 0.90 s). Set ``GNOST_READ_CHUNK`` to change the group size, or to 0 to read all at once.
- **Threads** limit JavaScript, TypeScript and Java reads. On jsts the peak is 904 MiB on 8 threads (2.3 s), 653 on 4
  (3.6 s), 457 on 2 (5.1 s) and 315 on 1 (7.7 s). Set ``RAYON_NUM_THREADS`` (for example to 2) on a small machine or
  a container with a memory limit.

Linux and Windows
-----------------

A one-off GitHub Actions run (a benchmark workflow that has since been removed) ran the same folders on GitHub's
hosted Linux (ubuntu-24.04) and Windows (windows-2022) machines, while the Python readers still existed. These are
shared machines, so their timings vary more than a laptop's. The
`raw results <https://github.com/mohdzain/gnost/blob/main/docs/benchmarks/ci-0.11.0.json>`__ are on GitHub.

The facts of every file, core against Python reader, give the same answer as on macOS:

.. list-table::
   :header-rows: 1
   :widths: 40 20 20 20

   * - Files compared
     - macOS
     - Linux
     - Windows
   * - Python, py-small (195)
     - 0 differences
     - 0 differences
     - 0 differences
   * - Python, py-large (2,723)
     - 1 difference
     - 1 difference
     - 1 difference
   * - JavaScript, TypeScript and Java (6,394)
     - 0 differences
     - 0 differences
     - 0 differences

The one difference is the sympy file described above, on all three systems.

Reading only (seconds, Python reader against core):

.. list-table::
   :header-rows: 1
   :widths: 25 25 25 25

   * - Folder
     - Linux
     - Windows
     - Faster (Linux, Windows)
   * - py-small
     - 1.25 and 0.04
     - 1.37 and 0.08
     - 35x, 18x
   * - py-large
     - 42.46 and 1.42
     - 45.56 and 1.76
     - 30x, 26x
   * - JavaScript
     - 16.25 and 3.08
     - 18.15 and 5.29
     - 5.3x, 3.4x
   * - TypeScript
     - 0.97 and 0.19
     - 1.24 and 0.38
     - 5.1x, 3.3x
   * - Java
     - 7.51 and 1.21
     - 9.18 and 2.06
     - 6.2x, 4.5x

``gnost onboard`` on Linux (seconds, whole command):

.. list-table::
   :header-rows: 1
   :widths: 25 25 25 25

   * - Folder
     - Python
     - Core
     - Faster
   * - py-small
     - 1.39
     - 0.29
     - 4.8x
   * - java
     - 7.39
     - 4.13
     - 1.8x
   * - py-large
     - 29.25
     - 4.95
     - 5.9x
   * - jsts
     - 16.37
     - 6.36
     - 2.6x

``gnost learn`` on Linux takes 1.45 s with the Python reader and 0.26 s with the core on py-small; on py-large the
Python reader stops with the same ``RecursionError`` after 13.0 s and the core finishes in 1.9 s. The Windows job
checks the facts only: it has no process accounting for whole-command memory and CPU.

Size
----

The wheel grows from 1.67 MiB (0.9.1, pure Python) to 3.7 to 4.0 MiB (0.10.1 and later, with the compiled core, one
wheel per platform). The macOS binary is 47.6 MiB against 39.1 MiB for 0.6.1.

Limits of these numbers
-----------------------

The timings above the Linux and Windows section come from one laptop (macOS, warm cache); the Linux and Windows
section comes from one run on shared machines. The saved output hashes
(`docs/benchmarks/outputs-0.11.0.json <https://github.com/mohdzain/gnost/blob/main/docs/benchmarks/outputs-0.11.0.json>`__)
let you check on your own machine that ``onboard`` and ``learn`` give the same output (``--baseline``). The *Python* columns are the Python readers of 0.10.1 and of the 0.11 development build, run with
``GNOST_CORE=python`` (a switch that 0.11.0 removed); they are not byte for byte the code of 0.9.1.

Repeat it
---------

Build the four folders (this downloads the pinned packages, about five minutes), then run the harness:

.. code-block:: console

   $ python scripts/benchmark_corpora.py .cache/bench
   $ python scripts/benchmark_core.py --gnost $(which gnost) \
       --corpus py-small=.cache/bench/py-small --corpus py-large=.cache/bench/py-large \
       --corpus jsts=.cache/bench/jsts --corpus java=.cache/bench/java \
       --baseline docs/benchmarks/outputs-0.11.0.json

Each folder is its own git repository, or GNOST would analyze the repository above it.
