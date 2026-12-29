# Rust core benchmark: GNOST 0.10.1

What the Rust core (`gnost._core`, new in 0.10.0) changes in speed, results and size. Measured on the
published `gnost==0.10.1` wheel on 2026-12-29. The public version of this page is `docs/performance.rst`;
the raw numbers are in `docs/benchmarks/core-0.10.1.json`; the harness is `scripts/benchmark_core.py`.

## Setup

- Machine: Apple M1, 8 cores, 16 GiB, macOS 26.5, Python 3.12.11.
- Package: the PyPI wheel `macosx_11_0_arm64`, in a clean venv.
- Modes: **core** (normal) and **python** (`GNOST_CORE=python`, the Python readers in the same package).
- Times are medians of 2 to 5 runs, warm file cache, run under `caffeinate` (the Mac must not sleep).
- Corpora (copies in `.cache/0.10.1/corpus/`, each its own git root, or GNOST analyses the repo above it):

| Name | What | Files |
|---|---|---|
| py-small | GNOST's own package | 195 Python, 3 JavaScript |
| py-large | a venv's `site-packages` | 2,962 Python |
| jsts | a `node_modules` folder | 13,896 JavaScript, 4,136 TypeScript |
| java | JDK 17 `java.base` sources | 3,054 Java |

## Quality: same results

| Check | Result |
|---|---|
| Facts of every file (parity scripts) | 0 differences in 24,243 files |
| `gnost onboard` `insights.json` | byte for byte identical on all four corpora |
| `gnost learn`, Python counts | identical (21 keys on py-small, 26 on py-large) |
| `gnost learn`, JavaScript counts | only with the core (8 `es.*` keys; the Python path cannot learn JS or TS) |

## Speed

Facts layer alone (read and parse every file, one process):

| Folder | Files | Python (s) | Core (s) | Faster |
|---|---|---|---|---|
| py-small | 195 | 0.91 | 0.02 | 41x |
| py-large | 2,962 | 14.05 | 0.42 | 34x |
| JavaScript | 13,896 | 39.32 | 6.64 | 5.9x |
| TypeScript | 4,136 | 5.78 | 0.96 | 6.0x |
| Java | 3,054 | 6.49 | 0.84 | 7.7x |

Whole commands (seconds):

| Folder | onboard Python | onboard core | Faster | learn Python | learn core |
|---|---|---|---|---|---|
| py-small | 1.28 | 0.38 | 3.4x | 1.17 | 0.33 |
| py-large | 61.21 | 49.85 | 1.2x | 14.91 | 1.10 |
| jsts | 56.53 | 35.32 | 1.6x | Python files only | 5.91 |
| java | 23.68 | 17.38 | 1.4x | not supported | not supported |

- `gnost version` starts in 0.19 s (core) and 0.20 s (Python): no startup cost.
- `learn` gains most (13.6x on py-large): it is almost all reading and counting.
- `onboard` gains the reading time and nothing else (py-large: 11.4 s faster; the facts timings differ by 13.6 s).
- `analyze` is not faster for Python (mypy, bandit, radon, ruff do the work).

## Where the time goes now (the finding)

cProfile of `onboard` on py-large with the core: scanning and reading are about 2 s of 49 s. Most of the rest
is `gnost/reporters/mermaid.py` `_deduplicate_paths`, which calls `_common_prefix` about 120 million times
(a quadratic loop over file paths). It has nothing to do with the core, and it is why `onboard` on a large
folder gains little and does not speed up with more threads:

| Folder | 1 thread | 2 | 4 | 8 |
|---|---|---|---|---|
| java | 20.3 s | 18.6 s | 17.8 s | 17.8 s |
| py-large | 49.7 s | 49.4 s | 48.6 s | 48.4 s |
| jsts | 45.4 s | 41.2 s | 36.4 s | 36.0 s |

The core itself scales (jsts falls with more threads); the Python side of `onboard` does not.

**Next speed-up, no Rust needed:** replace the quadratic path grouping in `reporters/mermaid.py` (and the
generator in `cli/commands/onboard.py` that calls it). Expected: `onboard` on py-large from about 50 s to a few
seconds. Not done yet; a candidate for 0.10.2 or 0.11.0.

## Memory and size

| Folder | Python (MiB) | Core (MiB) |
|---|---|---|
| py-small | 50.5 | 55.8 |
| java | 93.0 | 127.8 |
| py-large | 133.9 | 172.6 |
| jsts | 527.8 | 710.8 |

- Peak memory is 10 to 37 % higher with the core (many files are read at once).
- Wheel: 1.67 MiB (0.9.1, pure Python) to 3.7 to 4.0 MiB (0.10.1, one per platform). The core file is 7.0 MiB unpacked.
- macOS binary: 47.6 MiB in CI (39.1 MiB baseline for 0.6.1, budget now +30 MiB).

## Limits

One laptop, macOS only, warm cache. Linux and Windows were not measured. The two large corpora were run twice.
`GNOST_CORE=python` is the core's fallback, not byte for byte the code of 0.9.1.

## How to repeat

```
cp -cR SOURCE .cache/X/corpus/NAME     # APFS clone; then `git init` inside each corpus
python scripts/benchmark_core.py --gnost .cache/X/venv/bin/gnost \
  --corpus py-small=DIR@5 --corpus java=DIR@3 --corpus py-large=DIR@2 --corpus jsts=DIR@2 \
  --scaling py-large --scaling jsts --scaling java --out results.json
python scripts/rust_facts_parity.py DIR --style        # Python facts
python scripts/rust_source_parity.py DIR               # JavaScript, TypeScript, Java facts
```

Use `caffeinate -dimsu` on a laptop: a first run without it gave 348 s and 244 s because the Mac slept.
Never run `gnost onboard` on a folder inside this repository without its own `.git`: it analyses the repo root.
