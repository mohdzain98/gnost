"""Learning a developer's style: profiles of repositories, merged and turned into rules.

`StyleProfile` is what is kept (counts only), `ProfileStore` keeps it in `~/.gnost/.learn/`,
`merge_profiles` weights it by GNOST score and `derive_rules` keeps only clear conventions.
"""

from gnost.learn.model import ProfileError, StyleProfile, repo_id
from gnost.learn.store import LoadedProfiles, ProfileStore, learn_home

__all__ = [
    "LoadedProfiles",
    "ProfileError",
    "ProfileStore",
    "StyleProfile",
    "learn_home",
    "repo_id",
]
