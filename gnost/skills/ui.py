"""The ui skill: how this project writes Tailwind classes and CSS, counted from its own code.

Conventions appear only when a choice clearly dominates (the same 80% over 20 cases as the style
skill); what is only common is described, not decided. The project's own config gives the stack.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from gnost.learn import MIN_CASES, MIN_CASES_LIBRARY, MIN_SHARE
from gnost.skills.model import SkillDocument, SkillError
from gnost.ui import UiFacts

TOP_FAMILIES = 8
TOP_REFERENCE = 25
PERCENTILES = (50, 90)
COMBINE_HELPERS = ("cn", "clsx", "classnames", "classNames", "cx", "twMerge", "twJoin")
BREAKPOINTS = ("sm", "md", "lg", "xl", "2xl")
LIBRARIES = {
    "shadcn": "shadcn/ui",
    "radix": "Radix UI",
    "headlessui": "Headless UI",
    "mui": "MUI",
    "chakra": "Chakra UI",
    "mantine": "Mantine",
    "antd": "Ant Design",
    "react-aria": "React Aria",
    "ark": "Ark UI",
    "flowbite": "Flowbite",
    "nextui": "NextUI",
    "heroui": "HeroUI",
}
PATHS = (
    "**/*.tsx",
    "**/*.jsx",
    "**/*.css",
    "**/*.scss",
    "**/*.html",
    "**/*.vue",
    "**/*.svelte",
    "**/*.astro",
)


@dataclass(frozen=True)
class Choice:
    """The option that most cases chose, with its share of all the cases."""

    option: str
    share: float
    cases: int

    @property
    def clear(self) -> bool:
        """True when it has enough cases and enough of them agree."""
        return self.cases >= MIN_CASES and self.share >= MIN_SHARE


class Counts:
    """Read-only questions about the summed counts of a project."""

    def __init__(self, groups: Mapping[str, Mapping[str, int]]) -> None:
        self.groups = groups

    def get(self, group: str) -> Mapping[str, int]:
        """The options of a group with their counts (empty when it has none)."""
        return self.groups.get(group, {})

    def total(self, group: str) -> int:
        """All the cases of a group."""
        return sum(self.get(group).values())

    def top(self, group: str, limit: int) -> list[tuple[str, int]]:
        """The most counted options, ties in name order."""
        return sorted(self.get(group).items(), key=lambda kv: (-kv[1], kv[0]))[:limit]

    def choice(self, group: str, among: tuple[str, ...] = ()) -> Choice | None:
        """The leading option among `among` (all when empty), or None without cases."""
        options = {o: n for o, n in self.get(group).items() if not among or o in among}
        cases = sum(options.values())
        if not cases:
            return None
        option, count = max(options.items(), key=lambda kv: (kv[1], kv[0]))
        return Choice(option, count / cases, cases)

    def percentile(self, group: str, percent: int) -> int:
        """The number below which `percent`% of the cases of a numeric group fall."""
        values = sorted((int(o), n) for o, n in self.get(group).items())
        target = sum(n for _, n in values) * percent / 100
        running = 0
        for value, count in values:
            running += count
            if running >= target:
                return value
        return values[-1][0]


class UiSkill:
    """Builds the ui skill from the UI facts of a project."""

    name = "gnost-ui"

    def __init__(self, facts: UiFacts) -> None:
        self.facts = facts
        self.counts = Counts(facts.counts.groups)

    def build(self) -> SkillDocument:
        """The skill; raises SkillError when the project has no Tailwind classes or CSS."""
        if self.facts.empty:
            raise SkillError(
                "no Tailwind classes or CSS found; this skill needs a project with UI code"
            )
        stack, rules = self._stack(), self._conventions()
        use = self._in_use()
        body = [
            *self._intro(),
            *_section("Stack", stack),
            *_section("Conventions", [_rule(r) for r in rules]),
            *_section("In use (described, not required)", use[:12]),
        ]
        return SkillDocument(
            name=self.name,
            title="UI conventions",
            description=(
                "How this project writes Tailwind classes and CSS, counted from its own code. "
                "Use when writing or editing components, markup or stylesheets."
            ),
            refresh="gnost skill --kind ui",
            body=tuple(body[:-1] if body and body[-1] == "" else body),
            reference=tuple(self._reference(use)),
            paths=PATHS,
        )

    # ------------------------------------------------------------ sections

    def _intro(self) -> list[str]:
        return [
            f"Counted by GNOST from {self.facts.files:,} UI files (counts only). A convention "
            f"appears only when at least {MIN_SHARE:.0%} of its cases agree over at least {MIN_CASES} cases.",
            "Precedence: this project's own rules, then GNOST's quality rules, then this.",
            "",
        ]

    def _stack(self) -> list[str]:
        stack, lines = self.facts.stack, []
        version = stack.tailwind or self._flavor_version()
        if version or stack.config:
            detail = [d for d in (stack.config, _dark(stack.dark_mode)) if d]
            suffix = f" ({', '.join(detail)})" if detail else ""
            lines.append(f"- Tailwind CSS{f' v{version}' if version else ''}{suffix}.")
        else:
            lines.append("- No Tailwind: the styles are plain CSS.")
        libraries = self._libraries()
        if libraries:
            lines.append(f"- Component libraries: {', '.join(libraries)}.")
        if stack.sorted_classes:
            lines.append(
                "- Prettier sorts the classes (`prettier-plugin-tailwindcss`): run it, do not order by hand."
            )
        if stack.plugins:
            lines.append(f"- Tailwind plugins: {', '.join(stack.plugins)}.")
        if stack.helpers:
            lines.append(f"- Class helpers installed: {', '.join(stack.helpers)}.")
        return lines[:8]

    def _flavor_version(self) -> str:
        """The Tailwind major from the stylesheets' directives, when the config names none."""
        flavors = self.counts.get("ui.css.flavor")
        if flavors.get("tailwind_v4"):
            return "4"
        return "3" if flavors.get("tailwind_v3") else ""

    def _libraries(self) -> list[str]:
        names = {name for name, _ in self.counts.top("ui.library", 6)}
        if self.facts.stack.shadcn:
            names.add("shadcn")
        shown = [n for n in LIBRARIES if n in names]
        return [
            f"{LIBRARIES[n]} ({self.facts.stack.shadcn} style)"
            if n == "shadcn" and self.facts.stack.shadcn != "default"
            else LIBRARIES[n]
            for n in shown
        ]

    def _conventions(self) -> list[tuple[str, Choice]]:
        """The rules the counts support, most certain first, at most ten."""
        found = [
            *self._spacing(),
            *self._color(),
            *self._helper(),
            *self._order(),
            *self._css(),
            *self._apply(),
        ]
        return sorted(found, key=lambda r: (-r[1].share, -r[1].cases))[:10]

    def _spacing(self) -> list[tuple[str, Choice]]:
        choice = self.counts.choice("ui.spacing.kind")
        if choice and choice.clear and choice.option == "scale":
            return [
                (
                    "Space with the Tailwind scale (`p-4`, `gap-2`), not arbitrary values (`p-[13px]`).",
                    choice,
                )
            ]
        return []

    def _color(self) -> list[tuple[str, Choice]]:
        choice = self.counts.choice(
            "ui.color.source", ("palette", "semantic", "arbitrary")
        )
        if not (choice and choice.clear):
            return []
        text = {
            "palette": "Colour with the palette (`bg-blue-500`), not hex values or invented tokens.",
            "semantic": "Colour with semantic tokens (`bg-primary`, `text-muted-foreground`), not palette colours or hex values.",
        }.get(choice.option)
        return [(text, choice)] if text else []

    def _helper(self) -> list[tuple[str, Choice]]:
        choice = self.counts.choice("ui.helper", COMBINE_HELPERS)
        if choice and choice.cases >= MIN_CASES_LIBRARY and choice.share >= MIN_SHARE:
            return [(f"Combine class names with `{choice.option}()`.", choice)]
        return []

    def _order(self) -> list[tuple[str, Choice]]:
        choice = self.counts.choice("ui.order")
        if choice and choice.clear and choice.option == "variants_last":
            return [
                (
                    "Write variant classes (`md:`, `hover:`) after the base classes of an element.",
                    choice,
                )
            ]
        return []

    def _css(self) -> list[tuple[str, Choice]]:
        found = []
        color = self.counts.choice("ui.css.color")
        if color and color.clear and color.option == "token":
            found.append(
                (
                    "In CSS, take colours from custom properties (`var(--name)`), not literal values.",
                    color,
                )
            )
        unit = self.counts.choice("ui.css.unit", ("rem", "px"))
        if unit and unit.clear:
            found.append(
                (
                    f"In CSS, size with `{unit.option}`, not `{'px' if unit.option == 'rem' else 'rem'}`.",
                    unit,
                )
            )
        return found

    def _apply(self) -> list[tuple[str, Choice]]:
        lists = self.counts.total("ui.length")
        if lists >= MIN_CASES and not self.counts.total("ui.css.apply"):
            return [
                (
                    "Style with utility classes in the markup; this project does not use `@apply`.",
                    Choice("none", 1.0, lists),
                )
            ]
        return []

    def _in_use(self) -> list[str]:
        """Descriptions of what is common, in the order they help most."""
        c, lines = self.counts, []
        families = [f for f in c.top("ui.family", TOP_REFERENCE) if f[0] != "other"]
        total = c.total("ui.family")
        if total >= MIN_CASES:
            top = ", ".join(f"{n} {k / total:.0%}" for n, k in families[:TOP_FAMILIES])
            lines.append(f"- Most used utilities: {top}.")
        if c.total("ui.layout"):
            lines.append(f"- Layout: {_shares(c.get('ui.layout'))}.")
        points = [(n, k) for n, k in c.top("ui.variant", 12) if n in BREAKPOINTS]
        if points:
            lines.append(
                "- Breakpoints: " + ", ".join(f"{n} ({k:,})" for n, k in points) + "."
            )
        dark = c.get("ui.variant").get("dark", 0)
        if dark:
            lines.append(f"- Dark mode: `dark:` variants ({dark:,}).")
        steps = [n for n, _ in c.top("ui.spacing.step", 6)]
        if steps:
            lines.append(f"- Spacing steps in use: {', '.join(steps)}.")
        palettes = c.top("ui.color.palette", 4)
        if palettes:
            lines.append(
                "- Palettes: " + ", ".join(f"{n} ({k:,})" for n, k in palettes) + "."
            )
        if c.total("ui.length") >= MIN_CASES:
            p50, p90 = (c.percentile("ui.length", p) for p in PERCENTILES)
            lines.append(
                f"- Elements usually have about {p50} classes; 90% have {p90} or fewer."
            )
        names = c.top("ui.css.var", 4)
        if names:
            lines.append(
                "- CSS custom properties: "
                + ", ".join(f"`--{n}-*` ({k:,})" for n, k in names)
                + "."
            )
        if c.total("ui.css.apply"):
            lines.append(f"- `@apply` is used {c.total('ui.css.apply'):,} times.")
        return lines

    def _reference(self, use: list[str]) -> list[str]:
        """The longer lists that did not fit the body."""
        families = [
            f for f in self.counts.top("ui.family", TOP_REFERENCE) if f[0] != "other"
        ]
        if not families:
            return []
        lines = ["# More about this project's UI", ""]
        lines += [f"- {name}: {count:,}" for name, count in families]
        return [*lines, "", *use[12:]] if use[12:] else lines


def _rule(rule: tuple[str, Choice]) -> str:
    text, choice = rule
    return f"- {text} ({choice.share:.0%} of {choice.cases:,})"


def _section(title: str, lines: list[str]) -> list[str]:
    return [f"## {title}", *lines, ""] if lines else []


def _dark(mode: str) -> str:
    return f"dark mode: {mode}" if mode else ""


def _shares(options: Mapping[str, int]) -> str:
    total = sum(options.values())
    ordered = sorted(options.items(), key=lambda kv: (-kv[1], kv[0]))
    return ", ".join(f"{name} {count / total:.0%}" for name, count in ordered)
