"""The core benchmark harness: corpus arguments, medians, and measuring one real process."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

ROOT = Path(__file__).resolve().parents[2]


def script() -> ModuleType:
    spec = importlib.util.spec_from_file_location(
        "benchmark_core", ROOT / "scripts" / "benchmark_core.py"
    )
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module  # dataclasses look the module up by name
    spec.loader.exec_module(module)
    return module


def test_a_corpus_argument_carries_its_name_folder_and_runs(tmp_path: Path) -> None:
    mod = script()
    assert mod.parse_corpus(f"big={tmp_path}@2", 5) == ("big", tmp_path.resolve(), 2)
    assert mod.parse_corpus(f"small={tmp_path}", 5)[2] == 5


def test_the_median_of_samples_is_taken_per_field() -> None:
    mod = script()
    samples = [mod.Sample(w, w / 2, w * 10, 0, "") for w in (1.0, 9.0, 2.0)]
    assert mod.median(samples) == {"wall": 2.0, "cpu": 1.0, "rss_mib": 20.0}


def test_measure_reads_the_output_and_exit_code_of_a_process() -> None:
    mod = script()
    done = mod.measure([sys.executable, "-c", "print('hi'); raise SystemExit(3)"], {})
    assert (done.stdout.strip(), done.code) == ("hi", 3)
    assert done.wall > 0 and done.rss_mib > 0


def test_the_core_and_python_modes_set_the_right_environment(tmp_path: Path) -> None:
    mod = script()
    bench = mod.Benchmark(Path("gnost"), tmp_path)
    assert "GNOST_CORE" not in bench.env(False)
    assert bench.env(True)["GNOST_CORE"] == "python"
    assert bench.env(False, 4)["RAYON_NUM_THREADS"] == "4"
    assert bench.env(False)["GNOST_NO_UPDATE_CHECK"] == "1"


def test_a_profile_digest_ignores_the_core_only_javascript_counts(
    tmp_path: Path,
) -> None:
    mod = script()
    plain, richer = tmp_path / "a.json", tmp_path / "b.json"
    plain.write_text('{"files": 3, "counts": {"x": {"a": 1}}}')
    richer.write_text('{"files": 5, "counts": {"x": {"a": 1}, "es.y": {"b": 2}}}')
    assert mod.profile_digest(plain) == mod.profile_digest(richer)
    richer.write_text('{"files": 5, "counts": {"x": {"a": 2}}}')
    assert mod.profile_digest(plain) != mod.profile_digest(richer)
    assert mod.profile_digest(tmp_path / "none.json") is None
