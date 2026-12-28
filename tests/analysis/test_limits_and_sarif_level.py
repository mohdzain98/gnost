"""Tests for configurable rule limits (`[analyze.limits]`, `--limit`) and the SARIF minimum level.

The limits are checked in one place (`RuleSettings`) and reach the rules from the config file,
the command line and the GitHub Action's `limits` input; the minimum level decides which findings
GitHub code scanning receives.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List

import pytest

from gnost.analysis.rules.base import LimitError, RuleSettings
from gnost.config.settings import ConfigError, GnostConfig, _validate

ACTION = Path(__file__).resolve().parents[2] / "action.yml"


# ---- RuleSettings ----


def test_the_defaults_and_the_names_of_the_limits() -> None:
    assert RuleSettings.names() == [
        "max_complexity",
        "max_function_lines",
        "max_file_lines",
        "max_nesting",
        "max_parameters",
        "max_class_methods",
        "max_line_length",
    ]
    assert RuleSettings().max_function_lines == 60
    assert (
        RuleSettings.from_mapping({"max_function_lines": 100}).max_function_lines == 100
    )
    assert RuleSettings.from_mapping({"max_function_lines": 100}).max_nesting == 4


@pytest.mark.parametrize(
    "given, message",
    [
        ({"max_funtion_lines": 100}, "unknown limit 'max_funtion_lines'"),
        ({"max_nesting": 0}, "whole number of 1 or more"),
        ({"max_nesting": -3}, "whole number of 1 or more"),
        ({"max_nesting": 2.5}, "whole number of 1 or more"),
        ({"max_nesting": True}, "whole number of 1 or more"),
        ({"max_nesting": "4"}, "whole number of 1 or more"),
    ],
)
def test_a_bad_limit_is_refused_with_a_reason(
    given: Dict[str, Any], message: str
) -> None:
    with pytest.raises(LimitError, match=message):
        RuleSettings.from_mapping(given)


def test_overrides_come_as_pairs_lines_or_commas() -> None:
    parse = RuleSettings.parse_overrides
    assert parse(["max_function_lines=100"]) == {"max_function_lines": 100}
    assert parse(["max_function_lines=100\nmax_complexity=15\n"]) == {
        "max_function_lines": 100,
        "max_complexity": 15,
    }
    assert parse(["max_nesting=5, max_parameters=7", "max_nesting=6"]) == {
        "max_nesting": 6,  # a later pair wins
        "max_parameters": 7,
    }
    assert parse([]) == {} and parse([""]) == {}
    for bad, message in [
        (["max_function_lines"], "should look like"),
        (["=100"], "should look like"),
        (["max_function_lines=abc"], "must be a whole number, not 'abc'"),
        (["max_function_lines=0"], "1 or more"),
        (["nope=3"], "unknown limit"),
    ]:
        with pytest.raises(LimitError, match=message):
            parse(bad)


# ---- the config file ----


def _config(text: str) -> GnostConfig:
    try:
        import tomllib
    except ModuleNotFoundError:  # Python 3.9 and 3.10
        import tomli as tomllib

    config = GnostConfig()
    _validate(tomllib.loads(text), config)
    return config


def test_the_limits_table_is_read_from_the_config() -> None:
    config = _config("[analyze.limits]\nmax_function_lines = 100\nmax_nesting = 6\n")
    assert config.rule_limits() == {"max_function_lines": 100, "max_nesting": 6}
    assert _config("").rule_limits() == {}


def test_an_unknown_limit_is_a_warning_and_a_bad_value_an_error() -> None:
    config = _config("[analyze.limits]\nmax_funtion_lines = 100\nmax_nesting = 6\n")
    assert config.rule_limits() == {"max_nesting": 6}
    assert any("max_funtion_lines" in w and "known:" in w for w in config.warnings)
    for text in ("max_nesting = 0", "max_nesting = 'big'", "max_nesting = 2.5"):
        with pytest.raises(ConfigError, match="whole number of 1 or more"):
            _config(f"[analyze.limits]\n{text}\n")


def test_the_sarif_level_in_the_config_is_checked() -> None:
    assert (
        _config('[analyze]\nsarif_min_level = "warning"\n').get(
            "analyze", "sarif_min_level"
        )
        == "warning"
    )
    with pytest.raises(ConfigError, match="note, warning, error"):
        _config('[analyze]\nsarif_min_level = "loud"\n')


# ---- end to end on a real project ----


def _project(root: Path) -> None:
    (root / ".git").mkdir()
    body = "".join(f"  const v{i} = a + {i};\n" for i in range(68))
    (root / "app.js").write_text(
        f"function big(a) {{\n{body}  return a;\n}}\n", "utf-8"
    )
    (root / "empty.js").write_text("try { risky(); } catch (e) {}\n", "utf-8")


def _analyze(
    root: Path, monkeypatch: pytest.MonkeyPatch, *flags: str
) -> Dict[str, Any]:
    import gnost.cli.app as app

    monkeypatch.chdir(root)
    monkeypatch.setattr(
        "sys.argv", ["gnost", "analyze", ".", "--no-progress", "--quiet", "-o", *flags]
    )
    code = app.main()
    report = root / ".gnost" / "analysis" / "analysis.json"
    return {
        "code": code,
        "report": json.loads(report.read_text("utf-8")) if report.exists() else None,
    }


def _titles(result: Dict[str, Any]) -> List[str]:
    return sorted(f["title"] for f in result["report"]["findings"])


def test_a_long_function_is_found_until_the_limit_is_raised(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _project(tmp_path)
    assert "Function is too long" in _titles(_analyze(tmp_path, monkeypatch))
    by_flag = _analyze(tmp_path, monkeypatch, "--limit", "max_function_lines=100")
    assert _titles(by_flag) == ["Empty catch block"]
    (tmp_path / ".gnost.toml").write_text(
        "[analyze.limits]\nmax_function_lines = 100\n"
    )
    assert _titles(_analyze(tmp_path, monkeypatch)) == ["Empty catch block"]
    # the flag wins over the config file
    lowered = _analyze(tmp_path, monkeypatch, "--limit", "max_function_lines=20")
    assert "Function is too long" in _titles(lowered)


def test_the_limit_flag_takes_the_action_form_too(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _project(tmp_path)
    result = _analyze(
        tmp_path, monkeypatch, "--limit", "max_function_lines=100\nmax_complexity=20\n"
    )
    assert _titles(result) == ["Empty catch block"]


def test_a_bad_limit_stops_the_run_with_a_usage_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    from gnost.cli.app import ExitCode

    _project(tmp_path)
    result = _analyze(tmp_path, monkeypatch, "--limit", "max_function_lines=abc")
    assert result["code"] == ExitCode.USAGE and result["report"] is None


# ---- the SARIF minimum level ----


def test_the_sarif_file_holds_only_findings_at_or_above_the_level(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _project(tmp_path)
    sarif = tmp_path / ".gnost" / "analysis" / "analysis.sarif"

    def written(*flags: str) -> List[Any]:
        _analyze(tmp_path, monkeypatch, "--sarif", *flags)
        return [
            (r["ruleId"].split("/")[1], r["level"])
            for r in json.loads(sarif.read_text("utf-8"))["runs"][0]["results"]
        ]

    assert written() == [("MNT-LONG-FUNCTION", "note"), ("ROB-EMPTY-CATCH", "warning")]
    assert written("--sarif-min-level", "warning") == [("ROB-EMPTY-CATCH", "warning")]
    assert written("--sarif-min-level", "error") == []
    # the full report keeps every finding, whatever goes to code scanning
    full = json.loads((sarif.parent / "analysis.json").read_text("utf-8"))
    assert len(full["findings"]) == 2


def test_the_sarif_level_can_come_from_the_config(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _project(tmp_path)
    (tmp_path / ".gnost.toml").write_text('[analyze]\nsarif_min_level = "warning"\n')
    _analyze(tmp_path, monkeypatch, "--sarif")
    sarif = json.loads((tmp_path / ".gnost/analysis/analysis.sarif").read_text("utf-8"))
    assert [r["level"] for r in sarif["runs"][0]["results"]] == ["warning"]


# ---- the GitHub Action ----


@pytest.mark.skipif(
    sys.platform == "win32" or shutil.which("bash") is None,
    reason="the Action runs bash on Linux; on Windows `bash` is the WSL stub",
)
def test_the_action_passes_hostile_input_as_single_arguments() -> None:
    text = ACTION.read_text(encoding="utf-8")
    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip().startswith(
            ('[ -n "$INPUT_SARIF_MIN_LEVEL" ]', '[ -n "$INPUT_LIMITS" ]')
        )
    ]
    assert len(lines) == 2
    script = (
        "ARGS=(analyze /repo); " + "; ".join(lines) + '; printf "%s\\0" "${ARGS[@]}"'
    )
    hostile = 'max_function_lines=100\n$(touch /tmp/gnost-pwned)\n"quoted"; rm -rf ~'
    done = subprocess.run(
        ["bash", "-ceo", "pipefail", script],
        env={
            "INPUT_SARIF_MIN_LEVEL": "warning",
            "INPUT_LIMITS": hostile,
            "PATH": "/usr/bin:/bin",
        },
        capture_output=True,
        text=True,
    )
    assert done.returncode == 0, done.stderr
    assert done.stdout.split("\0")[:-1] == [
        "analyze",
        "/repo",
        "--sarif-min-level",
        "warning",
        "--limit",
        hostile,
    ]
    assert not Path("/tmp/gnost-pwned").exists()  # nothing in the input was executed
    empty = subprocess.run(
        ["bash", "-ceo", "pipefail", script],
        env={"INPUT_SARIF_MIN_LEVEL": "", "INPUT_LIMITS": "", "PATH": "/usr/bin:/bin"},
        capture_output=True,
        text=True,
    )
    assert empty.stdout.split("\0")[:-1] == ["analyze", "/repo"]  # unset adds nothing


def test_the_new_inputs_are_documented_in_the_action() -> None:
    import yaml

    inputs = yaml.safe_load(ACTION.read_text(encoding="utf-8"))["inputs"]
    assert inputs["sarif-min-level"]["default"] == ""
    assert inputs["limits"]["default"] == ""
    for name in RuleSettings.names():
        assert name in inputs["limits"]["description"]
    assert re.search(r"0\.9\.1", inputs["limits"]["description"])
