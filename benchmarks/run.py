"""Benchmark: the same coding tasks done by Claude Code with and without GNOST's skills.

Each run copies the subject app (`benchmarks/shop`) into `.cache/benchmark/`, lets Claude Code do one
task there, then measures the result with `gnost analyze` and the app's tests. Results go to
`results.json` and `results.md` in the output folder. Needs `claude` and `gnost` on PATH.

    python benchmarks/run.py --tasks discount-code notify-retry --repeats 1
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import time
from collections import Counter
from dataclasses import asdict, dataclass, field
from enum import Enum
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
SUBJECT = HERE / "shop"
TASKS_FILE = HERE / "tasks.json"
DEFAULT_OUT = REPO / ".cache" / "benchmark"
BUDGET_USD = 1.0  # cap for one run
RUN_TIMEOUT = 900  # seconds for one run
TOOLS = [
    "Read",
    "Edit",
    "Write",
    "Glob",
    "Grep",
    "Bash(python -m pytest:*)",
    "Bash(python3 -m pytest:*)",
    "Bash(pytest:*)",
]
GNOST_TOOLS = ["mcp__gnost__gnost_check", "mcp__gnost__gnost_rules"]
# The copy sits under this repository, so Claude Code would read GNOST's own CLAUDE.md files
# (and the user's) in both arms; the copy's settings switch every CLAUDE.md off.
SETTINGS = {"claudeMdExcludes": ["**/CLAUDE.md", "**/.claude/CLAUDE.md"]}
IGNORED = shutil.ignore_patterns("__pycache__", ".pytest_cache", ".gnost", ".venv")


class Arm(Enum):
    """The two ways of working: nothing from GNOST, or GNOST's skills and its check tool."""

    CONTROL = "control"
    GNOST = "gnost"


@dataclass(frozen=True)
class Task:
    """One thing to ask for."""

    id: str
    prompt: str


@dataclass
class RunResult:
    """What one run did and how the result measures."""

    task: str
    arm: str
    repeat: int
    tests_passed: bool = False
    score: float | None = None
    findings: int | None = None
    new_findings: dict[str, int] = field(default_factory=dict)
    cost_usd: float | None = None
    seconds: float = 0.0
    turns: int | None = None
    check_calls: int = 0
    error: str = ""


def load_tasks(ids: list[str] | None = None) -> list[Task]:
    """The tasks of `tasks.json`, only the named ones when `ids` is given."""
    tasks = [
        Task(**item) for item in json.loads(TASKS_FILE.read_text(encoding="utf-8"))
    ]
    if ids:
        unknown = set(ids) - {t.id for t in tasks}
        if unknown:
            raise SystemExit(f"unknown task(s): {', '.join(sorted(unknown))}")
        tasks = [t for t in tasks if t.id in ids]
    return tasks


def _run(
    command: list[str], cwd: Path, timeout: int = 300
) -> subprocess.CompletedProcess[str]:
    """Run a command in a folder and capture its text output."""
    return subprocess.run(
        command, cwd=cwd, capture_output=True, text=True, timeout=timeout, check=False
    )


class Workspace:
    """A throwaway copy of the subject app, made ready for one arm."""

    def __init__(self, root: Path, arm: Arm, gnost: str) -> None:
        self.root = root
        self.arm = arm
        self.gnost = gnost

    def create(self) -> Path:
        """Copy the subject, make it its own git repository and set the arm up."""
        if self.root.exists():
            shutil.rmtree(self.root)
        shutil.copytree(SUBJECT, self.root, ignore=IGNORED)
        _run(["git", "init", "-q"], self.root)
        settings = self.root / ".claude" / "settings.json"
        settings.parent.mkdir(exist_ok=True)
        settings.write_text(json.dumps(SETTINGS), encoding="utf-8")
        if self.arm is Arm.GNOST:
            _run([self.gnost, "onboard", "."], self.root)
            _run([self.gnost, "skill", ".", "--writer", "claude-skills"], self.root)
        return self.root

    def mcp_config(self) -> Path:
        """The MCP config for the run: GNOST's server for its arm, none for the control."""
        servers = {}
        if self.arm is Arm.GNOST:
            servers["gnost"] = {"command": self.gnost, "args": ["mcp", str(self.root)]}
        path = self.root.parent / f"{self.root.name}.mcp.json"
        path.write_text(json.dumps({"mcpServers": servers}), encoding="utf-8")
        return path


class Session:
    """One headless Claude Code run of a task in a workspace."""

    def __init__(self, claude: str, workspace: Workspace) -> None:
        self.claude = claude
        self.workspace = workspace

    def command(self) -> list[str]:
        """The headless call: edits allowed in the copy only, a spending cap, no saved session."""
        tools = [*TOOLS, *(GNOST_TOOLS if self.workspace.arm is Arm.GNOST else [])]
        return [
            self.claude, "-p", "--output-format", "stream-json", "--verbose",
            "--permission-mode", "acceptEdits",
            "--allowedTools", *tools,
            "--max-budget-usd", str(BUDGET_USD),
            "--no-session-persistence", "--strict-mcp-config",
            "--mcp-config", str(self.workspace.mcp_config()),
            "--setting-sources", "project",
        ]  # fmt: skip

    def run(self, prompt: str, result: RunResult) -> None:
        """Run the task and fill the result's cost, turns, time and tool use."""
        started = time.perf_counter()
        try:
            done = subprocess.run(
                self.command(), input=prompt, cwd=self.workspace.root, capture_output=True,
                text=True, timeout=RUN_TIMEOUT, check=False,
            )  # fmt: skip
        except subprocess.TimeoutExpired:
            result.error = f"timed out after {RUN_TIMEOUT} seconds"
            done = None
        result.seconds = round(time.perf_counter() - started, 1)
        if done is not None:
            raw = (
                self.workspace.root.parent / f"{self.workspace.root.name}.stream.jsonl"
            )
            raw.write_text(
                done.stdout + done.stderr, encoding="utf-8"
            )  # kept for debugging
            self._read_stream(done.stdout, result)
            if done.returncode != 0 and not result.error:
                tail = (done.stderr.strip().splitlines() or ["no message"])[-1]
                result.error = f"claude exited {done.returncode}: {tail[:200]}"

    @staticmethod
    def _read_stream(stdout: str, result: RunResult) -> None:
        """Pick the cost and turns from the final event, and count calls of the check tool."""
        for line in stdout.splitlines():
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if not isinstance(event, dict):
                continue
            if event.get("type") == "result":
                result.cost_usd = event.get("total_cost_usd")
                result.turns = event.get("num_turns")
                if event.get("is_error"):
                    result.error = str(event.get("result", "error"))[:200]
            message = event.get("message")
            content = message.get("content") if isinstance(message, dict) else None
            for block in content if isinstance(content, list) else []:
                if (
                    isinstance(block, dict)
                    and block.get("name") == "mcp__gnost__gnost_check"
                ):
                    result.check_calls += 1


def _file_of(finding: dict[str, object], root: Path) -> str:
    """The file a finding is in; findings about the whole project get `.` whatever the folder is called."""
    location = finding.get("location")
    name = location.get("file_path") if isinstance(location, dict) else None
    return "." if not name or name == root.name else str(name)


class Scorer:
    """Measures a workspace: the app's tests and `gnost analyze` against the untouched subject."""

    def __init__(self, gnost: str) -> None:
        self.gnost = gnost
        self._baseline: Counter[tuple[str, str]] | None = None

    def analyze(self, root: Path) -> tuple[float | None, Counter[tuple[str, str]]]:
        """The final score and the findings, as (rule, file) counts."""
        _run([self.gnost, "analyze", ".", "-o"], root, timeout=600)
        path = root / ".gnost" / "analysis" / "analysis.json"
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None, Counter()
        keys = Counter(
            (f.get("rule_id") or "", _file_of(f, root))
            for f in data.get("findings", [])
        )
        return data.get("summary", {}).get("final_score"), keys

    def baseline(self, scratch: Path) -> Counter[tuple[str, str]]:
        """The findings of the untouched subject, measured once."""
        if self._baseline is None:
            root = Workspace(scratch / "baseline", Arm.CONTROL, self.gnost).create()
            self._baseline = self.analyze(root)[1]
        return self._baseline

    @staticmethod
    def tests_pass(root: Path) -> bool:
        """True when the app's own tests pass in the workspace."""
        return _run([sys.executable, "-m", "pytest", "-q", "-x"], root).returncode == 0

    def score(self, root: Path, scratch: Path, result: RunResult) -> None:
        """Fill the result's test outcome, score and the findings the run added."""
        result.tests_passed = self.tests_pass(root)
        score, found = self.analyze(root)
        result.score = score
        result.findings = sum(found.values())
        added = found - self.baseline(scratch)
        result.new_findings = {
            f"{rule} {file}".strip(): n for (rule, file), n in sorted(added.items())
        }


class Benchmark:
    """Runs every task in every arm, scores each run and writes the report."""

    def __init__(self, claude: str, gnost: str, out: Path) -> None:
        self.claude, self.gnost, self.out = claude, gnost, out
        self.scorer = Scorer(gnost)

    def run(self, tasks: list[Task], repeats: int) -> list[RunResult]:
        """All runs, in task, arm, repeat order; runs already done in `out` are kept, not redone."""
        self.out.mkdir(parents=True, exist_ok=True)
        done = _load_done(self.out)
        results: list[RunResult] = []
        for task in tasks:
            for arm in Arm:
                for repeat in range(1, repeats + 1):
                    kept = done.get((task.id, arm.value, repeat))
                    results.append(kept or self._one(task, arm, repeat))
                    write_report(results, self.out)
        return results

    def _one(self, task: Task, arm: Arm, repeat: int) -> RunResult:
        result = RunResult(task.id, arm.value, repeat)
        workspace = Workspace(
            self.out / f"{task.id}-{arm.value}-{repeat}", arm, self.gnost
        )
        workspace.create()
        print(
            f"[{task.id} / {arm.value} / {repeat}] running Claude Code ...", flush=True
        )
        Session(self.claude, workspace).run(task.prompt, result)
        self.scorer.score(workspace.root, self.out, result)
        print(f"    tests {'pass' if result.tests_passed else 'FAIL'}, score {result.score}, "
              f"new findings {sum(result.new_findings.values())}, cost {result.cost_usd}", flush=True)  # fmt: skip
        return result


def _load_done(out: Path) -> dict[tuple[str, str, int], RunResult]:
    """Runs saved in `out/results.json` that finished without an error."""
    saved = out / "results.json"
    if not saved.is_file():
        return {}
    runs = (RunResult(**item) for item in json.loads(saved.read_text(encoding="utf-8")))
    return {(r.task, r.arm, r.repeat): r for r in runs if not r.error}


def write_report(results: list[RunResult], out: Path) -> None:
    """Write `results.json` and a summary table `results.md`."""
    (out / "results.json").write_text(
        json.dumps([asdict(r) for r in results], indent=2) + "\n", encoding="utf-8"
    )
    rows = ["| task | arm | run | tests | score | new findings | check calls | turns | cost | seconds |",
            "|---|---|---|---|---|---|---|---|---|---|"]  # fmt: skip
    for r in results:
        rows.append(
            f"| {r.task} | {r.arm} | {r.repeat} | {'pass' if r.tests_passed else 'FAIL'} | {r.score} "
            f"| {sum(r.new_findings.values())} | {r.check_calls} | {r.turns} | {r.cost_usd} "
            f"| {r.seconds} |" + (f" error: {r.error}" if r.error else "")
        )
    (out / "results.md").write_text("\n".join(rows) + "\n", encoding="utf-8")


def main() -> int:
    """Parse the options and run the benchmark."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tasks", nargs="*", help="task ids (default: all)")
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument(
        "--out", type=Path, default=DEFAULT_OUT
    )  # made absolute: runs change folder
    parser.add_argument("--claude", default=shutil.which("claude") or "claude")
    parser.add_argument("--gnost", default=shutil.which("gnost") or "gnost")
    args = parser.parse_args()
    results = Benchmark(args.claude, args.gnost, args.out.resolve()).run(
        load_tasks(args.tasks), args.repeats
    )
    print(f"{len(results)} runs; see {args.out / 'results.md'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
