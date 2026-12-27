"""Where profiles live: one JSON file per repository in `~/.gnost/.learn/profiles/`.

Learning a repository again replaces its file, so a repository is never counted twice.
`GNOST_LEARN_DIR` moves the folder (tests, or a shared machine).
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path

from gnost.learn.model import ProfileError, StyleProfile

HOME_ENV = "GNOST_LEARN_DIR"


def learn_home() -> Path:
    """The folder that holds everything `gnost learn` keeps."""
    given = os.environ.get(HOME_ENV)
    return Path(given) if given else Path.home() / ".gnost" / ".learn"


@dataclass(frozen=True)
class LoadedProfiles:
    """The readable profiles, and a note for each file that was not."""

    profiles: tuple[StyleProfile, ...]
    problems: tuple[str, ...]


class ProfileStore:
    """Saves, lists and forgets profiles."""

    def __init__(self, home: Path | None = None) -> None:
        self.folder = (home or learn_home()) / "profiles"

    def save(self, profile: StyleProfile) -> Path:
        """Write the profile, replacing the one of the same repository."""
        self.folder.mkdir(parents=True, exist_ok=True)
        path = self.folder / f"{profile.repo_id}.json"
        temp = path.with_suffix(".tmp")
        temp.write_text(
            json.dumps(profile.to_dict(), indent=2) + "\n", encoding="utf-8"
        )
        os.replace(temp, path)
        return path

    def load(self) -> LoadedProfiles:
        """Every profile, ordered by name; damaged files are reported, not trusted."""
        profiles: list[StyleProfile] = []
        problems: list[str] = []
        for path in sorted(self.folder.glob("*.json")):
            try:
                profiles.append(
                    StyleProfile.from_dict(json.loads(path.read_text("utf-8")))
                )
            except (OSError, ValueError, ProfileError) as exc:
                problems.append(f"{path.name}: {exc}")
        profiles.sort(key=lambda p: (p.name, p.repo_id))
        return LoadedProfiles(tuple(profiles), tuple(problems))

    def forget(self, name: str) -> int:
        """Delete the profiles with this name; returns how many were removed."""
        removed = 0
        for profile in self.load().profiles:
            if profile.name == name:
                (self.folder / f"{profile.repo_id}.json").unlink(missing_ok=True)
                removed += 1
        return removed
