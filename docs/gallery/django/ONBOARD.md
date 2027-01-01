# django — Project Onboarding Guide

_Generated automatically by <a href='https://gnost.readthedocs.io'>GNOST</a>._

## Project Overview

- **Root:** `https://github.com/django/django`
- **Languages:** python (921), javascript (22)
- **Framework:** Not detected

## Summary Table

| Language | Files | LOC |
|---|---:|---:|
| CSS | 43 | 5699 |
| HTML | 371 | 5599 |
| JavaScript | 45 | 5946 |
| Python | 2943 | 533911 |

## Stats Table

| Language | Files | Code | Comments | Blanks | LOC |
|---|---:|---:|---:|---:|---:|
| CSS | 43 | 4605 | 126 | 968 | 5699 |
| HTML | 371 | 5044 | 13 | 542 | 5599 |
| JavaScript | 45 | 5250 | 311 | 385 | 5946 |
| Python | 2943 | 437686 | 25361 | 70864 | 533911 |

## Get it running

_Read from this project's own files. Each line names its source; nothing is guessed._

**Prerequisites**

- Python >= 3.12 _(pyproject.toml)_

**Install**

- `npm install` _(package.json)_
- `pip install -e .` _(pyproject.toml)_

**Run**

- `django` _(pyproject.toml)_
- `django-admin` _(pyproject.toml)_

**Test**

- `npm test` _(package.json)_

**Check the code**

- `flake8` _(.github/workflows/linters.yml)_
- `isort --check --diff django tests scripts` _(.github/workflows/linters.yml)_

## Entry Points

- `django/__main__.py` — __main__ guard
- `docs/blacken-sources.py` — __main__ guard
- `docs/lint.py` — __main__ guard
- `scripts/archive_eol_stable_branches.py` — __main__ guard
- `scripts/check_migrations.py` — __main__ guard
- `scripts/do_django_release.py` — __main__ guard
- `scripts/manage_translations.py` — __main__ guard
- `scripts/pr_limit/check_pr.py` — __main__ guard
- `scripts/pr_quality/check_pr.py` — __main__ guard
- `scripts/prepare_commit_msg.py` — __main__ guard

## Routes

28 endpoints found. Each row is a URL and the code that handles it.

| Method | Path | Handler | File |
|---|---|---|---|
| ANY | `/` | `wrap` | `django/contrib/admin/sites.py:272` |
| ANY | `/` | `views.BaseAdminDocsView.as_view` | `django/contrib/admindocs/urls.py:5` |
| ANY | `/<dynamic>` | `wrap` | `django/contrib/admin/sites.py:312` |
| ANY | `/<path:url>` | `views.flatpage` | `django/contrib/flatpages/urls.py:5` |
| ANY | `/autocomplete/` | `wrap` | `django/contrib/admin/sites.py:285` |
| ANY | `/bookmarklets/` | `views.BookmarkletsView.as_view` | `django/contrib/admindocs/urls.py:10` |
| ANY | `/filters/` | `views.TemplateFilterIndexView.as_view` | `django/contrib/admindocs/urls.py:20` |
| ANY | `/jsi18n/` | `wrap` | `django/contrib/admin/sites.py:286` |
| ANY | `/login/` | `self.login` | `django/contrib/admin/sites.py:273` |
| ANY | `/login/` | `views.LoginView.as_view` | `django/contrib/auth/urls.py:10` |
| ANY | `/logout/` | `wrap` | `django/contrib/admin/sites.py:274` |
| ANY | `/logout/` | `views.LogoutView.as_view` | `django/contrib/auth/urls.py:11` |
| ANY | `/models/` | `views.ModelIndexView.as_view` | `django/contrib/admindocs/urls.py:35` |
| ANY | `/models/(?P<app_label>[^.]+)\.(?P<model_name>[^/]+)/` | `views.ModelDetailView.as_view` | `django/contrib/admindocs/urls.py:40` |
| ANY | `/password_change/` | `wrap` | `django/contrib/admin/sites.py:275` |
| ANY | `/password_change/` | `views.PasswordChangeView.as_view` | `django/contrib/auth/urls.py:12` |
| ANY | `/password_change/done/` | `wrap` | `django/contrib/admin/sites.py:280` |
| ANY | `/password_change/done/` | `views.PasswordChangeDoneView.as_view` | `django/contrib/auth/urls.py:15` |
| ANY | `/password_reset/` | `views.PasswordResetView.as_view` | `django/contrib/auth/urls.py:20` |
| ANY | `/password_reset/done/` | `views.PasswordResetDoneView.as_view` | `django/contrib/auth/urls.py:21` |
| ANY | `/r/<path:content_type_id>/<path:object_id>/` | `wrap` | `django/contrib/admin/sites.py:287` |
| ANY | `/reset/<uidb64>/<token>/` | `views.PasswordResetConfirmView.as_view` | `django/contrib/auth/urls.py:26` |
| ANY | `/reset/done/` | `views.PasswordResetCompleteView.as_view` | `django/contrib/auth/urls.py:31` |
| ANY | `/setlang/` | `set_language` | `django/conf/urls/i18n.py:38` |
| ANY | `/tags/` | `views.TemplateTagIndexView.as_view` | `django/contrib/admindocs/urls.py:15` |
| ANY | `/templates/<path:template>/` | `views.TemplateDetailView.as_view` | `django/contrib/admindocs/urls.py:45` |
| ANY | `/views/` | `views.ViewIndexView.as_view` | `django/contrib/admindocs/urls.py:25` |
| ANY | `/views/<view>/` | `views.ViewDetailView.as_view` | `django/contrib/admindocs/urls.py:30` |

## Execution Flow (High Level)

- `django/__main__.py` → `django/core/__init__.py`
- `django/__main__.py` → `django/core/management/__init__.py` → `django/utils/__init__.py`
- `django/__main__.py` → `django/core/management/__init__.py` → `django/apps/__init__.py` → `django/apps/config.py`
- `django/__main__.py` → `django/core/management/__init__.py` → `django/apps/__init__.py` → `django/apps/registry.py`
- `django/__main__.py` → `django/core/management/__init__.py` → `django/conf/__init__.py` → `django/conf/global_settings.py`

_(22527 additional paths omitted for clarity.)_

## Function-level Flow

What each entry point calls, function by function (Python only; calls through other objects such as `self.client.send()` are not followed). Full diagrams: [function-flow.md](flow/function-flow.md).

### `django/__main__.py` → `<main>`

`django/__main__.py:10`

- `execute_from_command_line` (`django/core/management/__init__.py:437`)
  - `ManagementUtility.__init__` (`django/core/management/__init__.py:203`)
    - `color_style` (`django/core/management/color.py:114`)
      - _..._

## Execution Flow (Overview)

```mermaid
flowchart TD
  dir_django["django<br/>3 files"]
  dir_django_apps["django/apps<br/>3 files"]
  dir_django_conf["django/conf<br/>4 files"]
  dir_django_contrib["django/contrib<br/>182 files"]
  dir_django_core["django/core<br/>65 files"]
  dir_django_db["django/db<br/>107 files"]
  dir_django_dispatch["django/dispatch<br/>2 files"]
  dir_django_forms["django/forms<br/>9 files"]
  dir_django_http["django/http<br/>4 files"]
  dir_django_middleware["django/middleware<br/>5 files"]
  dir_django_template["django/template<br/>17 files"]
  dir_django_templatetags["django/templatetags<br/>1 file"]
  dir_django_urls["django/urls<br/>7 files"]
  dir_django_utils["django/utils<br/>40 files"]
  dir_django_views["django/views<br/>14 files"]
  dir_django -.-> dir_django_apps
  dir_django -.-> dir_django_conf
  dir_django -.->|2| dir_django_urls
  dir_django -.->|5| dir_django_utils
  dir_django_apps -.->|2| dir_django_conf
  dir_django_conf -.->|4| dir_django_urls
  dir_django_conf -->|3| dir_django_utils
  dir_django_conf -->|4| dir_django_views
  dir_django_contrib -->|35| dir_django_conf
  dir_django_contrib -->|84| dir_django_core
  dir_django_contrib -->|146| dir_django_utils
  dir_django_core -->|4| dir_django
  dir_django_core -.->|7| dir_django_apps
  dir_django_core -.->|32| dir_django_conf
  dir_django_core -.->|23| dir_django_db
  dir_django_core -.-> dir_django_middleware
  dir_django_core -.->|2| dir_django_template
  dir_django_core -.->|5| dir_django_urls
  dir_django_core -.->|76| dir_django_utils
  dir_django_db -->|7| dir_django
  dir_django_db -->|15| dir_django_apps
  dir_django_db -.->|24| dir_django_conf
  dir_django_db -.->|56| dir_django_core
  dir_django_db -->|2| dir_django_dispatch
  dir_django_db -->|4| dir_django_forms
  dir_django_db -->|98| dir_django_utils
  dir_django_dispatch -.-> dir_django_conf
  dir_django_forms -->|2| dir_django_conf
  dir_django_forms -->|9| dir_django_core
  dir_django_forms -.->|5| dir_django_db
  dir_django_forms -.->|3| dir_django_template
  dir_django_forms -->|25| dir_django_utils
  dir_django_http -->|3| dir_django_conf
  dir_django_http -->|10| dir_django_core
  dir_django_http -->|13| dir_django_utils
  dir_django_middleware -->|3| dir_django_conf
  dir_django_middleware -->|13| dir_django_utils
  dir_django_template -->|2| dir_django_apps
  dir_django_template -->|5| dir_django_conf
  dir_django_template -->|5| dir_django_core
  dir_django_template -.-> dir_django_forms
  dir_django_template -->|2| dir_django_http
  dir_django_template -->|3| dir_django_middleware
  dir_django_template -->|40| dir_django_utils
  dir_django_templatetags -.-> dir_django_conf
  dir_django_templatetags -.-> dir_django_contrib
  dir_django_urls -.->|2| dir_django_conf
  dir_django_urls -->|5| dir_django_core
  dir_django_urls -->|9| dir_django_utils
  dir_django_urls -.->|2| dir_django_views
  dir_django_utils -.->|3| dir_django
  dir_django_utils -.->|4| dir_django_apps
  dir_django_utils -.->|12| dir_django_conf
  dir_django_utils -.->|15| dir_django_core
  dir_django_utils -.-> dir_django_db
  dir_django_utils -.-> dir_django_urls
  dir_django_views -->|10| dir_django_http
  dir_django_views -->|8| dir_django_template
  dir_django_views -->|3| dir_django_urls
  dir_django_views -->|20| dir_django_utils
  linkStyle 0,1,2,3,4,5,12,13,14,15,16,17,18,21,22,26,29,30,40,44,45,46,49,50,51,52,53,54,55 stroke:#f57c00,stroke-width:2px
  linkStyle 6,7,8,9,10,11,19,20,23,24,25,27,28,31,32,33,34,35,36,37,38,39,41,42,43,47,48,56,57,58,59 stroke:#f57c00,stroke-width:2px
```

> Grouped by folder to stay readable: 15 folders; numbers on arrows count the file-level imports they stand for.
> Arrows into `django`, `django/apps`, `django/conf`, `django/core`, `django/db`, `django/dispatch`, `django/http`, `django/template`, `django/urls`, `django/utils` are not drawn: most folders import them, and drawing every arrow would hide the structure.
> 23 less important dependencies are not drawn (cycles are always kept first).
> Orange arrows (dotted when the import itself is deferred): circular dependencies that only close through an import inside a function, a type-only import or a dynamic import.

> 📌 This diagram shows the high-level execution flow.<br>For the complete flow, see [**flow/flow-full.md**](./flow/FLOW-full.md)<br>Raw Mermaid: [flow/flow-full.mmd](./flow/FLOW-full.mmd)<br>Every file and import, ungrouped (for tools and AI): [flow/flow-complete.mmd](./flow/flow-complete.mmd)<br>Interactive explorer: run `gnost open flow` (the page is `flow.html` in this folder; it is rebuilt, not committed)

## Recommended Reading Order

### Start Here

- `django/__main__.py`
- `django/contrib/admin/apps.py`
- `django/contrib/admin/migrations/0001_initial.py`
- `django/contrib/admin/migrations/0002_logentry_remove_auto_add.py`
- `django/contrib/admin/migrations/0003_logentry_add_action_flag_choices.py`
- `django/contrib/admin/templatetags/admin_filters.py`
- `django/contrib/admin/templatetags/admin_modify.py`
- `django/contrib/admin/templatetags/log.py`
- `django/contrib/admindocs/apps.py`
- `django/contrib/admindocs/middleware.py`
- `django/contrib/admindocs/urls.py`
- `django/contrib/auth/admin.py`
- `django/contrib/auth/apps.py`
- `django/contrib/auth/context_processors.py`
- `django/contrib/auth/handlers/modwsgi.py`
- _...and 150 more (closest to an entry point listed first)_

### Core Logic

- `django/__init__.py`
- `django/apps/__init__.py`
- `django/conf/__init__.py`
- `django/conf/urls/i18n.py`
- `django/conf/urls/static.py`
- `django/contrib/admin/__init__.py`
- `django/contrib/admin/checks.py`
- `django/contrib/admin/models.py`
- `django/contrib/admin/options.py`
- `django/contrib/admin/templatetags/base.py`
- `django/contrib/admin/utils.py`
- `django/contrib/admindocs/utils.py`
- `django/contrib/admindocs/views.py`
- `django/contrib/auth/__init__.py`
- `django/contrib/auth/backends.py`
- _...and 453 more (closest to an entry point listed first)_

### Supporting / Leaf Code

- `django/conf/global_settings.py`
- `django/contrib/__init__.py`
- `django/contrib/admindocs/__init__.py`
- `django/contrib/flatpages/__init__.py`
- `django/contrib/gis/__init__.py`
- `django/contrib/messages/constants.py`
- `django/contrib/staticfiles/__init__.py`
- `django/core/__init__.py`
- `django/core/cache/utils.py`
- `django/db/backends/base/client.py`
- `django/db/backends/ddl_references.py`
- `django/db/backends/postgresql/psycopg_any.py`
- `django/db/migrations/optimizer.py`
- `django/middleware/__init__.py`
- `django/template/context.py`
- _...and 39 more (closest to an entry point listed first)_

## 📘 First Files to Read
- **`django/db/models/__init__.py`**
  - Core logic file referenced by multiple execution paths
- **`django/conf/__init__.py`**
  - Core logic file referenced by multiple execution paths
- **`django/core/management/base.py`**
  - Core logic file referenced by multiple execution paths
- **`django/utils/translation/__init__.py`**
  - Core logic file referenced by multiple execution paths
- **`django/core/checks/__init__.py`**
  - Core logic file referenced by multiple execution paths
- **`django/urls/__init__.py`**
  - Core logic file referenced by multiple execution paths
- **`django/__init__.py`**
  - Core logic file referenced by multiple execution paths
- **`django/template/__init__.py`**
  - Core logic file referenced by multiple execution paths
- **`django/contrib/auth/__init__.py`**
  - Core logic file referenced by multiple execution paths
- **`django/contrib/admin/__init__.py`**
  - Core logic file referenced by multiple execution paths

## ⚠️ Caution Areas
### `django/contrib/admin/options.py`
- **Type:** circular_dependency
- **Severity:** 5
- **Caution score:** 99.8/100
- Part of an import-time circular dependency; a function with complexity 41; 2,657 lines of code
### `django/db/models/fields/__init__.py`
- **Type:** circular_dependency
- **Severity:** 5
- **Caution score:** 99.8/100
- Part of an import-time circular dependency; 2,595 lines of code; imported by 23 files
### `django/db/models/base.py`
- **Type:** circular_dependency
- **Severity:** 5
- **Caution score:** 99.7/100
- Part of an import-time circular dependency; a function with complexity 74; 2,343 lines of code
### `django/db/models/expressions.py`
- **Type:** circular_dependency
- **Severity:** 5
- **Caution score:** 99.7/100
- Part of an import-time circular dependency; imported by 37 files; 1,878 lines of code
### `django/db/models/query.py`
- **Type:** circular_dependency
- **Severity:** 5
- **Caution score:** 99.7/100
- Part of an import-time circular dependency; a function with complexity 35; 2,840 lines of code
### `django/db/models/fields/related.py`
- **Type:** circular_dependency
- **Severity:** 5
- **Caution score:** 99.6/100
- Part of an import-time circular dependency; a function with complexity 37; 1,989 lines of code
### `django/db/models/sql/query.py`
- **Type:** circular_dependency
- **Severity:** 5
- **Caution score:** 99.6/100
- Part of an import-time circular dependency; a function with complexity 44; 2,787 lines of code
### `django/db/models/__init__.py`
- **Type:** circular_dependency
- **Severity:** 5
- **Caution score:** 98.8/100
- Part of an import-time circular dependency; imported by 115 files; imports 21 project files
### `django/db/models/options.py`
- **Type:** circular_dependency
- **Severity:** 5
- **Caution score:** 98.8/100
- Part of an import-time circular dependency; 948 lines of code; 6 except blocks that neither log nor re-raise
### `django/db/models/constraints.py`
- **Type:** circular_dependency
- **Severity:** 5
- **Caution score:** 98.6/100
- Part of an import-time circular dependency; a function with complexity 33; 654 lines of code

## Change Hotspots

Files that changed most in the last 365 days (1013 commits). A file that changes often and is touched by many people is where merge conflicts and regressions tend to start.

| File | Commits | Authors | Last 90 days | Last change |
|---|---:|---:|---:|---|
| `django/db/models/sql/query.py` | 20 | 13 | 6 | 2026-12-08 |
| `django/db/models/query.py` | 24 | 17 | 4 | 2026-11-16 |
| `django/template/base.py` | 11 | 10 | 3 | 2026-11-23 |
| `django/contrib/admin/options.py` | 30 | 18 | 2 | 2026-11-11 |
| `django/http/request.py` | 9 | 9 | 4 | 2026-12-09 |
| `django/http/response.py` | 12 | 11 | 2 | 2026-11-01 |
| `django/db/backends/postgresql/features.py` | 9 | 7 | 3 | 2026-12-28 |
| `django/contrib/admin/utils.py` | 10 | 9 | 2 | 2026-11-04 |
| `django/db/models/expressions.py` | 10 | 8 | 2 | 2026-12-02 |
| `django/db/backends/oracle/features.py` | 9 | 5 | 4 | 2026-12-14 |
| `django/db/backends/base/features.py` | 10 | 6 | 2 | 2026-12-28 |
| `scripts/pr_quality/check_pr.py` | 9 | 5 | 3 | 2026-10-19 |
| `django/db/models/query_utils.py` | 7 | 7 | 3 | 2026-10-22 |
| `django/db/models/lookups.py` | 7 | 6 | 3 | 2026-11-18 |
| `django/contrib/admin/views/main.py` | 8 | 7 | 2 | 2026-12-01 |

_Lines changed are not shown: this copy of the repository has no file contents (a partial clone), so added and removed lines cannot be counted, and a renamed file counts as a new file._

## Risky and Changing

Files that are fragile to change (high caution score) and also change often. Start here when adding tests or reviewing changes. Risk = caution score scaled by how much the file changes.

| File | Risk | Caution | Change activity | Why fragile | Commits | Authors |
|---|---:|---:|---:|---|---:|---:|
| `django/db/models/sql/query.py` | 98.9 | 99.6 | 99.3 | circular import, complex code | 20 | 13 |
| `django/db/models/query.py` | 98.8 | 99.7 | 99.1 | circular import, complex code | 24 | 17 |
| `django/contrib/admin/options.py` | 95.4 | 99.8 | 95.6 | circular import, complex code | 30 | 18 |
| `django/db/models/expressions.py` | 92.1 | 99.7 | 92.4 | circular import, many files depend on it | 10 | 8 |
| `django/template/base.py` | 90.9 | 94.3 | 96.4 | large file, errors swallowed silently | 11 | 10 |
| `django/contrib/admin/utils.py` | 87.2 | 94.1 | 92.7 | complex code, imports many files | 10 | 9 |
| `django/db/models/query_utils.py` | 86.7 | 96.6 | 89.7 | circular import, many files depend on it | 7 | 7 |
| `django/db/models/lookups.py` | 86.2 | 96.7 | 89.1 | circular import, large file | 7 | 6 |
| `django/db/models/fields/__init__.py` | 83.5 | 99.8 | 83.7 | circular import, large file | 9 | 8 |
| `django/db/models/sql/compiler.py` | 83.3 | 95.9 | 86.9 | complex code, large file | 16 | 8 |

## 🔁 Circular Dependencies

10 import-time, 13 deferred. Import-time cycles load as the modules start and can fail there; deferred ones go through an import inside a function, a type-only import or a dynamic `import()` and are usually intentional.

### Import-time

- `django/db/models/__init__.py` → `django/db/models/base.py` → `django/db/models/__init__.py` _(group of 35 files)_
- `django/core/checks/__init__.py` → `django/core/checks/async_checks.py` → `django/core/checks/__init__.py` _(group of 15 files)_
- `django/contrib/gis/geos/__init__.py` → `django/contrib/gis/geos/collections.py` → `django/contrib/gis/geos/__init__.py` _(group of 9 files)_
- `django/contrib/admin/__init__.py` → `django/contrib/admin/options.py` → `django/contrib/admin/__init__.py` _(group of 6 files)_
- `django/contrib/messages/__init__.py` → `django/contrib/messages/api.py` → `django/contrib/messages/__init__.py` _(group of 4 files)_
- `django/db/backends/oracle/base.py` → `django/db/backends/oracle/operations.py` → `django/db/backends/oracle/base.py` _(group of 3 files)_
- `django/db/backends/sqlite3/base.py` → `django/db/backends/sqlite3/features.py` → `django/db/backends/sqlite3/base.py` _(group of 3 files)_
- `django/template/__init__.py` → `django/template/autoreload.py` → `django/template/__init__.py` _(group of 3 files)_
- `django/core/mail/__init__.py` → `django/core/mail/handler.py` → `django/core/mail/__init__.py`
- `django/db/backends/postgresql/base.py` → `django/db/backends/postgresql/introspection.py` → `django/db/backends/postgresql/base.py`

### Deferred

- `django/__init__.py` → `django/apps/__init__.py` → `django/apps/config.py` → `django/conf/__init__.py` → `django/utils/warnings.py` → `django/__init__.py` _(group of 182 files)_
- `django/contrib/gis/gdal/geometries.py` → `django/contrib/gis/geos/__init__.py` → `django/contrib/gis/geos/geometry.py` → `django/contrib/gis/gdal/__init__.py` → `django/contrib/gis/gdal/geometries.py` _(group of 16 files)_
- `django/contrib/admin/checks.py` → `django/contrib/admin/__init__.py` → `django/contrib/admin/options.py` → `django/contrib/admin/checks.py` _(group of 14 files)_
- `django/contrib/postgres/expressions.py` → `django/contrib/postgres/fields/__init__.py` → `django/contrib/postgres/fields/array.py` → `django/contrib/postgres/lookups.py` → `django/contrib/postgres/expressions.py` _(group of 7 files)_
- `django/db/backends/oracle/client.py` → `django/db/backends/oracle/utils.py` → `django/db/backends/oracle/base.py` → `django/db/backends/oracle/client.py` _(group of 4 files)_
- `django/tasks/__init__.py` → `django/tasks/base.py` → `django/tasks/__init__.py` _(group of 4 files)_
- `django/contrib/auth/__init__.py` → `django/contrib/auth/models.py` → `django/contrib/auth/__init__.py` _(group of 3 files)_
- `django/contrib/auth/decorators.py` → `django/contrib/auth/views.py` → `django/contrib/auth/decorators.py`
- `django/contrib/flatpages/models.py` → `django/contrib/flatpages/views.py` → `django/contrib/flatpages/models.py`
- `django/contrib/gis/db/models/fields.py` → `django/contrib/gis/db/models/lookups.py` → `django/contrib/gis/db/models/fields.py`
- _...and 3 more_
## Key Execution Paths

To understand specific scenarios, see the entry-based execution paths:

- 📍 [Entry-based Paths](flow/entry-paths.md)

- 🧭 [folder-based Paths](flow/folder-paths.md)

(Whole system: [flow/FLOW-full.md](flow/FLOW-full.md). For a small project it is the same as [flow/flow-complete.mmd](flow/flow-complete.mmd), every file and import; for a big one FLOW-full groups them by folder to stay readable. Interactive: `gnost open flow`.)

---

<sub>Generated by [GNOST](https://gnost.readthedocs.io) 0.12.0rc1. Try it on your own code: `uvx gnost onboard .`</sub>
