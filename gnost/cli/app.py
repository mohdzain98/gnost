import os
import json
import logging
import asyncio
import argparse
import dataclasses
import traceback
import sys
from typing import Any, Dict, Optional, Set
import datetime
import enum
import pathlib
import shlex
import webbrowser
from termcolor import cprint
from dataclasses import is_dataclass, asdict
from rich.console import Console
from rich.table import Table

from gnost import __version__
from gnost.scanner.loc import scan
from gnost.reporters import stats, folders, files, loc_summary
from gnost.reporters.analysis_html import render_analysis_html
from gnost.reporters.badge import ScoreBadge
from gnost.reporters.pages import PagesError, PagesRequest
from gnost.analysis.core.models import (
    AnalysisConfiguration,
    SeverityLevel,
)
from gnost.analysis.languages import AnalysisLanguages
from gnost.analysis.rules.base import LimitError, RuleSettings
from gnost.utils.progress import ProgressPolicy
from gnost.cli.commands.init import InitCommand
from gnost.cli.commands import skill as skill_commands
from gnost.cli.commands.remote import RemoteTarget
from gnost.vcs.remote import RemoteError
from gnost.cli.commands.onboard import run as onboard_run
from gnost.config.settings import (
    ANALYZE_MAX_FINDINGS,
    ANALYZE_TIMEOUT,
    ConfigError,
    load_config,
    report_warnings,
)
from gnost.reporters.mermaid import DEFAULT_MAX_EDGES
from gnost.cli.commands.analysis import Analysis
from gnost.ci.baseline import BaselineError
from gnost.ci.exit_codes import ExitCode
from gnost.facts.native import CoreMissingError
from gnost.ci.run import CiOptions, CiRun
from gnost.ci.scorecard import ScoreCard
from gnost.analysis.utils.tool_command import RUN_TOOL_FLAG, run_tool_entry
from gnost.utils.logger import AppLogger
from gnost.utils.layout import OutputLayout

AppLogger.init(level=logging.INFO)
logger = AppLogger.get_logger(__name__)
analysis = Analysis()


def _to_dict_payload(report):
    payload = None
    if hasattr(report, "to_dict"):
        payload = report.to_dict()  # type: ignore
    elif is_dataclass(report):
        payload = asdict(report)  # type: ignore
    elif hasattr(report, "model_dump"):
        payload = report.model_dump()  # type: ignore
    elif hasattr(report, "dict"):
        payload = report.dict()  # type: ignore
    elif hasattr(report, "json"):
        try:
            payload = json.loads(report.json())  # type: ignore
        except Exception:
            payload = None
    if payload is None and hasattr(report, "__dict__"):
        payload = report.__dict__  # type: ignore
    if payload is None:
        payload = {"result": report}

    return _normalize_for_json(payload)


def _normalize_for_json(value):
    """Convert dataclass/report payload objects into JSON serializable types."""
    if isinstance(value, datetime.datetime):
        return value.isoformat()
    if isinstance(value, datetime.date):
        return value.isoformat()
    if isinstance(value, datetime.time):
        return value.isoformat()
    if isinstance(value, enum.Enum):
        return value.value
    if isinstance(value, pathlib.Path):
        return str(value)
    if isinstance(value, (set, tuple)):
        return [_normalize_for_json(v) for v in value]
    if is_dataclass(value):
        return _normalize_for_json(asdict(value))
    if hasattr(value, "to_dict") and callable(getattr(value, "to_dict")):
        return _normalize_for_json(value.to_dict())
    if hasattr(value, "model_dump") and callable(getattr(value, "model_dump")):
        return _normalize_for_json(value.model_dump())
    if isinstance(value, dict):
        return {str(k): _normalize_for_json(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_normalize_for_json(v) for v in value]
    return value


def _resolve_repo_root(path: str) -> str:
    """Nearest parent with .git or pyproject.toml; the project folder if none."""
    current = os.path.abspath(path)
    if os.path.isfile(current):
        current = os.path.dirname(current)
    start = current

    while True:
        if os.path.isdir(os.path.join(current, ".git")) or os.path.isfile(
            os.path.join(current, "pyproject.toml")
        ):
            return current

        parent = os.path.dirname(current)
        if parent == current:
            return start
        current = parent


def _layout(
    target_path: str,
    output_dir: Optional[str] = None,
    output_root: Optional[str] = None,
) -> OutputLayout:
    """Output paths; `output_root` replaces the project root (used for remote repositories)."""
    return OutputLayout(output_root or _resolve_repo_root(target_path), output_dir)


def _analysis_output_path(
    target_path: str,
    output_dir: Optional[str] = None,
    output_root: Optional[str] = None,
) -> str:
    return _layout(target_path, output_dir, output_root).analysis_json


def _analysis_open_command(report_path: str) -> str:
    safe_path = shlex.quote(os.path.abspath(report_path))
    if sys.platform == "darwin":
        return f"open {safe_path}"
    if sys.platform.startswith("linux"):
        return f"xdg-open {safe_path}"
    if os.name == "nt":
        return f'start "" "{os.path.abspath(report_path)}"'
    return os.path.abspath(report_path)


def _open_analysis_report(report_path: str) -> bool:
    abs_path = os.path.abspath(report_path)
    if not os.path.isfile(abs_path):
        return False
    try:
        return webbrowser.open(pathlib.Path(abs_path).as_uri())
    except Exception:
        return False


def _analysis_html_output_path(
    target_path: str,
    output_dir: Optional[str] = None,
    output_root: Optional[str] = None,
) -> str:
    return _layout(target_path, output_dir, output_root).analysis_html


def _badge_path(
    flag: Optional[str], configured: Any, layout: OutputLayout
) -> Optional[str]:
    """Where to write the badge: the flag's file, the config's, the default, or None (off).

    A bare --badge or `badge = true` means `<output folder>/badge.svg`; a configured path is
    relative to the project root, like `baseline`.
    """
    if flag:
        return os.path.abspath(flag)
    if flag == "" or configured is True:
        return layout.badge_svg
    if isinstance(configured, str) and configured:
        return os.path.normpath(os.path.join(layout.root, configured))
    return None


def _print_analysis_scores(card: ScoreCard) -> None:
    """Print the per-analyzer score table and the final score."""
    if not card.analyzers:
        return

    table = Table(title="Analysis Scores")
    table.add_column("Analyzer", justify="left", style="cyan")
    table.add_column("Score", justify="right")
    table.add_column("Findings", justify="right")
    table.add_column("High", justify="right", style="red")
    table.add_column("Medium", justify="right", style="yellow")
    table.add_column("Low", justify="right", style="green")

    for item in card.analyzers:
        style = ScoreCard.style(item.score)
        table.add_row(
            item.name,
            f"[{style}]{item.score:.2f}[/]",
            f"{item.findings}",
            f"{item.high}",
            f"{item.medium}",
            f"{item.low}",
        )

    console = Console()
    console.print(table)
    style = ScoreCard.style(card.final_score)
    console.print(f"[bold]final score:[/]  [{style}]{card.final_score:.2f}[/] / 10.00")


def _update_notice() -> None:
    """Say on stderr if a newer gnost exists (silent offline, in CI and in scripts)."""
    from gnost.utils.update_check import UpdateNotifier

    try:
        allowed = load_config(os.getcwd()).check_updates
    except ConfigError:
        allowed = True
    UpdateNotifier.standard(__version__, config_allows=allowed).notify()


class _VersionAction(argparse.Action):
    """`gnost --version`: print the version, then the update notice, then exit."""

    def __call__(
        self,
        parser: argparse.ArgumentParser,
        namespace: argparse.Namespace,
        values: Any,
        option_string: Optional[str] = None,
    ) -> None:
        """Print the version and the notice, then exit."""
        print(f"gnost {__version__}")
        _update_notice()
        parser.exit()


def _open_3d(layout: OutputLayout, args: argparse.Namespace) -> int:
    """Open flow-3d.html, writing it first from insights.json when it is missing or -o is given."""
    from gnost.reporters.flow3d import Flow3dPage

    page = args.output or layout.flow3d_html
    if args.output or not os.path.isfile(page):
        if not os.path.isfile(layout.insights_json):
            logger.error(f"No insights.json in {layout.folder}")
            logger.error("Run `gnost onboard .` first")
            return 1
        with open(layout.insights_json, encoding="utf-8") as handle:
            payload = json.load(handle)
        with open(page, "w", encoding="utf-8") as handle:
            handle.write(Flow3dPage(payload).render())
    print(f"3D view: {page}")
    if not args.no_open and not webbrowser.open(pathlib.Path(page).resolve().as_uri()):
        print("Could not open a browser; open the file above manually.")
    return 0


def _mindmap_format(args: argparse.Namespace) -> Optional[str]:
    """The project map format to write, or None when no map was asked for.

    Any of --mindmap, --inject-mindmap or --mindmap-format asks for one; svg is the default.
    """
    fmt = getattr(args, "mindmap_format", None)
    wanted = getattr(args, "mindmap", False) or getattr(args, "inject_mindmap", False)
    return (fmt or "svg") if wanted or fmt else None


def _summary_git(args: argparse.Namespace) -> int:
    """`gnost summary --git`: the language shares GitHub shows for the last commit."""
    from gnost.vcs.linguist import GitError, LinguistCounter

    if args.include or args.exclude:
        print(
            "gnost: --include and --exclude are ignored with --git "
            "(use linguist-vendored in .gitattributes, as on GitHub)",
            file=sys.stderr,
        )
    try:
        result = LinguistCounter(args.path).count()
    except GitError as exc:
        print(
            f"gnost: summary --git needs a git repository with a commit: {exc}",
            file=sys.stderr,
        )
        return 2
    loc_summary.render_git(result)
    return 0


def _open(args: argparse.Namespace) -> int:
    """gnost open: the flow explorer, the analysis report or a file."""
    from gnost.cli.commands.onboard import resolve_repo_root
    from gnost.cli.commands.show import run as show_run

    try:
        config = load_config(os.getcwd())
    except ConfigError:
        config = None
    layout = OutputLayout(
        resolve_repo_root(os.getcwd()), config.output_dir if config else None
    )
    target = str(args.target).lower()

    if target == "flow" and getattr(args, "three_d", False):
        return _open_3d(layout, args)
    if target == "flow":
        flow_file = args.path
        explicit_view = args.view != "auto"
        if not flow_file:
            candidates = [
                layout.flow_html if not explicit_view else None,
                os.path.join(layout.flow_dir, "flow-complete.mmd"),
            ]
            flow_file = next((c for c in candidates if c and os.path.isfile(c)), None)
        if not flow_file:
            legacy = os.path.join(layout.legacy_flow_dir, "flow-complete.mmd")
            if os.path.isfile(legacy):
                print(f"gnost: {layout.moved_notice()}", file=sys.stderr)
                flow_file = legacy
        if not flow_file or not os.path.isfile(flow_file):
            logger.error(f"Flow diagram not found in {layout.folder}")
            logger.error("Run `gnost onboard .` first")
            return 1
        return show_run(flow_file, args.output, not args.no_open, args.view)

    if target not in {"report", "rpt"}:
        if not os.path.isfile(args.target):
            logger.error(
                f"Unsupported target: {args.target}. Use report, flow, "
                "or the path of a .mmd, .md or .html file"
            )
            return 2
        return show_run(args.target, args.output, not args.no_open, args.view)

    if getattr(args, "path", None):
        report_path = os.path.abspath(args.path)
    else:
        report_path = layout.analysis_html
        if not os.path.isfile(report_path) and os.path.isfile(
            layout.legacy_analysis_html
        ):
            print(f"gnost: {layout.moved_notice()}", file=sys.stderr)
            report_path = layout.legacy_analysis_html
    if not os.path.isfile(report_path):
        logger.error(f"Report not found: {report_path}")
        logger.error(
            "Run `gnost analyze -o` first to generate "
            f"{layout.relative_name}/analysis/analysis.html"
        )
        return 1

    if not _open_analysis_report(report_path):
        fallback = _analysis_open_command(report_path)
        logger.error(
            f"Unable to open report automatically using webbrowser. Use: {fallback}"
        )
        return 1

    cprint(f"Opened report: {report_path}", "green")
    return 0


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    if len(sys.argv) > 2 and sys.argv[1] == RUN_TOOL_FLAG:
        raise SystemExit(run_tool_entry(sys.argv[2:]))
    parser = argparse.ArgumentParser(
        prog="gnost",
        usage="gnost [command]",
        description="GNOST — Codebase Knowledge",
        formatter_class=argparse.RawTextHelpFormatter,
        epilog=(
            "Command Options:\n"
            "  summary|stats|folders|files:\n"
            "    --include            Comma-separated folder names to include\n"
            "    --exclude            Comma-separated folder names to exclude\n"
            "    --progress           Show a progress bar while scanning\n"
            "    --git                summary: languages as GitHub's language bar shows them\n\n"
            "  onboard:\n"
            "    --progress           Always show the progress bar (default: in a terminal only)\n"
            "    --no-progress        Never show the progress bar\n"
            "    --mermaid            Generate only Mermaid flow diagram\n"
            "    --inject             Inject onboarding link into README.md\n"
            "    --3d                 Also write the 3D view of the flow (.gnost/flow-3d.html)\n"
            "    --mindmap            Write the project map (.gnost/mindmap.svg); no README is changed\n"
            "    --inject-mindmap     Write the project map and add it to the end of README.md\n"
            "    --mindmap-format F   svg (default), gif (turning in 3D, needs gnost[media]) or mermaid\n"
            "    --layered            Produce Layered mermaid as Entry -> Core -> Leaf\n"
            "    --depth DEPTH        Limit execution flow depth (e.g. --depth 2)\n"
            "    --json FILE          Write the insights JSON to FILE instead of .gnost/insights.json\n"
            "    --no-html            Do not write the flow explorer page (.gnost/flow.html)\n"
            "    --pages [FOLDER]     Also publish the explorer for GitHub Pages (docs/ or docs/gnost/)\n"
            "    --insights-only      Write only the insights JSON\n"
            "    --max-edges N        Largest diagram drawn file by file (default 80); bigger ones group by folder\n"
            "    --collapse [LEVEL]   Group diagrams by folder, LEVEL folders deep (default 1)\n\n"
            "  analyze:\n"
            "    path                 File or directory to analyze (default: .)\n"
            "    -a, --analyzer       Enable only specific analyzers\n"
            "    --language NAME      Only python, javascript, typescript, java or go (default: all)\n"
            "    --parallel           Run analyzers in parallel\n"
            "    -o, --out            Write the report to .gnost/analysis/analysis.json and analysis.html\n"
            "    -v, --verbose        Show traceback on failures\n"
            "    --quiet              Reduce logs; keep warnings/errors only\n"
            "    --list-analyzers     List available analyzers and exit\n"
            "    --timeout SECONDS    Analyzer timeout (default: 900)\n"
            "    --compact            Write compact JSON when --out is used\n"
            "    --no-progress        Hide progress updates\n"
            "    --max-findings N     Per-analyzer findings limit (default: 1000)\n"
            "    --fail-under SCORE   Exit with code 3 when the final score (0 to 10) is below SCORE\n"
            "    --baseline [FILE]    Report only findings that are not in the baseline\n"
            "    --write-baseline [FILE]  Save today's findings as the baseline\n"
            "    --fail-on-new        With a baseline, exit with code 3 on new findings\n"
            "    --sarif [FILE]       Write the findings as SARIF (for GitHub code scanning)\n"
            "    --badge [FILE]       Write a README badge with the final score (.gnost/badge.svg)\n\n"
            "  files:\n"
            "    --top                Number of files to show (default: 5)\n\n"
            "  init:\n"
            "    path                 Project folder (default: .)\n"
            "    --print              Print the default settings instead of writing .gnost.toml\n"
            "    --force              Overwrite files that already exist\n"
            "    --dry-run            Show what would change, write nothing\n"
            + "".join(
                f"    {'--' + i.flag:<21}{i.help}\n" for i in InitCommand.available()
            )
            + "\n"
            "  onboard|analyze|changes also take an https:// or ssh repository address\n"
            "    in place of the folder (cloned to a temporary folder, results go to\n"
            "    .gnost/<repo-name>/ in the current folder), and --ref BRANCH to pick a branch or tag.\n\n"
            "  changes:\n"
            "    refs                 BASE or BASE..HEAD, compared like a pull request\n"
            "    --depth N            How far to follow importers (default 3)\n"
            "    --format FORMAT      text, markdown or json: what to print (files go to .gnost/changes/)\n"
            "    --findings           Also run the analyzers on the changed Python and Go files\n"
            "    --no-cycles          Skip scanning the base commit\n"
            "    --no-write           Do not write .gnost/changes/\n"
            "    --fail-on-violations Exit with code 3 when the change breaks an [architecture] rule\n\n"
            "  mcp:\n"
            "    path                 Project folder (default: .); run `gnost onboard` first\n\n"
            "  skill:\n"
            "    path                 Project folder (default: .)\n"
            "    --kind KIND          all (default), quality, project, style or ui\n"
            "    --writer NAME        Where to write it, repeatable (default: claude-skills and agents-skills)\n"
            "    --language NAME      Languages to cover, repeatable (default: those found)\n"
            "    --dry-run            Show what would be written\n"
            "    --agent [NAME]       Reword the skills with your agent\n"
            "    --user               With --kind style: write it to your home folder\n\n"
            "  learn:\n"
            "    path                 Project folder or repository address (default: .)\n"
            "    --as NAME            Keep it as a reference profile with this name\n"
            "    --ref REF            For an address: the branch or tag to clone\n"
            "    --list               List what has been learned\n"
            "    --forget NAME        Delete the profiles of this name\n"
            "    --patterns NAME      Show the agent patterns kept for a profile, numbered\n"
            "    --remove N           With --patterns: remove pattern number N\n"
            "    --agent [NAME]       Also ask your agent for patterns the numbers miss\n"
            "    --no-agent           Do not use the agent, even with [learn] agent = true in .gnost.toml\n"
            "    --max-files N        With --agent: files to send (default 10)\n"
            "    --dry-run            With --agent: list the files that would be sent; send and save nothing\n\n"
            "  agent:\n"
            "    list|use NAME|off    Show, choose or turn off the agent GNOST may call\n"
            "    --yes                Agree without asking (scripts)\n\n"
            "  open|show:\n"
            "    target               report|rpt (default): the analysis report;\n"
            "                         flow: the flow explorer; or a .mmd, .md or .html file\n"
            "                         (`show` takes only a file)\n"
            "    --path FILE          Custom report or diagram path\n"
            "    --view MODE          auto|graph|mermaid: the explorer (default); mermaid draws one flat picture\n"
            "    --3d                 flow: open the 3D view (built from .gnost/insights.json if missing)\n"
            "    -o, --output FILE    Where to save the HTML page (default: a temp file)\n"
            "    --no-open            Write the HTML but do not open a browser\n\n"
            "Use `gnost <command> --help` for full command options."
        ),
    )
    parser.add_argument("--version", action=_VersionAction, nargs=0)

    sub = parser.add_subparsers(
        dest="cmd",
        required=True,
        title="Available Commands",
        metavar="command",
    )

    base = argparse.ArgumentParser(add_help=False)
    base.add_argument("path", nargs="?", default=".", help="Directory to scan")
    base.add_argument(
        "--exclude",
        help="Comma-separated folder names to exclude (e.g. node_modules,dist)",
    )
    base.add_argument(
        "--include",
        help="Comma-separated folder names to include (only these are scanned)",
    )
    base.add_argument(
        "--progress",
        action="store_true",
        help="Show a progress bar while scanning",
    )

    summary_parser = sub.add_parser(
        "summary", parents=[base], help="Show a summary table"
    )
    summary_parser.add_argument(
        "--git",
        action="store_true",
        help="Languages as GitHub's language bar shows them (bytes of committed files, "
        "without vendored, documentation or generated files)",
    )
    sub.add_parser("stats", parents=[base], help="Show detailed stats per language")
    sub.add_parser("folders", parents=[base], help="Show LOC grouped by folder")

    files_parser = sub.add_parser(
        "files", parents=[base], help="Show the largest files by LOC"
    )
    files_parser.add_argument(
        "--top",
        type=int,
        default=5,
        help="Number of files to show (default: 5)",
    )

    sub.add_parser("version", help="Display gnost version")
    onboard = sub.add_parser("onboard", help="Onboard a new codebase")
    onboard.add_argument("path", nargs="?", default=".")
    onboard.add_argument(
        "--mermaid",
        action="store_true",
        help="Generate only Mermaid flow diagram (FLOW.mmd)",
    )
    onboard.add_argument(
        "--progress",
        action="store_true",
        help="Always show the progress bar (default: shown in a terminal, not in CI or pipes)",
    )
    onboard.add_argument(
        "--no-progress",
        action="store_true",
        help="Never show the progress bar",
    )
    onboard.add_argument(
        "--inject",
        action="store_true",
        help="Inject onboarding link into README.md",
    )
    onboard.add_argument(
        "--3d",
        dest="three_d",
        action="store_true",
        help="Also write the 3D view of the flow (.gnost/flow-3d.html)",
    )
    onboard.add_argument(
        "--mindmap",
        action="store_true",
        help="Write the project map (.gnost/mindmap.svg); no README is changed",
    )
    onboard.add_argument(
        "--inject-mindmap",
        action="store_true",
        help="Write the project map and put it at the end of README.md (not for a remote repository)",
    )
    onboard.add_argument(
        "--mindmap-format",
        choices=("svg", "gif", "mermaid"),
        default=None,
        help="Project map format: svg (default), gif (turning in 3D, needs "
        '"gnost[media]") or mermaid; on its own it writes the map like --mindmap',
    )
    onboard.add_argument(
        "--layered",
        action="store_true",
        help="Produce Layered mermaid as Entry -> Core -> Leaf",
    )
    onboard.add_argument(
        "--depth",
        type=int,
        default=None,
        help="Limit execution flow depth (e.g. --depth 2)",
    )
    onboard.add_argument(
        "--json",
        nargs="?",
        const="",
        default=None,
        metavar="FILE",
        help="Write the insights JSON to FILE instead of the default "
        "(.gnost/insights.json, which is always written)",
    )
    onboard.add_argument(
        "--no-html",
        action="store_true",
        help="Do not write the flow explorer page (.gnost/flow.html)",
    )
    onboard.add_argument(
        "--pages",
        nargs="?",
        const="",
        default=None,
        metavar="FOLDER",
        help="Also write the flow explorer for GitHub Pages: docs/index.html, or "
        "docs/gnost/index.html when docs/ already has a site (or FOLDER/index.html)",
    )
    onboard.add_argument(
        "--insights-only",
        action="store_true",
        help="Write only the insights JSON; skip ONBOARD.md, the diagrams and the page",
    )
    onboard.add_argument(
        "--max-edges",
        type=int,
        default=None,
        metavar="N",
        help=f"Largest diagram to draw file by file (default: {DEFAULT_MAX_EDGES}); "
        "bigger ones are grouped by folder",
    )
    onboard.add_argument(
        "--collapse",
        nargs="?",
        type=int,
        const=1,
        default=None,
        metavar="LEVEL",
        help="Group diagrams by folder, LEVEL folders deep (default 1: top-level folders)",
    )
    analyze = sub.add_parser("analyze", help="Analyze the codebase")
    analyze.add_argument(
        "path",
        nargs="?",
        default=".",
        help="File or directory to analyze. By default scan the current folder from terminal",
    )
    analyze.add_argument(
        "-a",
        "--analyzer",
        action="append",
        default=[],
        help="Enable only these analyzers (repeatable, by name).",
    )
    analyze.add_argument(
        "--language",
        action="append",
        default=[],
        help="Analyze only these languages (repeatable): python, javascript, typescript, java, go.",
    )
    analyze.add_argument(
        "--parallel",
        action="store_true",
        help="Does Parallel Processing for faster execution",
    )
    analyze.add_argument(
        "-o",
        "--out",
        action="store_true",
        help="Write JSON and HTML report to docs/analysis/gnost_analysis.[json|html]",
    )
    analyze.add_argument(
        "-v",
        "--verbose",
        action="count",
        default=0,
        help="Use for checking error i.e. traceback",
    )
    analyze.add_argument(
        "--quiet",
        action="store_true",
        help="Only show warnings and errors logs, hides info logs.",
    )
    analyze.add_argument(
        "--list-analyzers",
        action="store_true",
        help="List available analyzers and exit.",
    )
    analyze.add_argument(
        "--timeout", type=int, default=None, help="Waiting time in sec, default 900"
    )
    analyze.add_argument(
        "--compact",
        action="store_true",
        help="Write compact JSON output when --out is provided.",
    )
    analyze.add_argument(
        "--no-progress",
        action="store_true",
        help="Hide progress updates while analysis is running.",
    )
    analyze.add_argument(
        "--fail-under",
        type=float,
        default=None,
        metavar="SCORE",
        help="Exit with code 3 when the final score (0 to 10) is below SCORE",
    )
    analyze.add_argument(
        "--baseline",
        nargs="?",
        const="",
        default=None,
        metavar="FILE",
        help="Report only findings that are not in this baseline "
        "(default file: .gnost/baseline.json)",
    )
    analyze.add_argument(
        "--write-baseline",
        nargs="?",
        const="",
        default=None,
        metavar="FILE",
        help="Save today's findings as the baseline (default file: .gnost/baseline.json)",
    )
    analyze.add_argument(
        "--fail-on-new",
        action="store_true",
        help="Exit with code 3 when there are findings that are not in the baseline",
    )
    analyze.add_argument(
        "--sarif",
        nargs="?",
        const="",
        default=None,
        metavar="FILE",
        help="Write the findings as SARIF 2.1.0 (default file: .gnost/analysis/analysis.sarif)",
    )
    analyze.add_argument(
        "--sarif-min-level",
        choices=("note", "warning", "error"),
        default=None,
        help="Put only findings at this level or above in the SARIF file "
        "(note = all, the default; warning = medium and above; error = high and critical)",
    )
    analyze.add_argument(
        "--limit",
        action="append",
        metavar="NAME=VALUE",
        help="Change a limit of the JavaScript, TypeScript, Java and Go rules, e.g. "
        "--limit max_function_lines=100 (repeatable; also [analyze.limits] in .gnost.toml)",
    )
    analyze.add_argument(
        "--badge",
        nargs="?",
        const="",
        default=None,
        metavar="FILE",
        help="Write a README badge with the final score (default file: .gnost/badge.svg)",
    )
    analyze.add_argument(
        "--max-findings",
        type=int,
        default=None,
        help="Finding threshold for individual analyzer, default 1000",
    )

    open_cmd = sub.add_parser(
        "open", help="Open a report or diagram in the browser (report, flow or a file)"
    )
    open_cmd.add_argument(
        "target",
        nargs="?",
        default="report",
        help=(
            "report (default, alias: rpt): the analysis report; "
            "flow: the flow explorer (.gnost/flow.html); "
            "or a .mmd, .md or .html file"
        ),
    )
    open_cmd.add_argument(
        "--path",
        help="Custom report or diagram path (optional)",
    )
    open_cmd.add_argument(
        "--view",
        choices=["auto", "graph", "mermaid"],
        default="auto",
        help="auto and graph: the interactive explorer (default); mermaid: one flat Mermaid picture",
    )
    open_cmd.add_argument(
        "--3d",
        dest="three_d",
        action="store_true",
        help="flow only: the 3D view (.gnost/flow-3d.html), built from insights.json if missing",
    )
    open_cmd.add_argument("-o", "--output", help="Where to save the HTML page")
    open_cmd.add_argument(
        "--no-open", action="store_true", help="Write the HTML page but do not open it"
    )

    changes_cmd = sub.add_parser(
        "changes",
        help="What a change touches: files, blast radius, risk, routes, cycles",
    )
    changes_cmd.add_argument(
        "refs", help="BASE or BASE..HEAD (for example origin/main or v0.5.3..HEAD)"
    )
    changes_cmd.add_argument(
        "path", nargs="?", default=".", help="Project folder or repository address"
    )
    changes_cmd.add_argument(
        "--depth", type=int, default=3, help="How far to follow importers (default 3)"
    )
    changes_cmd.add_argument(
        "--format",
        choices=["text", "markdown", "json"],
        default="text",
        help="What to print (the files in .gnost/changes/ are always written)",
    )
    changes_cmd.add_argument(
        "--findings",
        action="store_true",
        help="Also run the analyzers on the changed Python and Go files (slower)",
    )
    changes_cmd.add_argument(
        "--no-cycles",
        action="store_true",
        help="Skip scanning the base commit (no new-cycle or removed-route comparison)",
    )
    changes_cmd.add_argument(
        "--no-write", action="store_true", help="Do not write .gnost/changes/"
    )
    changes_cmd.add_argument(
        "--fail-on-violations",
        action="store_true",
        help="Exit with code 3 when the change breaks an [architecture] rule",
    )

    for command in (onboard, analyze, changes_cmd):
        command.add_argument(
            "--ref",
            help="For a repository address: the branch or tag to clone (default: its default branch)",
        )

    init_cmd = sub.add_parser(
        "init",
        help="Write a complete .gnost.toml, and optionally add GNOST to your build",
    )
    init_cmd.add_argument("path", nargs="?", default=".", help="Project folder")
    init_cmd.add_argument(
        "--force", action="store_true", help="Overwrite files that already exist"
    )
    init_cmd.add_argument(
        "--print",
        dest="print_only",
        action="store_true",
        help="Print the default settings instead of writing the file",
    )
    init_cmd.add_argument(
        "--dry-run", action="store_true", help="Show what would change, write nothing"
    )
    for integration in InitCommand.available():
        init_cmd.add_argument(
            f"--{integration.flag}",
            action="append_const",
            const=integration.flag,
            dest="integrations",
            help=integration.help,
        )

    show_cmd = sub.add_parser(
        "show", help="Same as `gnost open FILE` (kept as a shorter name)"
    )
    show_cmd.add_argument("file", help="Mermaid (.mmd) or Markdown (.md) file")
    show_cmd.add_argument("-o", "--output", help="Where to save the HTML page")
    show_cmd.add_argument(
        "--view",
        choices=["auto", "graph", "mermaid"],
        default="auto",
        help="auto and graph: the interactive explorer (default); mermaid: one flat Mermaid picture",
    )
    show_cmd.add_argument(
        "--no-open", action="store_true", help="Write the HTML page but do not open it"
    )

    mcp_cmd = sub.add_parser(
        "mcp",
        help="Serve this project's GNOST facts to coding agents (MCP over stdio, read-only)",
    )
    mcp_cmd.add_argument("path", nargs="?", default=".", help="Project folder")

    skill_cmd = sub.add_parser(
        "skill",
        help="Write skills that tell coding agents how to work in this project",
    )
    skill_cmd.add_argument("path", nargs="?", default=".", help="Project folder")
    skill_cmd.add_argument(
        "--kind",
        choices=skill_commands.KINDS,
        default="all",
        help="Which skill to write (default: all)",
    )
    skill_cmd.add_argument(
        "--writer",
        action="append",
        type=skill_commands.canonical_writer,
        choices=["all", *skill_commands.WRITERS],
        help="Where to write it, repeatable (default: claude-skills = .claude/skills and "
        "agents-skills = .agents/skills; all = every target)",
    )
    skill_cmd.add_argument(
        "--language",
        action="append",
        choices=AnalysisLanguages.names(),
        help="Languages to cover, repeatable (default: those found in the project)",
    )
    skill_cmd.add_argument(
        "--dry-run", action="store_true", help="Show what would be written"
    )
    skill_cmd.add_argument(
        "--agent",
        nargs="?",
        const="",
        metavar="NAME",
        help="Reword the skills with your agent (NAME, or the one chosen with `gnost agent use`)",
    )
    skill_cmd.add_argument(
        "--user",
        action="store_true",
        help="Write the style skill to your home folder, for every project (with --kind style)",
    )

    learn_cmd = sub.add_parser(
        "learn",
        help="Learn a repository's coding style (counts only) for the style skill",
    )
    learn_cmd.add_argument(
        "path", nargs="?", default=".", help="Project folder or repository address"
    )
    learn_cmd.add_argument(
        "--as",
        dest="name",
        help="Keep it as a reference profile with this name (default: your own, named by its folder)",
    )
    learn_cmd.add_argument(
        "--blend",
        action="store_true",
        help="Keep it as a repository you follow: its style is merged into your own",
    )
    learn_cmd.add_argument("--ref", help="For an address: the branch or tag to clone")
    learn_cmd.add_argument(
        "--list", action="store_true", help="List what has been learned"
    )
    learn_cmd.add_argument(
        "--forget", metavar="NAME", help="Delete the profiles of this name"
    )
    learn_cmd.add_argument(
        "--patterns",
        metavar="NAME",
        help="Show the agent patterns kept for this profile, numbered",
    )
    learn_cmd.add_argument(
        "--remove",
        type=int,
        metavar="N",
        help="With --patterns: remove the pattern with this number",
    )
    learn_cmd.add_argument(
        "--agent",
        nargs="?",
        const="",
        metavar="NAME",
        help="Also ask your agent for patterns the numbers miss (NAME, or the one chosen with `gnost agent use`)",
    )
    learn_cmd.add_argument(
        "--no-agent",
        action="store_true",
        help="Do not use the agent, even when .gnost.toml has [learn] agent = true",
    )
    learn_cmd.add_argument(
        "--max-files",
        type=int,
        default=10,
        help="With --agent: how many representative files to send (default 10)",
    )
    learn_cmd.add_argument(
        "--dry-run",
        action="store_true",
        help="With --agent: list the files that would be sent, and send and save nothing",
    )

    agent_cmd = sub.add_parser(
        "agent",
        help="Choose the agent CLI GNOST may call (list, use NAME, off)",
    )
    agent_cmd.add_argument("action", choices=["list", "use", "off"])
    agent_cmd.add_argument("name", nargs="?", help="Agent name, for `use`")
    agent_cmd.add_argument(
        "--yes", action="store_true", help="Agree without asking (scripts)"
    )

    args = parser.parse_args()
    return _run_remote_or_local(args)


def _run_remote_or_local(args: argparse.Namespace) -> int:
    """Run the command; if the path is a repository address, clone it first (and clean up)."""
    try:
        target = RemoteTarget.from_args(args)
        if target is None:
            return _dispatch(args)
        with target.open() as folder:
            args.path = folder
            args.output_root = (
                os.getcwd()
            )  # results go to the current folder, not the clone
            args.remote = True
            args.source = target.url.text
            args.repo_slug = target.url.slug  # results go to .gnost/<repo-name>/
            return _dispatch(args)
    except (RemoteError, CoreMissingError) as exc:
        print(f"gnost: {exc}", file=sys.stderr)
        return ExitCode.USAGE


def _dispatch(args: argparse.Namespace) -> int:
    """Run one parsed command."""
    output_root = getattr(args, "output_root", None)
    remote = getattr(args, "remote", False)
    repo_slug = getattr(args, "repo_slug", None)
    if args.cmd == "init":
        from gnost.cli.commands.init import run as init_run

        return init_run(
            args.path,
            selected=args.integrations or [],
            force=args.force,
            print_only=args.print_only,
            dry_run=args.dry_run,
        )

    if args.cmd == "changes":
        from gnost.cli.commands.changes import run as changes_run

        return changes_run(
            args.path,
            args.refs,
            depth=args.depth,
            output_format=args.format,
            findings=args.findings,
            compare_base=not args.no_cycles,
            write=not args.no_write,
            output_root=output_root,
            remote=remote,
            output_subdir=repo_slug,
            fail_on_violations=args.fail_on_violations,
        )

    if args.cmd == "skill":
        if remote:
            print("gnost: skill writes into a local project folder", file=sys.stderr)
            return ExitCode.USAGE
        return skill_commands.run(
            args.path,
            args.kind,
            args.writer or (),
            args.language or (),
            args.dry_run,
            args.user,
            args.agent,
        )

    if args.cmd == "agent":
        from gnost.cli.commands.agent import run as agent_run

        return agent_run(args.action, args.name, args.yes)

    if args.cmd == "learn":
        from gnost.cli.commands.learn import LearnOptions
        from gnost.cli.commands.learn import run as learn_run

        if args.remove is not None and args.patterns is None:
            print("gnost: --remove needs --patterns NAME", file=sys.stderr)
            return ExitCode.USAGE

        if args.no_agent and args.agent is not None:
            print(
                "gnost: --no-agent and --agent cannot be used together", file=sys.stderr
            )
            return ExitCode.USAGE

        return learn_run(
            args.path,
            LearnOptions(
                name=args.name,
                list_only=args.list,
                forget=args.forget,
                patterns=args.patterns,
                remove=args.remove,
                remote=remote,
                source=getattr(args, "source", None),
                slug=repo_slug,
                agent=args.agent,
                max_files=args.max_files,
                dry_run=args.dry_run,
                no_agent=args.no_agent,
                blend=args.blend,
            ),
        )

    if args.cmd == "mcp":
        from gnost.cli.commands.mcp import run as mcp_run

        return mcp_run(args.path)

    if args.cmd == "show":
        from gnost.cli.commands.show import run as show_run

        return show_run(args.file, args.output, not args.no_open, args.view)

    if args.cmd == "version":
        print(f"gnost {__version__}")
        _update_notice()
        return 0

    if args.cmd in ("onboard", "analyze"):
        try:
            # A remote repository's own .gnost.toml is never read (output_dir could point anywhere).
            config = load_config(output_root if remote else args.path)
        except ConfigError as exc:
            print(f"gnost: {exc}", file=sys.stderr)
            return 2
        report_warnings(config)
        # one folder per remote repository, so several runs do not overwrite each other
        output_dir = (
            os.path.join(config.output_dir, repo_slug)
            if repo_slug
            else config.output_dir
        )

    if args.cmd == "onboard":
        flag = getattr(args, "pages", None)
        pages = PagesRequest.resolve(flag, config.get("onboard", "pages"))
        skips_page = any(
            getattr(args, name, False)
            for name in ("no_html", "insights_only", "mermaid")
        )
        if pages and (remote or skips_page):
            if flag is not None:
                reason = (
                    "--pages publishes a page in your own repository, not a remote one"
                    if remote
                    else "--pages needs the explorer page; drop --no-html, --insights-only or --mermaid"
                )
                print(f"gnost: {reason}", file=sys.stderr)
                return 2
            pages = None  # set in .gnost.toml, but this run writes no page
        try:
            onboard_run(
                args.path,
                diagram_only=getattr(args, "mermaid", False),
                progress=ProgressPolicy().enabled(
                    force=getattr(args, "progress", False),
                    disabled=getattr(args, "no_progress", False),
                ),
                inject=getattr(args, "inject", False),
                depth=config.pick(
                    "onboard", "depth", getattr(args, "depth", None), None
                ),
                layered=getattr(args, "layered", False),
                json_out=getattr(args, "json", None),
                insights_only=getattr(args, "insights_only", False),
                max_edges=config.pick(
                    "onboard",
                    "max_edges",
                    getattr(args, "max_edges", None),
                    DEFAULT_MAX_EDGES,
                ),
                collapse=config.pick(
                    "onboard", "collapse", getattr(args, "collapse", None), None
                ),
                exclude=config.exclude,
                caution=config.caution_settings(),
                output_dir=output_dir,
                html=not getattr(args, "no_html", False),
                history=(
                    dataclasses.replace(config.history_settings(), allow_shallow=True)
                    if remote
                    else config.history_settings()
                ),
                risk=config.risk_settings(),
                output_root=output_root,
                source=args.source if remote else None,
                footer=config.footer,
                architecture=config.architecture_settings(),
                pages=pages,
                three_d=getattr(args, "three_d", False),
                mindmap=_mindmap_format(args),
                inject_mindmap=getattr(args, "inject_mindmap", False),
            )
        except PagesError as exc:
            print(f"gnost: {exc}", file=sys.stderr)
            return 2
        return 0

    if args.cmd == "analyze":
        analysis.initialize_analyzers()
        analyzer_registry = analysis.get_analyzer_registry()
        if args.list_analyzers:
            for name in analyzer_registry.list_analyzer_names():
                print(name)
            return 0

        target_path = os.path.abspath(args.path)
        if not os.path.exists(target_path):
            logger.error(f"Error: path not found: {target_path}")
            return ExitCode.USAGE

        ci_options = CiOptions.from_args(
            args, config, _layout(target_path, output_dir, output_root)
        )
        if ci_options.problem():
            logger.error(f"Error: {ci_options.problem()}")
            return ExitCode.USAGE

        if not args.verbose:
            logging.getLogger("asyncio").setLevel(logging.CRITICAL)

        wanted = args.language or config.get("analyze", "languages", [])
        unknown = [n for n in wanted if n.lower() not in AnalysisLanguages.names()]
        if unknown:
            logger.error(
                f"Error: unknown language {', '.join(unknown)}; "
                f"choose from {', '.join(AnalysisLanguages.names())}"
            )
            return ExitCode.USAGE
        try:
            rule_limits = {
                **config.rule_limits(),
                **RuleSettings.parse_overrides(args.limit or []),
            }
        except LimitError as exc:
            logger.error(f"Error: {exc}")
            return ExitCode.USAGE
        collect_options: Dict[str, Any] = {}
        if config.exclude:
            collect_options["exclude"] = config.exclude
        if wanted:
            collect_options["languages"] = AnalysisLanguages(wanted)
        reader_files, count = analysis.collect_code_files(
            target_path, **collect_options
        )
        if args.quiet:
            cprint(f"Total Files for Analysis : {count}", "green")
            analysis.set_quiet_logging()
        logger.info(f"Total Files for Analysis : {count}")

        if not reader_files:
            logger.warning(
                "⚠️ No supported source files found after filtering "
                f"({', '.join(AnalysisLanguages.names())})."
            )
            return ExitCode.OK

        enabled_analyzers: Set[str] = set(
            args.analyzer or config.get("analyze", "analyzers", [])
        )
        cfg = AnalysisConfiguration(
            target_path=target_path,
            enabled_analyzers=enabled_analyzers,
            severity_threshold=SeverityLevel.INFO,
            rule_limits=rule_limits,
            parallel_execution=bool(
                args.parallel or config.get("analyze", "parallel", False)
            ),
            include_low_confidence=False,
            timeout_seconds=int(
                config.pick("analyze", "timeout", args.timeout, ANALYZE_TIMEOUT)
            ),
            max_findings_per_analyzer=int(
                config.pick(
                    "analyze", "max_findings", args.max_findings, ANALYZE_MAX_FINDINGS
                )
            ),
            files=reader_files,
        )

        try:
            if args.quiet and args.no_progress:
                cprint("Running", "green")

            report = asyncio.run(
                analysis.run_async(cfg, show_progress=not args.no_progress)
            )
        except (KeyboardInterrupt, asyncio.CancelledError):
            logger.info("Interrupted.")
            return ExitCode.INTERRUPTED
        except Exception as e:
            logger.error(f"Error during analysis: {e}")
            if args.verbose:
                traceback.print_exc()
            return ExitCode.ERROR

        if isinstance(report.summary, dict):
            report.summary["analyzed_lines"] = ScoreCard.count_lines(reader_files)
        try:
            outcome = CiRun(
                ci_options, _resolve_repo_root(target_path), reader_files
            ).process(report)
        except BaselineError as exc:
            logger.error(f"Error: {exc}")
            return ExitCode.USAGE

        payload = _to_dict_payload(outcome.report)
        if isinstance(payload.get("summary"), dict):
            payload["summary"]["final_score"] = outcome.card.final_score
            payload["summary"]["score"] = outcome.card.to_dict()
        if outcome.baseline_summary():
            payload["baseline"] = outcome.baseline_summary()
        html_output = _analysis_html_output_path(target_path, output_dir, output_root)
        if args.out:
            try:
                _layout(target_path, output_dir, output_root).prepare()
                output_file = _analysis_output_path(
                    target_path, output_dir, output_root
                )
                analysis.write_json_file(output_file, payload, compact=args.compact)
                logger.info(f"✅ Findings saved to {output_file}")
                if args.quiet:
                    cprint(f"✅ Findings saved to {output_file}", "green")
                html_output = _analysis_html_output_path(
                    target_path, output_dir, output_root
                )
                render_analysis_html(payload, html_output)
                logger.info(f"✅ Interactive HTML report saved to {html_output}")
                if args.quiet:
                    cprint(
                        f"✅ Interactive HTML report saved to {html_output}", "green"
                    )
            except Exception as e:
                logger.error(
                    f"❌ Failed to write output file '{_analysis_output_path(target_path, output_dir, output_root)}': {e}, use verbose to check"
                )
                if args.verbose:
                    traceback.print_exc()
                return ExitCode.ERROR

        _print_analysis_scores(outcome.card)
        badge = _badge_path(
            getattr(args, "badge", None),
            config.get("analyze", "badge"),
            _layout(target_path, output_dir, output_root),
        )
        if badge:
            ScoreBadge(outcome.card.final_score).write(badge)
            line = ScoreBadge.markdown(badge, _resolve_repo_root(target_path))
            message = f"Badge written to {badge}; in the README: {line}"
            if args.quiet:
                cprint(message, "green")
            else:
                logger.info(message)
        for note in outcome.notes:
            if args.quiet:
                cprint(note, "green")
            else:
                logger.info(note)
        if args.out:
            open_cmd = _analysis_open_command(html_output)
            console = Console()
            console.print("[blue]To open the findings report in browser:[/blue]")
            if (
                repo_slug
            ):  # plain `open report` does not look in the repository's subfolder
                console.print(f"  Run: [cyan]gnost open {html_output}[/cyan]")
            else:
                console.print(
                    "  Either run: [cyan]gnost open report[/cyan] (or [cyan]gnost open rpt[/cyan])"
                )
                console.print(f"  or run: [cyan]{open_cmd}[/cyan]")
        if not args.out:
            msg = "To see the findings, use the -o/--out argument."
            if args.quiet:
                cprint(msg, "yellow")
            else:
                logger.info(msg)
        if not outcome.gate.passed:
            for message in outcome.gate.messages:
                logger.error(f"Quality gate failed: {message}")
            return ExitCode.GATE_FAILED
        return ExitCode.OK

    if args.cmd == "open":
        return _open(args)

    if args.cmd == "summary" and getattr(args, "git", False):
        return _summary_git(args)

    include = args.include.split(",") if args.include else []
    exclude = args.exclude.split(",") if args.exclude else []

    data = scan(args.path, include, exclude, progress=args.progress)

    if args.cmd == "stats":
        stats.render(data)
    elif args.cmd == "folders":
        folders.render(data)
    elif args.cmd == "files":
        files.render(data, args.top)
    else:
        loc_summary.render(data)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
