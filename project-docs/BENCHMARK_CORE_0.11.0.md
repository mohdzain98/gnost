# Rust core benchmark: GNOST 0.11.0 (development build) against 0.10.1

Public version: `docs/performance.rst`. Raw numbers: `docs/benchmarks/core-0.11.0.json`. Harness:
`scripts/benchmark_core.py`. Corpora: `scripts/benchmark_corpora.py` (pinned, public, rebuildable;
they replace the private folders of `BENCHMARK_CORE_0.10.1.md`, which stays as the 0.10.1 record).
Linux and Windows: `.github/workflows/benchmark.yml` (manual run; not run yet when this was written).

Setup: Apple M1, 8 cores, 16 GiB, macOS 26.5, Python 3.12.11. Medians of 2 to 3 runs, warm cache, under
`caffeinate`, machine idle. A first "after" run was thrown away because tests ran at the same time (wall time
far above CPU time); only the clean run is used. Corpora in `.cache/0.11.0/public/`: py-small (195 Python),
py-large (django, sqlalchemy, sympy, pytest: 2,723 Python), jsts (2,479 JS, 687 TS), java (guava: 3,226).

## `onboard`, whole command (s)

| Folder | 0.10.1 Python | 0.10.1 core | 0.11 Python | 0.11 core |
|---|---|---|---|---|
| py-small | 1.22 | 0.35 | 1.21 | 0.42 |
| java | 32.39 | 35.87 | 6.74 | 4.17 |
| py-large | 49.72 | 31.72 | 22.62 | 4.99 |
| jsts | 13.51 | 7.47 | 11.49 | 5.57 |

The 0.11 gain is the Mermaid path grouping (was quadratic), the keyword filter in `cli/commands/onboard.py`
and the folder lookup in `reporters/mermaid_graph.py`. Output is byte for byte unchanged: `insights.json` equal
in both modes on all four corpora, and all 46 files per folder equal to the pre-change baseline on the
four earlier private corpora.

## `learn` (s), 0.11

py-small 1.21 Python / 0.32 core. py-large: the Python reader fails (`RecursionError` in `facts/style.py`
`visit_BinOp`, one sympy file, `numberfields/resolvent_lookup.py`) after 32.6 s; core 1.82. jsts 2.78 core
(Python mode finds no Python files, exit 2). java 0.32 core (not supported without the core).
Python counts identical on py-small (the harness now hashes the Python counts only, not `es.*` or `files`).

## Quality

- Facts parity: 0 differences in 3,166 JS/TS, 3,226 Java, 195 Python files; 1 in 2,723 py-large files, the same sympy
  file: Python's `measures` complexity is `None` (recursion), the core gives 1.0. The core is the correct side.
- Python side of `rust_facts_parity.py --style` crashes on that file as well.

## Reading only (parity scripts)

| Folder | Files | Python (s) | Core (s) | Faster |
|---|---|---|---|---|
| py-small | 195 | 0.80 | 0.02 | 40x |
| py-large | 2,723 | 31.76 | 1.06 | 30x |
| JavaScript | 2,479 | 10.86 | 2.57 | 4.2x |
| TypeScript | 687 | 1.00 | 0.21 | 4.8x |
| Java | 3,226 | 6.66 | 1.16 | 5.7x |

## Memory (MiB, whole `onboard`) and the read cap (b2)

Python / core: py-small 50.5 / 55.9, java 96.3 / 121.9, py-large 165.0 / 213.8 (243.6 in 0.10.1), jsts 516.3 / 622.0.
Reading step alone: py-large chunk 0 / 512 / 32 = 325 / 252 / 219 MiB in 0.93 / 0.90 / 1.01 s (default 512,
`GNOST_READ_CHUNK`). jsts by threads 8 / 4 / 2 / 1 = 904 / 653 / 457 / 315 MiB in 2.3 / 3.6 / 5.1 / 7.7 s
(`RAYON_NUM_THREADS`); chunking JS/TS/Java reads did not help, so only Python reads are chunked.
jsts `onboard` by threads 1/2/4/8: 8.0 / 6.3 / 6.0 / 5.4 s.

## Still slow, not fixed

On a large JS tree `routes/javascript.py` `extract` (about 5 s self time on 8k files) and
`estimated_complexity` in `facts/text.py` (about 2.7 s) are Python-side costs that remain.
