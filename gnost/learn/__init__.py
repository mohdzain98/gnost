"""Learning a developer's style: profiles of repositories, merged and turned into rules.

`StyleProfile` is what is kept (counts only), `ProfileStore` keeps it in `~/.gnost/.learn/`,
`merge_profiles` weights it by GNOST score and `derive_rules` keeps only clear conventions.
"""

from gnost.learn.collect import (
    es_files,
    read_counts,
    read_parts,
    read_score,
)
from gnost.learn.identity import project_id, repository_address
from gnost.learn.merge import MergedStyle, merge_profiles, weight
from gnost.learn.model import (
    AgentPattern,
    Evidence,
    ProfileError,
    StyleProfile,
    repo_id,
)
from gnost.learn.patterns import (
    Dropped,
    PatternFinder,
    PatternResult,
    PatternRequest,
    SentFile,
    build_request,
    closest_to_typical,
    read_sent_file,
    validate_patterns,
)
from gnost.learn.rules import (
    MIN_CASES,
    MIN_CASES_LIBRARY,
    MIN_SHARE,
    StyleRule,
    StyleRules,
    derive_rules,
)
from gnost.learn.store import LoadedProfiles, ProfileStore, learn_home
from gnost.learn.style import learned_rules
from gnost.learn.tooling import read_tooling

__all__ = [
    "MIN_CASES",
    "MIN_CASES_LIBRARY",
    "MIN_SHARE",
    "AgentPattern",
    "Evidence",
    "Dropped",
    "PatternFinder",
    "PatternResult",
    "PatternRequest",
    "SentFile",
    "build_request",
    "closest_to_typical",
    "project_id",
    "es_files",
    "read_parts",
    "read_sent_file",
    "validate_patterns",
    "LoadedProfiles",
    "MergedStyle",
    "ProfileError",
    "ProfileStore",
    "StyleProfile",
    "repository_address",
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
