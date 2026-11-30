"""Maintainability diagnostics for a single Python file.

Computes MI, cyclomatic complexity, raw and Halstead metrics with Radon.
Radon runs in-process, so each file is read once and no subprocess starts.
"""

import tokenize

from radon.complexity import cc_visit, sorted_results
from radon.metrics import h_visit, mi_visit
from radon.raw import analyze


class MIDiagnose:
    """Builds the maintainability report for files that score poorly.

    Returns raw metrics, Halstead values and refactoring suggestions.
    """

    @staticmethod
    def analyze_file(file_path: str) -> dict:
        """Analyze one file and return stats and suggestions.

        Raises if the file cannot be read or parsed.
        """
        with tokenize.open(file_path) as handle:
            code = handle.read()

        # Maintainability Index
        mi_score = mi_visit(code, multi=True)

        # Cyclomatic Complexity, highest first as in `radon cc`
        blocks = sorted_results(cc_visit(code))
        cc_avg = sum(b.complexity for b in blocks) / len(blocks) if blocks else 0
        high_complex_funcs = [b for b in blocks if b.complexity > 10]
        high_complex_funcs_name = [b.name for b in high_complex_funcs]

        # Raw and Halstead metrics
        raw = analyze(code)
        loc, sloc, comments = raw.loc, raw.sloc, raw.comments
        scomments, multi, blank = raw.single_comments, raw.multi, raw.blank
        halstead = h_visit(code).total

        # Diagnostic Report
        comment_density = round(((scomments + multi) / loc) * 100, 2) if loc else 0
        stats = {
            "maintainability_index": mi_score,
            "loc": loc,
            "source_loc": sloc,
            # "comments": comments,
            "single_line_comments": scomments,
            "multi_line_commnets": multi,
            "blank_lines": blank,
            "difficulty": round(halstead.difficulty, 2),
            "bugs": round(halstead.bugs, 2),
            "time": f"{round(halstead.time, 2)} sec",
        }
        # Suggestions
        suggestions = []

        if loc > 1000:
            suggestions.append("Reduce file length. Consider breaking into modules.")
        if cc_avg > 8:
            suggestions.append(
                "Many functions have high decision logic. Refactor complex functions."
            )
        if len(high_complex_funcs) > 0:
            suggestions.append(
                f"{len(high_complex_funcs)} functions have complexity > 10. Split them."
            )

        if comments < sloc * 0.1:
            suggestions.append(
                "Consider adding more comments and docstrings for clarity."
            )
        if halstead.volume > 8000:
            suggestions.append(
                f"Halstead volume is high ({halstead.volume:.0f}). Refactor to reduce complexity and improve maintainability."
            )

        # High Halstead Difficulty
        if halstead.difficulty > 15:
            suggestions.append(
                f"Halstead difficulty is {halstead.difficulty:.1f}. Consider simplifying logic and reducing nested structures."
            )

        # High Estimated Bugs
        if halstead.bugs >= 3:
            suggestions.append(
                f"Estimated bugs ≈ {halstead.bugs:.2f}. Add tests and refactor complex parts to improve reliability."
            )
        time_in_m = halstead.time / 60
        time_in_h = time_in_m / 60
        suggestions.append(
            f"Time requires to program is {time_in_m:.2f} Minutes or {time_in_h:.2f} Hours"
        )
        final_suggestion = " ".join(suggestions)
        response = {}
        response["stats"] = stats
        response["comment_density"] = comment_density
        response["suggestions"] = final_suggestion
        response["hcf"] = high_complex_funcs_name
        response["cc_avg"] = cc_avg

        return response
