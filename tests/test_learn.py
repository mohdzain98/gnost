"""`gnost.learn`: profiles and their store, the score-weighted merge, rules and tooling."""

from __future__ import annotations

import json
from pathlib import Path

import jsonschema
import pytest

from gnost.facts import PythonFactsExtractor, StyleCounts
from gnost.learn import (
    MergedStyle,
    ProfileError,
    ProfileStore,
    StyleProfile,
    derive_rules,
    learn_home,
    merge_profiles,
    read_tooling,
    repo_id,
    weight,
)

SCHEMA = json.loads(Path("gnost/schemas/style-profile.schema.json").read_text())


def profile(
    name: str = "me",
    groups: dict[str, dict[str, int]] | None = None,
    score: float | None = 10.0,
    source: str = "https://github.com/a/b",
    role: str = "me",
    tooling: dict[str, str] | None = None,
) -> StyleProfile:
    return StyleProfile(
        name=name,
        role=role,
        repo_id=repo_id(source),
        files=5,
        score=score,
        counts=StyleCounts(groups or {"naming.function": {"snake": 30}}),
        tooling=tooling or {},
        learned="2026-12-26",
    )


def merged(groups: dict[str, dict[str, int]], **kwargs: dict[str, str]) -> MergedStyle:
    return merge_profiles([profile(groups=groups, **kwargs)])


class TestStyleProfile:
    def test_it_round_trips_and_matches_the_schema(self) -> None:
        original = profile(tooling={"line_length": "88"})
        data = original.to_dict()
        jsonschema.validate(data, SCHEMA)
        assert StyleProfile.from_dict(json.loads(json.dumps(data))) == original

    def test_an_unscored_profile_is_valid(self) -> None:
        data = profile(score=None).to_dict()
        jsonschema.validate(data, SCHEMA)
        assert StyleProfile.from_dict(data).score is None

    @pytest.mark.parametrize(
        "change, message",
        [
            ({"schema_version": 2}, "schema_version"),
            ({"role": "friend"}, "role"),
            ({"name": ""}, "name"),
            ({"score": "high"}, "score"),
            ({"files": -1}, "files"),
            ({"tooling": {"a": 1}}, "tooling"),
            ({"counts": []}, "counts"),
            ({"counts": {"g": {"x": -1}}}, "counts.g.x"),
            ({"counts": {"g": {"x": True}}}, "counts.g.x"),
        ],
    )
    def test_a_damaged_profile_is_refused_with_a_reason(
        self, change: dict[str, object], message: str
    ) -> None:
        data = {**profile().to_dict(), **change}
        with pytest.raises(ProfileError, match=message):
            StyleProfile.from_dict(data)

    def test_something_that_is_not_an_object_is_refused(self) -> None:
        with pytest.raises(ProfileError, match="JSON object"):
            StyleProfile.from_dict([1, 2])

    def test_a_learned_file_keeps_counts_and_no_source_text(self) -> None:
        source = "def secret_name(token: str) -> None:\n    '''Hidden docstring.'''\n"
        counts = PythonFactsExtractor(style=True).extract("a.py", source).style
        assert counts is not None
        text = json.dumps(profile(groups=counts.to_dict()).to_dict())
        assert (
            "secret_name" not in text and "Hidden" not in text and "token" not in text
        )


class TestRepoId:
    def test_the_same_repository_gets_the_same_id(self) -> None:
        assert repo_id("https://github.com/A/B.git/") == repo_id(
            "https://github.com/a/b"
        )

    def test_different_repositories_get_different_ids(self) -> None:
        assert repo_id("https://github.com/a/b") != repo_id("https://github.com/a/c")

    def test_the_id_is_short_and_safe_for_a_file_name(self) -> None:
        assert len(repo_id("/home/me/project")) == 12 and repo_id("/x").isalnum()


class TestProfileStore:
    def test_saves_and_loads_a_profile(self, tmp_path: Path) -> None:
        store = ProfileStore(tmp_path)
        store.save(profile())
        loaded = store.load()
        assert loaded.profiles == (profile(),) and loaded.problems == ()

    def test_a_repository_learned_twice_keeps_one_profile(self, tmp_path: Path) -> None:
        store = ProfileStore(tmp_path)
        store.save(profile(groups={"naming.function": {"snake": 5}}))
        store.save(profile(groups={"naming.function": {"snake": 9}}))
        (only,) = store.load().profiles
        assert only.counts.groups["naming.function"]["snake"] == 9

    def test_profiles_are_listed_by_name(self, tmp_path: Path) -> None:
        store = ProfileStore(tmp_path)
        store.save(profile("zed", source="https://x/z"))
        store.save(profile("amy", source="https://x/a"))
        assert [p.name for p in store.load().profiles] == ["amy", "zed"]

    def test_forget_removes_by_name(self, tmp_path: Path) -> None:
        store = ProfileStore(tmp_path)
        store.save(profile("keep", source="https://x/k"))
        store.save(profile("drop", source="https://x/d"))
        assert store.forget("drop") == 1 and store.forget("drop") == 0
        assert [p.name for p in store.load().profiles] == ["keep"]

    def test_a_damaged_file_is_reported_and_the_rest_still_load(
        self, tmp_path: Path
    ) -> None:
        store = ProfileStore(tmp_path)
        store.save(profile())
        (store.folder / "broken.json").write_text("{not json", encoding="utf-8")
        (store.folder / "wrong.json").write_text(
            '{"schema_version": 1}', encoding="utf-8"
        )
        loaded = store.load()
        assert len(loaded.profiles) == 1 and len(loaded.problems) == 2
        assert loaded.problems[0].startswith("broken.json")

    def test_an_empty_store_loads_nothing(self, tmp_path: Path) -> None:
        assert ProfileStore(tmp_path / "none").load().profiles == ()

    def test_saving_leaves_no_temporary_file(self, tmp_path: Path) -> None:
        store = ProfileStore(tmp_path)
        store.save(profile())
        assert [p.suffix for p in store.folder.iterdir()] == [".json"]

    def test_the_home_is_in_gnost_learn_unless_moved(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        monkeypatch.delenv("GNOST_LEARN_DIR", raising=False)
        assert learn_home() == Path.home() / ".gnost" / ".learn"
        monkeypatch.setenv("GNOST_LEARN_DIR", str(tmp_path))
        assert learn_home() == tmp_path


class TestMerge:
    def test_the_weight_follows_the_score(self) -> None:
        assert weight(profile(score=10)) == 1.0 and weight(profile(score=5)) == 0.5
        assert weight(profile(score=0)) == 0.1 and weight(profile(score=None)) == 0.5

    def test_counts_add_up_weighted_and_cases_stay_raw(self) -> None:
        good = profile("a", {"g": {"x": 10}}, score=10, source="https://x/a")
        weak = profile("b", {"g": {"x": 10, "y": 10}}, score=5, source="https://x/b")
        result = merge_profiles([good, weak])
        assert result.options["g"] == {"x": 15.0, "y": 5.0}
        assert result.cases["g"] == 30 and result.profiles == 2

    def test_tooling_is_kept_only_where_profiles_agree(self) -> None:
        a = profile(
            "a",
            tooling={"line_length": "88", "formatter": "black"},
            source="https://x/a",
        )
        b = profile("b", tooling={"line_length": "100"}, source="https://x/b")
        assert merge_profiles([a, b]).tooling == {"formatter": "black"}

    def test_merging_nothing_gives_nothing(self) -> None:
        empty = merge_profiles([])
        assert empty.options == {} and empty.profiles == 0


class TestDeriveRules:
    def texts(self, groups: dict[str, dict[str, int]]) -> list[str]:
        return [r.text for r in derive_rules(merged(groups)).rules]

    def test_a_dominant_choice_with_enough_cases_becomes_a_rule(self) -> None:
        (rule,) = derive_rules(
            merged({"naming.function": {"snake": 99, "camel": 1}})
        ).rules
        assert rule.text == "Name functions and methods in snake_case."
        assert rule.share == pytest.approx(0.99) and rule.cases == 100

    def test_exactly_eighty_percent_counts_and_just_under_does_not(self) -> None:
        assert self.texts({"naming.function": {"snake": 80, "camel": 20}})
        assert not self.texts({"naming.function": {"snake": 79, "camel": 21}})

    def test_twenty_cases_are_enough_and_nineteen_are_not(self) -> None:
        assert self.texts({"naming.function": {"snake": 20}})
        assert not self.texts({"naming.function": {"snake": 19}})

    def test_an_unclear_group_is_counted_as_left_out(self) -> None:
        found = derive_rules(merged({"naming.function": {"snake": 50, "camel": 50}}))
        assert found.rules == () and found.left_out == 1

    def test_a_group_without_enough_cases_is_not_left_out_either(self) -> None:
        assert (
            derive_rules(merged({"naming.function": {"snake": 5, "camel": 5}})).left_out
            == 0
        )

    def test_a_habit_gnost_flags_is_a_conflict_and_not_a_rule(self) -> None:
        found = derive_rules(merged({"errors.except": {"bare": 30}}))
        assert found.rules == () and "bare `except`" in found.conflicts[0].text

    def test_a_group_with_nothing_to_say_is_ignored(self) -> None:
        found = derive_rules(merged({"imports.form": {"from": 90}}))
        assert found.rules == () and found.conflicts == () and found.left_out == 0

    def test_a_library_needs_only_five_files(self) -> None:
        assert self.texts({"libs.http": {"httpx": 5}}) == ["For http, use httpx."]
        assert not self.texts({"libs.http": {"httpx": 4}})

    def test_a_low_scoring_repository_cannot_outvote_a_clean_one(self) -> None:
        clean = profile(
            "a", {"output.channel": {"logging": 30}}, score=10, source="https://x/a"
        )
        messy = profile(
            "b", {"output.channel": {"print": 40}}, score=1, source="https://x/b"
        )
        found = derive_rules(merge_profiles([clean, messy]))
        (rule,) = (
            found.rules
        )  # 30 against 40 x 0.1 = 4 is 88%; unweighted it would be 43%
        assert rule.text == "Report through logging, not `print`."
        assert rule.share == pytest.approx(30 / 34) and rule.cases == 70
        assert found.conflicts == ()

    def test_sizes_are_described_by_median_and_ninetieth_percentile(self) -> None:
        sizes = {str(n): 1 for n in range(1, 101)}
        found = derive_rules(merged({"function.lines": sizes}))
        assert found.sizes == (
            "Functions are usually about 50 lines long; 90% are under 90.",
        )

    def test_too_few_functions_give_no_size_line(self) -> None:
        assert derive_rules(merged({"function.lines": {"5": 10}})).sizes == ()

    def test_tooling_becomes_rules(self) -> None:
        found = derive_rules(
            merged(
                {},
                tooling={
                    "line_length": "88",
                    "formatter": "black",
                    "mypy_strict": "true",
                },
            )
        )
        assert found.tooling == (
            "Keep lines to 88 characters (black).",
            "mypy runs in strict mode here: type everything.",
        )

    def test_the_same_counts_always_give_the_same_rules(self) -> None:
        groups = {"naming.function": {"snake": 30}, "naming.class": {"pascal": 30}}
        assert derive_rules(merged(groups)) == derive_rules(merged(groups))


class TestReadTooling:
    def write(self, root: Path, name: str, text: str) -> None:
        (root / name).write_text(text, encoding="utf-8")

    def test_ruff_in_pyproject(self, tmp_path: Path) -> None:
        self.write(tmp_path, "pyproject.toml", "[tool.ruff]\nline-length = 100\n")
        assert read_tooling(tmp_path) == {"line_length": "100", "formatter": "ruff"}

    def test_black_when_ruff_does_not_say(self, tmp_path: Path) -> None:
        self.write(tmp_path, "pyproject.toml", "[tool.black]\nline-length = 88\n")
        assert read_tooling(tmp_path) == {"line_length": "88", "formatter": "black"}

    def test_ruff_toml_and_mypy_strict(self, tmp_path: Path) -> None:
        self.write(tmp_path, "ruff.toml", "line-length = 120\n")
        self.write(tmp_path, "pyproject.toml", "[tool.mypy]\nstrict = true\n")
        assert read_tooling(tmp_path) == {
            "line_length": "120",
            "formatter": "ruff",
            "mypy_strict": "true",
        }

    def test_nothing_declared_or_unreadable_gives_nothing(self, tmp_path: Path) -> None:
        assert read_tooling(tmp_path) == {}
        self.write(tmp_path, "pyproject.toml", "[broken")
        assert read_tooling(tmp_path) == {}
