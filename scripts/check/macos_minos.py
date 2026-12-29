"""Fails the build when a macOS wheel or binary needs a newer macOS than the one we support.

Reads the minimum macOS of every Mach-O file (with vtool) in the given wheels, folders and files,
and the version in each wheel's file name. Run: python scripts/check/macos_minos.py 11.0 dist dist-binary/bundle
A build on a newer runner keeps working on older macOS only if this passes.
"""

from __future__ import annotations

import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Callable, Iterator, List, Optional, Tuple

Version = Tuple[int, ...]
MACHO_MAGIC = {
    bytes.fromhex(h)
    for h in ("feedfacf", "cffaedfe", "cafebabe", "bebafeca", "feedface", "cefaedfe")
}
MINOS = re.compile(r"^\s*minos\s+(\d+(?:\.\d+)*)", re.MULTILINE)
VERSION_MIN = re.compile(
    r"LC_VERSION_MIN_MACOSX.*?^\s*version\s+(\d+(?:\.\d+)*)", re.MULTILINE | re.DOTALL
)
WHEEL_TAG = re.compile(r"-macosx_(\d+)_(\d+)_[a-z0-9_]+\.whl$")


def parse_version(text: str) -> Version:
    """Turn '11.0' into (11, 0)."""
    return tuple(int(part) for part in text.split("."))


def parse_build(output: str) -> Optional[Version]:
    """Return the highest minimum macOS in vtool output (one entry per architecture), or None."""
    found = MINOS.findall(output) or VERSION_MIN.findall(output)
    return max((parse_version(v) for v in found), default=None)


def read_vtool(path: Path) -> str:
    """Run `vtool -show-build` on one file."""
    result = subprocess.run(
        ["vtool", "-show-build", str(path)], capture_output=True, text=True
    )
    return result.stdout


def is_macho(path: Path) -> bool:
    """Tell whether the file starts with a Mach-O or universal-binary magic number."""
    try:
        with path.open("rb") as handle:
            return handle.read(4) in MACHO_MAGIC
    except OSError:
        return False


def files_under(root: Path) -> Iterator[Path]:
    """Yield every regular file below root (or root itself when it is a file)."""
    if root.is_file():
        yield root
    else:
        yield from sorted(
            p for p in root.rglob("*") if p.is_file() and not p.is_symlink()
        )


def check_tree(root: Path, limit: Version, reader: Callable[[Path], str]) -> List[str]:
    """List the Mach-O files below root that need more than the limit."""
    problems = []
    for path in files_under(root):
        if path.suffix == ".whl" or not is_macho(path):
            continue
        needed = parse_build(reader(path))
        if needed is not None and needed > limit:
            problems.append(f"{path}: needs macOS {'.'.join(map(str, needed))}")
    return problems


def check_wheel(
    wheel: Path, limit: Version, reader: Callable[[Path], str]
) -> List[str]:
    """Check the macOS version in a wheel's name and in the files inside it."""
    problems = []
    tag = WHEEL_TAG.search(wheel.name)
    if tag and (int(tag.group(1)), int(tag.group(2))) > limit:
        problems.append(
            f"{wheel.name}: the file name says macOS {tag.group(1)}.{tag.group(2)}"
        )
    with tempfile.TemporaryDirectory() as folder:
        with zipfile.ZipFile(wheel) as archive:
            archive.extractall(folder)
        problems += check_tree(Path(folder), limit, reader)
    return problems


def check(
    targets: List[Path], limit: Version, reader: Optional[Callable[[Path], str]] = None
) -> List[str]:
    """Check every wheel, folder and file in targets; return the problems found."""
    reader = reader or read_vtool
    problems: List[str] = []
    for target in targets:
        if target.is_dir():
            wheels = sorted(target.glob("*.whl"))
            for wheel in wheels:
                problems += check_wheel(wheel, limit, reader)
        if target.suffix == ".whl":
            problems += check_wheel(target, limit, reader)
        else:
            problems += check_tree(target, limit, reader)
    return problems


def main(argv: List[str]) -> int:
    """Check the paths in argv[2:] against the minimum macOS in argv[1]."""
    if len(argv) < 3:
        print(__doc__)
        return 2
    limit = parse_version(argv[1])
    targets = [Path(a) for a in argv[2:]]
    missing = [t for t in targets if not t.exists()]
    if missing:
        print("not found: " + ", ".join(str(t) for t in missing))
        return 2
    problems = check(targets, limit)
    for line in problems:
        print(line)
    print(f"macOS {argv[1]}: {'FAILED' if problems else 'ok'}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
