"""Time GNOST on folders of real code, and compare its output with an earlier run.

Each corpus must be its own git root (run `git init` in it), or GNOST analyses the repository above it.
Usage: python scripts/benchmark_core.py --gnost PATH --corpus NAME=DIR[@RUNS] ... [--baseline FILE.json]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import statistics
import subprocess
import sys
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

MIB = 1024 * 1024
RSS_UNIT = (
    1 if sys.platform == "darwin" else 1024
)  # ru_maxrss is bytes on macOS, KiB elsewhere
THREADS = (1, 2, 4, 8)
NOTHING_TO_LEARN = {
    2: "no Python files"
}  # learn's exit code when the readers see no file


@dataclass(frozen=True)
class Sample:
    """One finished process: wall and CPU seconds and peak memory."""

    wall: float
    cpu: float
    rss_mib: float
    code: int
    stdout: str


def measure(cmd: List[str], env: Dict[str, str], cwd: Optional[Path] = None) -> Sample:
    """Run cmd once and read its own resource use (not its children's) from wait4, where there is one."""
    start = time.perf_counter()
    with subprocess.Popen(
        cmd,
        env=env,
        cwd=cwd,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
    ) as proc:
        out = proc.stdout.read() if proc.stdout else ""
        if hasattr(os, "wait4"):
            _, status, usage = os.wait4(proc.pid, 0)
            proc.returncode = os.waitstatus_to_exitcode(status)
            cpu = usage.ru_utime + usage.ru_stime
            rss = usage.ru_maxrss * RSS_UNIT / MIB
        else:  # Windows has no wait4: wall time and exit code only
            proc.wait()
            cpu = rss = 0.0
    wall = time.perf_counter() - start
    return Sample(wall, cpu, rss, proc.returncode, out)


def median(samples: List[Sample]) -> Dict[str, float]:
    """Median wall, CPU and peak memory of the samples."""
    return {
        "wall": round(statistics.median(s.wall for s in samples), 2),
        "cpu": round(statistics.median(s.cpu for s in samples), 2),
        "rss_mib": round(statistics.median(s.rss_mib for s in samples), 1),
    }


def digest(path: Path) -> Optional[str]:
    """SHA-256 of a file, or None when it was not written."""
    return hashlib.sha256(path.read_bytes()).hexdigest()[:16] if path.exists() else None


def profile_digest(path: Path) -> Optional[str]:
    """Hash of the counts of a learn profile (its date and name are left out)."""
    if not path.exists():
        return None
    counts = json.loads(path.read_text())["counts"]
    return hashlib.sha256(json.dumps(counts, sort_keys=True).encode()).hexdigest()[:16]


class Benchmark:
    """Runs the commands against one gnost executable."""

    def __init__(self, gnost: Path, work: Path) -> None:
        self.gnost = gnost
        self.work = work

    def env(self, threads: Optional[int] = None) -> Dict[str, str]:
        """The environment of one run; update checks off, optional rayon thread count."""
        env = {k: v for k, v in os.environ.items() if k != "RAYON_NUM_THREADS"}
        env["GNOST_NO_UPDATE_CHECK"] = "1"
        env["GNOST_LEARN_DIR"] = str(self.work / "learn")
        if threads:
            env["RAYON_NUM_THREADS"] = str(threads)
        return env

    def onboard(
        self, corpus: Path, threads: Optional[int] = None
    ) -> Tuple[Sample, Optional[str]]:
        """Run `gnost onboard` and return its sample and the hash of the insights file it wrote."""
        shutil.rmtree(corpus / ".gnost", ignore_errors=True)
        cmd = [str(self.gnost), "onboard", str(corpus), "--no-progress", "--no-html"]
        sample = measure(cmd, self.env(threads))
        return sample, digest(corpus / ".gnost" / "insights.json")

    def learn(self, corpus: Path) -> Tuple[Sample, Optional[str]]:
        """Run `gnost learn` into a scratch profile folder; return the sample and the profile's hash."""
        folder = self.work / "learn"
        shutil.rmtree(folder, ignore_errors=True)
        env = self.env()
        env["HOME"] = env["USERPROFILE"] = str(
            self.work
        )  # a profile is never written to the real home
        sample = measure([str(self.gnost), "learn", str(corpus), "--as", "bench"], env)
        files = sorted((folder / "profiles").glob("*.json"))
        return sample, profile_digest(files[0]) if files else None

    def startup(self, runs: int) -> Dict[str, float]:
        """Median time of `gnost version`, the cost of starting and importing."""
        samples = [
            measure([str(self.gnost), "version"], self.env()) for _ in range(runs)
        ]
        return median(samples)


def time_command(
    label: str, name: str, runs: int, once: Callable[[], Tuple[Sample, Optional[str]]]
) -> Dict[str, object]:
    """Run a command `runs` times: the median sample, its exit code and the hash of its output."""
    pairs = [once() for _ in range(runs)]
    result: Dict[str, object] = {
        "corpus": name,
        "core": {**median([p[0] for p in pairs]), "exit": pairs[-1][0].code},
        "hash": pairs[-1][1],
    }
    print(f"{label:<7} {name:<9} {result['core']} {result['hash']}", flush=True)
    return result


def differences(report: Dict[str, object], baseline: Dict[str, object]) -> List[str]:
    """The commands whose output hash is not the one of the baseline run."""
    found: List[str] = []
    for command in ("onboard", "learn"):
        earlier = {r["corpus"]: r["hash"] for r in baseline.get(command, [])}
        for row in report.get(command, []):
            if row["corpus"] in earlier and row["hash"] != earlier[row["corpus"]]:
                found.append(f"{command} {row['corpus']}")
    return found


def scaling(bench: Benchmark, name: str, corpus: Path) -> List[Dict[str, object]]:
    """Time onboard with the core on 1, 2, 4 and 8 threads."""
    rows = []
    for threads in THREADS:
        sample, _ = bench.onboard(corpus, threads)
        rows.append(
            {
                "corpus": name,
                "threads": threads,
                "wall": round(sample.wall, 2),
                "cpu": round(sample.cpu, 2),
            }
        )
        print(f"threads {name:<9} {threads} {rows[-1]}", flush=True)
    return rows


def parse_corpus(text: str, default_runs: int) -> Tuple[str, Path, int]:
    """Split NAME=DIR[@RUNS] into its parts."""
    name, _, rest = text.partition("=")
    path, _, runs = rest.partition("@")
    return name, Path(path).resolve(), int(runs) if runs else default_runs


def main(argv: List[str]) -> int:
    """Run every experiment and write the results as JSON."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--gnost", required=True, type=Path, help="the gnost executable to test"
    )
    parser.add_argument("--corpus", action="append", default=[], help="NAME=DIR[@RUNS]")
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument(
        "--scaling",
        action="append",
        default=[],
        help="corpus names to time on 1-8 threads",
    )
    parser.add_argument(
        "--baseline",
        type=Path,
        help="an earlier --out file: its output hashes must match",
    )
    parser.add_argument("--skip-learn", action="store_true")
    parser.add_argument("--skip-onboard", action="store_true")
    parser.add_argument("--work", type=Path, default=Path(".cache/benchmark"))
    parser.add_argument("--out", type=Path, default=Path("benchmark.json"))
    args = parser.parse_args(argv)
    args.work.mkdir(parents=True, exist_ok=True)
    bench = Benchmark(args.gnost.resolve(), args.work.resolve())
    corpora = [parse_corpus(c, args.runs) for c in args.corpus]
    report: Dict[str, object] = {
        "machine": f"{os.cpu_count()} cores, {sys.platform}",
        "version": subprocess.run(
            [str(bench.gnost), "version"],
            env=bench.env(),
            capture_output=True,
            text=True,
        ).stdout.strip(),
    }
    report["startup"] = bench.startup(10)
    print("startup", report["startup"], flush=True)
    if not args.skip_onboard:
        report["onboard"] = [
            time_command("onboard", n, r, lambda p=p: bench.onboard(p))
            for n, p, r in corpora
        ]
    if not args.skip_learn:
        report["learn"] = [
            time_command("learn", n, min(r, 2), lambda p=p: bench.learn(p))
            for n, p, r in corpora
        ]
    report["scaling"] = [
        row for n, p, _ in corpora if n in args.scaling for row in scaling(bench, n, p)
    ]
    args.out.write_text(json.dumps(report, indent=2, default=asdict) + "\n")
    print(f"wrote {args.out}")
    if args.baseline:
        changed = differences(report, json.loads(args.baseline.read_text()))
        print(
            "output differs from the baseline:"
            if changed
            else "output equals the baseline",
            *changed,
        )
        return 1 if changed else 0
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
