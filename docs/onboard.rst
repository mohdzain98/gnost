Onboard
=======

``gnost onboard`` generates onboarding artifacts that help you quickly understand a repository.

Onboard a repository by address
-------------------------------

You do not need a local copy. Give ``gnost onboard`` an ``https://`` or ssh address and it clones the
repository into a temporary folder, writes the guide into ``.gnost/<repo-name>/`` in the **current folder**, and deletes the clone:

.. code-block:: bash

   gnost onboard https://github.com/spring-projects/spring-petclinic
   gnost onboard git@github.com:owner/repo.git --ref v1.2.0

Nothing in the repository is run (hooks, submodules and symlinks are off, and the analyzers ignore the
repository's own configuration). Details and limits: :ref:`remote-repositories`. The same works for
``gnost analyze`` and ``gnost changes``.

What it generates
-----------------

Everything goes into one folder in your project, ``.gnost/`` (a ``README.md`` inside
explains it to anyone who finds it). It is safe to commit; the ``.html`` pages are
ignored by the folder's own ``.gitignore`` because they are large and can be rebuilt.
Use ``output_dir`` in ``.gnost.toml`` to choose another folder.

- ``.gnost/ONBOARD.md``: the guide
- A "Function-level Flow" section (Python): what each entry point and route calls
- A "Routes" table: each HTTP endpoint and the function that handles it
- A "Circular Dependencies" section in ``ONBOARD.md`` (see below)
- ``.gnost/insights.json``: the same facts as data (see "Insights JSON")
- ``.gnost/flow.html``: the interactive flow explorer, one page that works offline
  (``gnost open flow`` opens it)
- Mermaid diagrams under ``.gnost/flow``:

  - ``FLOW-full.mmd`` and ``FLOW-full.md``
  - ``flow-complete.mmd``: every file and every import, ungrouped (for tools and AI; too large to read on big projects)
  - ``FLOW-overview.mmd``
  - ``entry-paths.md``
  - ``folder-paths.md``
  - ``function-flow.md`` (Python call trees, one diagram per entry point)

How files are read
------------------

GNOST builds the import graph from the syntax of each file, not from text patterns: Python with the ``ast``
module, and JavaScript, TypeScript (including TSX and JSX), Java and Go with
`tree-sitter <https://tree-sitter.github.io>`_.
That means an ``import`` inside a comment or a string is never counted, ``require('x')`` and dynamic ``import('x')``
are read exactly, ``import type`` (and imports where every name is a ``type``) is marked deferred, and a syntax
error in one place does not hide the rest of the file.

Java gets more than its ``import`` lines. A class in the same package needs no import, so GNOST also records
references to classes of the same package (types in declarations, ``new``, static calls and annotations). Static
imports are attributed to their class, wildcard imports (which name only a package) are skipped, and an import
of a nested class points to the file of its outer class. This is why the diagram of a Spring Boot application is
no longer nearly empty.

A Go import names a folder, so GNOST looks at the names a file uses: ``store.Open`` points to the files of that
package that declare ``Open``, and a name from another file of the same package points to that file. A blank
import (``import _ "path"``) points to the files with an ``init`` function. If no file declares what is used, or
the import is a dot import, all files of the package count. Import paths are matched with the ``module`` line of
every ``go.mod`` in the scanned folder (several modules are fine); the standard library and third-party modules
are left out, and so are ``_test.go`` files and everything under ``vendor/`` and ``testdata/``. A Go package in a
folder named ``build``, ``dist``, ``out``, ``target`` or ``env`` is read (other languages skip these folders),
unless ``.gitignore`` lists it. Entry points are the ``func main`` of each ``package main``, and the framework
comes from the direct ``require`` lines. Go forbids import cycles between packages, so files of one package that
use each other are never reported as a cycle.

The Rust core reads the files of every language. ``insights.json`` also says under ``project.parsers`` how each
language is read: ``ast`` for Python, ``tree-sitter`` for JavaScript, TypeScript, Java and Go.

Architecture rules
------------------

With an ``[architecture]`` section in ``.gnost.toml`` (layers, or "this folder must not import that one"; see
:doc:`configuration`), ``ONBOARD.md`` gets an "Architecture rules" section listing the imports that break a rule,
and ``insights.json`` has them under ``architecture``. Without rules there is no section.

Get it running
--------------

``ONBOARD.md`` starts with a **Get it running** section: how to install, build, run and test the project, how to
check the code (lint, format, type check), plus the environment variables it needs. It is read from the project's own files, and **every line names the file
it came from; nothing is guessed**. A group with nothing to say is left out, and a project with none of
these files has no section.

.. list-table::
   :header-rows: 1
   :widths: 28 72

   * - File
     - What GNOST reads
   * - ``package.json``
     - The package manager (from ``packageManager`` or the lock file), the ``dev``, ``start``, ``build``,
       ``test``, ``lint``, ``format`` and ``typecheck`` scripts, and the Node version in ``engines``
   * - ``pyproject.toml``, ``requirements.txt``, ``setup.py``
     - The Python version, how to install (pip, poetry or uv), the test extras, console scripts and pytest
   * - ``pom.xml``, ``build.gradle(.kts)``
     - The Java version, the Maven or Gradle build and test commands, and the Spring Boot run goal
   * - ``Makefile``
     - Targets with the usual names (``install``, ``setup``, ``build``, ``run``, ``dev``, ``api``, ``test``, ``check``, ``lint``,
       ``format``, ``typecheck``)
   * - ``Dockerfile``, ``docker-compose.yml``
     - The build and run commands, with the port the Dockerfile exposes
   * - ``.env.example`` (and ``.env.sample``, ``.env.template``)
     - The variable **names only**. Values are never copied, even from an example file
   * - ``.github/workflows/*.yml``
     - Install and test commands, used only for a group that no other file filled. The lint, format and type-check
       commands CI runs (``ruff check``, ``black``, ``mypy``, ``eslint``, ``tsc`` and similar) are always listed, first,
       because what CI runs is what must pass

The same data is in ``insights.json`` under ``quickstart`` and in the terminal summary (the first install, run
and test command).

Change hotspots
---------------

When the project is a git repository, ``ONBOARD.md`` also lists the files that **change most often**
(a "Change Hotspots" table) and ``insights.json`` has the same data under ``change_history``. A file
that changes often and is touched by many people is where merge conflicts and regressions tend to start.

For each file it shows the number of commits in the last year, how many different people made them,
how many of those were in the last 90 days, the lines added and removed, and the date of the last change.
Files are ranked by a score from 0 to 100: half from the number of commits, 30% from recent commits and
20% from the number of authors, each compared with the other files (so one huge file does not hide the
rest). Ties are broken by commits, then by path, so the same history always gives the same table.

What is counted: only commits in the window (365 days, at most 5,000 commits), merge commits are skipped,
renamed files keep their history, ``.mailmap`` is honoured, bots such as Dependabot are not counted as
people, and commits that touch more than 150 files (a mass reformat) are ignored. All of this can be
changed in the ``[history]`` section of ``.gnost.toml`` (see :doc:`configuration`).

It needs ``git`` and the history of the repository. If there is none the section is left out and
``insights.json`` says why (``change_history.available`` is ``false`` with a ``reason``):

- A **shallow clone** (the default checkout in CI) has only one commit. Fetch the history: in GitHub
  Actions use ``actions/checkout`` with ``fetch-depth: 0``.
- A folder that is not a git repository has nothing to report, and nothing is printed.

A repository given by address (``gnost onboard https://github.com/owner/repo``) is a partial clone, with no
file contents, so added and removed lines cannot be counted. The table then has no "Lines changed" column
(``lines_added`` and ``lines_removed`` are ``null`` in ``insights.json``), and a renamed file counts as a
new file. Commits, authors and dates are counted as usual. The same applies to a partial clone you made
yourself with ``--filter=blob:none``.
- If git is not installed, the message says so.

Risky and changing
------------------

Next to the change hotspots, ``ONBOARD.md`` lists the files that are **both fragile to change and changing
often**, a "Risky and Changing" table (and ``risk`` in ``insights.json``). These are the files to read
carefully, cover with tests and review closely, because a mistake there is likely and costly.

Each row shows the risk (0 to 100) and the two scores it comes from, so the number can always be
explained: the **caution score** (how fragile the file is: size, complexity, how many files depend on it,
circular imports; see :doc:`configuration`) and the **change activity** (the hotspot score above), plus a
plain-words reason such as "large file, complex code". The risk is the caution score scaled by the change
activity: ``risk = caution x (1 - w + w x change / 100)`` with ``w = 1`` by default. A fragile file that
nobody touches, or a busy file that is simple, is not listed.

It needs the same git history as the hotspots. Without it the section is left out. Settings are in the
``[risk]`` section of ``.gnost.toml``: ``threshold`` (lowest risk listed, default 20), ``limit`` (default 10)
and ``churn_weight`` (``w`` above, 0 to 1; 0 ignores change activity).

Command reference
-----------------

.. code-block:: bash

   gnost onboard [path]

Options
~~~~~~~

- ``--mermaid``: generate only the Mermaid diagram (``.gnost/flow/FLOW-full.mmd``).
- ``--no-html``: do not write the explorer page ``.gnost/flow.html``.
- ``--pages [FOLDER]``: also copy the explorer where GitHub Pages can serve it: ``docs/index.html``, or
  ``docs/gnost/index.html`` when ``docs/`` already holds a site (or ``FOLDER/index.html``). See
  `Publish the explorer on GitHub Pages`_.
- ``--progress`` / ``--no-progress``: ``onboard`` shows a progress bar with the step it is on (and a start line)
  by default when run in a terminal, so a long run is never a blank screen. It stays quiet in CI, in pipes
  and when ``CI`` or ``GNOST_NO_PROGRESS`` is set. Everything goes to stderr, so stdout stays clean.
- ``--progress``: show progress indicators.
- ``--inject``: inject onboarding link into repository README (not for a remote repository: see below).
- ``--3d``: also write the 3D view of the flow (see `The 3D view`_).
- ``--mindmap``: write the project map, ``.gnost/mindmap.svg``, and change no README.
- ``--inject-mindmap``: write the project map and put it at the end of the README (see
  `The project map in your README`_). ``--mindmap-format gif`` writes a rotating 3D image, ``mermaid`` a Mermaid
  diagram; on its own, ``--mindmap-format`` writes the map like ``--mindmap``.
- ``--layered``: generate layered flow (Entry -> Core -> Leaf).
- ``--depth N``: limit execution depth.
- ``--json FILE``: write the insights JSON to ``FILE`` instead of ``.gnost/insights.json`` (which is always written).
- ``--insights-only``: write only the insights JSON; skip ``ONBOARD.md``, the diagrams and the page.
- ``--max-edges N``: the largest diagram drawn file by file (default 80). Bigger ones are grouped by folder.
- ``--collapse [LEVEL]``: always group diagrams by folder, ``LEVEL`` folders deep (default 1: top-level folders).

Examples
~~~~~~~~

.. code-block:: bash

   gnost onboard .
   gnost onboard . --mermaid
   gnost onboard . --layered --depth 3
   gnost onboard . --json
   gnost onboard . --insights-only
   gnost onboard . --pages

Routes
------

GNOST lists the HTTP endpoints it can find and the code behind them, with URL prefixes
combined across files (``app.include_router(chat.router, prefix="/chat")``,
``app.use('/api', usersRouter)``, Django ``include()``).

========================  =====================================================
Framework                 What is read
========================  =====================================================
Flask                     ``@app.route``, ``@bp.get``, ``Blueprint(url_prefix=)``
FastAPI / Starlette       ``@app.get``, ``APIRouter(prefix=)``, ``include_router``
Django                    ``urlpatterns``, ``include()``, DRF ``router.register``
Express / Fastify / Hono  ``app.get('/x', handler)``, ``app.use('/api', router)``
NestJS                    ``@Controller('x')`` with ``@Get()``, ``@Post()`` ...
Spring MVC / Boot         ``@RestController`` with ``@GetMapping``, ``@RequestMapping``
========================  =====================================================

Limits: paths built at runtime appear as ``<dynamic>``; frameworks not listed are not
detected; file-based routers (Next.js, SvelteKit) are not read yet.

Function-level flow
-------------------

For Python projects GNOST also follows calls function by function, starting from the
program's main entry points and from each route. It resolves calls to functions in the
same file, names imported with ``from x import f``, ``module.f()``, classes (to their
``__init__`` or ``Class.method()``), ``self.method()`` (including base classes in the
same file) and Celery-style ``task.delay()`` / ``task.apply_async()``.

Calls through other objects, such as ``self.client.send()`` or ``request.json()``, are
not followed, because without type information there is no way to know what they point
at. Routes whose handler is defined in another file than the URL pattern (Django
``urls.py``) are not traced. The full call trees are in the insights JSON under
``flows``.

Reading the diagrams
--------------------

Large projects cannot be drawn file by file: GitHub refuses Mermaid diagrams over about
50,000 characters or 500 edges, and they would be unreadable anyway. When a diagram is
too big GNOST groups files by folder (using the deepest folder level that fits), labels
each arrow with the number of imports it stands for, and, in ``FLOW-full.md``, adds a
detailed diagram for each of the biggest folders. A note under the diagram says what
was done.

- thick red arrow: an import-time circular dependency
- orange arrow: a cycle that only closes through a deferred import (dotted when the
  import itself is deferred)
- dotted arrow: an import that does not run when the module loads

Circular dependencies
---------------------

GNOST finds groups of files that depend on each other and reports one concrete loop
for each (``a.py -> b.py -> a.py``). Every cycle is classified:

- **import-time**: the files import each other while the modules load, so the loop can
  fail at startup.
- **deferred**: connecting the full group needs an import inside a function, an import under
  ``TYPE_CHECKING``, a dynamic ``import()`` or a type-only import. These are usually
  deliberate ways of avoiding an import-time cycle.

A group connected through deferred imports can contain smaller import-time groups.
GNOST reports each import-time group separately and gives the larger deferred group
an example that crosses a deferred import. A file is flagged for an import-time
circular dependency only when it belongs to one of the import-time groups.

Moved in 0.6.0
--------------

Before 0.6.0 the files were ``ONBOARD.md`` at the project root and ``docs/flow``, ``docs/insights`` and
``docs/analysis``. GNOST never moves or deletes them for you. ``gnost open`` still finds the old
files when ``.gnost/`` does not exist yet, and says so; run ``gnost onboard .`` to create the new
folder, then delete the old files when you like. If you publish the Markdown with GitHub Pages
(Jekyll), folders that start with a dot are skipped, so add ``include: [".gnost"]`` to ``_config.yml``.

Insights JSON
-------------

``.gnost/insights.json`` exports the same data as ``ONBOARD.md`` in a
versioned format for scripts and CI: entry points, layers, first files to read,
hotspots, caution areas, cycles, the dependency graph and summary counts.

- Paths are relative to the scanned directory and use forward slashes, so files from
  different machines can be compared.
- Output is deterministic: running twice on the same code gives identical files.
- The format is described by ``schema_version`` and a JSON Schema shipped with the
  package (``gnost/schemas/insights.schema.json``). Adding a field bumps the minor
  version, so ignore fields you do not know; removing or renaming one bumps the major
  version.

Viewing diagrams
----------------

.. image:: ../assets/viewer_demo.gif
   :alt: The flow explorer: folder overview, open a folder, open a file, hover for details
   :width: 100%

The example is GNOST analysing its own source code.

``gnost open flow`` (or ``gnost open .gnost/flow/flow-complete.mmd``, or the shorter
``gnost show FILE``) opens a ``.mmd``, ``.md`` or ``.html`` file in your browser. A ``.mmd`` diagram always opens as the interactive
explorer, whatever its size (``--view mermaid`` draws one flat Mermaid picture instead):

- It starts with a **folder overview**: outlined boxes for folders, arrows sized by the
  number of imports between them. Shared folders that most others import are
  greyed out and their arrows hidden (untick the box to show them).
- **Click a folder** to open its files together with the files in other folders
  they touch, arranged in a ring: the folder in the middle and one box per
  other folder around it (left, top, bottom, then right), so arrows fan out
  without crossing other boxes. There is one arrow per box, ending at the box border (the number is how many imports it stands for); hover a file to see its own arrows. Green arrows go out of the folder, blue arrows come in.
- **Click a file** (in the graph or in the file list on the right) to see just
  what it imports and what imports it. "Show everything" draws the whole graph.
- **Mind map** shows the whole project as a tree: the project in the middle, folders as
  branches and every file on the outer ring. Bigger dots are imported by more files; entry
  points are green (with their imports drawn) and the most imported files amber. Folders deeper
  than two levels, or with more than 40 files directly inside, start closed as one box with a file count: click
  one to open or close it. Click a file to draw its imports (green) and importers (blue).

  .. image:: ../assets/viewer_mindmap.png
     :alt: The mind map of GNOST's own code, with graph.py clicked
     :width: 100%

- Circular imports stay red (at load time) or orange (closed by a deferred import).

Use
``--view mermaid`` or ``--view graph`` to force one, ``--no-open`` to only write
the HTML, and ``-o FILE`` to choose where it is saved. The page opens in a dark theme (a button switches to light, and the choice is
remembered), and hovering anything fades everything not connected to it, and a line at the bottom describes it. The magnifier ``+`` / ``-`` buttons (or the mouse wheel) zoom, and ``Fit`` resets the view. The arrow button under them saves what is drawn as a PNG image. The drawing
libraries are bundled into the page, so it works offline.

The 3D view
-----------

.. image:: ../assets/viewer_3d.png
   :alt: The 3D view of GNOST's own code: folders as clusters, one file clicked with its imports and importers named
   :width: 100%

.. code-block:: bash

   gnost onboard . --3d        # writes .gnost/flow-3d.html and adds a "3D view" button to the explorer
   gnost open flow --3d        # opens it (and builds it from .gnost/insights.json if it is missing)

The same import graph in 3D: every folder is a cluster, sub-folders sit next to their parent, and files are
coloured by folder (entry points green). It turns slowly when it opens (untick "Rotate" to stop it). Drag to
rotate, scroll to zoom, right-drag to pan.

- **Click a file** to fly to it: it is drawn with what it imports (green arrows) and what imports it (blue),
  with their names, and the card lists both (click a name to go there). "Hide files not connected to the
  selection" leaves only those. Esc clears.
- **Click a folder** in the panel to isolate it, search for a file, or show only circular imports
  (orange: closed by a deferred import, red: at load time).
- On large graphs (more than 2,500 imports) only the selected file's imports are drawn at first; tick
  "Show every import" to draw all of them.
- The page is larger than ``flow.html`` (about 1.5 MB on a small project) because it carries its 3D library,
  so it is written only on request. It needs WebGL; without it the page points to the 2D explorer.

The project map in your README
------------------------------

.. image:: ../assets/mindmap.svg
   :alt: GNOST's own project map: folders as branches, files on the outer ring
   :width: 100%

.. code-block:: bash

   gnost onboard . --inject-mindmap   # the map, added to README.md
   gnost onboard . --mindmap          # only the map file, no README change

``--inject-mindmap`` writes ``.gnost/mindmap.svg``, the mind map from the explorer as a static image, and adds it at the end of
``README.md`` under a "Project map" heading. Folders are branches and files are leaves. Entry points are green,
with lines to what they import, and the most imported files are amber. The image follows the reader's light or
dark theme. Running it again replaces the block instead of adding a second one.

- **Commit** ``.gnost/mindmap.svg`` **as well**, or GitHub cannot show the image.
- Large projects stay readable: the deepest folders are closed (shown as one box with a file count) until at
  most 300 leaves are left.
- ``--mindmap-format gif`` writes ``.gnost/mindmap.gif`` instead: the same tree in 3D, turning once around
  (one turn every 6.6 seconds, 600 pixels, about 1 to 2.5 MB, dark background). It is drawn by GNOST itself, the same image
  every time for the same project. It needs Pillow: ``pip install "gnost[media]"`` (the binaries and Docker
  image include it); without it GNOST says so and writes the SVG.
- ``--mindmap-format mermaid`` writes the same tree as a Mermaid ``mindmap`` diagram (``.gnost/mindmap.mmd``),
  and ``--inject-mindmap`` puts it inside the README as a block. GitHub draws it, so there is no image file to
  commit, but Mermaid uses its own layout and has no sizes or colours (entry points are marked with a star).
- **A remote repository's map** (``gnost onboard https://github.com/owner/repo --mindmap``) is written to
  ``.gnost/<repo>/`` in the folder you run GNOST from. GNOST never edits that folder's README for a remote
  repository, with ``--inject-mindmap`` or ``--inject``; it says so and writes the map anyway.

Publish the explorer on GitHub Pages
------------------------------------

``.gnost/flow.html`` is not committed, and GitHub Pages can only serve the repository root or the ``docs/``
folder. ``--pages`` copies the explorer to a place Pages serves, so everyone can open it from a link:

.. code-block:: bash

   gnost onboard . --pages
   git add docs && git commit -m "Publish the GNOST explorer"

Then turn Pages on once: **Settings > Pages > Build and deployment > Deploy from a branch**, choose your default
branch and the ``/docs`` folder. GNOST prints the address it will have.

**Where the page goes.** GNOST looks at ``docs/`` and never overwrites a page it did not write:

.. list-table::
   :header-rows: 1

   * - What GNOST finds
     - Where the explorer goes
     - Address
   * - no ``docs/``, or no site in it
     - ``docs/index.html`` (the site's home page)
     - ``https://<owner>.github.io/<repo>/``
   * - a site already: its own ``docs/index.html``, ``docs/index.md`` or ``docs/README.md``, Sphinx
       (``docs/conf.py``), MkDocs (``mkdocs.yml``), Jekyll (``docs/_config.yml``) or Docusaurus
     - ``docs/gnost/index.html``
     - ``https://<owner>.github.io/<repo>/gnost/``
   * - a page GNOST wrote before
     - the same place again
     - unchanged

Pages serves everything inside ``docs/``, so ``docs/gnost/index.html`` is published next to your own site
without touching it. If a site appears in ``docs/`` later, the next run moves the explorer to ``docs/gnost/`` and
says so; the old ``docs/index.html`` is left for you to delete. GNOST recognises its own page by a comment
after the first line; a ``docs/index.html`` without it is never touched, and if the folder you chose holds
one, ``onboard`` stops with exit code 2 before doing any work.

**Choose the folder yourself** with ``--pages FOLDER`` or in ``.gnost.toml``:

.. code-block:: toml

   [onboard]
   pages = "docs/gnost"   # or true: choose from docs/ as above; a folder outside docs/ needs Pages set to / (root)

With ``pages`` set, every ``gnost onboard`` refreshes the page; commit it when it changed.

**What GNOST prints** (on stderr):

.. code-block:: text

   Pages: no site found in docs/, so the explorer is the site's home page: docs/index.html
   Pages: wrote docs/.gitattributes so the page does not count as HTML in GitHub's language bar (delete it to count it)
   Pages: URL after you enable Pages (Settings > Pages > Branch: main, folder /docs): https://owner.github.io/repo/

The address comes from the ``origin`` remote (``github.com`` addresses, SSH host aliases included). Without one,
GNOST prints the folder and the Pages setting instead.

**GitHub's language bar.** A committed explorer page is a large HTML file, and GitHub would start showing your
project as mostly HTML. The first time it writes the page, GNOST adds ``/index.html linguist-generated=true``
to a ``.gitattributes`` file in that folder (appended once if the file already exists). That keeps the page out
of the language bar and collapsed in pull request diffs, and touches no other HTML. Delete the line (or the file)
to count the page; GNOST does not add it again.

**Size.** The page holds the whole graph. On large projects it can be several MB, and GNOST warns from 5 MB:
Pages allows it, but every committed update adds that much to the repository history.

The drawing libraries are bundled into the page, like the local explorer, so it loads nothing from other sites.

Folder overview, hovering a folder (the line at the bottom describes it):

.. image:: ../assets/viewer_folders.png
   :alt: Folder overview with the hover line at the bottom
   :width: 100%

A file in the middle, with the files it imports and the files that import it
around it; hovering a file shows its counts:

.. image:: ../assets/viewer_file_hover.png
   :alt: One file with its connections and the hover line at the bottom
   :width: 100%

A folder opened, with the folders it touches around it:

.. image:: ../assets/viewer_folder_open.png
   :alt: A folder opened with its neighbours around it
   :width: 100%
