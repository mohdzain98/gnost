import os

from gnost.config.languages import COUNTED
from gnost.scanner.classify import classify_lines
from gnost.scanner.documents import is_gnost_page, is_minified, read_notebook
from gnost.scanner.filters import (
    DEFAULT_EXCLUDES,
    is_gitignored,
    is_noise_file,
    is_virtualenv_dir,
    load_gitignore,
    should_ignore,
    should_skip,
)
from gnost.utils.progress import progress_bar


def _count(ext, text):
    """(code, comments, blanks) of one file, or None for a file that is not counted."""
    if ext == "ipynb":
        notebook = read_notebook(text)
        # A notebook that is not valid JSON still counts as one file, with no lines.
        return (
            (0, 0, 0)
            if notebook is None
            else (
                notebook.code,
                notebook.comments,
                notebook.blanks,
            )
        )
    if ext in ("html", "htm", "css") and (is_minified(text) or is_gnost_page(text)):
        return None
    return classify_lines(text.splitlines(), COUNTED[ext]["comment"])


def scan(path=".", include=None, exclude=None, progress=False):
    include = set(include or [])
    own_exclude = set(exclude or [])
    exclude = DEFAULT_EXCLUDES | own_exclude
    gitignore = load_gitignore(path)

    files = []
    by_language = {}
    by_folder = {}

    with progress_bar(enabled=progress, desc="Scanning") as bar:
        for root, dirnames, filenames in os.walk(path):
            dirnames[:] = [
                d
                for d in dirnames
                if not is_virtualenv_dir(os.path.join(root, d))
                and not is_gitignored(os.path.join(root, d), path, gitignore)
            ]
            rel_root = os.path.relpath(root, path)

            if is_gitignored(root, path, gitignore):
                continue
            skipped = should_skip(rel_root, include, exclude)
            go_skipped = should_skip(rel_root, include, own_exclude)

            for name in filenames:
                ext = name.split(".")[-1].lower()
                if ext not in COUNTED:
                    continue

                full_path = os.path.join(root, name)
                if ext == "go":  # may be in a folder called build: the scan's own rule
                    if go_skipped or should_ignore(full_path, path):
                        continue
                elif skipped:
                    continue

                if is_gitignored(full_path, path, gitignore):
                    continue

                # Vendored libraries and minified bundles are not the project's code.
                if is_noise_file(full_path, path):
                    continue

                try:
                    with open(full_path, "r", encoding="utf-8", errors="ignore") as f:
                        text = f.read()
                except Exception:
                    continue

                counts = _count(ext, text)
                if counts is None:
                    continue
                code, comments, blanks = counts

                loc = code + comments + blanks

                record = {
                    "path": os.path.join(rel_root, name),
                    "language": ext,
                    "loc": loc,
                    "code": code,
                    "comments": comments,
                    "blanks": blanks,
                }

                files.append(record)

                by_language.setdefault(
                    ext, {"files": 0, "loc": 0, "code": 0, "comments": 0, "blanks": 0}
                )

                lang = by_language[ext]
                lang["files"] += 1
                lang["loc"] += loc
                lang["code"] += code
                lang["comments"] += comments
                lang["blanks"] += blanks

                folder = rel_root.split(os.sep)[0]
                by_folder[folder] = by_folder.get(folder, 0) + loc

                if bar is not None:
                    bar.update(1)

    return {
        "files": files,
        "by_language": by_language,
        "by_folder": by_folder,
    }
