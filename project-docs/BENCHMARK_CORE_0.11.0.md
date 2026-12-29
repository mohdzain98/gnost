# Rust core benchmark: GNOST 0.11.0 (development build) against 0.10.1

Public version: `docs/performance.rst`. Raw numbers: `docs/benchmarks/core-0.11.0.json`. Harness:
`scripts/benchmark_core.py`. Corpora: `scripts/benchmark_corpora.py` (pinned, public, rebuildable;
they replace the private folders of `BENCHMARK_CORE_0.10.1.md`, which stays as the 0.10.1 record).
Linux and Windows: a one-off run of a temporary workflow (`benchmark.yml`, removed afterwards), run 52517911718 on release/0.11.0 at 5e75fa4 (see the last section).

## Setup

| Item | Value |
|---|---|
| Machine | Apple M1, 8 cores, 16 GiB |
| System | macOS 26.5, Python 3.12.11 |
| Method | Medians of 2 to 3 runs, warm cache, under `caffeinate`, machine idle |
| Discarded | A first "after" run, because tests ran at the same time (wall time far above CPU time). Only the clean run is used. |

Corpora, in `.cache/0.11.0/public/`:

| Corpus | Content | Files |
|---|---|---|
| py-small | this repo's `gnost` folder | 195 Python |
| py-large | django, sqlalchemy, sympy, pytest | 2,723 Python |
| jsts | JavaScript and TypeScript | 2,479 JS, 687 TS |
| java | guava | 3,226 Java |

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

## `learn`, whole command (s), 0.11

| Folder | Python reader | Core | Note |
|---|---|---|---|
| py-small | 1.21 | 0.32 | Python counts identical |
| py-large | stops after 32.6 | 1.82 | Python reader fails: `RecursionError` in `facts/style.py` `visit_BinOp` on one sympy file (`numberfields/resolvent_lookup.py`) |
| jsts | no Python files (exit 2) | 2.78 | JS and TS need the core |
| java | not supported (exit 2) | 0.32 | Java needs the core |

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

## Memory and the read cap (b2)

Peak memory of the whole `onboard` (MiB):

| Folder | Python reader | Core | Core in 0.10.1 |
|---|---|---|---|
| py-small | 50.5 | 55.9 | 55.8 |
| java | 96.3 | 121.9 | 118.9 |
| py-large | 165.0 | 213.8 | 243.6 |
| jsts | 516.3 | 622.0 | 738.0 |

Reading step alone, py-large, by read group size (`GNOST_READ_CHUNK`, default 512, 0 = one call):

| Group size | Peak (MiB) | Time (s) |
|---|---|---|
| 0 (all at once) | 325 | 0.93 |
| 512 (default) | 252 | 0.90 |
| 32 | 219 | 1.01 |

Reading step alone, jsts, by threads (`RAYON_NUM_THREADS`):

| Threads | Peak (MiB) | Time (s) | `onboard`, whole command (s) |
|---|---|---|---|
| 8 | 904 | 2.3 | 5.4 |
| 4 | 653 | 3.6 | 6.0 |
| 2 | 457 | 5.1 | 6.3 |
| 1 | 315 | 7.7 | 8.0 |

Chunking the JS, TS and Java reads did not help, so only Python reads are chunked. Threads are the memory cap there.

## Still slow, not fixed

On a large JS tree `routes/javascript.py` `extract` (about 5 s self time on 8k files) and
`estimated_complexity` in `facts/text.py` (about 2.7 s) are Python-side costs that remain.

## Linux and Windows (GitHub Actions, run 52517911718, before the Python readers were removed)

Run on release/0.11.0 at 5e75fa4. Raw numbers: `docs/benchmarks/ci-0.11.0.json`. Windows has no `wait4`, so only the
facts check ran there.

Facts of every file, core against Python reader (differences / files):

| Files | macOS | Linux | Windows |
|---|---|---|---|
| Python, py-small | 0 / 195 | 0 / 195 | 0 / 195 |
| Python, py-large | 1 / 2,723 | 1 / 2,723 | 1 / 2,723 |
| JS, TS and Java | 0 / 6,394 | 0 / 6,394 | 0 / 6,394 |

The one difference is the sympy file the Python reader cannot read (it gives no complexity, the core gives 1.0).

Reading only (s), Python reader / core:

| Folder | Linux | Windows |
|---|---|---|
| py-small | 1.25 / 0.04 | 1.37 / 0.08 |
| py-large | 42.46 / 1.42 | 45.56 / 1.76 |
| JavaScript | 16.25 / 3.08 | 18.15 / 5.29 |
| TypeScript | 0.97 / 0.19 | 1.24 / 0.38 |
| Java | 7.51 / 1.21 | 9.18 / 2.06 |

Linux, whole commands (s), Python reader / core:

| Folder | `onboard` | `learn` |
|---|---|---|
| py-small | 1.39 / 0.29 | 1.45 / 0.26 |
| java | 7.39 / 4.13 | not supported / 0.24 |
| py-large | 29.25 / 4.95 | fails (`RecursionError`, 13.0) / 1.9 |
| jsts | 16.37 / 6.36 | no Python files / 3.77 |

Earlier runs of this workflow failed twice, from bugs in the workflow itself:

| Failure | Cause | Fix |
|---|---|---|
| Linux, install check | the checkout's `gnost` folder hid the installed package | run the check outside the checkout |
| Windows, corpus build | git's read-only pack files could not be deleted | delete them with write permission set |
| Windows, parity step | the script exits 1 on the known sympy difference | the step tolerates that one file and fails on any other |

The Linux job's shell has no `pipefail`, so it hid the last failure; the final step checks the result explicitly.
