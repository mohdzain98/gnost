Performance and quality of the Rust core
========================================

What the Rust core (new in 0.10.0) changes, and what 0.11.0 changes on top of it. The numbers come from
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

Starting GNOST (``gnost version``) takes 0.20 s with the core and 0.21 s without it. ``gnost analyze`` is not
faster: Python files go to mypy, bandit, radon and ruff, which the core does not replace.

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
the parity scripts for `Python <https://github.com/mohdzain/gnost/blob/main/scripts/rust_facts_parity.py>`__ and for
`JavaScript, TypeScript and Java <https://github.com/mohdzain/gnost/blob/main/scripts/rust_source_parity.py>`__, which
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

Size
----

The wheel grows from 1.67 MiB (0.9.1, pure Python) to 3.7 to 4.0 MiB (0.10.1 and later, with the compiled core, one
wheel per platform). The macOS binary is 47.6 MiB against 39.1 MiB for 0.6.1.

Limits of these numbers
-----------------------

One laptop, macOS only, warm cache. Linux and Windows are measured by the
`benchmark workflow <https://github.com/mohdzain/gnost/blob/main/.github/workflows/benchmark.yml>`__, which you can run
by hand from the Actions tab; it also compares the core with the Python readers on every file. ``GNOST_CORE=python``
runs the core's fallback, which is not byte for byte the code of 0.9.1.

Repeat it
---------

Build the four folders (this downloads the pinned packages, about five minutes), then run the harness:

.. code-block:: console

   $ python scripts/benchmark_corpora.py .cache/bench
   $ python scripts/benchmark_core.py --gnost $(which gnost) \
       --corpus py-small=.cache/bench/py-small --corpus py-large=.cache/bench/py-large \
       --corpus jsts=.cache/bench/jsts --corpus java=.cache/bench/java

Each folder is its own git repository, or GNOST would analyze the repository above it.
