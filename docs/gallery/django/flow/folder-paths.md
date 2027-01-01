# Keyword-based Execution Paths

These diagrams show execution flows related to key features, auto-detected from the project structure.

## Feature: `auth`

### Representative Paths

#### Path Group 1

```mermaid
flowchart LR
  dir_django["django<br/>1 file"]
  dir_django_apps["django/apps<br/>3 files"]
  dir_django_conf["django/conf<br/>2 files"]
  dir_django_conf_locale["django/conf/locale<br/>1 file"]
  dir_django_conf_urls["django/conf/urls<br/>1 file"]
  dir_django_contrib["django/contrib<br/>1 file"]
  dir_django_contrib_auth["django/contrib/auth<br/>8 files"]
  dir_django_contrib_contenttypes["django/contrib/contenttypes<br/>1 file"]
  dir_django_contrib_staticfiles["django/contrib/staticfiles<br/>2 files"]
  dir_django_core["django/core<br/>5 files"]
  dir_django_core_cache["django/core/cache<br/>3 files"]
  dir_django_core_checks["django/core/checks<br/>17 files"]
  dir_django_core_files["django/core/files<br/>15 files"]
  dir_django_core_mail["django/core/mail<br/>6 files"]
  dir_django_core_management["django/core/management<br/>3 files"]
  dir_django_core_serializers["django/core/serializers<br/>4 files"]
  dir_django_db["django/db<br/>3 files"]
  dir_django_db_backends["django/db/backends<br/>3 files"]
  dir_django_db_migrations["django/db/migrations<br/>14 files"]
  dir_django_db_models["django/db/models<br/>44 files"]
  dir_django_dispatch["django/dispatch<br/>2 files"]
  dir_django_forms["django/forms<br/>9 files"]
  dir_django_http["django/http<br/>5 files"]
  dir_django_middleware["django/middleware<br/>2 files"]
  dir_django_template["django/template<br/>10 files"]
  dir_django_template_backends["django/template/backends<br/>4 files"]
  dir_django_templatetags["django/templatetags<br/>1 file"]
  dir_django_urls["django/urls<br/>7 files"]
  dir_django_utils["django/utils<br/>37 files"]
  dir_django_utils_translation["django/utils/translation<br/>5 files"]
  dir_django_views["django/views<br/>2 files"]
  dir_django_views_decorators["django/views/decorators<br/>2 files"]
  dir_django_views_generic["django/views/generic<br/>1 file"]
  dir_django_conf -.-> dir_django_urls
  dir_django_conf --> dir_django_utils
  dir_django_conf_urls --> dir_django_views
  dir_django_contrib_auth --> dir_django_apps
  dir_django_contrib_auth --> dir_django_conf
  dir_django_contrib_auth --> dir_django_contrib
  dir_django_contrib_auth --> dir_django_contrib_contenttypes
  dir_django_contrib_auth -->|4| dir_django_core
  dir_django_contrib_auth --> dir_django_core_mail
  dir_django_contrib_auth --> dir_django_db
  dir_django_contrib_auth -->|2| dir_django_db_models
  dir_django_contrib_auth --> dir_django_dispatch
  dir_django_contrib_auth --> dir_django_middleware
  dir_django_contrib_auth --> dir_django_utils_translation
  dir_django_contrib_auth --> dir_django_views_decorators
  dir_django_core -->|2| dir_django_utils
  dir_django_core_checks --> dir_django_core_cache
  dir_django_core_checks -.-> dir_django_core_management
  dir_django_core_checks -.-> dir_django_template
  dir_django_core_checks --> dir_django_utils
  dir_django_core_files --> dir_django_utils
  dir_django_core_mail -->|2| dir_django_utils
  dir_django_core_management -.-> dir_django_db_migrations
  dir_django_db -.-> dir_django_db_backends
  dir_django_db --> dir_django_utils
  dir_django_db_migrations --> dir_django_utils
  dir_django_db_models --> dir_django
  dir_django_db_models --> dir_django_core_checks
  dir_django_db_models -->|4| dir_django_core_files
  dir_django_db_models --> dir_django_db
  dir_django_db_models -.->|2| dir_django_db_backends
  dir_django_db_models --> dir_django_forms
  dir_django_db_models -->|6| dir_django_utils
  dir_django_forms --> dir_django_template
  dir_django_forms -.-> dir_django_template_backends
  dir_django_forms --> dir_django_templatetags
  dir_django_forms --> dir_django_utils
  dir_django_http --> dir_django_core
  dir_django_http --> dir_django_core_files
  dir_django_middleware --> dir_django_http
  dir_django_middleware -->|3| dir_django_utils
  dir_django_template -.-> dir_django_template_backends
  dir_django_template --> dir_django_utils
  dir_django_templatetags -.-> dir_django_contrib_staticfiles
  dir_django_urls -.-> dir_django_conf_urls
  dir_django_urls -.-> dir_django_views
  dir_django_utils --> dir_django_core_cache
  dir_django_utils --> dir_django_core_management
  dir_django_utils -.-> dir_django_core_serializers
  dir_django_utils_translation -.-> dir_django_conf_locale
  dir_django_utils_translation --> dir_django_template
  dir_django_utils_translation -->|3| dir_django_utils
  dir_django_views --> dir_django_views_decorators
  dir_django_views --> dir_django_views_generic
  dir_django_views_generic --> dir_django_template
  linkStyle 0,17,18,22,30,34,41,43,44,45,48 stroke:#f57c00,stroke-width:2px
  linkStyle 1,2,15,16,19,20,21,24,25,26,27,28,29,31,32,33,35,36,37,38,39,40,42,46,50,51,52,53,54 stroke:#f57c00,stroke-width:2px
```
**Execution chain:** django/contrib/auth/context_processors.py → django/contrib/auth/models.py → django/db/models/__init__.py → django/db/models/base.py → django/core/checks/__init__.py → django/core/checks/commands.py → django/core/management/__init__.py → django/core/management/base.py → django/db/migrations/executor.py → django/db/migrations/__init__.py → django/db/migrations/operations/__init__.py → django/db/migrations/operations/fields.py → django/db/migrations/operations/base.py

#### Path Group 2

```mermaid
flowchart LR
  dir_django["django<br/>1 file"]
  dir_django_apps["django/apps<br/>3 files"]
  dir_django_conf["django/conf<br/>2 files"]
  dir_django_conf_urls["django/conf/urls<br/>1 file"]
  dir_django_contrib_auth_handlers["django/contrib/auth/handlers<br/>1 file"]
  dir_django_core_cache_backends["django/core/cache/backends<br/>1 file"]
  dir_django_core_checks["django/core/checks<br/>13 files"]
  dir_django_core_checks_compatibility["django/core/checks/compatibility<br/>1 file"]
  dir_django_core_checks_security["django/core/checks/security<br/>3 files"]
  dir_django_core_files["django/core/files<br/>2 files"]
  dir_django_core_mail["django/core/mail<br/>6 files"]
  dir_django_core_management["django/core/management<br/>3 files"]
  dir_django_db_migrations["django/db/migrations<br/>9 files"]
  dir_django_db_migrations_operations["django/db/migrations/operations<br/>5 files"]
  dir_django_template["django/template<br/>6 files"]
  dir_django_urls["django/urls<br/>7 files"]
  dir_django_utils["django/utils<br/>12 files"]
  dir_django_views["django/views<br/>2 files"]
  dir_django_views_decorators["django/views/decorators<br/>1 file"]
  dir_django_views_generic["django/views/generic<br/>1 file"]
  dir_django -.-> dir_django_apps
  dir_django -.-> dir_django_conf
  dir_django -.-> dir_django_urls
  dir_django -.->|2| dir_django_utils
  dir_django_conf -->|3| dir_django_utils
  dir_django_conf_urls --> dir_django_views
  dir_django_contrib_auth_handlers --> dir_django
  dir_django_core_cache_backends -->|2| dir_django_core_files
  dir_django_core_cache_backends --> dir_django_utils
  dir_django_core_checks --> dir_django_core_cache_backends
  dir_django_core_checks ==> dir_django_core_checks_compatibility
  dir_django_core_checks ==>|3| dir_django_core_checks_security
  dir_django_core_checks -.-> dir_django_core_management
  dir_django_core_checks_security --> dir_django_utils
  dir_django_core_management -.-> dir_django_db_migrations
  dir_django_db_migrations --> dir_django_db_migrations_operations
  dir_django_db_migrations_operations --> dir_django_utils
  dir_django_urls -.-> dir_django_conf_urls
  dir_django_urls -->|2| dir_django_core_checks
  dir_django_urls -.-> dir_django_views
  dir_django_utils --> dir_django_core_mail
  dir_django_utils --> dir_django_core_management
  dir_django_views -->|2| dir_django_template
  dir_django_views --> dir_django_views_decorators
  dir_django_views --> dir_django_views_generic
  dir_django_views_generic --> dir_django_template
  linkStyle 0,1,2,3,12,14,17,19 stroke:#f57c00,stroke-width:2px
  linkStyle 4,5,8,9,13,15,16,18,20,22,23,24,25 stroke:#f57c00,stroke-width:2px
  linkStyle 10,11 stroke:#d32f2f,stroke-width:3px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class dir_django_core_checks,dir_django_core_checks_compatibility,dir_django_core_checks_security cycle
```
**Execution chain:** django/contrib/auth/handlers/modwsgi.py → django/__init__.py → django/urls/__init__.py → django/urls/resolvers.py → django/core/checks/__init__.py → django/core/checks/commands.py → django/core/management/__init__.py → django/core/management/base.py → django/db/migrations/executor.py → django/db/migrations/__init__.py → django/db/migrations/operations/__init__.py → django/db/migrations/operations/fields.py → django/db/migrations/operations/base.py

### Combined Flow (All `auth` Paths)

```mermaid
flowchart LR
  dir_django["django<br/>2 files"]
  dir_django_apps["django/apps<br/>3 files"]
  dir_django_conf["django/conf<br/>4 files"]
  dir_django_contrib["django/contrib<br/>87 files"]
  dir_django_core["django/core<br/>58 files"]
  dir_django_db["django/db<br/>64 files"]
  dir_django_dispatch["django/dispatch<br/>2 files"]
  dir_django_forms["django/forms<br/>9 files"]
  dir_django_http["django/http<br/>5 files"]
  dir_django_middleware["django/middleware<br/>3 files"]
  dir_django_template["django/template<br/>15 files"]
  dir_django_templatetags["django/templatetags<br/>1 file"]
  dir_django_urls["django/urls<br/>7 files"]
  dir_django_utils["django/utils<br/>43 files"]
  dir_django_views["django/views<br/>15 files"]
  dir_django -.-> dir_django_apps
  dir_django -.-> dir_django_conf
  dir_django -.-> dir_django_urls
  dir_django -.->|2| dir_django_utils
  dir_django_conf -.-> dir_django_urls
  dir_django_conf -->|3| dir_django_utils
  dir_django_conf --> dir_django_views
  dir_django_contrib -->|7| dir_django
  dir_django_contrib -->|4| dir_django_apps
  dir_django_contrib -->|4| dir_django_conf
  dir_django_contrib -.->|57| dir_django_db
  dir_django_contrib -->|2| dir_django_dispatch
  dir_django_contrib -->|6| dir_django_forms
  dir_django_contrib -->|3| dir_django_http
  dir_django_contrib -->|2| dir_django_middleware
  dir_django_contrib -->|2| dir_django_urls
  dir_django_contrib -->|12| dir_django_views
  dir_django_core --> dir_django
  dir_django_core -.->|2| dir_django_db
  dir_django_core --> dir_django_dispatch
  dir_django_core -.-> dir_django_middleware
  dir_django_core -.-> dir_django_template
  dir_django_core -->|16| dir_django_utils
  dir_django_core --> dir_django_views
  dir_django_db --> dir_django
  dir_django_db --> dir_django_apps
  dir_django_db --> dir_django_conf
  dir_django_db -.->|12| dir_django_core
  dir_django_db -->|2| dir_django_forms
  dir_django_db -->|29| dir_django_utils
  dir_django_dispatch --> dir_django_utils
  dir_django_forms --> dir_django_core
  dir_django_forms --> dir_django_db
  dir_django_forms -.->|3| dir_django_template
  dir_django_forms --> dir_django_templatetags
  dir_django_forms -->|4| dir_django_utils
  dir_django_http -->|5| dir_django_core
  dir_django_middleware --> dir_django_http
  dir_django_middleware -->|5| dir_django_utils
  dir_django_template -.-> dir_django_forms
  dir_django_template -->|3| dir_django_utils
  dir_django_templatetags -.-> dir_django_contrib
  dir_django_urls -.-> dir_django_conf
  dir_django_urls -->|2| dir_django_core
  dir_django_urls --> dir_django_http
  dir_django_urls -->|3| dir_django_utils
  dir_django_urls -.-> dir_django_views
  dir_django_utils -->|2| dir_django
  dir_django_utils -.-> dir_django_apps
  dir_django_utils -.-> dir_django_conf
  dir_django_utils -.->|5| dir_django_core
  dir_django_utils -.-> dir_django_middleware
  dir_django_utils --> dir_django_template
  dir_django_views --> dir_django_forms
  dir_django_views --> dir_django_middleware
  dir_django_views -->|4| dir_django_template
  dir_django_views -->|3| dir_django_utils
  linkStyle 0,1,2,3,4,18,20,21,27,33,39,41,42,46,48,50 stroke:#f57c00,stroke-width:2px
  linkStyle 5,6,17,19,22,24,25,26,28,29,30,31,32,34,35,36,37,38,40,43,44,45,47,52,55,56 stroke:#f57c00,stroke-width:2px
```

## Feature: `backends`

### Representative Paths

#### Path Group 1

```mermaid
flowchart LR
  dir_django["django<br/>1 file"]
  dir_django_apps["django/apps<br/>3 files"]
  dir_django_conf["django/conf<br/>2 files"]
  dir_django_conf_locale["django/conf/locale<br/>1 file"]
  dir_django_conf_urls["django/conf/urls<br/>1 file"]
  dir_django_contrib_staticfiles["django/contrib/staticfiles<br/>2 files"]
  dir_django_core["django/core<br/>5 files"]
  dir_django_core_cache["django/core/cache<br/>4 files"]
  dir_django_core_checks["django/core/checks<br/>17 files"]
  dir_django_core_files["django/core/files<br/>15 files"]
  dir_django_core_mail["django/core/mail<br/>6 files"]
  dir_django_core_management["django/core/management<br/>3 files"]
  dir_django_core_serializers["django/core/serializers<br/>4 files"]
  dir_django_db["django/db<br/>3 files"]
  dir_django_db_backends["django/db/backends<br/>3 files"]
  dir_django_db_migrations["django/db/migrations<br/>14 files"]
  dir_django_db_models["django/db/models<br/>44 files"]
  dir_django_dispatch["django/dispatch<br/>2 files"]
  dir_django_forms["django/forms<br/>9 files"]
  dir_django_http["django/http<br/>5 files"]
  dir_django_middleware["django/middleware<br/>2 files"]
  dir_django_template["django/template<br/>10 files"]
  dir_django_template_backends["django/template/backends<br/>4 files"]
  dir_django_templatetags["django/templatetags<br/>1 file"]
  dir_django_urls["django/urls<br/>7 files"]
  dir_django_utils["django/utils<br/>37 files"]
  dir_django_utils_translation["django/utils/translation<br/>5 files"]
  dir_django_views["django/views<br/>2 files"]
  dir_django_views_decorators["django/views/decorators<br/>1 file"]
  dir_django_views_generic["django/views/generic<br/>1 file"]
  dir_django -.-> dir_django_utils
  dir_django_apps -.-> dir_django_conf
  dir_django_conf -.-> dir_django_urls
  dir_django_conf_urls --> dir_django_views
  dir_django_core -->|2| dir_django_utils
  dir_django_core_cache --> dir_django_core
  dir_django_core_cache -->|2| dir_django_core_files
  dir_django_core_cache -->|4| dir_django_utils
  dir_django_core_checks -->|2| dir_django_core_cache
  dir_django_core_checks -.-> dir_django_core_management
  dir_django_core_checks --> dir_django_db
  dir_django_core_checks -.->|2| dir_django_db_models
  dir_django_core_checks -.-> dir_django_middleware
  dir_django_core_checks --> dir_django_utils
  dir_django_core_mail -->|2| dir_django_utils
  dir_django_core_management -.-> dir_django_db_migrations
  dir_django_db -.-> dir_django_db_backends
  dir_django_db_migrations --> dir_django_utils
  dir_django_db_models -->|2| dir_django_core_files
  dir_django_db_models --> dir_django_db
  dir_django_db_models -.->|2| dir_django_db_backends
  dir_django_db_models --> dir_django_forms
  dir_django_db_models -->|5| dir_django_utils
  dir_django_forms -.-> dir_django_template_backends
  dir_django_forms --> dir_django_templatetags
  dir_django_http -->|2| dir_django_core
  dir_django_http -->|2| dir_django_core_files
  dir_django_http --> dir_django_core_serializers
  dir_django_middleware --> dir_django_utils
  dir_django_template -.-> dir_django_forms
  dir_django_template -.-> dir_django_template_backends
  dir_django_template -->|3| dir_django_utils
  dir_django_templatetags -.-> dir_django_contrib_staticfiles
  dir_django_urls -.-> dir_django_conf_urls
  dir_django_urls -->|2| dir_django_core_checks
  dir_django_urls --> dir_django_http
  dir_django_urls -->|2| dir_django_utils
  dir_django_urls --> dir_django_utils_translation
  dir_django_urls -.-> dir_django_views
  dir_django_utils --> dir_django
  dir_django_utils -.-> dir_django_apps
  dir_django_utils -->|2| dir_django_core
  dir_django_utils --> dir_django_core_mail
  dir_django_utils --> dir_django_core_management
  dir_django_utils --> dir_django_dispatch
  dir_django_utils -.-> dir_django_middleware
  dir_django_utils_translation -.-> dir_django_conf_locale
  dir_django_utils_translation --> dir_django_template
  dir_django_utils_translation -->|2| dir_django_utils
  dir_django_views -->|2| dir_django_template
  dir_django_views --> dir_django_views_decorators
  dir_django_views --> dir_django_views_generic
  dir_django_views_generic --> dir_django_template
  linkStyle 0,1,2,9,11,12,15,20,23,29,30,32,33,38,40 stroke:#f57c00,stroke-width:2px
  linkStyle 3,4,7,8,10,13,14,17,18,19,21,22,24,25,26,27,28,31,34,35,36,37,39,41,42,44,47,48,49,50,51,52 stroke:#f57c00,stroke-width:2px
```
**Execution chain:** django/core/cache/backends/dummy.py → django/core/cache/backends/base.py → django/utils/module_loading.py → django/apps/__init__.py → django/apps/config.py → django/conf/__init__.py → django/urls/__init__.py → django/urls/resolvers.py → django/core/checks/__init__.py → django/core/checks/commands.py → django/core/management/__init__.py → django/core/management/base.py → django/db/migrations/executor.py → django/db/migrations/__init__.py → django/db/migrations/operations/__init__.py → django/db/migrations/operations/fields.py → django/db/migrations/operations/base.py

#### Path Group 2

```mermaid
flowchart LR
  dir_django["django<br/>1 file"]
  dir_django_apps["django/apps<br/>3 files"]
  dir_django_conf["django/conf<br/>2 files"]
  dir_django_conf_locale["django/conf/locale<br/>1 file"]
  dir_django_conf_urls["django/conf/urls<br/>1 file"]
  dir_django_contrib_staticfiles["django/contrib/staticfiles<br/>2 files"]
  dir_django_core["django/core<br/>5 files"]
  dir_django_core_cache["django/core/cache<br/>4 files"]
  dir_django_core_checks["django/core/checks<br/>17 files"]
  dir_django_core_files["django/core/files<br/>15 files"]
  dir_django_core_mail["django/core/mail<br/>6 files"]
  dir_django_core_management["django/core/management<br/>3 files"]
  dir_django_core_serializers["django/core/serializers<br/>4 files"]
  dir_django_db["django/db<br/>3 files"]
  dir_django_db_backends["django/db/backends<br/>3 files"]
  dir_django_db_migrations["django/db/migrations<br/>14 files"]
  dir_django_db_models["django/db/models<br/>44 files"]
  dir_django_dispatch["django/dispatch<br/>2 files"]
  dir_django_forms["django/forms<br/>9 files"]
  dir_django_http["django/http<br/>5 files"]
  dir_django_middleware["django/middleware<br/>2 files"]
  dir_django_template["django/template<br/>10 files"]
  dir_django_template_backends["django/template/backends<br/>4 files"]
  dir_django_templatetags["django/templatetags<br/>1 file"]
  dir_django_urls["django/urls<br/>7 files"]
  dir_django_utils["django/utils<br/>37 files"]
  dir_django_utils_translation["django/utils/translation<br/>5 files"]
  dir_django_views["django/views<br/>2 files"]
  dir_django_views_decorators["django/views/decorators<br/>1 file"]
  dir_django_views_generic["django/views/generic<br/>1 file"]
  dir_django -.-> dir_django_utils
  dir_django_apps -.-> dir_django_conf
  dir_django_conf -.-> dir_django_urls
  dir_django_conf_urls --> dir_django_views
  dir_django_core -->|2| dir_django_utils
  dir_django_core_cache --> dir_django_core
  dir_django_core_cache -->|2| dir_django_core_files
  dir_django_core_cache -->|4| dir_django_utils
  dir_django_core_checks -->|2| dir_django_core_cache
  dir_django_core_checks -.-> dir_django_core_management
  dir_django_core_checks --> dir_django_db
  dir_django_core_checks -.->|2| dir_django_db_models
  dir_django_core_checks -.-> dir_django_middleware
  dir_django_core_checks --> dir_django_utils
  dir_django_core_mail -->|2| dir_django_utils
  dir_django_core_management -.-> dir_django_db_migrations
  dir_django_db -.-> dir_django_db_backends
  dir_django_db_migrations --> dir_django_utils
  dir_django_db_models -->|2| dir_django_core_files
  dir_django_db_models --> dir_django_db
  dir_django_db_models -.->|2| dir_django_db_backends
  dir_django_db_models --> dir_django_forms
  dir_django_db_models -->|5| dir_django_utils
  dir_django_forms -.-> dir_django_template_backends
  dir_django_forms --> dir_django_templatetags
  dir_django_http -->|2| dir_django_core
  dir_django_http -->|2| dir_django_core_files
  dir_django_http --> dir_django_core_serializers
  dir_django_middleware --> dir_django_utils
  dir_django_template -.-> dir_django_forms
  dir_django_template -.-> dir_django_template_backends
  dir_django_template -->|3| dir_django_utils
  dir_django_templatetags -.-> dir_django_contrib_staticfiles
  dir_django_urls -.-> dir_django_conf_urls
  dir_django_urls -->|2| dir_django_core_checks
  dir_django_urls --> dir_django_http
  dir_django_urls -->|2| dir_django_utils
  dir_django_urls --> dir_django_utils_translation
  dir_django_urls -.-> dir_django_views
  dir_django_utils --> dir_django
  dir_django_utils -.-> dir_django_apps
  dir_django_utils -->|2| dir_django_core
  dir_django_utils --> dir_django_core_mail
  dir_django_utils --> dir_django_core_management
  dir_django_utils --> dir_django_dispatch
  dir_django_utils -.-> dir_django_middleware
  dir_django_utils_translation -.-> dir_django_conf_locale
  dir_django_utils_translation --> dir_django_template
  dir_django_utils_translation -->|2| dir_django_utils
  dir_django_views -->|2| dir_django_template
  dir_django_views --> dir_django_views_decorators
  dir_django_views --> dir_django_views_generic
  dir_django_views_generic --> dir_django_template
  linkStyle 0,1,2,9,11,12,15,20,23,29,30,32,33,38,40 stroke:#f57c00,stroke-width:2px
  linkStyle 3,4,7,8,10,13,14,17,18,19,21,22,24,25,26,27,28,31,34,35,36,37,39,41,42,44,47,48,49,50,51,52 stroke:#f57c00,stroke-width:2px
```
**Execution chain:** django/core/cache/backends/locmem.py → django/core/cache/backends/base.py → django/utils/module_loading.py → django/apps/__init__.py → django/apps/config.py → django/conf/__init__.py → django/urls/__init__.py → django/urls/resolvers.py → django/core/checks/__init__.py → django/core/checks/commands.py → django/core/management/__init__.py → django/core/management/base.py → django/db/migrations/executor.py → django/db/migrations/__init__.py → django/db/migrations/operations/__init__.py → django/db/migrations/operations/fields.py → django/db/migrations/operations/base.py

### Combined Flow (All `backends` Paths)

```mermaid
flowchart LR
  dir_django["django<br/>3 files"]
  dir_django_apps["django/apps<br/>3 files"]
  dir_django_conf["django/conf<br/>6 files"]
  dir_django_contrib["django/contrib<br/>251 files"]
  dir_django_core["django/core<br/>99 files"]
  dir_django_db["django/db<br/>113 files"]
  dir_django_dispatch["django/dispatch<br/>2 files"]
  dir_django_forms["django/forms<br/>9 files"]
  dir_django_http["django/http<br/>5 files"]
  dir_django_middleware["django/middleware<br/>8 files"]
  dir_django_template["django/template<br/>22 files"]
  dir_django_templatetags["django/templatetags<br/>5 files"]
  dir_django_urls["django/urls<br/>7 files"]
  dir_django_utils["django/utils<br/>44 files"]
  dir_django_views["django/views<br/>14 files"]
  dir_django -.-> dir_django_apps
  dir_django -.-> dir_django_conf
  dir_django -.-> dir_django_urls
  dir_django -.->|2| dir_django_utils
  dir_django_apps -.-> dir_django_conf
  dir_django_conf -.-> dir_django_urls
  dir_django_conf -->|3| dir_django_utils
  dir_django_conf -->|3| dir_django_views
  dir_django_contrib -->|7| dir_django
  dir_django_contrib -->|133| dir_django_db
  dir_django_contrib -->|3| dir_django_forms
  dir_django_contrib -->|4| dir_django_http
  dir_django_contrib -->|5| dir_django_urls
  dir_django_contrib -->|3| dir_django_views
  dir_django_core -->|3| dir_django
  dir_django_core -->|4| dir_django_conf
  dir_django_core -.->|39| dir_django_db
  dir_django_core --> dir_django_dispatch
  dir_django_core -.-> dir_django_middleware
  dir_django_core -.->|2| dir_django_template
  dir_django_core -.->|34| dir_django_utils
  dir_django_db --> dir_django
  dir_django_db -->|4| dir_django_apps
  dir_django_db -->|4| dir_django_conf
  dir_django_db -->|22| dir_django_core
  dir_django_db -->|2| dir_django_forms
  dir_django_db -->|53| dir_django_utils
  dir_django_forms -.->|3| dir_django_template
  dir_django_forms --> dir_django_templatetags
  dir_django_forms -->|3| dir_django_utils
  dir_django_http -->|5| dir_django_core
  dir_django_middleware -->|3| dir_django_http
  dir_django_middleware -->|3| dir_django_urls
  dir_django_middleware -->|6| dir_django_utils
  dir_django_template -->|2| dir_django_apps
  dir_django_template --> dir_django_conf
  dir_django_template -->|2| dir_django_core
  dir_django_template -.-> dir_django_db
  dir_django_template --> dir_django_dispatch
  dir_django_template -.-> dir_django_forms
  dir_django_template --> dir_django_middleware
  dir_django_template -->|14| dir_django_utils
  dir_django_templatetags -.-> dir_django_contrib
  dir_django_urls -.-> dir_django_conf
  dir_django_urls -->|2| dir_django_core
  dir_django_urls --> dir_django_http
  dir_django_urls -->|6| dir_django_utils
  dir_django_urls -.-> dir_django_views
  dir_django_utils -.->|3| dir_django
  dir_django_utils -.-> dir_django_apps
  dir_django_utils -.->|4| dir_django_conf
  dir_django_utils -.->|7| dir_django_core
  dir_django_utils --> dir_django_dispatch
  dir_django_utils --> dir_django_http
  dir_django_utils -.-> dir_django_middleware
  dir_django_utils --> dir_django_template
  dir_django_views -->|2| dir_django_db
  dir_django_views -->|2| dir_django_http
  dir_django_views -.->|3| dir_django_middleware
  dir_django_views -->|8| dir_django_template
  linkStyle 0,1,2,3,4,5,16,18,19,20,27,39,42,43,47,48,49,50,51 stroke:#f57c00,stroke-width:2px
  linkStyle 6,7,14,15,17,21,22,23,24,25,26,28,29,30,31,32,33,34,35,36,38,40,41,44,45,46,52,53,55,59 stroke:#f57c00,stroke-width:2px
```

## Feature: `conf`

### Representative Paths

#### Path Group 1

```mermaid
flowchart LR
  dir_django_apps["django/apps<br/>2 files"]
  dir_django_conf["django/conf<br/>2 files"]
  dir_django_conf_locale["django/conf/locale<br/>1 file"]
  dir_django_conf_urls["django/conf/urls<br/>1 file"]
  dir_django_contrib_staticfiles["django/contrib/staticfiles<br/>2 files"]
  dir_django_core["django/core<br/>3 files"]
  dir_django_core_cache["django/core/cache<br/>1 file"]
  dir_django_core_cache_backends["django/core/cache/backends<br/>3 files"]
  dir_django_core_checks["django/core/checks<br/>13 files"]
  dir_django_core_checks_compatibility["django/core/checks/compatibility<br/>1 file"]
  dir_django_core_checks_security["django/core/checks/security<br/>3 files"]
  dir_django_core_files["django/core/files<br/>9 files"]
  dir_django_core_files_storage["django/core/files/storage<br/>6 files"]
  dir_django_core_management["django/core/management<br/>2 files"]
  dir_django_core_serializers["django/core/serializers<br/>4 files"]
  dir_django_db["django/db<br/>3 files"]
  dir_django_db_backends["django/db/backends<br/>2 files"]
  dir_django_db_backends_oracle["django/db/backends/oracle<br/>1 file"]
  dir_django_db_migrations["django/db/migrations<br/>9 files"]
  dir_django_db_migrations_operations["django/db/migrations/operations<br/>5 files"]
  dir_django_db_models["django/db/models<br/>17 files"]
  dir_django_db_models_fields["django/db/models/fields<br/>12 files"]
  dir_django_db_models_functions["django/db/models/functions<br/>9 files"]
  dir_django_db_models_sql["django/db/models/sql<br/>6 files"]
  dir_django_dispatch["django/dispatch<br/>2 files"]
  dir_django_forms["django/forms<br/>9 files"]
  dir_django_http["django/http<br/>5 files"]
  dir_django_middleware["django/middleware<br/>1 file"]
  dir_django_template["django/template<br/>10 files"]
  dir_django_template_backends["django/template/backends<br/>4 files"]
  dir_django_templatetags["django/templatetags<br/>1 file"]
  dir_django_urls["django/urls<br/>7 files"]
  dir_django_utils["django/utils<br/>25 files"]
  dir_django_utils_translation["django/utils/translation<br/>5 files"]
  dir_django_views["django/views<br/>2 files"]
  dir_django_views_decorators["django/views/decorators<br/>1 file"]
  dir_django_views_generic["django/views/generic<br/>1 file"]
  dir_django_apps -.-> dir_django_conf
  dir_django_conf -.-> dir_django_urls
  dir_django_conf_urls --> dir_django_views
  dir_django_core --> dir_django_utils
  dir_django_core_cache --> dir_django_utils
  dir_django_core_cache_backends -->|2| dir_django_core_files
  dir_django_core_cache_backends -->|2| dir_django_utils
  dir_django_core_checks --> dir_django_core_cache
  dir_django_core_checks --> dir_django_core_cache_backends
  dir_django_core_checks ==> dir_django_core_checks_compatibility
  dir_django_core_checks ==>|3| dir_django_core_checks_security
  dir_django_core_checks -.-> dir_django_core_management
  dir_django_core_checks --> dir_django_db
  dir_django_core_checks -.->|2| dir_django_db_models
  dir_django_core_checks_security -.-> dir_django_middleware
  dir_django_core_checks_security --> dir_django_utils
  dir_django_core_management -.-> dir_django_db_migrations
  dir_django_db -.-> dir_django_db_backends
  dir_django_db_migrations --> dir_django_db_migrations_operations
  dir_django_db_migrations_operations --> dir_django_utils
  dir_django_db_models --> dir_django_db
  dir_django_db_models ==>|7| dir_django_db_models_fields
  dir_django_db_models ==>|2| dir_django_db_models_functions
  dir_django_db_models ==>|3| dir_django_db_models_sql
  dir_django_db_models -->|2| dir_django_utils
  dir_django_db_models_fields --> dir_django_core_files
  dir_django_db_models_fields --> dir_django_core_files_storage
  dir_django_db_models_fields --> dir_django_db_backends
  dir_django_db_models_fields --> dir_django_forms
  dir_django_db_models_fields -->|3| dir_django_utils
  dir_django_db_models_functions -.-> dir_django_db_backends_oracle
  dir_django_forms -.-> dir_django_template_backends
  dir_django_forms --> dir_django_templatetags
  dir_django_http -->|2| dir_django_core
  dir_django_http -->|2| dir_django_core_files
  dir_django_http --> dir_django_core_serializers
  dir_django_middleware --> dir_django_utils
  dir_django_template -.-> dir_django_forms
  dir_django_template -.-> dir_django_template_backends
  dir_django_template -->|3| dir_django_utils
  dir_django_templatetags -.-> dir_django_contrib_staticfiles
  dir_django_urls -.-> dir_django_conf_urls
  dir_django_urls -->|2| dir_django_core_checks
  dir_django_urls --> dir_django_http
  dir_django_urls -->|2| dir_django_utils
  dir_django_urls --> dir_django_utils_translation
  dir_django_urls -.-> dir_django_views
  dir_django_utils -.-> dir_django_apps
  dir_django_utils --> dir_django_core
  dir_django_utils --> dir_django_dispatch
  dir_django_utils_translation -.-> dir_django_conf_locale
  dir_django_utils_translation --> dir_django_template
  dir_django_utils_translation -->|2| dir_django_utils
  dir_django_views -->|2| dir_django_template
  dir_django_views --> dir_django_views_decorators
  dir_django_views --> dir_django_views_generic
  dir_django_views_generic --> dir_django_template
  linkStyle 0,1,11,13,14,16,30,31,37,38,40,41,46,47 stroke:#f57c00,stroke-width:2px
  linkStyle 2,3,4,6,7,8,12,15,18,19,20,24,26,27,28,29,32,33,34,35,36,39,42,43,44,45,48,49,51,52,53,54,55,56 stroke:#f57c00,stroke-width:2px
  linkStyle 9,10,21,22,23 stroke:#d32f2f,stroke-width:3px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class dir_django_core_checks,dir_django_core_checks_compatibility,dir_django_core_checks_security,dir_django_db_models,dir_django_db_models_fields,dir_django_db_models_functions,dir_django_db_models_sql cycle
```
**Execution chain:** django/core/cache/backends/dummy.py → django/core/cache/backends/base.py → django/utils/module_loading.py → django/apps/__init__.py → django/apps/config.py → django/conf/__init__.py → django/urls/__init__.py → django/urls/resolvers.py → django/core/checks/__init__.py → django/core/checks/commands.py → django/core/management/__init__.py → django/core/management/base.py → django/db/migrations/executor.py → django/db/migrations/__init__.py → django/db/migrations/operations/__init__.py → django/db/migrations/operations/fields.py → django/db/migrations/operations/base.py

#### Path Group 2

```mermaid
flowchart LR
  dir_django_apps["django/apps<br/>2 files"]
  dir_django_conf["django/conf<br/>2 files"]
  dir_django_conf_locale["django/conf/locale<br/>1 file"]
  dir_django_conf_urls["django/conf/urls<br/>1 file"]
  dir_django_contrib_staticfiles["django/contrib/staticfiles<br/>2 files"]
  dir_django_core["django/core<br/>3 files"]
  dir_django_core_cache["django/core/cache<br/>1 file"]
  dir_django_core_cache_backends["django/core/cache/backends<br/>3 files"]
  dir_django_core_checks["django/core/checks<br/>13 files"]
  dir_django_core_checks_compatibility["django/core/checks/compatibility<br/>1 file"]
  dir_django_core_checks_security["django/core/checks/security<br/>3 files"]
  dir_django_core_files["django/core/files<br/>9 files"]
  dir_django_core_files_storage["django/core/files/storage<br/>6 files"]
  dir_django_core_management["django/core/management<br/>2 files"]
  dir_django_core_serializers["django/core/serializers<br/>4 files"]
  dir_django_db["django/db<br/>3 files"]
  dir_django_db_backends["django/db/backends<br/>2 files"]
  dir_django_db_backends_oracle["django/db/backends/oracle<br/>1 file"]
  dir_django_db_migrations["django/db/migrations<br/>9 files"]
  dir_django_db_migrations_operations["django/db/migrations/operations<br/>5 files"]
  dir_django_db_models["django/db/models<br/>17 files"]
  dir_django_db_models_fields["django/db/models/fields<br/>12 files"]
  dir_django_db_models_functions["django/db/models/functions<br/>9 files"]
  dir_django_db_models_sql["django/db/models/sql<br/>6 files"]
  dir_django_dispatch["django/dispatch<br/>2 files"]
  dir_django_forms["django/forms<br/>9 files"]
  dir_django_http["django/http<br/>5 files"]
  dir_django_middleware["django/middleware<br/>1 file"]
  dir_django_template["django/template<br/>10 files"]
  dir_django_template_backends["django/template/backends<br/>4 files"]
  dir_django_templatetags["django/templatetags<br/>1 file"]
  dir_django_urls["django/urls<br/>7 files"]
  dir_django_utils["django/utils<br/>25 files"]
  dir_django_utils_translation["django/utils/translation<br/>5 files"]
  dir_django_views["django/views<br/>2 files"]
  dir_django_views_decorators["django/views/decorators<br/>1 file"]
  dir_django_views_generic["django/views/generic<br/>1 file"]
  dir_django_apps -.-> dir_django_conf
  dir_django_conf -.-> dir_django_urls
  dir_django_conf_urls --> dir_django_views
  dir_django_core --> dir_django_utils
  dir_django_core_cache --> dir_django_utils
  dir_django_core_cache_backends -->|2| dir_django_core_files
  dir_django_core_cache_backends -->|2| dir_django_utils
  dir_django_core_checks --> dir_django_core_cache
  dir_django_core_checks --> dir_django_core_cache_backends
  dir_django_core_checks ==> dir_django_core_checks_compatibility
  dir_django_core_checks ==>|3| dir_django_core_checks_security
  dir_django_core_checks -.-> dir_django_core_management
  dir_django_core_checks --> dir_django_db
  dir_django_core_checks -.->|2| dir_django_db_models
  dir_django_core_checks_security -.-> dir_django_middleware
  dir_django_core_checks_security --> dir_django_utils
  dir_django_core_management -.-> dir_django_db_migrations
  dir_django_db -.-> dir_django_db_backends
  dir_django_db_migrations --> dir_django_db_migrations_operations
  dir_django_db_migrations_operations --> dir_django_utils
  dir_django_db_models --> dir_django_db
  dir_django_db_models ==>|7| dir_django_db_models_fields
  dir_django_db_models ==>|2| dir_django_db_models_functions
  dir_django_db_models ==>|3| dir_django_db_models_sql
  dir_django_db_models -->|2| dir_django_utils
  dir_django_db_models_fields --> dir_django_core_files
  dir_django_db_models_fields --> dir_django_core_files_storage
  dir_django_db_models_fields --> dir_django_db_backends
  dir_django_db_models_fields --> dir_django_forms
  dir_django_db_models_fields -->|3| dir_django_utils
  dir_django_db_models_functions -.-> dir_django_db_backends_oracle
  dir_django_forms -.-> dir_django_template_backends
  dir_django_forms --> dir_django_templatetags
  dir_django_http -->|2| dir_django_core
  dir_django_http -->|2| dir_django_core_files
  dir_django_http --> dir_django_core_serializers
  dir_django_middleware --> dir_django_utils
  dir_django_template -.-> dir_django_forms
  dir_django_template -.-> dir_django_template_backends
  dir_django_template -->|3| dir_django_utils
  dir_django_templatetags -.-> dir_django_contrib_staticfiles
  dir_django_urls -.-> dir_django_conf_urls
  dir_django_urls -->|2| dir_django_core_checks
  dir_django_urls --> dir_django_http
  dir_django_urls -->|2| dir_django_utils
  dir_django_urls --> dir_django_utils_translation
  dir_django_urls -.-> dir_django_views
  dir_django_utils -.-> dir_django_apps
  dir_django_utils --> dir_django_core
  dir_django_utils --> dir_django_dispatch
  dir_django_utils_translation -.-> dir_django_conf_locale
  dir_django_utils_translation --> dir_django_template
  dir_django_utils_translation -->|2| dir_django_utils
  dir_django_views -->|2| dir_django_template
  dir_django_views --> dir_django_views_decorators
  dir_django_views --> dir_django_views_generic
  dir_django_views_generic --> dir_django_template
  linkStyle 0,1,11,13,14,16,30,31,37,38,40,41,46,47 stroke:#f57c00,stroke-width:2px
  linkStyle 2,3,4,6,7,8,12,15,18,19,20,24,26,27,28,29,32,33,34,35,36,39,42,43,44,45,48,49,51,52,53,54,55,56 stroke:#f57c00,stroke-width:2px
  linkStyle 9,10,21,22,23 stroke:#d32f2f,stroke-width:3px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class dir_django_core_checks,dir_django_core_checks_compatibility,dir_django_core_checks_security,dir_django_db_models,dir_django_db_models_fields,dir_django_db_models_functions,dir_django_db_models_sql cycle
```
**Execution chain:** django/core/cache/backends/locmem.py → django/core/cache/backends/base.py → django/utils/module_loading.py → django/apps/__init__.py → django/apps/config.py → django/conf/__init__.py → django/urls/__init__.py → django/urls/resolvers.py → django/core/checks/__init__.py → django/core/checks/commands.py → django/core/management/__init__.py → django/core/management/base.py → django/db/migrations/executor.py → django/db/migrations/__init__.py → django/db/migrations/operations/__init__.py → django/db/migrations/operations/fields.py → django/db/migrations/operations/base.py

### Combined Flow (All `conf` Paths)

```mermaid
flowchart LR
  dir_django["django<br/>2 files"]
  dir_django_apps["django/apps<br/>3 files"]
  dir_django_conf["django/conf<br/>6 files"]
  dir_django_contrib["django/contrib<br/>157 files"]
  dir_django_core["django/core<br/>95 files"]
  dir_django_db["django/db<br/>74 files"]
  dir_django_dispatch["django/dispatch<br/>2 files"]
  dir_django_forms["django/forms<br/>9 files"]
  dir_django_http["django/http<br/>5 files"]
  dir_django_middleware["django/middleware<br/>7 files"]
  dir_django_template["django/template<br/>20 files"]
  dir_django_templatetags["django/templatetags<br/>5 files"]
  dir_django_urls["django/urls<br/>7 files"]
  dir_django_utils["django/utils<br/>42 files"]
  dir_django_views["django/views<br/>15 files"]
  dir_scripts["scripts<br/>2 files"]
  dir_django -.-> dir_django_apps
  dir_django -.-> dir_django_conf
  dir_django -.-> dir_django_urls
  dir_django -.->|2| dir_django_utils
  dir_django_apps -.-> dir_django_conf
  dir_django_apps --> dir_django_utils
  dir_django_conf -.-> dir_django_urls
  dir_django_conf -->|3| dir_django_utils
  dir_django_conf -->|3| dir_django_views
  dir_django_contrib -->|6| dir_django
  dir_django_contrib -->|46| dir_django_db
  dir_django_contrib -->|2| dir_django_template
  dir_django_contrib -->|9| dir_django_urls
  dir_django_contrib --> dir_django_views
  dir_django_core -->|6| dir_django
  dir_django_core -.->|17| dir_django_apps
  dir_django_core -->|19| dir_django_conf
  dir_django_core -.->|10| dir_django_db
  dir_django_core -.-> dir_django_middleware
  dir_django_core -.-> dir_django_urls
  dir_django_core -.->|22| dir_django_utils
  dir_django_db -->|4| dir_django
  dir_django_db -->|5| dir_django_apps
  dir_django_db -->|10| dir_django_conf
  dir_django_db -->|3| dir_django_core
  dir_django_db --> dir_django_forms
  dir_django_db -->|11| dir_django_utils
  dir_django_forms --> dir_django_db
  dir_django_forms -.-> dir_django_template
  dir_django_forms --> dir_django_templatetags
  dir_django_forms --> dir_django_utils
  dir_django_http -->|5| dir_django_core
  dir_django_http -->|4| dir_django_utils
  dir_django_middleware -->|3| dir_django_urls
  dir_django_middleware -->|3| dir_django_utils
  dir_django_template -->|2| dir_django_apps
  dir_django_template -->|2| dir_django_conf
  dir_django_template --> dir_django_dispatch
  dir_django_template -.-> dir_django_forms
  dir_django_template --> dir_django_middleware
  dir_django_template -->|8| dir_django_utils
  dir_django_templatetags -.-> dir_django_contrib
  dir_django_templatetags -->|4| dir_django_template
  dir_django_urls -.-> dir_django_conf
  dir_django_urls -->|2| dir_django_core
  dir_django_urls --> dir_django_http
  dir_django_urls -->|6| dir_django_utils
  dir_django_urls -.-> dir_django_views
  dir_django_utils --> dir_django
  dir_django_utils -.->|2| dir_django_apps
  dir_django_utils -.->|7| dir_django_conf
  dir_django_utils -->|5| dir_django_core
  dir_django_utils --> dir_django_dispatch
  dir_django_utils -.-> dir_django_middleware
  dir_django_utils --> dir_django_template
  dir_django_utils -.-> dir_django_urls
  dir_django_views -->|2| dir_django_db
  dir_django_views -->|2| dir_django_forms
  dir_django_views -->|7| dir_django_template
  dir_scripts -.->|2| dir_django
  linkStyle 0,1,2,3,4,6,15,17,18,19,20,28,38,41,43,47,49,50,55 stroke:#f57c00,stroke-width:2px
  linkStyle 5,7,8,14,16,21,22,23,24,25,26,27,29,30,31,32,33,34,35,36,37,39,40,44,45,46,48,51,52,54,58 stroke:#f57c00,stroke-width:2px
```

## Feature: `contrib`

### Representative Paths

#### Path Group 1

```mermaid
flowchart LR
  django_apps___init___py["django/apps/__init__.py"]
  django_apps_config_py["django/apps/config.py"]
  django_conf___init___py["django/conf/__init__.py"]
  django_contrib_staticfiles_storage_py["django/contrib/staticfiles/storage.py"]
  django_contrib_staticfiles_utils_py["django/contrib/staticfiles/utils.py"]
  django_core_cache_backends_base_py["django/core/cache/backends/base.py"]
  django_core_cache_backends_dummy_py["django/core/cache/backends/dummy.py"]
  django_core_checks___init___py["django/core/checks/__init__.py"]
  django_core_checks_messages_py["django/core/checks/messages.py"]
  django_db_models___init___py["django/db/models/__init__.py"]
  django_db_models_fields___init___py["django/db/models/fields/__init__.py"]
  django_forms___init___py["django/forms/__init__.py"]
  django_forms_widgets_py["django/forms/widgets.py"]
  django_templatetags_static_py["django/templatetags/static.py"]
  django_urls___init___py["django/urls/__init__.py"]
  django_urls_resolvers_py["django/urls/resolvers.py"]
  django_utils_module_loading_py["django/utils/module_loading.py"]
  django_apps___init___py --> django_apps_config_py
  django_apps_config_py -.-> django_conf___init___py
  django_conf___init___py -.-> django_urls___init___py
  django_contrib_staticfiles_storage_py --> django_contrib_staticfiles_utils_py
  django_core_cache_backends_base_py --> django_utils_module_loading_py
  django_core_cache_backends_dummy_py --> django_core_cache_backends_base_py
  django_core_checks___init___py --> django_core_checks_messages_py
  django_core_checks_messages_py -.-> django_db_models___init___py
  django_db_models___init___py ==> django_db_models_fields___init___py
  django_db_models_fields___init___py --> django_forms___init___py
  django_forms___init___py --> django_forms_widgets_py
  django_forms_widgets_py --> django_templatetags_static_py
  django_templatetags_static_py -.-> django_contrib_staticfiles_storage_py
  django_urls___init___py --> django_urls_resolvers_py
  django_urls_resolvers_py --> django_core_checks___init___py
  django_utils_module_loading_py -.-> django_apps___init___py
  linkStyle 0,3,4,6,9,10,11,13,14 stroke:#f57c00,stroke-width:2px
  linkStyle 1,2,7,12,15 stroke:#f57c00,stroke-width:2px
  linkStyle 8 stroke:#d32f2f,stroke-width:3px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class django_db_models___init___py,django_db_models_fields___init___py cycle
```
**Execution chain:** django/core/cache/backends/dummy.py → django/core/cache/backends/base.py → django/utils/module_loading.py → django/apps/__init__.py → django/apps/config.py → django/conf/__init__.py → django/urls/__init__.py → django/urls/resolvers.py → django/core/checks/__init__.py → django/core/checks/messages.py → django/db/models/__init__.py → django/db/models/fields/__init__.py → django/forms/__init__.py → django/forms/widgets.py → django/templatetags/static.py → django/contrib/staticfiles/storage.py → django/contrib/staticfiles/utils.py

#### Path Group 2

```mermaid
flowchart LR
  django_apps___init___py["django/apps/__init__.py"]
  django_apps_config_py["django/apps/config.py"]
  django_conf___init___py["django/conf/__init__.py"]
  django_contrib_staticfiles_storage_py["django/contrib/staticfiles/storage.py"]
  django_contrib_staticfiles_utils_py["django/contrib/staticfiles/utils.py"]
  django_core_cache_backends_base_py["django/core/cache/backends/base.py"]
  django_core_cache_backends_locmem_py["django/core/cache/backends/locmem.py"]
  django_core_checks___init___py["django/core/checks/__init__.py"]
  django_core_checks_messages_py["django/core/checks/messages.py"]
  django_db_models___init___py["django/db/models/__init__.py"]
  django_db_models_fields___init___py["django/db/models/fields/__init__.py"]
  django_forms___init___py["django/forms/__init__.py"]
  django_forms_widgets_py["django/forms/widgets.py"]
  django_templatetags_static_py["django/templatetags/static.py"]
  django_urls___init___py["django/urls/__init__.py"]
  django_urls_resolvers_py["django/urls/resolvers.py"]
  django_utils_module_loading_py["django/utils/module_loading.py"]
  django_apps___init___py --> django_apps_config_py
  django_apps_config_py -.-> django_conf___init___py
  django_conf___init___py -.-> django_urls___init___py
  django_contrib_staticfiles_storage_py --> django_contrib_staticfiles_utils_py
  django_core_cache_backends_base_py --> django_utils_module_loading_py
  django_core_cache_backends_locmem_py --> django_core_cache_backends_base_py
  django_core_checks___init___py --> django_core_checks_messages_py
  django_core_checks_messages_py -.-> django_db_models___init___py
  django_db_models___init___py ==> django_db_models_fields___init___py
  django_db_models_fields___init___py --> django_forms___init___py
  django_forms___init___py --> django_forms_widgets_py
  django_forms_widgets_py --> django_templatetags_static_py
  django_templatetags_static_py -.-> django_contrib_staticfiles_storage_py
  django_urls___init___py --> django_urls_resolvers_py
  django_urls_resolvers_py --> django_core_checks___init___py
  django_utils_module_loading_py -.-> django_apps___init___py
  linkStyle 0,3,4,6,9,10,11,13,14 stroke:#f57c00,stroke-width:2px
  linkStyle 1,2,7,12,15 stroke:#f57c00,stroke-width:2px
  linkStyle 8 stroke:#d32f2f,stroke-width:3px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class django_db_models___init___py,django_db_models_fields___init___py cycle
```
**Execution chain:** django/core/cache/backends/locmem.py → django/core/cache/backends/base.py → django/utils/module_loading.py → django/apps/__init__.py → django/apps/config.py → django/conf/__init__.py → django/urls/__init__.py → django/urls/resolvers.py → django/core/checks/__init__.py → django/core/checks/messages.py → django/db/models/__init__.py → django/db/models/fields/__init__.py → django/forms/__init__.py → django/forms/widgets.py → django/templatetags/static.py → django/contrib/staticfiles/storage.py → django/contrib/staticfiles/utils.py

### Combined Flow (All `contrib` Paths)

```mermaid
flowchart LR
  dir_django["django<br/>3 files"]
  dir_django_apps["django/apps<br/>3 files"]
  dir_django_conf["django/conf<br/>6 files"]
  dir_django_contrib["django/contrib<br/>305 files"]
  dir_django_core["django/core<br/>102 files"]
  dir_django_db["django/db<br/>113 files"]
  dir_django_dispatch["django/dispatch<br/>2 files"]
  dir_django_forms["django/forms<br/>9 files"]
  dir_django_http["django/http<br/>5 files"]
  dir_django_middleware["django/middleware<br/>8 files"]
  dir_django_template["django/template<br/>21 files"]
  dir_django_templatetags["django/templatetags<br/>5 files"]
  dir_django_urls["django/urls<br/>7 files"]
  dir_django_utils["django/utils<br/>45 files"]
  dir_django_views["django/views<br/>20 files"]
  dir_django -.-> dir_django_apps
  dir_django -.-> dir_django_conf
  dir_django -.-> dir_django_urls
  dir_django -.->|2| dir_django_utils
  dir_django_apps -.-> dir_django_conf
  dir_django_apps --> dir_django_utils
  dir_django_conf -.-> dir_django_urls
  dir_django_conf -->|3| dir_django_utils
  dir_django_conf -->|3| dir_django_views
  dir_django_contrib -->|30| dir_django_apps
  dir_django_contrib -.->|201| dir_django_db
  dir_django_contrib -->|140| dir_django_utils
  dir_django_core -->|4| dir_django
  dir_django_core -.->|3| dir_django_apps
  dir_django_core -->|6| dir_django_conf
  dir_django_core -.->|20| dir_django_db
  dir_django_core --> dir_django_dispatch
  dir_django_core -.-> dir_django_middleware
  dir_django_core -.-> dir_django_template
  dir_django_core -.-> dir_django_urls
  dir_django_core -.->|55| dir_django_utils
  dir_django_db -->|4| dir_django
  dir_django_db -->|4| dir_django_apps
  dir_django_db -->|7| dir_django_conf
  dir_django_db -.->|24| dir_django_core
  dir_django_db -->|2| dir_django_dispatch
  dir_django_db -->|2| dir_django_forms
  dir_django_db -->|76| dir_django_utils
  dir_django_dispatch --> dir_django_utils
  dir_django_forms --> dir_django_core
  dir_django_forms --> dir_django_db
  dir_django_forms -.->|3| dir_django_template
  dir_django_forms --> dir_django_templatetags
  dir_django_forms -->|7| dir_django_utils
  dir_django_http -->|9| dir_django_core
  dir_django_http -->|12| dir_django_utils
  dir_django_middleware -->|3| dir_django_http
  dir_django_middleware -->|6| dir_django_utils
  dir_django_template --> dir_django_core
  dir_django_template --> dir_django_dispatch
  dir_django_template -.-> dir_django_forms
  dir_django_template --> dir_django_middleware
  dir_django_template -->|22| dir_django_utils
  dir_django_templatetags -.-> dir_django_contrib
  dir_django_urls -.-> dir_django_conf
  dir_django_urls -->|2| dir_django_core
  dir_django_urls --> dir_django_http
  dir_django_urls -->|7| dir_django_utils
  dir_django_urls -.-> dir_django_views
  dir_django_utils -.->|3| dir_django
  dir_django_utils -.->|2| dir_django_apps
  dir_django_utils -.->|4| dir_django_conf
  dir_django_utils -.->|7| dir_django_core
  dir_django_utils --> dir_django_dispatch
  dir_django_utils --> dir_django_http
  dir_django_utils -.-> dir_django_middleware
  dir_django_utils --> dir_django_template
  dir_django_views -->|3| dir_django_middleware
  dir_django_views -->|6| dir_django_template
  dir_django_views -->|11| dir_django_utils
  linkStyle 0,1,2,3,4,6,13,15,17,18,19,20,24,31,40,43,44,48,49,50,51,52 stroke:#f57c00,stroke-width:2px
  linkStyle 5,7,8,11,12,14,16,21,22,23,25,26,27,28,29,30,32,33,34,35,36,37,38,39,41,42,45,46,47,53,54,56,57,58,59 stroke:#f57c00,stroke-width:2px
```

## Feature: `files`

### Representative Paths

#### Path Group 1

```mermaid
flowchart LR
  django_apps___init___py["django/apps/__init__.py"]
  django_apps_config_py["django/apps/config.py"]
  django_conf___init___py["django/conf/__init__.py"]
  django_contrib_staticfiles_storage_py["django/contrib/staticfiles/storage.py"]
  django_contrib_staticfiles_utils_py["django/contrib/staticfiles/utils.py"]
  django_core_cache_backends_base_py["django/core/cache/backends/base.py"]
  django_core_cache_backends_dummy_py["django/core/cache/backends/dummy.py"]
  django_core_cache_backends_filebased_py["django/core/cache/backends/filebased.py"]
  django_core_checks___init___py["django/core/checks/__init__.py"]
  django_core_checks_caches_py["django/core/checks/caches.py"]
  django_core_checks_files_py["django/core/checks/files.py"]
  django_core_checks_messages_py["django/core/checks/messages.py"]
  django_core_files___init___py["django/core/files/__init__.py"]
  django_core_files_base_py["django/core/files/base.py"]
  django_core_files_images_py["django/core/files/images.py"]
  django_core_files_locks_py["django/core/files/locks.py"]
  django_core_files_move_py["django/core/files/move.py"]
  django_core_files_storage___init___py["django/core/files/storage/__init__.py"]
  django_core_files_storage_base_py["django/core/files/storage/base.py"]
  django_core_files_storage_filesystem_py["django/core/files/storage/filesystem.py"]
  django_core_files_storage_handler_py["django/core/files/storage/handler.py"]
  django_core_files_storage_memory_py["django/core/files/storage/memory.py"]
  django_core_files_storage_mixins_py["django/core/files/storage/mixins.py"]
  django_core_files_temp_py["django/core/files/temp.py"]
  django_core_files_uploadedfile_py["django/core/files/uploadedfile.py"]
  django_core_files_uploadhandler_py["django/core/files/uploadhandler.py"]
  django_core_files_utils_py["django/core/files/utils.py"]
  django_db_models___init___py["django/db/models/__init__.py"]
  django_db_models_fields___init___py["django/db/models/fields/__init__.py"]
  django_db_models_fields_files_py["django/db/models/fields/files.py"]
  django_forms___init___py["django/forms/__init__.py"]
  django_forms_widgets_py["django/forms/widgets.py"]
  django_http___init___py["django/http/__init__.py"]
  django_http_request_py["django/http/request.py"]
  django_templatetags_static_py["django/templatetags/static.py"]
  django_urls___init___py["django/urls/__init__.py"]
  django_urls_base_py["django/urls/base.py"]
  django_urls_resolvers_py["django/urls/resolvers.py"]
  django_utils_module_loading_py["django/utils/module_loading.py"]
  django_apps___init___py --> django_apps_config_py
  django_apps_config_py -.-> django_conf___init___py
  django_conf___init___py -.-> django_urls___init___py
  django_contrib_staticfiles_storage_py --> django_contrib_staticfiles_utils_py
  django_core_cache_backends_base_py --> django_utils_module_loading_py
  django_core_cache_backends_dummy_py --> django_core_cache_backends_base_py
  django_core_cache_backends_filebased_py --> django_core_files_locks_py
  django_core_cache_backends_filebased_py --> django_core_files_move_py
  django_core_checks___init___py ==> django_core_checks_caches_py
  django_core_checks___init___py ==> django_core_checks_files_py
  django_core_checks___init___py --> django_core_checks_messages_py
  django_core_checks_caches_py --> django_core_cache_backends_filebased_py
  django_core_checks_messages_py -.-> django_db_models___init___py
  django_core_files___init___py --> django_core_files_base_py
  django_core_files_base_py --> django_core_files_utils_py
  django_core_files_storage___init___py --> django_core_files_storage_base_py
  django_core_files_storage___init___py --> django_core_files_storage_filesystem_py
  django_core_files_storage___init___py --> django_core_files_storage_handler_py
  django_core_files_storage___init___py --> django_core_files_storage_memory_py
  django_core_files_storage_filesystem_py --> django_core_files_storage_mixins_py
  django_core_files_uploadedfile_py --> django_core_files_temp_py
  django_core_files_uploadhandler_py --> django_core_files_uploadedfile_py
  django_db_models___init___py ==> django_db_models_fields___init___py
  django_db_models___init___py ==> django_db_models_fields_files_py
  django_db_models_fields___init___py --> django_forms___init___py
  django_db_models_fields_files_py --> django_core_files_images_py
  django_db_models_fields_files_py --> django_core_files_storage___init___py
  django_forms___init___py --> django_forms_widgets_py
  django_forms_widgets_py --> django_templatetags_static_py
  django_http___init___py --> django_http_request_py
  django_http_request_py --> django_core_files___init___py
  django_http_request_py --> django_core_files_uploadhandler_py
  django_templatetags_static_py -.-> django_contrib_staticfiles_storage_py
  django_urls___init___py --> django_urls_base_py
  django_urls___init___py --> django_urls_resolvers_py
  django_urls_base_py --> django_http___init___py
  django_urls_resolvers_py --> django_core_checks___init___py
  django_utils_module_loading_py -.-> django_apps___init___py
  linkStyle 0,3,4,10,11,15,16,17,18,21,24,26,27,28,29,31,33,34,35,36 stroke:#f57c00,stroke-width:2px
  linkStyle 1,2,12,32,37 stroke:#f57c00,stroke-width:2px
  linkStyle 8,9,22,23 stroke:#d32f2f,stroke-width:3px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class django_core_checks___init___py,django_core_checks_caches_py,django_core_checks_files_py,django_db_models___init___py,django_db_models_fields___init___py,django_db_models_fields_files_py cycle
```
**Execution chain:** django/core/cache/backends/dummy.py → django/core/cache/backends/base.py → django/utils/module_loading.py → django/apps/__init__.py → django/apps/config.py → django/conf/__init__.py → django/urls/__init__.py → django/urls/resolvers.py → django/core/checks/__init__.py → django/core/checks/messages.py → django/db/models/__init__.py → django/db/models/fields/__init__.py → django/forms/__init__.py → django/forms/widgets.py → django/templatetags/static.py → django/contrib/staticfiles/storage.py → django/contrib/staticfiles/utils.py

#### Path Group 2

```mermaid
flowchart LR
  django_apps___init___py["django/apps/__init__.py"]
  django_apps_config_py["django/apps/config.py"]
  django_conf___init___py["django/conf/__init__.py"]
  django_contrib_staticfiles_storage_py["django/contrib/staticfiles/storage.py"]
  django_contrib_staticfiles_utils_py["django/contrib/staticfiles/utils.py"]
  django_core_cache_backends_base_py["django/core/cache/backends/base.py"]
  django_core_cache_backends_filebased_py["django/core/cache/backends/filebased.py"]
  django_core_cache_backends_locmem_py["django/core/cache/backends/locmem.py"]
  django_core_checks___init___py["django/core/checks/__init__.py"]
  django_core_checks_caches_py["django/core/checks/caches.py"]
  django_core_checks_files_py["django/core/checks/files.py"]
  django_core_checks_messages_py["django/core/checks/messages.py"]
  django_core_files___init___py["django/core/files/__init__.py"]
  django_core_files_base_py["django/core/files/base.py"]
  django_core_files_images_py["django/core/files/images.py"]
  django_core_files_locks_py["django/core/files/locks.py"]
  django_core_files_move_py["django/core/files/move.py"]
  django_core_files_storage___init___py["django/core/files/storage/__init__.py"]
  django_core_files_storage_base_py["django/core/files/storage/base.py"]
  django_core_files_storage_filesystem_py["django/core/files/storage/filesystem.py"]
  django_core_files_storage_handler_py["django/core/files/storage/handler.py"]
  django_core_files_storage_memory_py["django/core/files/storage/memory.py"]
  django_core_files_storage_mixins_py["django/core/files/storage/mixins.py"]
  django_core_files_temp_py["django/core/files/temp.py"]
  django_core_files_uploadedfile_py["django/core/files/uploadedfile.py"]
  django_core_files_uploadhandler_py["django/core/files/uploadhandler.py"]
  django_core_files_utils_py["django/core/files/utils.py"]
  django_db_models___init___py["django/db/models/__init__.py"]
  django_db_models_fields___init___py["django/db/models/fields/__init__.py"]
  django_db_models_fields_files_py["django/db/models/fields/files.py"]
  django_forms___init___py["django/forms/__init__.py"]
  django_forms_widgets_py["django/forms/widgets.py"]
  django_http___init___py["django/http/__init__.py"]
  django_http_request_py["django/http/request.py"]
  django_templatetags_static_py["django/templatetags/static.py"]
  django_urls___init___py["django/urls/__init__.py"]
  django_urls_base_py["django/urls/base.py"]
  django_urls_resolvers_py["django/urls/resolvers.py"]
  django_utils_module_loading_py["django/utils/module_loading.py"]
  django_apps___init___py --> django_apps_config_py
  django_apps_config_py -.-> django_conf___init___py
  django_conf___init___py -.-> django_urls___init___py
  django_contrib_staticfiles_storage_py --> django_contrib_staticfiles_utils_py
  django_core_cache_backends_base_py --> django_utils_module_loading_py
  django_core_cache_backends_filebased_py --> django_core_files_locks_py
  django_core_cache_backends_filebased_py --> django_core_files_move_py
  django_core_cache_backends_locmem_py --> django_core_cache_backends_base_py
  django_core_checks___init___py ==> django_core_checks_caches_py
  django_core_checks___init___py ==> django_core_checks_files_py
  django_core_checks___init___py --> django_core_checks_messages_py
  django_core_checks_caches_py --> django_core_cache_backends_filebased_py
  django_core_checks_messages_py -.-> django_db_models___init___py
  django_core_files___init___py --> django_core_files_base_py
  django_core_files_base_py --> django_core_files_utils_py
  django_core_files_storage___init___py --> django_core_files_storage_base_py
  django_core_files_storage___init___py --> django_core_files_storage_filesystem_py
  django_core_files_storage___init___py --> django_core_files_storage_handler_py
  django_core_files_storage___init___py --> django_core_files_storage_memory_py
  django_core_files_storage_filesystem_py --> django_core_files_storage_mixins_py
  django_core_files_uploadedfile_py --> django_core_files_temp_py
  django_core_files_uploadhandler_py --> django_core_files_uploadedfile_py
  django_db_models___init___py ==> django_db_models_fields___init___py
  django_db_models___init___py ==> django_db_models_fields_files_py
  django_db_models_fields___init___py --> django_forms___init___py
  django_db_models_fields_files_py --> django_core_files_images_py
  django_db_models_fields_files_py --> django_core_files_storage___init___py
  django_forms___init___py --> django_forms_widgets_py
  django_forms_widgets_py --> django_templatetags_static_py
  django_http___init___py --> django_http_request_py
  django_http_request_py --> django_core_files___init___py
  django_http_request_py --> django_core_files_uploadhandler_py
  django_templatetags_static_py -.-> django_contrib_staticfiles_storage_py
  django_urls___init___py --> django_urls_base_py
  django_urls___init___py --> django_urls_resolvers_py
  django_urls_base_py --> django_http___init___py
  django_urls_resolvers_py --> django_core_checks___init___py
  django_utils_module_loading_py -.-> django_apps___init___py
  linkStyle 0,3,4,10,11,15,16,17,18,21,24,26,27,28,29,31,33,34,35,36 stroke:#f57c00,stroke-width:2px
  linkStyle 1,2,12,32,37 stroke:#f57c00,stroke-width:2px
  linkStyle 8,9,22,23 stroke:#d32f2f,stroke-width:3px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class django_core_checks___init___py,django_core_checks_caches_py,django_core_checks_files_py,django_db_models___init___py,django_db_models_fields___init___py,django_db_models_fields_files_py cycle
```
**Execution chain:** django/core/cache/backends/locmem.py → django/core/cache/backends/base.py → django/utils/module_loading.py → django/apps/__init__.py → django/apps/config.py → django/conf/__init__.py → django/urls/__init__.py → django/urls/resolvers.py → django/core/checks/__init__.py → django/core/checks/messages.py → django/db/models/__init__.py → django/db/models/fields/__init__.py → django/forms/__init__.py → django/forms/widgets.py → django/templatetags/static.py → django/contrib/staticfiles/storage.py → django/contrib/staticfiles/utils.py

### Combined Flow (All `files` Paths)

```mermaid
flowchart LR
  dir_django["django<br/>2 files"]
  dir_django_apps["django/apps<br/>3 files"]
  dir_django_conf["django/conf<br/>6 files"]
  dir_django_contrib["django/contrib<br/>167 files"]
  dir_django_core["django/core<br/>101 files"]
  dir_django_db["django/db<br/>78 files"]
  dir_django_dispatch["django/dispatch<br/>2 files"]
  dir_django_forms["django/forms<br/>9 files"]
  dir_django_http["django/http<br/>5 files"]
  dir_django_middleware["django/middleware<br/>7 files"]
  dir_django_template["django/template<br/>23 files"]
  dir_django_templatetags["django/templatetags<br/>5 files"]
  dir_django_urls["django/urls<br/>7 files"]
  dir_django_utils["django/utils<br/>43 files"]
  dir_django_views["django/views<br/>16 files"]
  dir_scripts["scripts<br/>2 files"]
  dir_django -.-> dir_django_urls
  dir_django -.-> dir_django_utils
  dir_django_apps -.-> dir_django_conf
  dir_django_apps --> dir_django_utils
  dir_django_conf -.-> dir_django_urls
  dir_django_conf -->|3| dir_django_utils
  dir_django_conf -->|3| dir_django_views
  dir_django_contrib -->|5| dir_django
  dir_django_contrib -->|3| dir_django_apps
  dir_django_contrib -->|70| dir_django_db
  dir_django_contrib -->|3| dir_django_forms
  dir_django_contrib -->|2| dir_django_template
  dir_django_contrib -->|5| dir_django_urls
  dir_django_contrib -->|17| dir_django_utils
  dir_django_contrib -->|2| dir_django_views
  dir_django_core -->|6| dir_django
  dir_django_core -.-> dir_django_apps
  dir_django_core -->|15| dir_django_conf
  dir_django_core -.->|21| dir_django_db
  dir_django_core --> dir_django_dispatch
  dir_django_core -.-> dir_django_middleware
  dir_django_core -.-> dir_django_template
  dir_django_core -.->|32| dir_django_utils
  dir_django_db -->|4| dir_django
  dir_django_db -->|2| dir_django_conf
  dir_django_db -->|14| dir_django_core
  dir_django_db --> dir_django_dispatch
  dir_django_db -->|2| dir_django_forms
  dir_django_db -->|7| dir_django_utils
  dir_django_forms -.->|2| dir_django_template
  dir_django_forms --> dir_django_templatetags
  dir_django_forms --> dir_django_utils
  dir_django_http -->|7| dir_django_core
  dir_django_http -->|5| dir_django_utils
  dir_django_middleware -->|4| dir_django_http
  dir_django_middleware -->|6| dir_django_utils
  dir_django_template -->|2| dir_django_conf
  dir_django_template -->|2| dir_django_core
  dir_django_template --> dir_django_dispatch
  dir_django_template -.-> dir_django_forms
  dir_django_template --> dir_django_middleware
  dir_django_template -->|16| dir_django_utils
  dir_django_templatetags -.-> dir_django_contrib
  dir_django_templatetags -->|5| dir_django_template
  dir_django_urls -.-> dir_django_conf
  dir_django_urls -->|2| dir_django_core
  dir_django_urls --> dir_django_http
  dir_django_urls -->|3| dir_django_utils
  dir_django_urls -.-> dir_django_views
  dir_django_utils -.->|3| dir_django
  dir_django_utils -.-> dir_django_apps
  dir_django_utils -.->|6| dir_django_conf
  dir_django_utils -.->|6| dir_django_core
  dir_django_utils --> dir_django_dispatch
  dir_django_utils --> dir_django_http
  dir_django_utils -.-> dir_django_middleware
  dir_django_utils --> dir_django_template
  dir_django_utils -.-> dir_django_urls
  dir_django_views -->|5| dir_django_template
  dir_scripts -.->|2| dir_django
  linkStyle 0,1,2,4,16,18,20,21,22,29,39,42,44,48,49,50,51,52,57 stroke:#f57c00,stroke-width:2px
  linkStyle 3,5,6,13,15,17,19,23,24,25,26,27,28,30,31,32,33,34,35,36,37,38,40,41,45,46,47,53,54,56,58 stroke:#f57c00,stroke-width:2px
```

## Feature: `gis`

### Representative Paths

#### Path Group 1

```mermaid
flowchart LR
  dir_django["django<br/>1 file"]
  dir_django_apps["django/apps<br/>3 files"]
  dir_django_conf["django/conf<br/>2 files"]
  dir_django_conf_locale["django/conf/locale<br/>1 file"]
  dir_django_conf_urls["django/conf/urls<br/>1 file"]
  dir_django_contrib_gis["django/contrib/gis<br/>1 file"]
  dir_django_contrib_sites["django/contrib/sites<br/>3 files"]
  dir_django_contrib_staticfiles["django/contrib/staticfiles<br/>2 files"]
  dir_django_contrib_syndication["django/contrib/syndication<br/>1 file"]
  dir_django_core["django/core<br/>5 files"]
  dir_django_core_cache["django/core/cache<br/>3 files"]
  dir_django_core_checks["django/core/checks<br/>17 files"]
  dir_django_core_files["django/core/files<br/>15 files"]
  dir_django_core_mail["django/core/mail<br/>6 files"]
  dir_django_core_management["django/core/management<br/>3 files"]
  dir_django_core_serializers["django/core/serializers<br/>4 files"]
  dir_django_db["django/db<br/>3 files"]
  dir_django_db_backends["django/db/backends<br/>3 files"]
  dir_django_db_migrations["django/db/migrations<br/>14 files"]
  dir_django_db_models["django/db/models<br/>44 files"]
  dir_django_dispatch["django/dispatch<br/>2 files"]
  dir_django_forms["django/forms<br/>7 files"]
  dir_django_http["django/http<br/>5 files"]
  dir_django_middleware["django/middleware<br/>1 file"]
  dir_django_template["django/template<br/>10 files"]
  dir_django_template_backends["django/template/backends<br/>2 files"]
  dir_django_templatetags["django/templatetags<br/>1 file"]
  dir_django_urls["django/urls<br/>7 files"]
  dir_django_utils["django/utils<br/>36 files"]
  dir_django_utils_translation["django/utils/translation<br/>5 files"]
  dir_django_views["django/views<br/>2 files"]
  dir_django_views_decorators["django/views/decorators<br/>1 file"]
  dir_django_views_generic["django/views/generic<br/>1 file"]
  dir_django -.-> dir_django_utils
  dir_django_conf -.-> dir_django_urls
  dir_django_conf_urls --> dir_django_views
  dir_django_contrib_gis --> dir_django_contrib_syndication
  dir_django_contrib_sites --> dir_django_apps
  dir_django_contrib_sites --> dir_django_db
  dir_django_contrib_sites -->|2| dir_django_db_models
  dir_django_contrib_syndication --> dir_django_contrib_sites
  dir_django_contrib_syndication --> dir_django_core
  dir_django_contrib_syndication --> dir_django_http
  dir_django_contrib_syndication -->|2| dir_django_template
  dir_django_contrib_syndication --> dir_django_utils_translation
  dir_django_core -->|4| dir_django_utils
  dir_django_core_checks -->|2| dir_django_core_cache
  dir_django_core_checks -.-> dir_django_core_management
  dir_django_core_checks --> dir_django_utils
  dir_django_core_management -.-> dir_django_db_migrations
  dir_django_db -.-> dir_django_db_backends
  dir_django_db --> dir_django_utils
  dir_django_db_migrations --> dir_django_utils
  dir_django_db_models -->|3| dir_django_core_files
  dir_django_db_models --> dir_django_db
  dir_django_db_models -.->|2| dir_django_db_backends
  dir_django_db_models --> dir_django_forms
  dir_django_db_models -->|3| dir_django_utils
  dir_django_forms --> dir_django_templatetags
  dir_django_http -->|3| dir_django_core
  dir_django_http -->|2| dir_django_core_files
  dir_django_http -->|2| dir_django_utils
  dir_django_template --> dir_django_dispatch
  dir_django_template ==> dir_django_template_backends
  dir_django_template -->|4| dir_django_utils
  dir_django_template_backends --> dir_django_core_checks
  dir_django_templatetags -.-> dir_django_contrib_staticfiles
  dir_django_urls -.-> dir_django_conf_urls
  dir_django_urls -.-> dir_django_views
  dir_django_utils --> dir_django
  dir_django_utils --> dir_django_conf
  dir_django_utils --> dir_django_core
  dir_django_utils --> dir_django_core_mail
  dir_django_utils --> dir_django_core_management
  dir_django_utils -.-> dir_django_core_serializers
  dir_django_utils -.-> dir_django_middleware
  dir_django_utils_translation -.-> dir_django_conf_locale
  dir_django_utils_translation --> dir_django_utils
  dir_django_views --> dir_django_views_decorators
  dir_django_views --> dir_django_views_generic
  dir_django_views_generic --> dir_django_template
  linkStyle 0,1,14,16,22,33,34,35,41 stroke:#f57c00,stroke-width:2px
  linkStyle 2,12,13,15,18,19,20,21,23,24,25,26,27,28,29,31,32,36,37,38,39,44,45,46,47 stroke:#f57c00,stroke-width:2px
  linkStyle 30 stroke:#d32f2f,stroke-width:3px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class dir_django_template,dir_django_template_backends cycle
```
**Execution chain:** django/contrib/gis/feeds.py → django/contrib/syndication/views.py → django/template/__init__.py → django/template/autoreload.py → django/template/backends/django.py → django/core/checks/__init__.py → django/core/checks/commands.py → django/core/management/__init__.py → django/core/management/base.py → django/db/migrations/executor.py → django/db/migrations/__init__.py → django/db/migrations/operations/__init__.py → django/db/migrations/operations/fields.py → django/db/migrations/operations/base.py

#### Path Group 2

```mermaid
flowchart LR
  dir_django["django<br/>1 file"]
  dir_django_apps["django/apps<br/>3 files"]
  dir_django_conf["django/conf<br/>2 files"]
  dir_django_conf_locale["django/conf/locale<br/>1 file"]
  dir_django_conf_urls["django/conf/urls<br/>1 file"]
  dir_django_contrib_gis["django/contrib/gis<br/>1 file"]
  dir_django_core["django/core<br/>1 file"]
  dir_django_core_cache["django/core/cache<br/>1 file"]
  dir_django_core_cache_backends["django/core/cache/backends<br/>2 files"]
  dir_django_core_checks["django/core/checks<br/>13 files"]
  dir_django_core_checks_compatibility["django/core/checks/compatibility<br/>1 file"]
  dir_django_core_checks_security["django/core/checks/security<br/>3 files"]
  dir_django_core_files["django/core/files<br/>2 files"]
  dir_django_core_mail["django/core/mail<br/>6 files"]
  dir_django_core_management["django/core/management<br/>3 files"]
  dir_django_db_migrations["django/db/migrations<br/>9 files"]
  dir_django_db_migrations_operations["django/db/migrations/operations<br/>5 files"]
  dir_django_dispatch["django/dispatch<br/>2 files"]
  dir_django_forms["django/forms<br/>1 file"]
  dir_django_middleware["django/middleware<br/>1 file"]
  dir_django_template["django/template<br/>10 files"]
  dir_django_template_backends["django/template/backends<br/>4 files"]
  dir_django_urls["django/urls<br/>7 files"]
  dir_django_utils["django/utils<br/>20 files"]
  dir_django_utils_translation["django/utils/translation<br/>5 files"]
  dir_django_views["django/views<br/>2 files"]
  dir_django_views_decorators["django/views/decorators<br/>1 file"]
  dir_django_views_generic["django/views/generic<br/>1 file"]
  dir_django -.-> dir_django_utils
  dir_django_conf -.-> dir_django_urls
  dir_django_conf_urls --> dir_django_views
  dir_django_contrib_gis --> dir_django_utils_translation
  dir_django_core -->|2| dir_django_utils
  dir_django_core_cache --> dir_django_core_cache_backends
  dir_django_core_cache_backends -->|2| dir_django_core_files
  dir_django_core_checks --> dir_django_core_cache
  dir_django_core_checks --> dir_django_core_cache_backends
  dir_django_core_checks ==> dir_django_core_checks_compatibility
  dir_django_core_checks ==>|3| dir_django_core_checks_security
  dir_django_core_checks -.-> dir_django_core_management
  dir_django_core_checks_security -.-> dir_django_middleware
  dir_django_core_checks_security --> dir_django_utils
  dir_django_core_management -.-> dir_django_db_migrations
  dir_django_core_management --> dir_django_utils
  dir_django_db_migrations --> dir_django_db_migrations_operations
  dir_django_db_migrations_operations --> dir_django_utils
  dir_django_forms -.-> dir_django_template_backends
  dir_django_middleware --> dir_django_utils
  dir_django_template -.-> dir_django_forms
  dir_django_template -.-> dir_django_template_backends
  dir_django_template -->|4| dir_django_utils
  dir_django_urls -.-> dir_django_conf_urls
  dir_django_urls -->|2| dir_django_core_checks
  dir_django_urls -.-> dir_django_views
  dir_django_utils --> dir_django
  dir_django_utils --> dir_django_apps
  dir_django_utils --> dir_django_core
  dir_django_utils --> dir_django_core_mail
  dir_django_utils --> dir_django_core_management
  dir_django_utils --> dir_django_dispatch
  dir_django_utils_translation -.-> dir_django_conf
  dir_django_utils_translation -.-> dir_django_conf_locale
  dir_django_utils_translation --> dir_django_template
  dir_django_utils_translation -->|4| dir_django_utils
  dir_django_views --> dir_django_template
  dir_django_views --> dir_django_views_decorators
  dir_django_views --> dir_django_views_generic
  dir_django_views_generic --> dir_django_template
  dir_django_views_generic --> dir_django_utils
  linkStyle 0,1,11,12,14,18,20,21,23,25,32 stroke:#f57c00,stroke-width:2px
  linkStyle 2,4,5,7,8,13,16,17,19,22,24,26,27,28,29,31,34,35,36,37,38,39 stroke:#f57c00,stroke-width:2px
  linkStyle 9,10 stroke:#d32f2f,stroke-width:3px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class dir_django_core_checks,dir_django_core_checks_compatibility,dir_django_core_checks_security cycle
```
**Execution chain:** django/contrib/gis/views.py → django/utils/translation/__init__.py → django/conf/__init__.py → django/urls/__init__.py → django/urls/resolvers.py → django/core/checks/__init__.py → django/core/checks/commands.py → django/core/management/__init__.py → django/core/management/base.py → django/db/migrations/executor.py → django/db/migrations/__init__.py → django/db/migrations/operations/__init__.py → django/db/migrations/operations/fields.py → django/db/migrations/operations/base.py

### Combined Flow (All `gis` Paths)

```mermaid
flowchart LR
  dir_django["django<br/>3 files"]
  dir_django_apps["django/apps<br/>3 files"]
  dir_django_conf["django/conf<br/>5 files"]
  dir_django_contrib["django/contrib<br/>264 files"]
  dir_django_core["django/core<br/>95 files"]
  dir_django_db["django/db<br/>111 files"]
  dir_django_dispatch["django/dispatch<br/>2 files"]
  dir_django_forms["django/forms<br/>9 files"]
  dir_django_http["django/http<br/>5 files"]
  dir_django_middleware["django/middleware<br/>8 files"]
  dir_django_template["django/template<br/>21 files"]
  dir_django_templatetags["django/templatetags<br/>5 files"]
  dir_django_urls["django/urls<br/>7 files"]
  dir_django_utils["django/utils<br/>45 files"]
  dir_django_views["django/views<br/>17 files"]
  dir_django -.-> dir_django_apps
  dir_django -.-> dir_django_conf
  dir_django -.-> dir_django_urls
  dir_django -.->|2| dir_django_utils
  dir_django_apps -.-> dir_django_conf
  dir_django_apps --> dir_django_utils
  dir_django_conf -.-> dir_django_urls
  dir_django_conf -->|3| dir_django_utils
  dir_django_conf -->|2| dir_django_views
  dir_django_contrib -->|8| dir_django
  dir_django_contrib -.->|79| dir_django_db
  dir_django_contrib -->|7| dir_django_forms
  dir_django_contrib -->|6| dir_django_http
  dir_django_contrib -->|8| dir_django_template
  dir_django_contrib -->|7| dir_django_urls
  dir_django_contrib -->|6| dir_django_views
  dir_django_core -->|5| dir_django
  dir_django_core -.->|17| dir_django_apps
  dir_django_core -->|5| dir_django_conf
  dir_django_core -.->|11| dir_django_db
  dir_django_core --> dir_django_dispatch
  dir_django_core -.-> dir_django_middleware
  dir_django_core -.-> dir_django_template
  dir_django_core -.-> dir_django_urls
  dir_django_core -.->|29| dir_django_utils
  dir_django_db --> dir_django
  dir_django_db -->|5| dir_django_apps
  dir_django_db -->|19| dir_django_core
  dir_django_db -->|2| dir_django_forms
  dir_django_db -->|47| dir_django_utils
  dir_django_forms -.->|2| dir_django_template
  dir_django_forms --> dir_django_templatetags
  dir_django_forms -->|3| dir_django_utils
  dir_django_http -->|8| dir_django_core
  dir_django_http -->|10| dir_django_utils
  dir_django_middleware --> dir_django_http
  dir_django_middleware -->|2| dir_django_urls
  dir_django_middleware -->|5| dir_django_utils
  dir_django_template -->|2| dir_django_apps
  dir_django_template --> dir_django_core
  dir_django_template --> dir_django_dispatch
  dir_django_template -.-> dir_django_forms
  dir_django_template --> dir_django_middleware
  dir_django_template -->|9| dir_django_utils
  dir_django_templatetags -.-> dir_django_contrib
  dir_django_templatetags -->|4| dir_django_template
  dir_django_urls -.-> dir_django_conf
  dir_django_urls -->|2| dir_django_core
  dir_django_urls --> dir_django_http
  dir_django_urls -->|4| dir_django_utils
  dir_django_urls -.-> dir_django_views
  dir_django_utils -.->|3| dir_django
  dir_django_utils -.->|2| dir_django_apps
  dir_django_utils -.->|4| dir_django_conf
  dir_django_utils -.->|7| dir_django_core
  dir_django_utils --> dir_django_dispatch
  dir_django_utils -.-> dir_django_middleware
  dir_django_utils --> dir_django_template
  dir_django_views -->|2| dir_django_middleware
  dir_django_views -->|3| dir_django_template
  linkStyle 0,1,2,3,4,6,17,19,21,22,23,24,30,41,44,46,50,51,52,53,54 stroke:#f57c00,stroke-width:2px
  linkStyle 5,7,8,16,18,20,25,26,27,28,29,31,32,33,34,35,37,38,39,40,42,43,47,48,49,55,57,59 stroke:#f57c00,stroke-width:2px
```

## Feature: `man`

### Representative Paths

#### Path Group 1

```mermaid
flowchart LR
  django___init___py["django/__init__.py"]
  django_apps___init___py["django/apps/__init__.py"]
  django_apps_config_py["django/apps/config.py"]
  django_conf___init___py["django/conf/__init__.py"]
  django_core_cache_backends_base_py["django/core/cache/backends/base.py"]
  django_core_cache_backends_dummy_py["django/core/cache/backends/dummy.py"]
  django_core_checks___init___py["django/core/checks/__init__.py"]
  django_core_checks_commands_py["django/core/checks/commands.py"]
  django_core_checks_messages_py["django/core/checks/messages.py"]
  django_core_management___init___py["django/core/management/__init__.py"]
  django_core_management_base_py["django/core/management/base.py"]
  django_core_management_color_py["django/core/management/color.py"]
  django_db_migrations___init___py["django/db/migrations/__init__.py"]
  django_db_migrations_exceptions_py["django/db/migrations/exceptions.py"]
  django_db_migrations_executor_py["django/db/migrations/executor.py"]
  django_db_migrations_graph_py["django/db/migrations/graph.py"]
  django_db_migrations_loader_py["django/db/migrations/loader.py"]
  django_db_migrations_migration_py["django/db/migrations/migration.py"]
  django_db_migrations_operations___init___py["django/db/migrations/operations/__init__.py"]
  django_db_migrations_operations_base_py["django/db/migrations/operations/base.py"]
  django_db_migrations_operations_fields_py["django/db/migrations/operations/fields.py"]
  django_db_migrations_operations_models_py["django/db/migrations/operations/models.py"]
  django_db_migrations_operations_special_py["django/db/migrations/operations/special.py"]
  django_db_migrations_recorder_py["django/db/migrations/recorder.py"]
  django_db_migrations_state_py["django/db/migrations/state.py"]
  django_db_migrations_utils_py["django/db/migrations/utils.py"]
  django_db_models___init___py["django/db/models/__init__.py"]
  django_db_models_manager_py["django/db/models/manager.py"]
  django_urls___init___py["django/urls/__init__.py"]
  django_urls_resolvers_py["django/urls/resolvers.py"]
  django_utils___init___py["django/utils/__init__.py"]
  django_utils_copy_py["django/utils/copy.py"]
  django_utils_functional_py["django/utils/functional.py"]
  django_utils_log_py["django/utils/log.py"]
  django_utils_module_loading_py["django/utils/module_loading.py"]
  django_utils_regex_helper_py["django/utils/regex_helper.py"]
  django_utils_termcolors_py["django/utils/termcolors.py"]
  django_utils_warnings_py["django/utils/warnings.py"]
  django___init___py -.-> django_utils_log_py
  django_apps___init___py --> django_apps_config_py
  django_apps_config_py -.-> django_conf___init___py
  django_conf___init___py -.-> django_urls___init___py
  django_core_cache_backends_base_py --> django_utils_module_loading_py
  django_core_cache_backends_base_py --> django_utils_regex_helper_py
  django_core_cache_backends_dummy_py --> django_core_cache_backends_base_py
  django_core_checks___init___py ==> django_core_checks_commands_py
  django_core_checks___init___py --> django_core_checks_messages_py
  django_core_checks_commands_py -.-> django_core_management___init___py
  django_core_checks_messages_py -.-> django_db_models___init___py
  django_core_management___init___py --> django_core_management_base_py
  django_core_management_base_py -.-> django_db_migrations_executor_py
  django_core_management_color_py --> django_utils___init___py
  django_core_management_color_py --> django_utils_termcolors_py
  django_db_migrations___init___py --> django_db_migrations_migration_py
  django_db_migrations___init___py --> django_db_migrations_operations___init___py
  django_db_migrations_executor_py --> django_db_migrations___init___py
  django_db_migrations_executor_py --> django_db_migrations_exceptions_py
  django_db_migrations_executor_py --> django_db_migrations_loader_py
  django_db_migrations_executor_py --> django_db_migrations_recorder_py
  django_db_migrations_executor_py --> django_db_migrations_state_py
  django_db_migrations_loader_py --> django_db_migrations_graph_py
  django_db_migrations_operations___init___py --> django_db_migrations_operations_fields_py
  django_db_migrations_operations___init___py --> django_db_migrations_operations_models_py
  django_db_migrations_operations___init___py --> django_db_migrations_operations_special_py
  django_db_migrations_operations_fields_py --> django_db_migrations_operations_base_py
  django_db_migrations_operations_fields_py --> django_utils_copy_py
  django_db_migrations_state_py --> django_db_migrations_utils_py
  django_db_models___init___py ==> django_db_models_manager_py
  django_urls___init___py --> django_urls_resolvers_py
  django_urls_resolvers_py --> django_core_checks___init___py
  django_utils_functional_py -.-> django_utils_warnings_py
  django_utils_log_py --> django_core_management_color_py
  django_utils_module_loading_py -.-> django_apps___init___py
  django_utils_regex_helper_py --> django_utils_functional_py
  django_utils_warnings_py --> django___init___py
  linkStyle 0,2,3,9,10,12,32,34 stroke:#f57c00,stroke-width:2px
  linkStyle 1,4,5,8,11,15,16,17,18,19,20,21,22,23,24,25,26,27,28,30,31,35,36 stroke:#f57c00,stroke-width:2px
  linkStyle 7,29 stroke:#d32f2f,stroke-width:3px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class django_core_checks___init___py,django_core_checks_commands_py,django_db_models___init___py,django_db_models_manager_py cycle
```
**Execution chain:** django/core/cache/backends/dummy.py → django/core/cache/backends/base.py → django/utils/module_loading.py → django/apps/__init__.py → django/apps/config.py → django/conf/__init__.py → django/urls/__init__.py → django/urls/resolvers.py → django/core/checks/__init__.py → django/core/checks/commands.py → django/core/management/__init__.py → django/core/management/base.py → django/db/migrations/executor.py → django/db/migrations/__init__.py → django/db/migrations/operations/__init__.py → django/db/migrations/operations/fields.py → django/db/migrations/operations/base.py

#### Path Group 2

```mermaid
flowchart LR
  django___init___py["django/__init__.py"]
  django_apps___init___py["django/apps/__init__.py"]
  django_apps_config_py["django/apps/config.py"]
  django_conf___init___py["django/conf/__init__.py"]
  django_core_cache_backends_base_py["django/core/cache/backends/base.py"]
  django_core_cache_backends_locmem_py["django/core/cache/backends/locmem.py"]
  django_core_checks___init___py["django/core/checks/__init__.py"]
  django_core_checks_commands_py["django/core/checks/commands.py"]
  django_core_checks_messages_py["django/core/checks/messages.py"]
  django_core_management___init___py["django/core/management/__init__.py"]
  django_core_management_base_py["django/core/management/base.py"]
  django_core_management_color_py["django/core/management/color.py"]
  django_db_migrations___init___py["django/db/migrations/__init__.py"]
  django_db_migrations_exceptions_py["django/db/migrations/exceptions.py"]
  django_db_migrations_executor_py["django/db/migrations/executor.py"]
  django_db_migrations_graph_py["django/db/migrations/graph.py"]
  django_db_migrations_loader_py["django/db/migrations/loader.py"]
  django_db_migrations_migration_py["django/db/migrations/migration.py"]
  django_db_migrations_operations___init___py["django/db/migrations/operations/__init__.py"]
  django_db_migrations_operations_base_py["django/db/migrations/operations/base.py"]
  django_db_migrations_operations_fields_py["django/db/migrations/operations/fields.py"]
  django_db_migrations_operations_models_py["django/db/migrations/operations/models.py"]
  django_db_migrations_operations_special_py["django/db/migrations/operations/special.py"]
  django_db_migrations_recorder_py["django/db/migrations/recorder.py"]
  django_db_migrations_state_py["django/db/migrations/state.py"]
  django_db_migrations_utils_py["django/db/migrations/utils.py"]
  django_db_models___init___py["django/db/models/__init__.py"]
  django_db_models_manager_py["django/db/models/manager.py"]
  django_urls___init___py["django/urls/__init__.py"]
  django_urls_resolvers_py["django/urls/resolvers.py"]
  django_utils___init___py["django/utils/__init__.py"]
  django_utils_copy_py["django/utils/copy.py"]
  django_utils_functional_py["django/utils/functional.py"]
  django_utils_log_py["django/utils/log.py"]
  django_utils_module_loading_py["django/utils/module_loading.py"]
  django_utils_regex_helper_py["django/utils/regex_helper.py"]
  django_utils_termcolors_py["django/utils/termcolors.py"]
  django_utils_warnings_py["django/utils/warnings.py"]
  django___init___py -.-> django_utils_log_py
  django_apps___init___py --> django_apps_config_py
  django_apps_config_py -.-> django_conf___init___py
  django_conf___init___py -.-> django_urls___init___py
  django_core_cache_backends_base_py --> django_utils_module_loading_py
  django_core_cache_backends_base_py --> django_utils_regex_helper_py
  django_core_cache_backends_locmem_py --> django_core_cache_backends_base_py
  django_core_checks___init___py ==> django_core_checks_commands_py
  django_core_checks___init___py --> django_core_checks_messages_py
  django_core_checks_commands_py -.-> django_core_management___init___py
  django_core_checks_messages_py -.-> django_db_models___init___py
  django_core_management___init___py --> django_core_management_base_py
  django_core_management_base_py -.-> django_db_migrations_executor_py
  django_core_management_color_py --> django_utils___init___py
  django_core_management_color_py --> django_utils_termcolors_py
  django_db_migrations___init___py --> django_db_migrations_migration_py
  django_db_migrations___init___py --> django_db_migrations_operations___init___py
  django_db_migrations_executor_py --> django_db_migrations___init___py
  django_db_migrations_executor_py --> django_db_migrations_exceptions_py
  django_db_migrations_executor_py --> django_db_migrations_loader_py
  django_db_migrations_executor_py --> django_db_migrations_recorder_py
  django_db_migrations_executor_py --> django_db_migrations_state_py
  django_db_migrations_loader_py --> django_db_migrations_graph_py
  django_db_migrations_operations___init___py --> django_db_migrations_operations_fields_py
  django_db_migrations_operations___init___py --> django_db_migrations_operations_models_py
  django_db_migrations_operations___init___py --> django_db_migrations_operations_special_py
  django_db_migrations_operations_fields_py --> django_db_migrations_operations_base_py
  django_db_migrations_operations_fields_py --> django_utils_copy_py
  django_db_migrations_state_py --> django_db_migrations_utils_py
  django_db_models___init___py ==> django_db_models_manager_py
  django_urls___init___py --> django_urls_resolvers_py
  django_urls_resolvers_py --> django_core_checks___init___py
  django_utils_functional_py -.-> django_utils_warnings_py
  django_utils_log_py --> django_core_management_color_py
  django_utils_module_loading_py -.-> django_apps___init___py
  django_utils_regex_helper_py --> django_utils_functional_py
  django_utils_warnings_py --> django___init___py
  linkStyle 0,2,3,9,10,12,32,34 stroke:#f57c00,stroke-width:2px
  linkStyle 1,4,5,8,11,15,16,17,18,19,20,21,22,23,24,25,26,27,28,30,31,35,36 stroke:#f57c00,stroke-width:2px
  linkStyle 7,29 stroke:#d32f2f,stroke-width:3px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class django_core_checks___init___py,django_core_checks_commands_py,django_db_models___init___py,django_db_models_manager_py cycle
```
**Execution chain:** django/core/cache/backends/locmem.py → django/core/cache/backends/base.py → django/utils/module_loading.py → django/apps/__init__.py → django/apps/config.py → django/conf/__init__.py → django/urls/__init__.py → django/urls/resolvers.py → django/core/checks/__init__.py → django/core/checks/commands.py → django/core/management/__init__.py → django/core/management/base.py → django/db/migrations/executor.py → django/db/migrations/__init__.py → django/db/migrations/operations/__init__.py → django/db/migrations/operations/fields.py → django/db/migrations/operations/base.py

### Combined Flow (All `man` Paths)

```mermaid
flowchart LR
  dir_django["django<br/>2 files"]
  dir_django_apps["django/apps<br/>3 files"]
  dir_django_conf["django/conf<br/>5 files"]
  dir_django_contrib["django/contrib<br/>211 files"]
  dir_django_core["django/core<br/>104 files"]
  dir_django_db["django/db<br/>87 files"]
  dir_django_dispatch["django/dispatch<br/>2 files"]
  dir_django_forms["django/forms<br/>9 files"]
  dir_django_http["django/http<br/>5 files"]
  dir_django_middleware["django/middleware<br/>7 files"]
  dir_django_template["django/template<br/>21 files"]
  dir_django_templatetags["django/templatetags<br/>5 files"]
  dir_django_urls["django/urls<br/>7 files"]
  dir_django_utils["django/utils<br/>44 files"]
  dir_django_views["django/views<br/>15 files"]
  dir_django -.-> dir_django_apps
  dir_django -.-> dir_django_conf
  dir_django -.-> dir_django_urls
  dir_django -.->|2| dir_django_utils
  dir_django_apps -.-> dir_django_conf
  dir_django_apps --> dir_django_utils
  dir_django_conf -.-> dir_django_urls
  dir_django_conf -->|3| dir_django_utils
  dir_django_conf -->|2| dir_django_views
  dir_django_contrib -->|8| dir_django
  dir_django_contrib -->|5| dir_django_apps
  dir_django_contrib -->|68| dir_django_db
  dir_django_contrib -->|5| dir_django_http
  dir_django_contrib -->|4| dir_django_template
  dir_django_contrib -->|4| dir_django_urls
  dir_django_contrib -->|34| dir_django_utils
  dir_django_contrib -->|4| dir_django_views
  dir_django_core -->|6| dir_django
  dir_django_core -.->|15| dir_django_apps
  dir_django_core -->|18| dir_django_conf
  dir_django_core -.->|59| dir_django_db
  dir_django_core --> dir_django_dispatch
  dir_django_core -.-> dir_django_middleware
  dir_django_core -.->|2| dir_django_template
  dir_django_core -.->|2| dir_django_urls
  dir_django_core -.->|64| dir_django_utils
  dir_django_db -->|3| dir_django_conf
  dir_django_db -.->|18| dir_django_core
  dir_django_db --> dir_django_dispatch
  dir_django_db -->|2| dir_django_forms
  dir_django_db -->|30| dir_django_utils
  dir_django_forms -.->|2| dir_django_template
  dir_django_forms --> dir_django_templatetags
  dir_django_forms --> dir_django_utils
  dir_django_http -->|5| dir_django_core
  dir_django_http -->|2| dir_django_utils
  dir_django_middleware -->|3| dir_django_http
  dir_django_middleware -->|8| dir_django_utils
  dir_django_template --> dir_django_core
  dir_django_template --> dir_django_dispatch
  dir_django_template -.-> dir_django_forms
  dir_django_template --> dir_django_middleware
  dir_django_template -->|19| dir_django_utils
  dir_django_templatetags -.-> dir_django_contrib
  dir_django_urls -.-> dir_django_conf
  dir_django_urls -->|2| dir_django_core
  dir_django_urls --> dir_django_http
  dir_django_urls -->|6| dir_django_utils
  dir_django_urls -.-> dir_django_views
  dir_django_utils -.->|3| dir_django
  dir_django_utils -.-> dir_django_apps
  dir_django_utils -.->|3| dir_django_conf
  dir_django_utils -.->|7| dir_django_core
  dir_django_utils --> dir_django_dispatch
  dir_django_utils --> dir_django_http
  dir_django_utils -.-> dir_django_middleware
  dir_django_utils --> dir_django_template
  dir_django_views -.->|2| dir_django_middleware
  dir_django_views -->|5| dir_django_template
  dir_django_views -->|7| dir_django_utils
  linkStyle 0,1,2,3,4,6,18,20,22,23,24,25,27,31,40,43,44,48,49,50,51,52 stroke:#f57c00,stroke-width:2px
  linkStyle 5,7,8,15,17,19,21,26,28,29,30,32,33,34,35,36,37,38,39,41,42,45,46,47,53,54,56,58,59 stroke:#f57c00,stroke-width:2px
```

## Feature: `messages`

### Representative Paths

#### Path Group 1

```mermaid
flowchart LR
  dir_django_apps["django/apps<br/>2 files"]
  dir_django_conf["django/conf<br/>1 file"]
  dir_django_contrib_staticfiles["django/contrib/staticfiles<br/>2 files"]
  dir_django_core_cache_backends["django/core/cache/backends<br/>2 files"]
  dir_django_core_checks["django/core/checks<br/>2 files"]
  dir_django_core_files["django/core/files<br/>1 file"]
  dir_django_core_files_storage["django/core/files/storage<br/>6 files"]
  dir_django_db["django/db<br/>1 file"]
  dir_django_db_backends["django/db/backends<br/>1 file"]
  dir_django_db_backends_oracle["django/db/backends/oracle<br/>1 file"]
  dir_django_db_models["django/db/models<br/>14 files"]
  dir_django_db_models_fields["django/db/models/fields<br/>12 files"]
  dir_django_db_models_functions["django/db/models/functions<br/>9 files"]
  dir_django_db_models_sql["django/db/models/sql<br/>6 files"]
  dir_django_forms["django/forms<br/>8 files"]
  dir_django_templatetags["django/templatetags<br/>1 file"]
  dir_django_urls["django/urls<br/>2 files"]
  dir_django_utils["django/utils<br/>6 files"]
  dir_django_apps -.-> dir_django_conf
  dir_django_conf -.-> dir_django_urls
  dir_django_core_cache_backends --> dir_django_utils
  dir_django_core_checks -.-> dir_django_db_models
  dir_django_db_models --> dir_django_db
  dir_django_db_models ==>|7| dir_django_db_models_fields
  dir_django_db_models ==>|2| dir_django_db_models_functions
  dir_django_db_models ==>|3| dir_django_db_models_sql
  dir_django_db_models -->|2| dir_django_utils
  dir_django_db_models_fields --> dir_django_core_files
  dir_django_db_models_fields --> dir_django_core_files_storage
  dir_django_db_models_fields --> dir_django_db_backends
  dir_django_db_models_fields --> dir_django_forms
  dir_django_db_models_fields -->|3| dir_django_utils
  dir_django_db_models_functions -.-> dir_django_db_backends_oracle
  dir_django_forms --> dir_django_templatetags
  dir_django_templatetags -.-> dir_django_contrib_staticfiles
  dir_django_urls --> dir_django_core_checks
  dir_django_utils -.-> dir_django_apps
  linkStyle 0,1,3,14,16,18 stroke:#f57c00,stroke-width:2px
  linkStyle 2,4,8,10,11,12,13,15,17 stroke:#f57c00,stroke-width:2px
  linkStyle 5,6,7 stroke:#d32f2f,stroke-width:3px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class dir_django_db_models,dir_django_db_models_fields,dir_django_db_models_functions,dir_django_db_models_sql cycle
```
**Execution chain:** django/core/cache/backends/dummy.py → django/core/cache/backends/base.py → django/utils/module_loading.py → django/apps/__init__.py → django/apps/config.py → django/conf/__init__.py → django/urls/__init__.py → django/urls/resolvers.py → django/core/checks/__init__.py → django/core/checks/messages.py → django/db/models/__init__.py → django/db/models/fields/__init__.py → django/forms/__init__.py → django/forms/widgets.py → django/templatetags/static.py → django/contrib/staticfiles/storage.py → django/contrib/staticfiles/utils.py

#### Path Group 2

```mermaid
flowchart LR
  dir_django_apps["django/apps<br/>2 files"]
  dir_django_conf["django/conf<br/>1 file"]
  dir_django_contrib_staticfiles["django/contrib/staticfiles<br/>2 files"]
  dir_django_core_cache_backends["django/core/cache/backends<br/>2 files"]
  dir_django_core_checks["django/core/checks<br/>2 files"]
  dir_django_core_files["django/core/files<br/>1 file"]
  dir_django_core_files_storage["django/core/files/storage<br/>6 files"]
  dir_django_db["django/db<br/>1 file"]
  dir_django_db_backends["django/db/backends<br/>1 file"]
  dir_django_db_backends_oracle["django/db/backends/oracle<br/>1 file"]
  dir_django_db_models["django/db/models<br/>14 files"]
  dir_django_db_models_fields["django/db/models/fields<br/>12 files"]
  dir_django_db_models_functions["django/db/models/functions<br/>9 files"]
  dir_django_db_models_sql["django/db/models/sql<br/>6 files"]
  dir_django_forms["django/forms<br/>8 files"]
  dir_django_templatetags["django/templatetags<br/>1 file"]
  dir_django_urls["django/urls<br/>2 files"]
  dir_django_utils["django/utils<br/>6 files"]
  dir_django_apps -.-> dir_django_conf
  dir_django_conf -.-> dir_django_urls
  dir_django_core_cache_backends --> dir_django_utils
  dir_django_core_checks -.-> dir_django_db_models
  dir_django_db_models --> dir_django_db
  dir_django_db_models ==>|7| dir_django_db_models_fields
  dir_django_db_models ==>|2| dir_django_db_models_functions
  dir_django_db_models ==>|3| dir_django_db_models_sql
  dir_django_db_models -->|2| dir_django_utils
  dir_django_db_models_fields --> dir_django_core_files
  dir_django_db_models_fields --> dir_django_core_files_storage
  dir_django_db_models_fields --> dir_django_db_backends
  dir_django_db_models_fields --> dir_django_forms
  dir_django_db_models_fields -->|3| dir_django_utils
  dir_django_db_models_functions -.-> dir_django_db_backends_oracle
  dir_django_forms --> dir_django_templatetags
  dir_django_templatetags -.-> dir_django_contrib_staticfiles
  dir_django_urls --> dir_django_core_checks
  dir_django_utils -.-> dir_django_apps
  linkStyle 0,1,3,14,16,18 stroke:#f57c00,stroke-width:2px
  linkStyle 2,4,8,10,11,12,13,15,17 stroke:#f57c00,stroke-width:2px
  linkStyle 5,6,7 stroke:#d32f2f,stroke-width:3px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class dir_django_db_models,dir_django_db_models_fields,dir_django_db_models_functions,dir_django_db_models_sql cycle
```
**Execution chain:** django/core/cache/backends/locmem.py → django/core/cache/backends/base.py → django/utils/module_loading.py → django/apps/__init__.py → django/apps/config.py → django/conf/__init__.py → django/urls/__init__.py → django/urls/resolvers.py → django/core/checks/__init__.py → django/core/checks/messages.py → django/db/models/__init__.py → django/db/models/fields/__init__.py → django/forms/__init__.py → django/forms/widgets.py → django/templatetags/static.py → django/contrib/staticfiles/storage.py → django/contrib/staticfiles/utils.py

### Combined Flow (All `messages` Paths)

```mermaid
flowchart LR
  dir_django["django<br/>2 files"]
  dir_django_apps["django/apps<br/>3 files"]
  dir_django_conf["django/conf<br/>4 files"]
  dir_django_contrib["django/contrib<br/>143 files"]
  dir_django_core["django/core<br/>94 files"]
  dir_django_db["django/db<br/>71 files"]
  dir_django_dispatch["django/dispatch<br/>2 files"]
  dir_django_forms["django/forms<br/>9 files"]
  dir_django_http["django/http<br/>5 files"]
  dir_django_middleware["django/middleware<br/>7 files"]
  dir_django_tasks["django/tasks<br/>5 files"]
  dir_django_template["django/template<br/>20 files"]
  dir_django_templatetags["django/templatetags<br/>5 files"]
  dir_django_urls["django/urls<br/>7 files"]
  dir_django_utils["django/utils<br/>42 files"]
  dir_django_views["django/views<br/>9 files"]
  dir_docs["docs<br/>1 file"]
  dir_scripts["scripts<br/>2 files"]
  dir_django -.-> dir_django_apps
  dir_django -.-> dir_django_urls
  dir_django -.->|2| dir_django_utils
  dir_django_apps -.-> dir_django_conf
  dir_django_conf -.-> dir_django_urls
  dir_django_conf -->|3| dir_django_utils
  dir_django_conf --> dir_django_views
  dir_django_contrib -->|5| dir_django
  dir_django_contrib -->|2| dir_django_apps
  dir_django_contrib -->|37| dir_django_db
  dir_django_contrib --> dir_django_dispatch
  dir_django_contrib --> dir_django_http
  dir_django_contrib -->|2| dir_django_middleware
  dir_django_contrib --> dir_django_template
  dir_django_contrib -->|4| dir_django_urls
  dir_django_contrib --> dir_django_views
  dir_django_core -->|4| dir_django
  dir_django_core -.-> dir_django_apps
  dir_django_core -->|6| dir_django_conf
  dir_django_core -.->|8| dir_django_db
  dir_django_core --> dir_django_dispatch
  dir_django_core -.-> dir_django_middleware
  dir_django_core -.-> dir_django_template
  dir_django_core -.->|23| dir_django_utils
  dir_django_db --> dir_django
  dir_django_db -->|14| dir_django_core
  dir_django_db -->|2| dir_django_forms
  dir_django_db -->|12| dir_django_utils
  dir_django_forms -.->|2| dir_django_template
  dir_django_forms --> dir_django_templatetags
  dir_django_forms --> dir_django_utils
  dir_django_http -->|5| dir_django_core
  dir_django_http -->|6| dir_django_utils
  dir_django_middleware --> dir_django_http
  dir_django_middleware -->|2| dir_django_urls
  dir_django_middleware -->|5| dir_django_utils
  dir_django_template --> dir_django_core
  dir_django_template -.-> dir_django_forms
  dir_django_template -->|5| dir_django_utils
  dir_django_templatetags -.-> dir_django_contrib
  dir_django_templatetags -->|3| dir_django_template
  dir_django_urls -.-> dir_django_conf
  dir_django_urls -->|2| dir_django_core
  dir_django_urls --> dir_django_http
  dir_django_urls -->|5| dir_django_utils
  dir_django_urls -.-> dir_django_views
  dir_django_utils --> dir_django
  dir_django_utils -.-> dir_django_apps
  dir_django_utils -.->|3| dir_django_conf
  dir_django_utils -.->|6| dir_django_core
  dir_django_utils --> dir_django_dispatch
  dir_django_utils -.-> dir_django_middleware
  dir_django_utils --> dir_django_template
  dir_django_views --> dir_django_middleware
  dir_django_views -->|3| dir_django_template
  dir_docs --> dir_django
  linkStyle 0,1,2,3,4,17,19,21,22,23,28,37,39,41,45,47,48,49 stroke:#f57c00,stroke-width:2px
  linkStyle 5,6,16,18,20,24,25,26,27,29,30,31,32,33,35,36,38,42,43,44,46,50,52,54 stroke:#f57c00,stroke-width:2px
```

## Feature: `migrations`

### Representative Paths

#### Path Group 1

```mermaid
flowchart LR
  django_apps___init___py["django/apps/__init__.py"]
  django_apps_config_py["django/apps/config.py"]
  django_conf___init___py["django/conf/__init__.py"]
  django_core_cache_backends_base_py["django/core/cache/backends/base.py"]
  django_core_cache_backends_dummy_py["django/core/cache/backends/dummy.py"]
  django_core_checks___init___py["django/core/checks/__init__.py"]
  django_core_checks_commands_py["django/core/checks/commands.py"]
  django_core_management___init___py["django/core/management/__init__.py"]
  django_core_management_base_py["django/core/management/base.py"]
  django_db_migrations___init___py["django/db/migrations/__init__.py"]
  django_db_migrations_exceptions_py["django/db/migrations/exceptions.py"]
  django_db_migrations_executor_py["django/db/migrations/executor.py"]
  django_db_migrations_graph_py["django/db/migrations/graph.py"]
  django_db_migrations_loader_py["django/db/migrations/loader.py"]
  django_db_migrations_migration_py["django/db/migrations/migration.py"]
  django_db_migrations_operations___init___py["django/db/migrations/operations/__init__.py"]
  django_db_migrations_operations_base_py["django/db/migrations/operations/base.py"]
  django_db_migrations_operations_fields_py["django/db/migrations/operations/fields.py"]
  django_db_migrations_operations_models_py["django/db/migrations/operations/models.py"]
  django_db_migrations_operations_special_py["django/db/migrations/operations/special.py"]
  django_db_migrations_recorder_py["django/db/migrations/recorder.py"]
  django_db_migrations_state_py["django/db/migrations/state.py"]
  django_db_migrations_utils_py["django/db/migrations/utils.py"]
  django_urls___init___py["django/urls/__init__.py"]
  django_urls_resolvers_py["django/urls/resolvers.py"]
  django_utils_copy_py["django/utils/copy.py"]
  django_utils_module_loading_py["django/utils/module_loading.py"]
  django_apps___init___py --> django_apps_config_py
  django_apps_config_py -.-> django_conf___init___py
  django_conf___init___py -.-> django_urls___init___py
  django_core_cache_backends_base_py --> django_utils_module_loading_py
  django_core_cache_backends_dummy_py --> django_core_cache_backends_base_py
  django_core_checks___init___py ==> django_core_checks_commands_py
  django_core_checks_commands_py -.-> django_core_management___init___py
  django_core_management___init___py --> django_core_management_base_py
  django_core_management_base_py -.-> django_db_migrations_executor_py
  django_db_migrations___init___py --> django_db_migrations_migration_py
  django_db_migrations___init___py --> django_db_migrations_operations___init___py
  django_db_migrations_executor_py --> django_db_migrations___init___py
  django_db_migrations_executor_py --> django_db_migrations_exceptions_py
  django_db_migrations_executor_py --> django_db_migrations_loader_py
  django_db_migrations_executor_py --> django_db_migrations_recorder_py
  django_db_migrations_executor_py --> django_db_migrations_state_py
  django_db_migrations_loader_py --> django_db_migrations_graph_py
  django_db_migrations_operations___init___py --> django_db_migrations_operations_fields_py
  django_db_migrations_operations___init___py --> django_db_migrations_operations_models_py
  django_db_migrations_operations___init___py --> django_db_migrations_operations_special_py
  django_db_migrations_operations_fields_py --> django_db_migrations_operations_base_py
  django_db_migrations_operations_fields_py --> django_utils_copy_py
  django_db_migrations_state_py --> django_db_migrations_utils_py
  django_urls___init___py --> django_urls_resolvers_py
  django_urls_resolvers_py --> django_core_checks___init___py
  django_utils_module_loading_py -.-> django_apps___init___py
  linkStyle 0,3,7,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24 stroke:#f57c00,stroke-width:2px
  linkStyle 1,2,6,8,25 stroke:#f57c00,stroke-width:2px
  linkStyle 5 stroke:#d32f2f,stroke-width:3px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class django_core_checks___init___py,django_core_checks_commands_py cycle
```
**Execution chain:** django/core/cache/backends/dummy.py → django/core/cache/backends/base.py → django/utils/module_loading.py → django/apps/__init__.py → django/apps/config.py → django/conf/__init__.py → django/urls/__init__.py → django/urls/resolvers.py → django/core/checks/__init__.py → django/core/checks/commands.py → django/core/management/__init__.py → django/core/management/base.py → django/db/migrations/executor.py → django/db/migrations/__init__.py → django/db/migrations/operations/__init__.py → django/db/migrations/operations/fields.py → django/db/migrations/operations/base.py

#### Path Group 2

```mermaid
flowchart LR
  django_apps___init___py["django/apps/__init__.py"]
  django_apps_config_py["django/apps/config.py"]
  django_conf___init___py["django/conf/__init__.py"]
  django_core_cache_backends_base_py["django/core/cache/backends/base.py"]
  django_core_cache_backends_locmem_py["django/core/cache/backends/locmem.py"]
  django_core_checks___init___py["django/core/checks/__init__.py"]
  django_core_checks_commands_py["django/core/checks/commands.py"]
  django_core_management___init___py["django/core/management/__init__.py"]
  django_core_management_base_py["django/core/management/base.py"]
  django_db_migrations___init___py["django/db/migrations/__init__.py"]
  django_db_migrations_exceptions_py["django/db/migrations/exceptions.py"]
  django_db_migrations_executor_py["django/db/migrations/executor.py"]
  django_db_migrations_graph_py["django/db/migrations/graph.py"]
  django_db_migrations_loader_py["django/db/migrations/loader.py"]
  django_db_migrations_migration_py["django/db/migrations/migration.py"]
  django_db_migrations_operations___init___py["django/db/migrations/operations/__init__.py"]
  django_db_migrations_operations_base_py["django/db/migrations/operations/base.py"]
  django_db_migrations_operations_fields_py["django/db/migrations/operations/fields.py"]
  django_db_migrations_operations_models_py["django/db/migrations/operations/models.py"]
  django_db_migrations_operations_special_py["django/db/migrations/operations/special.py"]
  django_db_migrations_recorder_py["django/db/migrations/recorder.py"]
  django_db_migrations_state_py["django/db/migrations/state.py"]
  django_db_migrations_utils_py["django/db/migrations/utils.py"]
  django_urls___init___py["django/urls/__init__.py"]
  django_urls_resolvers_py["django/urls/resolvers.py"]
  django_utils_copy_py["django/utils/copy.py"]
  django_utils_module_loading_py["django/utils/module_loading.py"]
  django_apps___init___py --> django_apps_config_py
  django_apps_config_py -.-> django_conf___init___py
  django_conf___init___py -.-> django_urls___init___py
  django_core_cache_backends_base_py --> django_utils_module_loading_py
  django_core_cache_backends_locmem_py --> django_core_cache_backends_base_py
  django_core_checks___init___py ==> django_core_checks_commands_py
  django_core_checks_commands_py -.-> django_core_management___init___py
  django_core_management___init___py --> django_core_management_base_py
  django_core_management_base_py -.-> django_db_migrations_executor_py
  django_db_migrations___init___py --> django_db_migrations_migration_py
  django_db_migrations___init___py --> django_db_migrations_operations___init___py
  django_db_migrations_executor_py --> django_db_migrations___init___py
  django_db_migrations_executor_py --> django_db_migrations_exceptions_py
  django_db_migrations_executor_py --> django_db_migrations_loader_py
  django_db_migrations_executor_py --> django_db_migrations_recorder_py
  django_db_migrations_executor_py --> django_db_migrations_state_py
  django_db_migrations_loader_py --> django_db_migrations_graph_py
  django_db_migrations_operations___init___py --> django_db_migrations_operations_fields_py
  django_db_migrations_operations___init___py --> django_db_migrations_operations_models_py
  django_db_migrations_operations___init___py --> django_db_migrations_operations_special_py
  django_db_migrations_operations_fields_py --> django_db_migrations_operations_base_py
  django_db_migrations_operations_fields_py --> django_utils_copy_py
  django_db_migrations_state_py --> django_db_migrations_utils_py
  django_urls___init___py --> django_urls_resolvers_py
  django_urls_resolvers_py --> django_core_checks___init___py
  django_utils_module_loading_py -.-> django_apps___init___py
  linkStyle 0,3,7,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24 stroke:#f57c00,stroke-width:2px
  linkStyle 1,2,6,8,25 stroke:#f57c00,stroke-width:2px
  linkStyle 5 stroke:#d32f2f,stroke-width:3px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class django_core_checks___init___py,django_core_checks_commands_py cycle
```
**Execution chain:** django/core/cache/backends/locmem.py → django/core/cache/backends/base.py → django/utils/module_loading.py → django/apps/__init__.py → django/apps/config.py → django/conf/__init__.py → django/urls/__init__.py → django/urls/resolvers.py → django/core/checks/__init__.py → django/core/checks/commands.py → django/core/management/__init__.py → django/core/management/base.py → django/db/migrations/executor.py → django/db/migrations/__init__.py → django/db/migrations/operations/__init__.py → django/db/migrations/operations/fields.py → django/db/migrations/operations/base.py

### Combined Flow (All `migrations` Paths)

```mermaid
flowchart LR
  dir_django["django<br/>3 files"]
  dir_django_apps["django/apps<br/>3 files"]
  dir_django_conf["django/conf<br/>4 files"]
  dir_django_contrib["django/contrib<br/>167 files"]
  dir_django_core["django/core<br/>95 files"]
  dir_django_db["django/db<br/>80 files"]
  dir_django_dispatch["django/dispatch<br/>2 files"]
  dir_django_forms["django/forms<br/>9 files"]
  dir_django_http["django/http<br/>5 files"]
  dir_django_middleware["django/middleware<br/>8 files"]
  dir_django_template["django/template<br/>21 files"]
  dir_django_templatetags["django/templatetags<br/>5 files"]
  dir_django_urls["django/urls<br/>7 files"]
  dir_django_utils["django/utils<br/>43 files"]
  dir_django_views["django/views<br/>17 files"]
  dir_scripts["scripts<br/>2 files"]
  dir_django -.-> dir_django_conf
  dir_django -.-> dir_django_urls
  dir_django -.->|2| dir_django_utils
  dir_django_apps -.-> dir_django_conf
  dir_django_apps --> dir_django_utils
  dir_django_conf -.-> dir_django_urls
  dir_django_conf -->|3| dir_django_utils
  dir_django_conf --> dir_django_views
  dir_django_contrib -->|6| dir_django
  dir_django_contrib -->|2| dir_django_apps
  dir_django_contrib -->|91| dir_django_db
  dir_django_contrib -->|4| dir_django_forms
  dir_django_contrib -->|2| dir_django_http
  dir_django_contrib -->|8| dir_django_template
  dir_django_contrib -->|4| dir_django_urls
  dir_django_contrib -->|6| dir_django_views
  dir_django_core -->|3| dir_django
  dir_django_core -->|3| dir_django_apps
  dir_django_core -->|6| dir_django_conf
  dir_django_core -.->|35| dir_django_db
  dir_django_core --> dir_django_dispatch
  dir_django_core -.-> dir_django_middleware
  dir_django_core -.-> dir_django_template
  dir_django_core -.->|22| dir_django_utils
  dir_django_db -->|2| dir_django
  dir_django_db --> dir_django_apps
  dir_django_db -->|4| dir_django_conf
  dir_django_db -.->|16| dir_django_core
  dir_django_db --> dir_django_dispatch
  dir_django_db -->|2| dir_django_forms
  dir_django_db -->|37| dir_django_utils
  dir_django_dispatch --> dir_django_utils
  dir_django_forms -.->|3| dir_django_template
  dir_django_forms --> dir_django_templatetags
  dir_django_forms -->|3| dir_django_utils
  dir_django_http -->|5| dir_django_core
  dir_django_http -->|5| dir_django_utils
  dir_django_middleware --> dir_django_http
  dir_django_middleware -->|2| dir_django_urls
  dir_django_middleware -->|6| dir_django_utils
  dir_django_template --> dir_django_core
  dir_django_template -.-> dir_django_forms
  dir_django_template -->|2| dir_django_utils
  dir_django_templatetags -.-> dir_django_contrib
  dir_django_templatetags -->|3| dir_django_template
  dir_django_urls -.-> dir_django_conf
  dir_django_urls -->|2| dir_django_core
  dir_django_urls --> dir_django_http
  dir_django_urls -->|3| dir_django_utils
  dir_django_urls -.-> dir_django_views
  dir_django_utils --> dir_django
  dir_django_utils -.-> dir_django_apps
  dir_django_utils -.->|4| dir_django_conf
  dir_django_utils -.->|6| dir_django_core
  dir_django_utils --> dir_django_dispatch
  dir_django_utils -.-> dir_django_middleware
  dir_django_utils --> dir_django_template
  dir_django_views -->|2| dir_django_template
  dir_scripts -.-> dir_django
  dir_scripts -.-> dir_django_apps
  linkStyle 0,1,2,3,5,19,21,22,23,27,32,41,43,45,49,51,52,53 stroke:#f57c00,stroke-width:2px
  linkStyle 4,6,7,16,18,20,24,25,26,28,29,30,31,33,34,35,36,37,39,40,42,46,47,48,50,54,56,57 stroke:#f57c00,stroke-width:2px
```

## Feature: `models`

### Representative Paths

#### Path Group 1

```mermaid
flowchart LR
  dir_django_apps["django/apps<br/>2 files"]
  dir_django_conf["django/conf<br/>1 file"]
  dir_django_contrib_staticfiles["django/contrib/staticfiles<br/>2 files"]
  dir_django_core_cache_backends["django/core/cache/backends<br/>2 files"]
  dir_django_core_checks["django/core/checks<br/>4 files"]
  dir_django_core_files["django/core/files<br/>1 file"]
  dir_django_core_files_storage["django/core/files/storage<br/>6 files"]
  dir_django_core_management["django/core/management<br/>2 files"]
  dir_django_db["django/db<br/>1 file"]
  dir_django_db_backends["django/db/backends<br/>1 file"]
  dir_django_db_backends_oracle["django/db/backends/oracle<br/>1 file"]
  dir_django_db_migrations["django/db/migrations<br/>2 files"]
  dir_django_db_migrations_operations["django/db/migrations/operations<br/>2 files"]
  dir_django_db_models["django/db/models<br/>17 files"]
  dir_django_db_models_fields["django/db/models/fields<br/>12 files"]
  dir_django_db_models_functions["django/db/models/functions<br/>9 files"]
  dir_django_db_models_sql["django/db/models/sql<br/>6 files"]
  dir_django_forms["django/forms<br/>8 files"]
  dir_django_templatetags["django/templatetags<br/>1 file"]
  dir_django_urls["django/urls<br/>2 files"]
  dir_django_utils["django/utils<br/>6 files"]
  dir_django_apps -.-> dir_django_conf
  dir_django_conf -.-> dir_django_urls
  dir_django_core_cache_backends --> dir_django_utils
  dir_django_core_checks -.-> dir_django_core_management
  dir_django_core_checks -.->|2| dir_django_db_models
  dir_django_core_management -.-> dir_django_db_migrations
  dir_django_db_migrations --> dir_django_db_migrations_operations
  dir_django_db_models --> dir_django_db
  dir_django_db_models ==>|7| dir_django_db_models_fields
  dir_django_db_models ==>|2| dir_django_db_models_functions
  dir_django_db_models ==>|3| dir_django_db_models_sql
  dir_django_db_models -->|2| dir_django_utils
  dir_django_db_models_fields --> dir_django_core_files
  dir_django_db_models_fields --> dir_django_core_files_storage
  dir_django_db_models_fields --> dir_django_db_backends
  dir_django_db_models_fields --> dir_django_forms
  dir_django_db_models_fields -->|3| dir_django_utils
  dir_django_db_models_functions -.-> dir_django_db_backends_oracle
  dir_django_forms --> dir_django_templatetags
  dir_django_templatetags -.-> dir_django_contrib_staticfiles
  dir_django_urls --> dir_django_core_checks
  dir_django_utils -.-> dir_django_apps
  linkStyle 0,1,3,4,5,17,19,21 stroke:#f57c00,stroke-width:2px
  linkStyle 2,6,7,11,13,14,15,16,18,20 stroke:#f57c00,stroke-width:2px
  linkStyle 8,9,10 stroke:#d32f2f,stroke-width:3px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class dir_django_db_models,dir_django_db_models_fields,dir_django_db_models_functions,dir_django_db_models_sql cycle
```
**Execution chain:** django/core/cache/backends/dummy.py → django/core/cache/backends/base.py → django/utils/module_loading.py → django/apps/__init__.py → django/apps/config.py → django/conf/__init__.py → django/urls/__init__.py → django/urls/resolvers.py → django/core/checks/__init__.py → django/core/checks/messages.py → django/db/models/__init__.py → django/db/models/fields/__init__.py → django/forms/__init__.py → django/forms/widgets.py → django/templatetags/static.py → django/contrib/staticfiles/storage.py → django/contrib/staticfiles/utils.py

#### Path Group 2

```mermaid
flowchart LR
  dir_django_apps["django/apps<br/>2 files"]
  dir_django_conf["django/conf<br/>1 file"]
  dir_django_contrib_staticfiles["django/contrib/staticfiles<br/>2 files"]
  dir_django_core_cache_backends["django/core/cache/backends<br/>2 files"]
  dir_django_core_checks["django/core/checks<br/>4 files"]
  dir_django_core_files["django/core/files<br/>1 file"]
  dir_django_core_files_storage["django/core/files/storage<br/>6 files"]
  dir_django_core_management["django/core/management<br/>2 files"]
  dir_django_db["django/db<br/>1 file"]
  dir_django_db_backends["django/db/backends<br/>1 file"]
  dir_django_db_backends_oracle["django/db/backends/oracle<br/>1 file"]
  dir_django_db_migrations["django/db/migrations<br/>2 files"]
  dir_django_db_migrations_operations["django/db/migrations/operations<br/>2 files"]
  dir_django_db_models["django/db/models<br/>17 files"]
  dir_django_db_models_fields["django/db/models/fields<br/>12 files"]
  dir_django_db_models_functions["django/db/models/functions<br/>9 files"]
  dir_django_db_models_sql["django/db/models/sql<br/>6 files"]
  dir_django_forms["django/forms<br/>8 files"]
  dir_django_templatetags["django/templatetags<br/>1 file"]
  dir_django_urls["django/urls<br/>2 files"]
  dir_django_utils["django/utils<br/>6 files"]
  dir_django_apps -.-> dir_django_conf
  dir_django_conf -.-> dir_django_urls
  dir_django_core_cache_backends --> dir_django_utils
  dir_django_core_checks -.-> dir_django_core_management
  dir_django_core_checks -.->|2| dir_django_db_models
  dir_django_core_management -.-> dir_django_db_migrations
  dir_django_db_migrations --> dir_django_db_migrations_operations
  dir_django_db_models --> dir_django_db
  dir_django_db_models ==>|7| dir_django_db_models_fields
  dir_django_db_models ==>|2| dir_django_db_models_functions
  dir_django_db_models ==>|3| dir_django_db_models_sql
  dir_django_db_models -->|2| dir_django_utils
  dir_django_db_models_fields --> dir_django_core_files
  dir_django_db_models_fields --> dir_django_core_files_storage
  dir_django_db_models_fields --> dir_django_db_backends
  dir_django_db_models_fields --> dir_django_forms
  dir_django_db_models_fields -->|3| dir_django_utils
  dir_django_db_models_functions -.-> dir_django_db_backends_oracle
  dir_django_forms --> dir_django_templatetags
  dir_django_templatetags -.-> dir_django_contrib_staticfiles
  dir_django_urls --> dir_django_core_checks
  dir_django_utils -.-> dir_django_apps
  linkStyle 0,1,3,4,5,17,19,21 stroke:#f57c00,stroke-width:2px
  linkStyle 2,6,7,11,13,14,15,16,18,20 stroke:#f57c00,stroke-width:2px
  linkStyle 8,9,10 stroke:#d32f2f,stroke-width:3px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class dir_django_db_models,dir_django_db_models_fields,dir_django_db_models_functions,dir_django_db_models_sql cycle
```
**Execution chain:** django/core/cache/backends/locmem.py → django/core/cache/backends/base.py → django/utils/module_loading.py → django/apps/__init__.py → django/apps/config.py → django/conf/__init__.py → django/urls/__init__.py → django/urls/resolvers.py → django/core/checks/__init__.py → django/core/checks/messages.py → django/db/models/__init__.py → django/db/models/fields/__init__.py → django/forms/__init__.py → django/forms/widgets.py → django/templatetags/static.py → django/contrib/staticfiles/storage.py → django/contrib/staticfiles/utils.py

### Combined Flow (All `models` Paths)

```mermaid
flowchart LR
  dir_django["django<br/>3 files"]
  dir_django_apps["django/apps<br/>3 files"]
  dir_django_conf["django/conf<br/>5 files"]
  dir_django_contrib["django/contrib<br/>258 files"]
  dir_django_core["django/core<br/>95 files"]
  dir_django_db["django/db<br/>93 files"]
  dir_django_dispatch["django/dispatch<br/>2 files"]
  dir_django_forms["django/forms<br/>9 files"]
  dir_django_http["django/http<br/>5 files"]
  dir_django_middleware["django/middleware<br/>8 files"]
  dir_django_tasks["django/tasks<br/>6 files"]
  dir_django_template["django/template<br/>21 files"]
  dir_django_templatetags["django/templatetags<br/>5 files"]
  dir_django_urls["django/urls<br/>7 files"]
  dir_django_utils["django/utils<br/>43 files"]
  dir_django_views["django/views<br/>17 files"]
  dir_django -.-> dir_django_urls
  dir_django --> dir_django_utils
  dir_django_apps -.-> dir_django_conf
  dir_django_conf -.-> dir_django_urls
  dir_django_conf -->|3| dir_django_utils
  dir_django_conf -->|2| dir_django_views
  dir_django_contrib -->|7| dir_django
  dir_django_contrib -->|2| dir_django_apps
  dir_django_contrib -.->|130| dir_django_db
  dir_django_contrib --> dir_django_dispatch
  dir_django_contrib -->|8| dir_django_forms
  dir_django_contrib -->|6| dir_django_http
  dir_django_contrib --> dir_django_middleware
  dir_django_contrib -->|11| dir_django_template
  dir_django_contrib --> dir_django_templatetags
  dir_django_contrib -->|5| dir_django_urls
  dir_django_contrib -->|11| dir_django_views
  dir_django_core -->|2| dir_django
  dir_django_core -->|4| dir_django_conf
  dir_django_core -.->|22| dir_django_db
  dir_django_core --> dir_django_dispatch
  dir_django_core -.-> dir_django_middleware
  dir_django_core -.-> dir_django_template
  dir_django_core -->|12| dir_django_utils
  dir_django_db -->|3| dir_django
  dir_django_db -->|2| dir_django_apps
  dir_django_db -->|3| dir_django_conf
  dir_django_db -.->|19| dir_django_core
  dir_django_db --> dir_django_dispatch
  dir_django_db -->|2| dir_django_forms
  dir_django_db -->|50| dir_django_utils
  dir_django_forms --> dir_django_core
  dir_django_forms --> dir_django_db
  dir_django_forms -.->|3| dir_django_template
  dir_django_forms --> dir_django_templatetags
  dir_django_forms -->|4| dir_django_utils
  dir_django_http -->|5| dir_django_core
  dir_django_http -->|4| dir_django_utils
  dir_django_middleware -->|3| dir_django_http
  dir_django_middleware -->|2| dir_django_urls
  dir_django_middleware -->|6| dir_django_utils
  dir_django_tasks --> dir_django_db
  dir_django_template --> dir_django_core
  dir_django_template -->|6| dir_django_utils
  dir_django_templatetags -.-> dir_django_contrib
  dir_django_templatetags -->|4| dir_django_template
  dir_django_urls -.-> dir_django_conf
  dir_django_urls -->|2| dir_django_core
  dir_django_urls --> dir_django_http
  dir_django_urls -.-> dir_django_views
  dir_django_utils --> dir_django
  dir_django_utils -.-> dir_django_apps
  dir_django_utils -.->|3| dir_django_conf
  dir_django_utils -.->|4| dir_django_core
  dir_django_utils --> dir_django_http
  dir_django_utils -.-> dir_django_middleware
  dir_django_utils --> dir_django_template
  dir_django_views -->|2| dir_django_http
  dir_django_views -->|3| dir_django_middleware
  dir_django_views -->|2| dir_django_template
  linkStyle 0,2,3,19,21,22,27,33,44,46,49,51,52,53 stroke:#f57c00,stroke-width:2px
  linkStyle 1,4,5,18,20,23,24,25,26,28,29,30,31,32,34,35,36,37,38,40,42,43,47,48,50,54,56,58,59 stroke:#f57c00,stroke-width:2px
```

## Feature: `template`

### Representative Paths

#### Path Group 1

```mermaid
flowchart LR
  django_apps___init___py["django/apps/__init__.py"]
  django_apps_config_py["django/apps/config.py"]
  django_conf___init___py["django/conf/__init__.py"]
  django_conf_urls___init___py["django/conf/urls/__init__.py"]
  django_contrib_staticfiles_storage_py["django/contrib/staticfiles/storage.py"]
  django_contrib_staticfiles_utils_py["django/contrib/staticfiles/utils.py"]
  django_core_cache_backends_base_py["django/core/cache/backends/base.py"]
  django_core_cache_backends_dummy_py["django/core/cache/backends/dummy.py"]
  django_core_checks___init___py["django/core/checks/__init__.py"]
  django_core_checks_messages_py["django/core/checks/messages.py"]
  django_core_checks_templates_py["django/core/checks/templates.py"]
  django_core_validators_py["django/core/validators.py"]
  django_db_models___init___py["django/db/models/__init__.py"]
  django_db_models_fields___init___py["django/db/models/fields/__init__.py"]
  django_forms___init___py["django/forms/__init__.py"]
  django_forms_renderers_py["django/forms/renderers.py"]
  django_forms_widgets_py["django/forms/widgets.py"]
  django_template___init___py["django/template/__init__.py"]
  django_template_autoreload_py["django/template/autoreload.py"]
  django_template_backends_base_py["django/template/backends/base.py"]
  django_template_backends_django_py["django/template/backends/django.py"]
  django_template_backends_jinja2_py["django/template/backends/jinja2.py"]
  django_template_backends_utils_py["django/template/backends/utils.py"]
  django_template_base_py["django/template/base.py"]
  django_template_context_py["django/template/context.py"]
  django_template_engine_py["django/template/engine.py"]
  django_template_exceptions_py["django/template/exceptions.py"]
  django_template_library_py["django/template/library.py"]
  django_template_loader_py["django/template/loader.py"]
  django_template_response_py["django/template/response.py"]
  django_template_utils_py["django/template/utils.py"]
  django_templatetags_static_py["django/templatetags/static.py"]
  django_urls___init___py["django/urls/__init__.py"]
  django_urls_base_py["django/urls/base.py"]
  django_urls_conf_py["django/urls/conf.py"]
  django_urls_resolvers_py["django/urls/resolvers.py"]
  django_utils_dateformat_py["django/utils/dateformat.py"]
  django_utils_dates_py["django/utils/dates.py"]
  django_utils_formats_py["django/utils/formats.py"]
  django_utils_html_py["django/utils/html.py"]
  django_utils_module_loading_py["django/utils/module_loading.py"]
  django_utils_numberformat_py["django/utils/numberformat.py"]
  django_utils_text_py["django/utils/text.py"]
  django_utils_translation___init___py["django/utils/translation/__init__.py"]
  django_utils_translation_template_py["django/utils/translation/template.py"]
  django_views___init___py["django/views/__init__.py"]
  django_views_defaults_py["django/views/defaults.py"]
  django_views_generic_base_py["django/views/generic/base.py"]
  django_apps___init___py --> django_apps_config_py
  django_apps_config_py -.-> django_conf___init___py
  django_conf___init___py -.-> django_urls___init___py
  django_conf_urls___init___py --> django_views_defaults_py
  django_contrib_staticfiles_storage_py --> django_contrib_staticfiles_utils_py
  django_core_cache_backends_base_py --> django_utils_module_loading_py
  django_core_cache_backends_dummy_py --> django_core_cache_backends_base_py
  django_core_checks___init___py --> django_core_checks_messages_py
  django_core_checks___init___py ==> django_core_checks_templates_py
  django_core_checks_messages_py -.-> django_db_models___init___py
  django_db_models___init___py ==> django_db_models_fields___init___py
  django_db_models_fields___init___py --> django_forms___init___py
  django_forms___init___py --> django_forms_widgets_py
  django_forms_renderers_py -.-> django_template_backends_jinja2_py
  django_forms_widgets_py --> django_templatetags_static_py
  django_template___init___py ==> django_template_autoreload_py
  django_template___init___py --> django_template_library_py
  django_template___init___py --> django_template_utils_py
  django_template_autoreload_py -.-> django_forms_renderers_py
  django_template_backends_django_py --> django_template_backends_base_py
  django_template_backends_jinja2_py --> django_template_backends_utils_py
  django_template_base_py --> django_template_context_py
  django_template_base_py -.-> django_template_engine_py
  django_template_base_py --> django_template_exceptions_py
  django_template_base_py --> django_utils_formats_py
  django_template_base_py --> django_utils_html_py
  django_template_base_py --> django_utils_text_py
  django_template_engine_py -.-> django_template_backends_django_py
  django_templatetags_static_py -.-> django_contrib_staticfiles_storage_py
  django_urls___init___py --> django_urls_base_py
  django_urls___init___py --> django_urls_conf_py
  django_urls___init___py --> django_urls_resolvers_py
  django_urls_base_py --> django_utils_translation___init___py
  django_urls_conf_py -.-> django_views___init___py
  django_urls_resolvers_py -.-> django_conf_urls___init___py
  django_urls_resolvers_py --> django_core_checks___init___py
  django_utils_dateformat_py --> django_utils_dates_py
  django_utils_formats_py --> django_utils_dateformat_py
  django_utils_formats_py --> django_utils_numberformat_py
  django_utils_html_py --> django_core_validators_py
  django_utils_module_loading_py -.-> django_apps___init___py
  django_utils_translation___init___py -.-> django_utils_translation_template_py
  django_utils_translation_template_py --> django_template_base_py
  django_views___init___py --> django_views_generic_base_py
  django_views_defaults_py --> django_template___init___py
  django_views_defaults_py --> django_template_loader_py
  django_views_generic_base_py --> django_template_response_py
  linkStyle 0,3,4,5,7,11,12,14,16,17,19,20,24,25,26,29,30,31,32,35,36,37,38,39,42,43,44,45,46 stroke:#f57c00,stroke-width:2px
  linkStyle 1,2,9,13,18,22,27,28,33,34,40,41 stroke:#f57c00,stroke-width:2px
  linkStyle 8,10,15 stroke:#d32f2f,stroke-width:3px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class django_core_checks___init___py,django_core_checks_templates_py,django_db_models___init___py,django_db_models_fields___init___py,django_template___init___py,django_template_autoreload_py cycle
```
**Execution chain:** django/core/cache/backends/dummy.py → django/core/cache/backends/base.py → django/utils/module_loading.py → django/apps/__init__.py → django/apps/config.py → django/conf/__init__.py → django/urls/__init__.py → django/urls/resolvers.py → django/core/checks/__init__.py → django/core/checks/messages.py → django/db/models/__init__.py → django/db/models/fields/__init__.py → django/forms/__init__.py → django/forms/widgets.py → django/templatetags/static.py → django/contrib/staticfiles/storage.py → django/contrib/staticfiles/utils.py

#### Path Group 2

```mermaid
flowchart LR
  django_apps___init___py["django/apps/__init__.py"]
  django_apps_config_py["django/apps/config.py"]
  django_conf___init___py["django/conf/__init__.py"]
  django_conf_urls___init___py["django/conf/urls/__init__.py"]
  django_contrib_staticfiles_storage_py["django/contrib/staticfiles/storage.py"]
  django_contrib_staticfiles_utils_py["django/contrib/staticfiles/utils.py"]
  django_core_cache_backends_base_py["django/core/cache/backends/base.py"]
  django_core_cache_backends_locmem_py["django/core/cache/backends/locmem.py"]
  django_core_checks___init___py["django/core/checks/__init__.py"]
  django_core_checks_messages_py["django/core/checks/messages.py"]
  django_core_checks_templates_py["django/core/checks/templates.py"]
  django_core_validators_py["django/core/validators.py"]
  django_db_models___init___py["django/db/models/__init__.py"]
  django_db_models_fields___init___py["django/db/models/fields/__init__.py"]
  django_forms___init___py["django/forms/__init__.py"]
  django_forms_renderers_py["django/forms/renderers.py"]
  django_forms_widgets_py["django/forms/widgets.py"]
  django_template___init___py["django/template/__init__.py"]
  django_template_autoreload_py["django/template/autoreload.py"]
  django_template_backends_base_py["django/template/backends/base.py"]
  django_template_backends_django_py["django/template/backends/django.py"]
  django_template_backends_jinja2_py["django/template/backends/jinja2.py"]
  django_template_backends_utils_py["django/template/backends/utils.py"]
  django_template_base_py["django/template/base.py"]
  django_template_context_py["django/template/context.py"]
  django_template_engine_py["django/template/engine.py"]
  django_template_exceptions_py["django/template/exceptions.py"]
  django_template_library_py["django/template/library.py"]
  django_template_loader_py["django/template/loader.py"]
  django_template_response_py["django/template/response.py"]
  django_template_utils_py["django/template/utils.py"]
  django_templatetags_static_py["django/templatetags/static.py"]
  django_urls___init___py["django/urls/__init__.py"]
  django_urls_base_py["django/urls/base.py"]
  django_urls_conf_py["django/urls/conf.py"]
  django_urls_resolvers_py["django/urls/resolvers.py"]
  django_utils_dateformat_py["django/utils/dateformat.py"]
  django_utils_dates_py["django/utils/dates.py"]
  django_utils_formats_py["django/utils/formats.py"]
  django_utils_html_py["django/utils/html.py"]
  django_utils_module_loading_py["django/utils/module_loading.py"]
  django_utils_numberformat_py["django/utils/numberformat.py"]
  django_utils_text_py["django/utils/text.py"]
  django_utils_translation___init___py["django/utils/translation/__init__.py"]
  django_utils_translation_template_py["django/utils/translation/template.py"]
  django_views___init___py["django/views/__init__.py"]
  django_views_defaults_py["django/views/defaults.py"]
  django_views_generic_base_py["django/views/generic/base.py"]
  django_apps___init___py --> django_apps_config_py
  django_apps_config_py -.-> django_conf___init___py
  django_conf___init___py -.-> django_urls___init___py
  django_conf_urls___init___py --> django_views_defaults_py
  django_contrib_staticfiles_storage_py --> django_contrib_staticfiles_utils_py
  django_core_cache_backends_base_py --> django_utils_module_loading_py
  django_core_cache_backends_locmem_py --> django_core_cache_backends_base_py
  django_core_checks___init___py --> django_core_checks_messages_py
  django_core_checks___init___py ==> django_core_checks_templates_py
  django_core_checks_messages_py -.-> django_db_models___init___py
  django_db_models___init___py ==> django_db_models_fields___init___py
  django_db_models_fields___init___py --> django_forms___init___py
  django_forms___init___py --> django_forms_widgets_py
  django_forms_renderers_py -.-> django_template_backends_jinja2_py
  django_forms_widgets_py --> django_templatetags_static_py
  django_template___init___py ==> django_template_autoreload_py
  django_template___init___py --> django_template_library_py
  django_template___init___py --> django_template_utils_py
  django_template_autoreload_py -.-> django_forms_renderers_py
  django_template_backends_django_py --> django_template_backends_base_py
  django_template_backends_jinja2_py --> django_template_backends_utils_py
  django_template_base_py --> django_template_context_py
  django_template_base_py -.-> django_template_engine_py
  django_template_base_py --> django_template_exceptions_py
  django_template_base_py --> django_utils_formats_py
  django_template_base_py --> django_utils_html_py
  django_template_base_py --> django_utils_text_py
  django_template_engine_py -.-> django_template_backends_django_py
  django_templatetags_static_py -.-> django_contrib_staticfiles_storage_py
  django_urls___init___py --> django_urls_base_py
  django_urls___init___py --> django_urls_conf_py
  django_urls___init___py --> django_urls_resolvers_py
  django_urls_base_py --> django_utils_translation___init___py
  django_urls_conf_py -.-> django_views___init___py
  django_urls_resolvers_py -.-> django_conf_urls___init___py
  django_urls_resolvers_py --> django_core_checks___init___py
  django_utils_dateformat_py --> django_utils_dates_py
  django_utils_formats_py --> django_utils_dateformat_py
  django_utils_formats_py --> django_utils_numberformat_py
  django_utils_html_py --> django_core_validators_py
  django_utils_module_loading_py -.-> django_apps___init___py
  django_utils_translation___init___py -.-> django_utils_translation_template_py
  django_utils_translation_template_py --> django_template_base_py
  django_views___init___py --> django_views_generic_base_py
  django_views_defaults_py --> django_template___init___py
  django_views_defaults_py --> django_template_loader_py
  django_views_generic_base_py --> django_template_response_py
  linkStyle 0,3,4,5,7,11,12,14,16,17,19,20,24,25,26,29,30,31,32,35,36,37,38,39,42,43,44,45,46 stroke:#f57c00,stroke-width:2px
  linkStyle 1,2,9,13,18,22,27,28,33,34,40,41 stroke:#f57c00,stroke-width:2px
  linkStyle 8,10,15 stroke:#d32f2f,stroke-width:3px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class django_core_checks___init___py,django_core_checks_templates_py,django_db_models___init___py,django_db_models_fields___init___py,django_template___init___py,django_template_autoreload_py cycle
```
**Execution chain:** django/core/cache/backends/locmem.py → django/core/cache/backends/base.py → django/utils/module_loading.py → django/apps/__init__.py → django/apps/config.py → django/conf/__init__.py → django/urls/__init__.py → django/urls/resolvers.py → django/core/checks/__init__.py → django/core/checks/messages.py → django/db/models/__init__.py → django/db/models/fields/__init__.py → django/forms/__init__.py → django/forms/widgets.py → django/templatetags/static.py → django/contrib/staticfiles/storage.py → django/contrib/staticfiles/utils.py

### Combined Flow (All `template` Paths)

```mermaid
flowchart LR
  dir_django["django<br/>3 files"]
  dir_django_apps["django/apps<br/>3 files"]
  dir_django_conf["django/conf<br/>6 files"]
  dir_django_contrib["django/contrib<br/>197 files"]
  dir_django_core["django/core<br/>100 files"]
  dir_django_db["django/db<br/>79 files"]
  dir_django_dispatch["django/dispatch<br/>2 files"]
  dir_django_forms["django/forms<br/>9 files"]
  dir_django_http["django/http<br/>5 files"]
  dir_django_middleware["django/middleware<br/>9 files"]
  dir_django_template["django/template<br/>25 files"]
  dir_django_templatetags["django/templatetags<br/>5 files"]
  dir_django_urls["django/urls<br/>7 files"]
  dir_django_utils["django/utils<br/>46 files"]
  dir_django_views["django/views<br/>19 files"]
  dir_scripts["scripts<br/>2 files"]
  dir_django -.-> dir_django_apps
  dir_django -.-> dir_django_conf
  dir_django -.-> dir_django_urls
  dir_django -.->|2| dir_django_utils
  dir_django_apps -.-> dir_django_conf
  dir_django_conf -.-> dir_django_urls
  dir_django_conf -->|3| dir_django_utils
  dir_django_conf -->|3| dir_django_views
  dir_django_contrib -->|10| dir_django
  dir_django_contrib -.->|76| dir_django_db
  dir_django_contrib -->|7| dir_django_forms
  dir_django_contrib -->|7| dir_django_http
  dir_django_contrib -->|6| dir_django_urls
  dir_django_contrib -->|13| dir_django_views
  dir_django_core -->|6| dir_django
  dir_django_core -->|16| dir_django_conf
  dir_django_core -.->|15| dir_django_db
  dir_django_core --> dir_django_dispatch
  dir_django_core -.-> dir_django_middleware
  dir_django_core -.->|2| dir_django_template
  dir_django_core -.-> dir_django_urls
  dir_django_core -.->|28| dir_django_utils
  dir_django_db -->|4| dir_django
  dir_django_db -->|4| dir_django_conf
  dir_django_db -->|15| dir_django_core
  dir_django_db -->|2| dir_django_forms
  dir_django_db -->|12| dir_django_utils
  dir_django_forms -.->|3| dir_django_template
  dir_django_forms --> dir_django_templatetags
  dir_django_forms -->|2| dir_django_utils
  dir_django_http -->|6| dir_django_core
  dir_django_middleware -->|3| dir_django_http
  dir_django_middleware -->|3| dir_django_urls
  dir_django_middleware -->|6| dir_django_utils
  dir_django_template -->|2| dir_django_apps
  dir_django_template -->|2| dir_django_conf
  dir_django_template -->|4| dir_django_core
  dir_django_template -.-> dir_django_db
  dir_django_template --> dir_django_dispatch
  dir_django_template -.-> dir_django_forms
  dir_django_template -->|2| dir_django_middleware
  dir_django_template -->|37| dir_django_utils
  dir_django_templatetags -.-> dir_django_contrib
  dir_django_urls -.-> dir_django_conf
  dir_django_urls -->|2| dir_django_core
  dir_django_urls --> dir_django_http
  dir_django_urls -->|4| dir_django_utils
  dir_django_urls -.-> dir_django_views
  dir_django_utils -.->|3| dir_django
  dir_django_utils -.-> dir_django_apps
  dir_django_utils -.->|7| dir_django_conf
  dir_django_utils -.->|7| dir_django_core
  dir_django_utils --> dir_django_dispatch
  dir_django_utils --> dir_django_http
  dir_django_utils -.-> dir_django_middleware
  dir_django_utils --> dir_django_template
  dir_django_utils -.-> dir_django_urls
  dir_django_views -->|3| dir_django_middleware
  dir_django_views -->|11| dir_django_template
  dir_scripts -.->|2| dir_django
  linkStyle 0,1,2,3,4,5,16,18,19,20,21,27,39,42,43,47,48,49,50,51,56 stroke:#f57c00,stroke-width:2px
  linkStyle 6,7,14,15,17,22,23,24,25,26,28,29,30,31,32,33,34,35,36,38,40,41,44,45,46,52,53,55,57,58 stroke:#f57c00,stroke-width:2px
```

## Feature: `urls`

### Representative Paths

#### Path Group 1

```mermaid
flowchart LR
  dir_django_apps["django/apps<br/>2 files"]
  dir_django_conf["django/conf<br/>1 file"]
  dir_django_conf_locale["django/conf/locale<br/>1 file"]
  dir_django_conf_urls["django/conf/urls<br/>1 file"]
  dir_django_contrib_staticfiles["django/contrib/staticfiles<br/>2 files"]
  dir_django_core["django/core<br/>3 files"]
  dir_django_core_cache["django/core/cache<br/>1 file"]
  dir_django_core_cache_backends["django/core/cache/backends<br/>3 files"]
  dir_django_core_checks["django/core/checks<br/>13 files"]
  dir_django_core_checks_compatibility["django/core/checks/compatibility<br/>1 file"]
  dir_django_core_checks_security["django/core/checks/security<br/>3 files"]
  dir_django_core_files["django/core/files<br/>9 files"]
  dir_django_core_files_storage["django/core/files/storage<br/>6 files"]
  dir_django_core_management["django/core/management<br/>2 files"]
  dir_django_core_serializers["django/core/serializers<br/>4 files"]
  dir_django_db["django/db<br/>3 files"]
  dir_django_db_backends["django/db/backends<br/>2 files"]
  dir_django_db_backends_oracle["django/db/backends/oracle<br/>1 file"]
  dir_django_db_migrations["django/db/migrations<br/>9 files"]
  dir_django_db_migrations_operations["django/db/migrations/operations<br/>5 files"]
  dir_django_db_models["django/db/models<br/>17 files"]
  dir_django_db_models_fields["django/db/models/fields<br/>12 files"]
  dir_django_db_models_functions["django/db/models/functions<br/>9 files"]
  dir_django_db_models_sql["django/db/models/sql<br/>6 files"]
  dir_django_dispatch["django/dispatch<br/>2 files"]
  dir_django_forms["django/forms<br/>9 files"]
  dir_django_http["django/http<br/>5 files"]
  dir_django_middleware["django/middleware<br/>1 file"]
  dir_django_template["django/template<br/>10 files"]
  dir_django_template_backends["django/template/backends<br/>4 files"]
  dir_django_templatetags["django/templatetags<br/>1 file"]
  dir_django_urls["django/urls<br/>7 files"]
  dir_django_utils["django/utils<br/>25 files"]
  dir_django_utils_translation["django/utils/translation<br/>5 files"]
  dir_django_views["django/views<br/>2 files"]
  dir_django_views_decorators["django/views/decorators<br/>1 file"]
  dir_django_views_generic["django/views/generic<br/>1 file"]
  dir_django_apps -.-> dir_django_conf
  dir_django_conf -.-> dir_django_urls
  dir_django_conf_urls --> dir_django_views
  dir_django_core --> dir_django_utils
  dir_django_core_cache --> dir_django_utils
  dir_django_core_cache_backends -->|2| dir_django_core_files
  dir_django_core_cache_backends -->|2| dir_django_utils
  dir_django_core_checks --> dir_django_core_cache
  dir_django_core_checks --> dir_django_core_cache_backends
  dir_django_core_checks ==> dir_django_core_checks_compatibility
  dir_django_core_checks ==>|3| dir_django_core_checks_security
  dir_django_core_checks -.-> dir_django_core_management
  dir_django_core_checks --> dir_django_db
  dir_django_core_checks -.->|2| dir_django_db_models
  dir_django_core_checks_security -.-> dir_django_middleware
  dir_django_core_checks_security --> dir_django_utils
  dir_django_core_management -.-> dir_django_db_migrations
  dir_django_db -.-> dir_django_db_backends
  dir_django_db_migrations --> dir_django_db_migrations_operations
  dir_django_db_migrations_operations --> dir_django_utils
  dir_django_db_models --> dir_django_db
  dir_django_db_models ==>|7| dir_django_db_models_fields
  dir_django_db_models ==>|2| dir_django_db_models_functions
  dir_django_db_models ==>|3| dir_django_db_models_sql
  dir_django_db_models -->|2| dir_django_utils
  dir_django_db_models_fields --> dir_django_core_files
  dir_django_db_models_fields --> dir_django_core_files_storage
  dir_django_db_models_fields --> dir_django_db_backends
  dir_django_db_models_fields --> dir_django_forms
  dir_django_db_models_fields -->|3| dir_django_utils
  dir_django_db_models_functions -.-> dir_django_db_backends_oracle
  dir_django_forms -.-> dir_django_template_backends
  dir_django_forms --> dir_django_templatetags
  dir_django_http -->|2| dir_django_core
  dir_django_http -->|2| dir_django_core_files
  dir_django_http --> dir_django_core_serializers
  dir_django_middleware --> dir_django_utils
  dir_django_template -.-> dir_django_forms
  dir_django_template -.-> dir_django_template_backends
  dir_django_template -->|3| dir_django_utils
  dir_django_templatetags -.-> dir_django_contrib_staticfiles
  dir_django_urls -.-> dir_django_conf_urls
  dir_django_urls -->|2| dir_django_core_checks
  dir_django_urls --> dir_django_http
  dir_django_urls -->|2| dir_django_utils
  dir_django_urls --> dir_django_utils_translation
  dir_django_urls -.-> dir_django_views
  dir_django_utils -.-> dir_django_apps
  dir_django_utils --> dir_django_core
  dir_django_utils --> dir_django_dispatch
  dir_django_utils_translation -.-> dir_django_conf_locale
  dir_django_utils_translation --> dir_django_template
  dir_django_utils_translation -->|2| dir_django_utils
  dir_django_views -->|2| dir_django_template
  dir_django_views --> dir_django_views_decorators
  dir_django_views --> dir_django_views_generic
  dir_django_views_generic --> dir_django_template
  linkStyle 0,1,11,13,14,16,30,31,37,38,40,41,46,47 stroke:#f57c00,stroke-width:2px
  linkStyle 2,3,4,6,7,8,12,15,18,19,20,24,26,27,28,29,32,33,34,35,36,39,42,43,44,45,48,49,51,52,53,54,55,56 stroke:#f57c00,stroke-width:2px
  linkStyle 9,10,21,22,23 stroke:#d32f2f,stroke-width:3px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class dir_django_core_checks,dir_django_core_checks_compatibility,dir_django_core_checks_security,dir_django_db_models,dir_django_db_models_fields,dir_django_db_models_functions,dir_django_db_models_sql cycle
```
**Execution chain:** django/core/cache/backends/dummy.py → django/core/cache/backends/base.py → django/utils/module_loading.py → django/apps/__init__.py → django/apps/config.py → django/conf/__init__.py → django/urls/__init__.py → django/urls/resolvers.py → django/core/checks/__init__.py → django/core/checks/commands.py → django/core/management/__init__.py → django/core/management/base.py → django/db/migrations/executor.py → django/db/migrations/__init__.py → django/db/migrations/operations/__init__.py → django/db/migrations/operations/fields.py → django/db/migrations/operations/base.py

#### Path Group 2

```mermaid
flowchart LR
  dir_django_apps["django/apps<br/>2 files"]
  dir_django_conf["django/conf<br/>1 file"]
  dir_django_conf_locale["django/conf/locale<br/>1 file"]
  dir_django_conf_urls["django/conf/urls<br/>1 file"]
  dir_django_contrib_staticfiles["django/contrib/staticfiles<br/>2 files"]
  dir_django_core["django/core<br/>3 files"]
  dir_django_core_cache["django/core/cache<br/>1 file"]
  dir_django_core_cache_backends["django/core/cache/backends<br/>3 files"]
  dir_django_core_checks["django/core/checks<br/>13 files"]
  dir_django_core_checks_compatibility["django/core/checks/compatibility<br/>1 file"]
  dir_django_core_checks_security["django/core/checks/security<br/>3 files"]
  dir_django_core_files["django/core/files<br/>9 files"]
  dir_django_core_files_storage["django/core/files/storage<br/>6 files"]
  dir_django_core_management["django/core/management<br/>2 files"]
  dir_django_core_serializers["django/core/serializers<br/>4 files"]
  dir_django_db["django/db<br/>3 files"]
  dir_django_db_backends["django/db/backends<br/>2 files"]
  dir_django_db_backends_oracle["django/db/backends/oracle<br/>1 file"]
  dir_django_db_migrations["django/db/migrations<br/>9 files"]
  dir_django_db_migrations_operations["django/db/migrations/operations<br/>5 files"]
  dir_django_db_models["django/db/models<br/>17 files"]
  dir_django_db_models_fields["django/db/models/fields<br/>12 files"]
  dir_django_db_models_functions["django/db/models/functions<br/>9 files"]
  dir_django_db_models_sql["django/db/models/sql<br/>6 files"]
  dir_django_dispatch["django/dispatch<br/>2 files"]
  dir_django_forms["django/forms<br/>9 files"]
  dir_django_http["django/http<br/>5 files"]
  dir_django_middleware["django/middleware<br/>1 file"]
  dir_django_template["django/template<br/>10 files"]
  dir_django_template_backends["django/template/backends<br/>4 files"]
  dir_django_templatetags["django/templatetags<br/>1 file"]
  dir_django_urls["django/urls<br/>7 files"]
  dir_django_utils["django/utils<br/>25 files"]
  dir_django_utils_translation["django/utils/translation<br/>5 files"]
  dir_django_views["django/views<br/>2 files"]
  dir_django_views_decorators["django/views/decorators<br/>1 file"]
  dir_django_views_generic["django/views/generic<br/>1 file"]
  dir_django_apps -.-> dir_django_conf
  dir_django_conf -.-> dir_django_urls
  dir_django_conf_urls --> dir_django_views
  dir_django_core --> dir_django_utils
  dir_django_core_cache --> dir_django_utils
  dir_django_core_cache_backends -->|2| dir_django_core_files
  dir_django_core_cache_backends -->|2| dir_django_utils
  dir_django_core_checks --> dir_django_core_cache
  dir_django_core_checks --> dir_django_core_cache_backends
  dir_django_core_checks ==> dir_django_core_checks_compatibility
  dir_django_core_checks ==>|3| dir_django_core_checks_security
  dir_django_core_checks -.-> dir_django_core_management
  dir_django_core_checks --> dir_django_db
  dir_django_core_checks -.->|2| dir_django_db_models
  dir_django_core_checks_security -.-> dir_django_middleware
  dir_django_core_checks_security --> dir_django_utils
  dir_django_core_management -.-> dir_django_db_migrations
  dir_django_db -.-> dir_django_db_backends
  dir_django_db_migrations --> dir_django_db_migrations_operations
  dir_django_db_migrations_operations --> dir_django_utils
  dir_django_db_models --> dir_django_db
  dir_django_db_models ==>|7| dir_django_db_models_fields
  dir_django_db_models ==>|2| dir_django_db_models_functions
  dir_django_db_models ==>|3| dir_django_db_models_sql
  dir_django_db_models -->|2| dir_django_utils
  dir_django_db_models_fields --> dir_django_core_files
  dir_django_db_models_fields --> dir_django_core_files_storage
  dir_django_db_models_fields --> dir_django_db_backends
  dir_django_db_models_fields --> dir_django_forms
  dir_django_db_models_fields -->|3| dir_django_utils
  dir_django_db_models_functions -.-> dir_django_db_backends_oracle
  dir_django_forms -.-> dir_django_template_backends
  dir_django_forms --> dir_django_templatetags
  dir_django_http -->|2| dir_django_core
  dir_django_http -->|2| dir_django_core_files
  dir_django_http --> dir_django_core_serializers
  dir_django_middleware --> dir_django_utils
  dir_django_template -.-> dir_django_forms
  dir_django_template -.-> dir_django_template_backends
  dir_django_template -->|3| dir_django_utils
  dir_django_templatetags -.-> dir_django_contrib_staticfiles
  dir_django_urls -.-> dir_django_conf_urls
  dir_django_urls -->|2| dir_django_core_checks
  dir_django_urls --> dir_django_http
  dir_django_urls -->|2| dir_django_utils
  dir_django_urls --> dir_django_utils_translation
  dir_django_urls -.-> dir_django_views
  dir_django_utils -.-> dir_django_apps
  dir_django_utils --> dir_django_core
  dir_django_utils --> dir_django_dispatch
  dir_django_utils_translation -.-> dir_django_conf_locale
  dir_django_utils_translation --> dir_django_template
  dir_django_utils_translation -->|2| dir_django_utils
  dir_django_views -->|2| dir_django_template
  dir_django_views --> dir_django_views_decorators
  dir_django_views --> dir_django_views_generic
  dir_django_views_generic --> dir_django_template
  linkStyle 0,1,11,13,14,16,30,31,37,38,40,41,46,47 stroke:#f57c00,stroke-width:2px
  linkStyle 2,3,4,6,7,8,12,15,18,19,20,24,26,27,28,29,32,33,34,35,36,39,42,43,44,45,48,49,51,52,53,54,55,56 stroke:#f57c00,stroke-width:2px
  linkStyle 9,10,21,22,23 stroke:#d32f2f,stroke-width:3px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class dir_django_core_checks,dir_django_core_checks_compatibility,dir_django_core_checks_security,dir_django_db_models,dir_django_db_models_fields,dir_django_db_models_functions,dir_django_db_models_sql cycle
```
**Execution chain:** django/core/cache/backends/locmem.py → django/core/cache/backends/base.py → django/utils/module_loading.py → django/apps/__init__.py → django/apps/config.py → django/conf/__init__.py → django/urls/__init__.py → django/urls/resolvers.py → django/core/checks/__init__.py → django/core/checks/commands.py → django/core/management/__init__.py → django/core/management/base.py → django/db/migrations/executor.py → django/db/migrations/__init__.py → django/db/migrations/operations/__init__.py → django/db/migrations/operations/fields.py → django/db/migrations/operations/base.py

### Combined Flow (All `urls` Paths)

```mermaid
flowchart LR
  dir_django["django<br/>3 files"]
  dir_django_apps["django/apps<br/>3 files"]
  dir_django_conf["django/conf<br/>6 files"]
  dir_django_contrib["django/contrib<br/>177 files"]
  dir_django_core["django/core<br/>93 files"]
  dir_django_db["django/db<br/>74 files"]
  dir_django_dispatch["django/dispatch<br/>2 files"]
  dir_django_forms["django/forms<br/>9 files"]
  dir_django_http["django/http<br/>5 files"]
  dir_django_middleware["django/middleware<br/>8 files"]
  dir_django_template["django/template<br/>20 files"]
  dir_django_templatetags["django/templatetags<br/>5 files"]
  dir_django_urls["django/urls<br/>7 files"]
  dir_django_utils["django/utils<br/>43 files"]
  dir_django_views["django/views<br/>18 files"]
  dir_scripts["scripts<br/>2 files"]
  dir_django -.-> dir_django_urls
  dir_django -.-> dir_django_utils
  dir_django_apps -.-> dir_django_conf
  dir_django_conf -.-> dir_django_urls
  dir_django_conf -->|3| dir_django_utils
  dir_django_conf -->|3| dir_django_views
  dir_django_contrib -->|11| dir_django
  dir_django_contrib -->|4| dir_django_apps
  dir_django_contrib -->|59| dir_django_db
  dir_django_contrib -->|6| dir_django_forms
  dir_django_contrib -->|4| dir_django_http
  dir_django_contrib -->|8| dir_django_template
  dir_django_contrib -->|11| dir_django_urls
  dir_django_contrib -->|13| dir_django_views
  dir_django_core -->|6| dir_django
  dir_django_core --> dir_django_apps
  dir_django_core -->|15| dir_django_conf
  dir_django_core -.->|6| dir_django_db
  dir_django_core -.-> dir_django_middleware
  dir_django_core -.-> dir_django_template
  dir_django_core -.->|2| dir_django_urls
  dir_django_core -.->|16| dir_django_utils
  dir_django_db -->|4| dir_django
  dir_django_db -->|4| dir_django_conf
  dir_django_db -->|14| dir_django_core
  dir_django_db -->|2| dir_django_forms
  dir_django_db -->|10| dir_django_utils
  dir_django_forms --> dir_django_core
  dir_django_forms --> dir_django_db
  dir_django_forms -.-> dir_django_template
  dir_django_forms --> dir_django_templatetags
  dir_django_forms -->|3| dir_django_utils
  dir_django_http -->|6| dir_django_core
  dir_django_http -->|4| dir_django_utils
  dir_django_middleware -->|3| dir_django_urls
  dir_django_middleware -->|5| dir_django_utils
  dir_django_template -->|2| dir_django_conf
  dir_django_template --> dir_django_core
  dir_django_template --> dir_django_dispatch
  dir_django_template -.-> dir_django_forms
  dir_django_template --> dir_django_middleware
  dir_django_template -->|9| dir_django_utils
  dir_django_templatetags -.-> dir_django_contrib
  dir_django_urls -.-> dir_django_conf
  dir_django_urls -->|2| dir_django_core
  dir_django_urls --> dir_django_http
  dir_django_urls -->|8| dir_django_utils
  dir_django_urls -.-> dir_django_views
  dir_django_utils --> dir_django
  dir_django_utils -.-> dir_django_apps
  dir_django_utils -.->|7| dir_django_conf
  dir_django_utils -->|5| dir_django_core
  dir_django_utils --> dir_django_dispatch
  dir_django_utils -.-> dir_django_middleware
  dir_django_utils --> dir_django_template
  dir_django_utils -.-> dir_django_urls
  dir_django_views -->|3| dir_django_middleware
  dir_django_views -->|6| dir_django_template
  dir_django_views -->|9| dir_django_utils
  dir_scripts -.->|2| dir_django
  linkStyle 0,1,2,3,17,18,19,20,21,29,39,42,43,47,49,50,55 stroke:#f57c00,stroke-width:2px
  linkStyle 4,5,14,15,16,22,23,24,25,26,27,28,30,31,32,33,34,35,36,37,38,40,41,44,45,46,48,51,52,54,56,57,58 stroke:#f57c00,stroke-width:2px
```

---

<sub>Generated by [GNOST](https://gnost.readthedocs.io) 0.12.0rc1. Try it on your own code: `uvx gnost onboard .`</sub>
