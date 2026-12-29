"""Install GNOST and the development tools, asking before it installs Rust.

Used by `make install`. GNOST reads files only with its Rust core, so Rust is required: the
script offers to install it, and stops with a message when it is not there.
"""

from __future__ import annotations

import os
import platform
import shutil
import subprocess
import sys
import sysconfig
import tempfile
import urllib.request
from pathlib import Path
from typing import Callable, Mapping, Sequence

ROOT = Path(__file__).resolve().parents[2]
RUSTUP_SH = "https://sh.rustup.rs"
RUSTUP_EXE = "https://win.rustup.rs/{arch}"  # x86_64 or aarch64
PTH_NAME = "gnost-dev.pth"  # the link an older install left
Runner = Callable[[Sequence[str]], int]


def cargo_path(env: Mapping[str, str], home: Path) -> str | None:
    """The cargo executable: on PATH, or in the folder rustup installs it to."""
    found = shutil.which("cargo", path=env.get("PATH"))
    if found:
        return found
    name = "cargo.exe" if os.name == "nt" else "cargo"
    candidate = Path(env.get("CARGO_HOME") or home / ".cargo") / "bin" / name
    return str(candidate) if candidate.exists() else None


def _windows_arch(machine: str) -> str:
    """The rustup download name for this CPU."""
    return "aarch64" if machine.lower() in ("arm64", "aarch64") else "x86_64"


def rustup_command(system: str, machine: str) -> list[str] | None:
    """The command that installs Rust here (shown to the user first), or None if unsupported."""
    if system in ("Darwin", "Linux"):
        return [
            "sh",
            "-c",
            f"curl --proto '=https' --tlsv1.2 -sSf {RUSTUP_SH} | sh -s -- -y",
        ]
    if system == "Windows":
        arch = "aarch64" if machine.lower() in ("arm64", "aarch64") else "x86_64"
        return [
            "rustup-init.exe",
            "-y",
            f"(downloaded from {RUSTUP_EXE.format(arch=arch)})",
        ]
    return None


def _version(cargo: str) -> str:
    """What `cargo --version` prints, or just `cargo` when it cannot be run."""
    try:
        done = subprocess.run([cargo, "--version"], capture_output=True, text=True)
    except OSError:
        return "cargo"
    return done.stdout.strip() or "cargo"


def ask(question: str, answer: str | None) -> bool:
    """Yes only for y or yes. `answer` (from GNOST_SETUP_RUST) skips the question; no terminal means no."""
    if answer is None:
        if not sys.stdin.isatty():
            return False
        answer = input(f"{question} [y/N] ")
    return answer.strip().lower() in ("y", "yes")


def install_rust(system: str, machine: str, run: Runner) -> bool:
    """Run the installer for this system; True when it exited with success."""
    command = rustup_command(system, machine)
    if command is None:
        print(
            f"No automatic Rust install for {system}: see https://rustup.rs",
            file=sys.stderr,
        )
        return False
    if system == "Windows":
        with tempfile.TemporaryDirectory() as folder:
            exe = Path(folder) / "rustup-init.exe"
            url = RUSTUP_EXE.format(
                arch="aarch64" if "aarch64" in command[2] else "x86_64"
            )
            urllib.request.urlretrieve(url, exe)  # noqa: S310 (fixed https URL)
            return run([str(exe), "-y"]) == 0
    return run(command) == 0


def unlink_source_tree() -> None:
    """Remove the link an older `make install` made when Rust was missing."""
    (Path(sysconfig.get_paths()["purelib"]) / PTH_NAME).unlink(missing_ok=True)


def main(
    env: Mapping[str, str] | None = None,
    home: Path | None = None,
    run: Runner | None = None,
    system: str | None = None,
) -> int:
    """Install with the core when Rust is there or the user lets us install it; 1 when it is missing."""
    env = dict(os.environ if env is None else env)
    home = home or Path.home()
    system = system or platform.system()
    run = run or (lambda cmd: subprocess.call(list(cmd), cwd=ROOT, env=env))
    pip = [sys.executable, "-m", "pip", "install"]
    run([*pip, "--upgrade", "pip"])

    cargo = cargo_path(env, home)
    if cargo:
        print(f"Rust found: {_version(cargo)}")
    else:
        print("Rust was not found. GNOST needs it to build its core.")
        command = rustup_command(system, platform.machine())
        if command is not None:
            print(f"Installing it runs: {' '.join(command)}")
        if ask("Install Rust now?", env.get("GNOST_SETUP_RUST")) and install_rust(
            system, platform.machine(), run
        ):
            cargo = cargo_path(env, home)
            if cargo:
                env["PATH"] = f"{Path(cargo).parent}{os.pathsep}{env.get('PATH', '')}"
    if not cargo:
        print(
            "GNOST needs Rust to build its core: install it from https://rustup.rs and run `make install` again.",
            file=sys.stderr,
        )
        return 1
    unlink_source_tree()
    return run([*pip, "-r", str(ROOT / "requirements-dev.txt")])


if __name__ == "__main__":
    sys.exit(main())
