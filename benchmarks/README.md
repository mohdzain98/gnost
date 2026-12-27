# Skills benchmark

Does an AI coding agent write cleaner code when GNOST has told it the rules first?

This folder measures that. It is a test tool, not part of GNOST: no wheel, binary, npm package, Docker
image or Maven plugin includes it.

## What it does

For each task in `tasks.json`, `run.py` makes two throwaway copies of the small shop app in `shop/` and has
**Claude Code** (headless, `claude -p`) do the task in each:

| arm | what Claude gets |
|---|---|
| `control` | the task, nothing from GNOST |
| `gnost` | the same task, plus `gnost onboard`, `gnost skill` (the quality and project skills) and the `gnost_check` MCP tool |

Afterwards each copy is measured with the app's own tests and `gnost analyze`. The result that matters is
the **new findings** a run added and the **points lost** against the untouched app (its score is the
ceiling, so an arm can tie it but not beat it). Tests must pass in both arms; the prompts never mention GNOST.

## Why no run scores above 8.29

The untouched `shop` app already has 5 findings (4 observability, mostly missing logging, and 1 readability).
`gnost analyze` scores it 8.29, and Claude does not fix them, so a run that adds nothing new also scores
8.29. That is the best any run can do. A score of 8.29 therefore means "added no new findings", not "scored the
same by chance".

So compare arms by **new findings** and **points lost** (8.29 minus the run's score), not by the score alone.
The baseline stays fixed so every run is measured the same way. A cleaner subject app (baseline near 10) would
spread the scores more, but it would mean running everything again.

## Run it

```bash
pip install -e ".[test]"          # GNOST, with mypy, bandit, radon and ruff
python benchmarks/run.py --tasks discount-code notify-retry --repeats 1
```

Options: `--tasks` (ids from `tasks.json`, default all), `--repeats`, `--out` (default `.cache/benchmark/`).
It needs `claude` and `gnost` on `PATH`. Results go to `results.md` and `results.json` in the output folder,
and each run's raw Claude output is kept beside its copy.

## Results (6 tasks, 36 runs)

Run on 2026-12-26 with Claude Code 2.1.358 on a claude.ai subscription: 6 tasks, 3 repeats, both arms. No run
failed and the tests passed in all 36.

| task | arm | new findings per run | points lost per run | tests pass | cost per run | turns per run |
|---|---|---|---|---|---|---|
| discount-code | control | 4.0 | 0.71 | 3/3 | $0.21 | 30 |
| discount-code | **gnost** | **0.0** | **0.00** | 3/3 | $0.27 | 37 |
| notify-retry | control | 2.0 | 0.16 | 3/3 | $0.18 | 13 |
| notify-retry | **gnost** | **0.0** | **0.00** | 3/3 | $0.19 | 21 |
| low-stock-report | control | 4.7 | 0.42 | 3/3 | $0.17 | 18 |
| low-stock-report | **gnost** | **0.7** | **0.05** | 3/3 | $0.19 | 23 |
| cancel-order | control | 2.0 | 0.16 | 3/3 | $0.18 | 21 |
| cancel-order | **gnost** | **0.0** | **0.00** | 3/3 | $0.22 | 26 |
| csv-import | control | 4.3 | 0.56 | 3/3 | $0.19 | 16 |
| csv-import | **gnost** | **0.0** | **0.00** | 3/3 | $0.21 | 22 |
| order-search | control | 2.0 | 0.16 | 3/3 | $0.20 | 21 |
| order-search | **gnost** | **0.7** | **0.05** | 3/3 | $0.22 | 23 |

| all 18 runs per arm | control | gnost |
|---|---|---|
| new findings per run | 3.17 | 0.22 |
| points lost per run | 0.36 | 0.02 |
| runs with no new finding | 0 of 18 | 15 of 18 |
| tests pass | 18 of 18 | 18 of 18 |
| cost per run | $0.19 | $0.22 (about 15% more) |
| turns per run | 20 | 25 |

"Points lost" is the untouched app's score (8.29) minus the run's score. The cost is Claude Code's own
estimate. A pilot of one run per arm on the first two tasks gave the same picture.

What this shows: the control arm added findings (missing docstrings, missing logging) in every run. The GNOST
arm added none in 15 of 18 runs and 1 or 2 in the other 3, while both passed their tests. The price was about
15% more cost and 5 more turns per run.

What it does not show: that the code is better in other ways than GNOST measures, that other apps or other
agents behave the same, or how large the effect is on bigger projects. GNOST also grades its own rules, so
this measures how well the skills make an agent follow them, not an independent quality score.

The raw numbers are in `results/2026-12-26.json`.

Known limits: the same single subject app was used for every task; and in the first 14 runs (discount-code,
notify-retry and two low-stock-report control runs) Claude could not run the tests itself, because the allowed
command was only `python -m pytest`. The harness ran them afterwards, and `python3 -m pytest` was allowed for
the other 22 runs.

## Cost and safety

- **It uses your own Claude Code account**: your plan's usage or your API credit. The pilot's runs cost about
  $0.17 to $0.28 each by Claude Code's own estimate; 6 tasks x 2 arms x 3 repeats is 36 runs.
- Each run has a spending cap (`--max-budget-usd 1`). Claude may edit and write files only in its copy, read
  and search, and run `pytest`. It has no other shell access.
- Every copy is its own git repository, outside any CLAUDE.md: the copy's `.claude/settings.json` switches all
  `CLAUDE.md` files off, so neither arm sees GNOST's or your own instructions.

## Files

- `shop/`: the subject app, 10 tests, passing at the start. GNOST scores it 8.29 (see below). Keep it passing and free of
  surprises; the baseline findings are measured from it.
- `tasks.json`: the six tasks.
- `run.py`: the harness. Its tests are in `tests/test_benchmark.py` (they use a fake `claude`).
