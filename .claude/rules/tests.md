---
paths:
  - "tests/**/*.py"
---

# Tests: where they go and how they are named

Applies to any project. Replace the example names with the project's own packages.

## Layout: one folder per domain

- `tests/` mirrors the source layout. Each top-level package (or layer) of the source gets one folder with the
  same name: code in `src/billing/` is tested in `tests/billing/`.
- The domain is the package you would edit to fix a failure. If a test needs two domains, it is an integration
  test: put it in `tests/integration/`.
- Nothing loose in the root of `tests/` except `conftest.py` and the shared folders below. A new source package
  gets a new test folder in the same change.
- One test file per production module: `billing/invoice.py` is tested in `tests/billing/test_invoice.py`. Split a
  file that passes about 400 lines by behaviour (`test_invoice_tax.py`), not by test type.
- Keep file names unique across folders (no `__init__.py` is needed then), and never import one test module
  from another.

## Shared files

- `tests/conftest.py`: fixtures used by several domains. A fixture used by one domain lives in that domain's
  own `conftest.py`.
- `tests/fixtures/<name>/`: sample projects and input files. `tests/snapshots/<name>/`: golden output. Both are
  excluded from linting and formatting.
- Helpers used by three or more files go in one module in `tests/` (for example `tests/helpers.py`). Two files
  may keep a copy.
- Find data with `Path(__file__).resolve().parents[n]` or a constant in `conftest.py`, never the working
  directory.

## Names and shape

- Test names say the behaviour: `test_an_expired_invoice_cannot_be_paid`, not `test_pay_2`.
- One test class per production class, plain functions for production functions (see the python-style rule).
- A test needs no docstring when its name says what it checks.
- Each test builds its own data (`tmp_path`, a fixture). No test depends on another test's order or leftovers.
- A bug fix starts with a test that fails for that bug.

## Moving or adding test files

- Use `git mv` so history follows. Then fix the path constants, CI and Makefile commands that name a test file
  (`grep -rn "tests/test_" .`), and run the whole suite.
- Run one folder with `pytest tests/billing -q`, one file with `pytest tests/billing/test_invoice.py -q`.
