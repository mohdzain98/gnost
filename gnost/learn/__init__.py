"""Learning a developer's style: profiles of repositories, merged and turned into rules.

`StyleProfile` is what is kept (counts only), `ProfileStore` keeps it in `~/.gnost/.learn/`,
`merge_profiles` weights it by GNOST score and `derive_rules` keeps only clear conventions.
"""

from gnost.learn.collect import read_counts, read_score
from gnost.learn.merge import MergedStyle, merge_profiles, weight
from gnost.learn.model import ProfileError, StyleProfile, repo_id
from gnost.learn.rules import StyleRule, StyleRules, derive_rules
from gnost.learn.store import LoadedProfiles, ProfileStore, learn_home
from gnost.learn.style import learned_rules
from gnost.learn.tooling import read_tooling

__all__ = [
    "LoadedProfiles",
    "MergedStyle",
    "ProfileError",
    "ProfileStore",
    "StyleProfile",
    "StyleRule",
    "StyleRules",
    "derive_rules",
    "learn_home",
    "learned_rules",
    "merge_profiles",
    "read_counts",
    "read_score",
    "read_tooling",
    "repo_id",
    "weight",
]
