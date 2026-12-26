"""Which repository a folder is: the address and the id its profile is saved under."""

from __future__ import annotations

from pathlib import Path

from gnost.learn.model import repo_id
from gnost.vcs.git import GitError, GitRunner


def repository_address(root: Path) -> str:
    """The repository's `origin` address, or its path when it has none."""
    try:
        return GitRunner().run(
            ["config", "--get", "remote.origin.url"], str(root)
        ).strip() or str(root)
    except GitError:
        return str(root)


def project_id(root: Path) -> str:
    """The id of the profile that `gnost learn` keeps for this folder's repository."""
    return repo_id(repository_address(root))
