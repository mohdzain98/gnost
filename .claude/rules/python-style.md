---
name: python-style
paths:
  - "**/*.py"
description: Python code style and structure conventions for this project, covering when to use a class or a function, type hints, docstrings, SOLID, DRY, pandas, errors and tooling. Apply whenever writing or editing any Python file (.py), including new modules, classes, functions and edits to existing code, not only when asked about style.
---

# Python Style

Conventions for all Python code written or edited in this project. Apply automatically; do not wait to be asked.

**When rules conflict, choose the simplest design that meets today's requirement.** The structure rules serve readable code; they are not a reason to add layers.

## Structure: class or function

Classes are the default for application behaviour. Decide in this order:

**Use a class when any of these is true:**
- It holds state or configuration used by more than one method.
- It has dependencies to inject (client, repository, settings, logger).
- Several operations work on the same data or belong to one domain service.
- It is one of several interchangeable implementations (`Metric`, `Exporter`).
- It represents data: use a frozen dataclass, pydantic model or `Enum`.

**Use a function when all of these are true:**
- The output depends only on its arguments.
- It has no dependencies to inject and no shared state.
- It does one thing and has no family of alternatives.

Entry points (`main`), decorators, pytest fixtures and framework hooks such as FastAPI routes are also functions. Keep them thin and delegate to a class.

**Never create:**
- A class with only `__init__` and one method that could be a function, unless it has injected dependencies or implements a shared interface.
- A class made only of `@staticmethod`s. Use module functions.
- A `Manager`, `Helper` or `Utils` class that groups unrelated functions.
- A method that never uses `self`, unless an interface requires it. Make it a private module function.

```python
# Good: injected dependency and related operations, so a class
class StockService:
    """Answers stock questions for one plant.

    Owns the reorder rule; loading is delegated to the repository.
    """

    def __init__(self, repository: StockRepository, settings: StockSettings) -> None:
        self._repository = repository
        self._settings = settings

    def needs_reorder(self, part_id: str) -> bool:
        """Tell whether a part is below its reorder level.

        Raises PartNotFoundError when the part does not exist.
        """
        return self._repository.get_quantity(part_id) < self._settings.reorder_level


# Good: pure calculation, so a function
def days_between(start: date, end: date) -> int:
    """Return the whole days from start to end.

    Negative when end is before start.
    """
    return (end - start).days


# Bad: no state, no dependencies, no interface
class DaysCalculator:
    def calculate(self, start: date, end: date) -> int:
        return (end - start).days
```

## Files and imports

- Keep related classes and helpers of one domain in one file; do not split one class per file. Use a folder only for several files of one type (`core/metrics/`); a single file stays a plain module (`utility/logger.py`).
- A pure function used in one file stays there with a `_` prefix. Move it to the `utility` package when a second module needs it.
- Each package `__init__.py` re-exports its public names and defines `__all__`.
- Other layers import only from a layer's package, never its internal modules. Add a facade class only when callers would otherwise coordinate several classes.
- Lower layers never import higher ones (`core` never imports `ui` or `api`).
- Absolute imports only, with the `src.` prefix, ordered standard library, third party, local. No `import *`.

```python
# src/core/__init__.py
"""Public interface of the core layer."""

from src.core.services import MetricService

__all__ = ["MetricService"]

# elsewhere
from src.core import MetricService
```

## Dependencies and SOLID

- Pass services, clients, repositories and settings in through `__init__`. Build them in one place, the entry point. Creating plain data objects or collections inside a class is fine.
- Prefer composition. Keep project inheritance to one level.
- Single responsibility: one reason to change per class. If describing it needs "and", consider splitting it.
- Add an ABC or `Protocol` when there are two or more real implementations, or at a boundary to an external system (database, API, LLM) that tests must replace. Do not add an interface for one internal class.

## Extension points

Use a base class plus registry when the set of cases is expected to grow, or already has three or more. Then add a case by adding a class, not by editing the caller. Fix bugs in existing classes normally.

- For a simple value mapping, use a dict.
- For two stable cases, a plain `if/else` is fine.
- Do not write a growing `if/elif` chain on a type or name.
- Modules holding registered classes must be imported in the package `__init__.py`, or they never register.

```python
METRICS: dict[str, type["Metric"]] = {}


def register_metric(cls: type["Metric"]) -> type["Metric"]:
    """Add a metric class to the registry under its class name."""
    METRICS[cls.__name__] = cls
    return cls


class Metric(ABC):
    """Base for every metric; subclasses implement compute only."""

    @abstractmethod
    def compute(self, params: Params) -> pd.DataFrame:
        """Return the metric as a new DataFrame."""


@register_metric
class SlowMovingMetric(Metric):
    """Parts with no consumption for N years."""

    def compute(self, params: Params) -> pd.DataFrame: ...
```

## DRY

- Rule of three: tolerate a second copy, extract on the third. Extract a function first; use a class only if the test above calls for one.
- No unexplained numbers or strings. Use a `Settings` class, constants or an `Enum` (`MovementType.ORDER_ISSUE = "261"`). Obvious values such as `0`, `1` and `""` are fine inline.
- Define each column name, format and default once and reference it.

## Type hints: mandatory

Every function and method signature has type hints for all parameters and the return type, including `-> None`. Give containers their contents: `dict[str, str]`, not `dict`. Avoid `Any`; where a library forces it, keep it at the boundary.

```python
def get_user_profile(user_id: UUID, include_facts: bool = False) -> UserProfile | None: ...


async def save_turn(self, chat_id: UUID, user_message: str) -> ChatTurn: ...


def log_event(self, name: str, data: dict[str, str] | None = None) -> None: ...
```

## Docstrings

Lengths are maximums and include blank lines between text. One line is enough when it says everything. Never pad.

| Where | Maximum | Content |
|---|---|---|
| Module | 5 lines | What it contains and its role in the system |
| Class | 4 lines | What it represents and any non-obvious responsibility |
| Function or method | 3 lines | What it does, side effects, when it returns None or raises |

Skip docstrings on trivial accessors, `__init__` methods that only assign, dunder methods, overrides that add nothing to the base docstring, and tests with descriptive names.

```python
"""Repository layer for chat turns and their embedded child chunks.

Handles persistence of ChatTurn (parent) and ChatMemoryChunk (child) records.
Used by the memory tools and the profile extraction pipeline.
"""
```

If a docstring needs more room, the code is probably doing too much; consider splitting it.

## Comments: short, not narrative

A phrase, only where the *why* is not obvious. Never restate the code. Prefer a clear name over a comment.

```python
# Good
retries = 3  # API occasionally rate-limits on cold start

# Bad: restates the obvious
retries = 3  # set retries to 3
```

## Data objects

- Params and results are `@dataclass(frozen=True)` or pydantic models, not raw dicts or tuples. Use pydantic for external input that needs validation, dataclasses internally.
- Fixed choices are `Enum`s, not strings.
- Do not mutate inputs; return new objects.

## Errors and logging

- Custom exceptions live in one module and inherit from one base error. Add one only when a caller handles it differently.
- No bare `except:`. Catch the narrowest type, never swallow errors silently, and re-raise with `raise NewError(...) from error`.
- Use `logger`, never `print`. Never log secrets or data rows.

## Size and naming

- Aim for functions of about 30 lines, files of about 300 lines and at most 5 parameters (group extras into a params object). Do not split readable code only to meet a number.
- `PascalCase` classes, `snake_case` functions and variables, `UPPER_SNAKE` constants. Names say what the thing is (`days_since_consumed`, not `d`).
- Use `pathlib.Path`, never string paths. Read paths from config, not inside functions.

## Pandas

- Vectorize; no `iterrows` or row-wise `apply` where a column operation works.
- Reference columns through constants or enums, not repeated literals.
- Return new DataFrames; do not modify the argument.

## Tests and tooling

- One test class per production class; plain test functions for production functions. Assert known reference values where they exist.
- Code must pass `ruff check`, `ruff format --check` and `mypy`. Run them before finishing when available, and say so if they could not be run.

## Applying this to existing code

Bring the function or class you are touching into compliance as part of the edit. Do not reformat the whole file for an unrelated change, and do not convert working functions to classes, or the reverse, unless the task calls for it.

## Final check

1. Does every class pass the class test? If not, make it a function.
2. Do several functions pass the same state or dependency around? If so, make them a class.
3. Does every interface, registry and facade have a real need today? If not, remove it.
