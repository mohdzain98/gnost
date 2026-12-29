"""What a project's user interface code does: Tailwind classes, CSS and component libraries, as counts.

`UiReader` asks the Rust core for the counts of each file and reads the project's own config; the
`gnost-ui` skill turns the result into conventions. Counts only, never source text.
"""

from gnost.ui.reader import UI_SUFFIXES, UiFacts, UiReader, UiStack, read_stack

__all__ = ["UI_SUFFIXES", "UiFacts", "UiReader", "UiStack", "read_stack"]
