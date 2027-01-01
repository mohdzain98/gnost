# Full Execution Flow

```mermaid
flowchart TD
  dir_django["django<br/>3 files"]
  dir_django_apps["django/apps<br/>3 files"]
  dir_django_conf["django/conf<br/>6 files"]
  dir_django_contrib["django/contrib<br/>305 files"]
  dir_django_core["django/core<br/>106 files"]
  dir_django_db["django/db<br/>117 files"]
  dir_django_dispatch["django/dispatch<br/>2 files"]
  dir_django_forms["django/forms<br/>9 files"]
  dir_django_http["django/http<br/>5 files"]
  dir_django_middleware["django/middleware<br/>10 files"]
  dir_django_template["django/template<br/>25 files"]
  dir_django_templatetags["django/templatetags<br/>5 files"]
  dir_django_urls["django/urls<br/>7 files"]
  dir_django_utils["django/utils<br/>48 files"]
  dir_django_views["django/views<br/>20 files"]
  dir_django -.-> dir_django_apps
  dir_django -.-> dir_django_conf
  dir_django -.->|2| dir_django_urls
  dir_django -.->|5| dir_django_utils
  dir_django_apps -.->|2| dir_django_conf
  dir_django_apps --> dir_django_utils
  dir_django_conf -.->|4| dir_django_urls
  dir_django_conf -->|3| dir_django_utils
  dir_django_conf -->|4| dir_django_views
  dir_django_contrib -->|55| dir_django_conf
  dir_django_contrib -->|154| dir_django_core
  dir_django_contrib -.->|260| dir_django_db
  dir_django_contrib -.->|26| dir_django_forms
  dir_django_contrib -->|204| dir_django_utils
  dir_django_core -->|7| dir_django
  dir_django_core -.->|19| dir_django_apps
  dir_django_core -.->|45| dir_django_conf
  dir_django_core -.->|71| dir_django_db
  dir_django_core --> dir_django_dispatch
  dir_django_core -.-> dir_django_middleware
  dir_django_core -.->|2| dir_django_template
  dir_django_core -.->|6| dir_django_urls
  dir_django_core -.->|101| dir_django_utils
  dir_django_db -->|7| dir_django
  dir_django_db -->|15| dir_django_apps
  dir_django_db -.->|24| dir_django_conf
  dir_django_db -.->|74| dir_django_core
  dir_django_db -->|2| dir_django_dispatch
  dir_django_db -->|4| dir_django_forms
  dir_django_db -->|125| dir_django_utils
  dir_django_dispatch -.-> dir_django_conf
  dir_django_dispatch --> dir_django_utils
  dir_django_forms -->|2| dir_django_conf
  dir_django_forms -->|10| dir_django_core
  dir_django_forms -.->|5| dir_django_db
  dir_django_forms -.->|3| dir_django_template
  dir_django_forms --> dir_django_templatetags
  dir_django_forms -->|32| dir_django_utils
  dir_django_http -->|3| dir_django_conf
  dir_django_http -->|12| dir_django_core
  dir_django_http -->|17| dir_django_utils
  dir_django_middleware -->|8| dir_django_conf
  dir_django_middleware -->|4| dir_django_http
  dir_django_middleware -->|3| dir_django_urls
  dir_django_middleware -->|17| dir_django_utils
  dir_django_template -->|2| dir_django_apps
  dir_django_template -->|5| dir_django_conf
  dir_django_template -->|6| dir_django_core
  dir_django_template -.-> dir_django_db
  dir_django_template --> dir_django_dispatch
  dir_django_template -.-> dir_django_forms
  dir_django_template -->|2| dir_django_http
  dir_django_template -->|3| dir_django_middleware
  dir_django_template -->|47| dir_django_utils
  dir_django_templatetags --> dir_django
  dir_django_templatetags --> dir_django_apps
  dir_django_templatetags -.->|2| dir_django_conf
  dir_django_templatetags -.-> dir_django_contrib
  dir_django_templatetags -->|7| dir_django_template
  dir_django_templatetags -->|9| dir_django_utils
  dir_django_urls -.->|2| dir_django_conf
  dir_django_urls -->|5| dir_django_core
  dir_django_urls -->|2| dir_django_http
  dir_django_urls -->|10| dir_django_utils
  dir_django_urls -.->|2| dir_django_views
  dir_django_utils -.->|3| dir_django
  dir_django_utils -.->|4| dir_django_apps
  dir_django_utils -.->|14| dir_django_conf
  dir_django_utils -.->|16| dir_django_core
  dir_django_utils -.-> dir_django_db
  dir_django_utils -->|2| dir_django_dispatch
  dir_django_utils --> dir_django_http
  dir_django_utils -.-> dir_django_middleware
  dir_django_utils --> dir_django_template
  dir_django_utils -.-> dir_django_urls
  dir_django_views -->|12| dir_django_http
  dir_django_views -->|5| dir_django_middleware
  dir_django_views -->|11| dir_django_template
  dir_django_views -->|3| dir_django_urls
  dir_django_views -->|36| dir_django_utils
  linkStyle 0,1,2,3,4,6,15,16,17,19,20,21,22,25,26,30,34,35,50,56,57,60,64,65,66,67,68,69,74 stroke:#f57c00,stroke-width:2px
  linkStyle 5,7,8,9,10,13,14,18,23,24,27,28,29,31,32,33,36,37,38,39,40,41,42,43,44,45,46,47,49,51,52,53,54,55,58,59,61,62,63,70,71,73,75,76,77,78,79 stroke:#f57c00,stroke-width:2px
```

> Grouped by folder to stay readable: 15 folders; numbers on arrows count the file-level imports they stand for.
> Arrows into `django`, `django/apps`, `django/conf`, `django/core`, `django/http`, `django/urls`, `django/utils` are not drawn: most folders import them, and drawing every arrow would hide the structure.
> 12 less important dependencies are not drawn (cycles are always kept first).
> Orange arrows (dotted when the import itself is deferred): circular dependencies that only close through an import inside a function, a type-only import or a dynamic import.
> Dotted arrows: imports that do not run when the module loads.

# Detail by folder

The diagram above groups files by folder. These show the files inside the biggest folders.

## `django/contrib` (305 files)

```mermaid
flowchart TD
  dir_django_contrib["django/contrib<br/>1 file"]
  dir_django_contrib_admin["django/contrib/admin<br/>24 files"]
  dir_django_contrib_admindocs["django/contrib/admindocs<br/>5 files"]
  dir_django_contrib_auth["django/contrib/auth<br/>28 files"]
  dir_django_contrib_contenttypes["django/contrib/contenttypes<br/>11 files"]
  dir_django_contrib_flatpages["django/contrib/flatpages<br/>9 files"]
  dir_django_contrib_gis["django/contrib/gis<br/>116 files"]
  dir_django_contrib_messages["django/contrib/messages<br/>14 files"]
  dir_django_contrib_postgres["django/contrib/postgres<br/>26 files"]
  dir_django_contrib_redirects["django/contrib/redirects<br/>3 files"]
  dir_django_contrib_sessions["django/contrib/sessions<br/>11 files"]
  dir_django_contrib_sitemaps["django/contrib/sitemaps<br/>2 files"]
  dir_django_contrib_sites["django/contrib/sites<br/>10 files"]
  dir_django_contrib_staticfiles["django/contrib/staticfiles<br/>13 files"]
  dir_django_contrib_syndication["django/contrib/syndication<br/>1 file"]
  dir_django_contrib_admin -.->|10| dir_django_contrib_auth
  dir_django_contrib_admin -.->|5| dir_django_contrib_contenttypes
  dir_django_contrib_admin -->|3| dir_django_contrib_messages
  dir_django_contrib_admindocs --> dir_django_contrib_auth
  dir_django_contrib_auth -->|2| dir_django_contrib_contenttypes
  dir_django_contrib_auth --> dir_django_contrib_messages
  dir_django_contrib_flatpages -.-> dir_django_contrib_auth
  dir_django_contrib_flatpages --> dir_django_contrib_sitemaps
  dir_django_contrib_gis --> dir_django_contrib_sitemaps
  dir_django_contrib_gis --> dir_django_contrib_syndication
```

> Grouped by folder to stay readable: 15 folders; numbers on arrows count the file-level imports they stand for.
> Arrows into `django/contrib`, `django/contrib/admin`, `django/contrib/sites` are not drawn: most folders import them, and drawing every arrow would hide the structure.
> Dotted arrows: imports that do not run when the module loads.

## `django/db` (117 files)

```mermaid
flowchart TD
  dir_django_db["django/db<br/>3 files"]
  dir_django_db_backends["django/db/backends<br/>4 files"]
  dir_django_db_backends_base["django/db/backends/base<br/>8 files"]
  dir_django_db_backends_dummy["django/db/backends/dummy<br/>2 files"]
  dir_django_db_backends_mysql["django/db/backends/mysql<br/>9 files"]
  dir_django_db_backends_oracle["django/db/backends/oracle<br/>10 files"]
  dir_django_db_backends_postgresql["django/db/backends/postgresql<br/>9 files"]
  dir_django_db_backends_sqlite3["django/db/backends/sqlite3<br/>8 files"]
  dir_django_db_migrations["django/db/migrations<br/>14 files"]
  dir_django_db_migrations_operations["django/db/migrations/operations<br/>5 files"]
  dir_django_db_models["django/db/models<br/>17 files"]
  dir_django_db_models_fields["django/db/models/fields<br/>12 files"]
  dir_django_db_models_functions["django/db/models/functions<br/>9 files"]
  dir_django_db_models_sql["django/db/models/sql<br/>7 files"]
  dir_django_db_backends --> dir_django_db
  dir_django_db_backends_base -.-> dir_django_db_migrations
  dir_django_db_backends_base -->|2| dir_django_db_models_fields
  dir_django_db_backends_base -->|2| dir_django_db_models_sql
  dir_django_db_backends_dummy -->|6| dir_django_db_backends_base
  dir_django_db_backends_mysql -->|8| dir_django_db_backends_base
  dir_django_db_backends_mysql --> dir_django_db_models_sql
  dir_django_db_backends_oracle -->|8| dir_django_db_backends_base
  dir_django_db_backends_oracle -->|3| dir_django_db_models
  dir_django_db_backends_postgresql -->|7| dir_django_db_backends_base
  dir_django_db_backends_postgresql --> dir_django_db_models_functions
  dir_django_db_backends_postgresql --> dir_django_db_models_sql
  dir_django_db_backends_sqlite3 -->|7| dir_django_db_backends_base
  dir_django_db_migrations -->|8| dir_django_db
  dir_django_db_migrations -->|4| dir_django_db_migrations_operations
  dir_django_db_migrations -->|8| dir_django_db_models
  dir_django_db_migrations -->|2| dir_django_db_models_fields
  dir_django_db_migrations_operations -->|3| dir_django_db
  dir_django_db_migrations_operations -->|3| dir_django_db_migrations
  dir_django_db_migrations_operations -->|3| dir_django_db_models
  dir_django_db_models -->|14| dir_django_db
  dir_django_db_models -.->|2| dir_django_db_backends
  dir_django_db_models ==>|17| dir_django_db_models_fields
  dir_django_db_models ==>|8| dir_django_db_models_functions
  dir_django_db_models ==>|9| dir_django_db_models_sql
  dir_django_db_models_fields -->|8| dir_django_db
  dir_django_db_models_fields -->|2| dir_django_db_backends
  dir_django_db_models_fields ==>|37| dir_django_db_models
  dir_django_db_models_fields ==>|2| dir_django_db_models_functions
  dir_django_db_models_fields ==>|4| dir_django_db_models_sql
  dir_django_db_models_functions -->|3| dir_django_db
  dir_django_db_models_functions -.-> dir_django_db_backends_oracle
  dir_django_db_models_functions ==>|10| dir_django_db_models
  dir_django_db_models_functions ==>|8| dir_django_db_models_fields
  dir_django_db_models_sql -->|3| dir_django_db
  dir_django_db_models_sql ==>|13| dir_django_db_models
  dir_django_db_models_sql ==>|3| dir_django_db_models_fields
  dir_django_db_models_sql ==>|2| dir_django_db_models_functions
  linkStyle 0,8,13,14,15,16,17,18,19,20,25,26,30,34 stroke:#f57c00,stroke-width:2px
  linkStyle 21,31 stroke:#f57c00,stroke-width:2px
  linkStyle 22,23,24,27,28,29,32,33,35,36,37 stroke:#d32f2f,stroke-width:3px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class dir_django_db_models,dir_django_db_models_fields,dir_django_db_models_functions,dir_django_db_models_sql cycle
```

> Grouped by folder to stay readable: 14 folders; numbers on arrows count the file-level imports they stand for.
> Arrows into `django/db`, `django/db/backends`, `django/db/models` are not drawn: most folders import them, and drawing every arrow would hide the structure.
> Thick red arrows: circular imports that happen as modules load.
> Orange arrows (dotted when the import itself is deferred): circular dependencies that only close through an import inside a function, a type-only import or a dynamic import.
> Dotted arrows: imports that do not run when the module loads.

## `django/core` (106 files)

```mermaid
flowchart TD
  dir_django_core["django/core<br/>6 files"]
  dir_django_core_cache["django/core/cache<br/>1 file"]
  dir_django_core_cache_backends["django/core/cache/backends<br/>7 files"]
  dir_django_core_checks["django/core/checks<br/>13 files"]
  dir_django_core_checks_compatibility["django/core/checks/compatibility<br/>1 file"]
  dir_django_core_checks_security["django/core/checks/security<br/>3 files"]
  dir_django_core_files["django/core/files<br/>9 files"]
  dir_django_core_files_storage["django/core/files/storage<br/>6 files"]
  dir_django_core_handlers["django/core/handlers<br/>5 files"]
  dir_django_core_mail["django/core/mail<br/>6 files"]
  dir_django_core_mail_backends["django/core/mail/backends<br/>6 files"]
  dir_django_core_management["django/core/management<br/>6 files"]
  dir_django_core_management_commands["django/core/management/commands<br/>26 files"]
  dir_django_core_serializers["django/core/serializers<br/>7 files"]
  dir_django_core_servers["django/core/servers<br/>1 file"]
  dir_django_core -->|2| dir_django_core_handlers
  dir_django_core_cache -->|2| dir_django_core
  dir_django_core_cache --> dir_django_core_cache_backends
  dir_django_core_cache_backends -->|3| dir_django_core_files
  dir_django_core_checks --> dir_django_core_cache
  dir_django_core_checks --> dir_django_core_cache_backends
  dir_django_core_checks ==> dir_django_core_checks_compatibility
  dir_django_core_checks ==>|3| dir_django_core_checks_security
  dir_django_core_checks --> dir_django_core_mail
  dir_django_core_checks -.-> dir_django_core_management
  dir_django_core_checks_compatibility ==> dir_django_core_checks
  dir_django_core_checks_security ==>|3| dir_django_core_checks
  dir_django_core_files_storage -->|4| dir_django_core
  dir_django_core_files_storage -->|6| dir_django_core_files
  dir_django_core_mail_backends -->|5| dir_django_core_mail
  dir_django_core_management --> dir_django_core_checks
  dir_django_core_management_commands --> dir_django_core_cache
  dir_django_core_management_commands --> dir_django_core_cache_backends
  dir_django_core_management_commands -->|2| dir_django_core_checks
  dir_django_core_management_commands --> dir_django_core_checks_security
  dir_django_core_management_commands --> dir_django_core_files
  dir_django_core_management_commands --> dir_django_core_mail
  dir_django_core_management_commands -->|43| dir_django_core_management
  dir_django_core_management_commands -->|2| dir_django_core_serializers
  dir_django_core_management_commands --> dir_django_core_servers
  dir_django_core_servers --> dir_django_core_handlers
  linkStyle 1,2,4,5,8,12,15 stroke:#f57c00,stroke-width:2px
  linkStyle 6,7,10,11 stroke:#d32f2f,stroke-width:3px
  linkStyle 9 stroke:#f57c00,stroke-width:2px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class dir_django_core_checks,dir_django_core_checks_compatibility,dir_django_core_checks_security cycle
```

> Grouped by folder to stay readable: 15 folders; numbers on arrows count the file-level imports they stand for.
> Arrows into `django/core` are not drawn: most folders import them, and drawing every arrow would hide the structure.
> Thick red arrows: circular imports that happen as modules load.
> Orange arrows (dotted when the import itself is deferred): circular dependencies that only close through an import inside a function, a type-only import or a dynamic import.

## `django/utils` (48 files)

```mermaid
flowchart TD
  django_utils___init___py["django/utils/__init__.py"]
  django_utils__os_py["django/utils/_os.py"]
  django_utils_asyncio_py["django/utils/asyncio.py"]
  django_utils_autoreload_py["django/utils/autoreload.py"]
  django_utils_cache_py["django/utils/cache.py"]
  django_utils_choices_py["django/utils/choices.py"]
  django_utils_copy_py["django/utils/copy.py"]
  django_utils_crypto_py["django/utils/crypto.py"]
  django_utils_csp_py["django/utils/csp.py"]
  django_utils_datastructures_py["django/utils/datastructures.py"]
  django_utils_dateformat_py["django/utils/dateformat.py"]
  django_utils_dateparse_py["django/utils/dateparse.py"]
  django_utils_dates_py["django/utils/dates.py"]
  django_utils_deconstruct_py["django/utils/deconstruct.py"]
  django_utils_deprecation_py["django/utils/deprecation.py"]
  django_utils_encoding_py["django/utils/encoding.py"]
  django_utils_feedgenerator_py["django/utils/feedgenerator.py"]
  django_utils_formats_py["django/utils/formats.py"]
  django_utils_functional_py["django/utils/functional.py"]
  django_utils_hashable_py["django/utils/hashable.py"]
  django_utils_html_py["django/utils/html.py"]
  django_utils_http_py["django/utils/http.py"]
  django_utils_inspect_py["django/utils/inspect.py"]
  django_utils_ipv6_py["django/utils/ipv6.py"]
  django_utils_log_py["django/utils/log.py"]
  django_utils_module_loading_py["django/utils/module_loading.py"]
  django_utils_numberformat_py["django/utils/numberformat.py"]
  django_utils_regex_helper_py["django/utils/regex_helper.py"]
  django_utils_safestring_py["django/utils/safestring.py"]
  django_utils_text_py["django/utils/text.py"]
  django_utils_timesince_py["django/utils/timesince.py"]
  django_utils_timezone_py["django/utils/timezone.py"]
  django_utils_translation___init___py["django/utils/translation/__init__.py"]
  django_utils_translation_reloader_py["django/utils/translation/reloader.py"]
  django_utils_translation_template_py["django/utils/translation/template.py"]
  django_utils_translation_trans_null_py["django/utils/translation/trans_null.py"]
  django_utils_translation_trans_real_py["django/utils/translation/trans_real.py"]
  django_utils_tree_py["django/utils/tree.py"]
  django_utils_version_py["django/utils/version.py"]
  django_utils_warnings_py["django/utils/warnings.py"]
  django_utils_xmlutils_py["django/utils/xmlutils.py"]
  django_utils__os_py --> django_utils_version_py
  django_utils_autoreload_py --> django_utils_version_py
  django_utils_cache_py --> django_utils_http_py
  django_utils_cache_py --> django_utils_log_py
  django_utils_cache_py --> django_utils_timezone_py
  django_utils_cache_py --> django_utils_translation___init___py
  django_utils_choices_py --> django_utils_functional_py
  django_utils_copy_py --> django_utils_version_py
  django_utils_crypto_py --> django_utils_deprecation_py
  django_utils_crypto_py --> django_utils_encoding_py
  django_utils_crypto_py --> django_utils_warnings_py
  django_utils_csp_py --> django_utils_functional_py
  django_utils_csp_py --> django_utils_html_py
  django_utils_dateformat_py --> django_utils_dates_py
  django_utils_dateformat_py --> django_utils_regex_helper_py
  django_utils_dateformat_py --> django_utils_timezone_py
  django_utils_dateformat_py --> django_utils_translation___init___py
  django_utils_dateparse_py --> django_utils_regex_helper_py
  django_utils_dateparse_py --> django_utils_timezone_py
  django_utils_dates_py --> django_utils_translation___init___py
  django_utils_deconstruct_py --> django_utils_version_py
  django_utils_deprecation_py --> django_utils_inspect_py
  django_utils_deprecation_py --> django_utils_warnings_py
  django_utils_encoding_py --> django_utils_functional_py
  django_utils_feedgenerator_py --> django_utils_encoding_py
  django_utils_feedgenerator_py --> django_utils_xmlutils_py
  django_utils_formats_py --> django_utils___init___py
  django_utils_formats_py --> django_utils_dateformat_py
  django_utils_formats_py --> django_utils_functional_py
  django_utils_formats_py --> django_utils_numberformat_py
  django_utils_formats_py --> django_utils_translation___init___py
  django_utils_functional_py -.-> django_utils_deprecation_py
  django_utils_functional_py -.-> django_utils_warnings_py
  django_utils_html_py --> django_utils_deprecation_py
  django_utils_html_py --> django_utils_functional_py
  django_utils_html_py --> django_utils_http_py
  django_utils_html_py --> django_utils_regex_helper_py
  django_utils_html_py --> django_utils_safestring_py
  django_utils_html_py --> django_utils_text_py
  django_utils_http_py --> django_utils_datastructures_py
  django_utils_http_py --> django_utils_regex_helper_py
  django_utils_inspect_py --> django_utils_version_py
  django_utils_ipv6_py --> django_utils_translation___init___py
  django_utils_log_py --> django_utils_deprecation_py
  django_utils_log_py --> django_utils_module_loading_py
  django_utils_log_py --> django_utils_warnings_py
  django_utils_numberformat_py --> django_utils_safestring_py
  django_utils_regex_helper_py --> django_utils_functional_py
  django_utils_safestring_py --> django_utils_functional_py
  django_utils_text_py --> django_utils_asyncio_py
  django_utils_text_py --> django_utils_functional_py
  django_utils_text_py -.-> django_utils_html_py
  django_utils_text_py --> django_utils_regex_helper_py
  django_utils_text_py --> django_utils_translation___init___py
  django_utils_timesince_py --> django_utils_html_py
  django_utils_timesince_py --> django_utils_timezone_py
  django_utils_timesince_py --> django_utils_translation___init___py
  django_utils_translation___init___py --> django_utils_autoreload_py
  django_utils_translation___init___py --> django_utils_functional_py
  django_utils_translation___init___py --> django_utils_regex_helper_py
  django_utils_translation___init___py -.-> django_utils_translation_reloader_py
  django_utils_translation___init___py -.-> django_utils_translation_template_py
  django_utils_translation___init___py -.-> django_utils_translation_trans_null_py
  django_utils_translation___init___py -.-> django_utils_translation_trans_real_py
  django_utils_translation_reloader_py --> django_utils_autoreload_py
  django_utils_translation_reloader_py -.-> django_utils_translation___init___py
  django_utils_translation_reloader_py -.-> django_utils_translation_trans_real_py
  django_utils_translation_template_py --> django_utils_regex_helper_py
  django_utils_translation_template_py --> django_utils_translation___init___py
  django_utils_translation_trans_real_py --> django_utils_regex_helper_py
  django_utils_translation_trans_real_py --> django_utils_safestring_py
  django_utils_translation_trans_real_py --> django_utils_translation___init___py
  django_utils_tree_py --> django_utils_hashable_py
  django_utils_version_py -.-> django_utils_deprecation_py
  django_utils_version_py --> django_utils_regex_helper_py
  django_utils_xmlutils_py --> django_utils_regex_helper_py
  linkStyle 0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,27,28,29,30,33,34,35,36,37,38,40,41,42,43,44,45,46,47,48,50,52,53,57,58,59,64,67,68,69,70,71,74 stroke:#f57c00,stroke-width:2px
  linkStyle 31,32,51,60,61,62,63,65,66,73 stroke:#f57c00,stroke-width:2px
```

> Orange arrows (dotted when the import itself is deferred): circular dependencies that only close through an import inside a function, a type-only import or a dynamic import.

## `django/template` (25 files)

```mermaid
flowchart TD
  django_template___init___py["django/template/__init__.py"]
  django_template_autoreload_py["django/template/autoreload.py"]
  django_template_backends_base_py["django/template/backends/base.py"]
  django_template_backends_django_py["django/template/backends/django.py"]
  django_template_backends_dummy_py["django/template/backends/dummy.py"]
  django_template_backends_jinja2_py["django/template/backends/jinja2.py"]
  django_template_backends_utils_py["django/template/backends/utils.py"]
  django_template_base_py["django/template/base.py"]
  django_template_context_py["django/template/context.py"]
  django_template_defaultfilters_py["django/template/defaultfilters.py"]
  django_template_defaulttags_py["django/template/defaulttags.py"]
  django_template_engine_py["django/template/engine.py"]
  django_template_exceptions_py["django/template/exceptions.py"]
  django_template_library_py["django/template/library.py"]
  django_template_loader_py["django/template/loader.py"]
  django_template_loader_tags_py["django/template/loader_tags.py"]
  django_template_loaders_app_directories_py["django/template/loaders/app_directories.py"]
  django_template_loaders_base_py["django/template/loaders/base.py"]
  django_template_loaders_cached_py["django/template/loaders/cached.py"]
  django_template_loaders_filesystem_py["django/template/loaders/filesystem.py"]
  django_template_loaders_locmem_py["django/template/loaders/locmem.py"]
  django_template_response_py["django/template/response.py"]
  django_template_smartif_py["django/template/smartif.py"]
  django_template_utils_py["django/template/utils.py"]
  django_template___init___py ==> django_template_autoreload_py
  django_template___init___py --> django_template_base_py
  django_template___init___py --> django_template_context_py
  django_template___init___py --> django_template_engine_py
  django_template___init___py --> django_template_exceptions_py
  django_template___init___py --> django_template_library_py
  django_template___init___py --> django_template_utils_py
  django_template_autoreload_py ==> django_template___init___py
  django_template_autoreload_py ==> django_template_backends_django_py
  django_template_backends_base_py --> django_template_utils_py
  django_template_backends_django_py ==> django_template___init___py
  django_template_backends_django_py --> django_template_backends_base_py
  django_template_backends_django_py --> django_template_context_py
  django_template_backends_django_py --> django_template_engine_py
  django_template_backends_django_py --> django_template_library_py
  django_template_backends_dummy_py --> django_template___init___py
  django_template_backends_dummy_py --> django_template_backends_base_py
  django_template_backends_dummy_py --> django_template_backends_utils_py
  django_template_backends_jinja2_py --> django_template___init___py
  django_template_backends_jinja2_py --> django_template_backends_base_py
  django_template_backends_jinja2_py --> django_template_backends_utils_py
  django_template_base_py --> django_template_context_py
  django_template_base_py -.-> django_template_engine_py
  django_template_base_py --> django_template_exceptions_py
  django_template_defaultfilters_py --> django_template_base_py
  django_template_defaultfilters_py --> django_template_library_py
  django_template_defaulttags_py --> django_template_base_py
  django_template_defaulttags_py --> django_template_context_py
  django_template_defaulttags_py --> django_template_defaultfilters_py
  django_template_defaulttags_py --> django_template_library_py
  django_template_defaulttags_py --> django_template_smartif_py
  django_template_engine_py -.-> django_template___init___py
  django_template_engine_py -.-> django_template_backends_django_py
  django_template_engine_py --> django_template_base_py
  django_template_engine_py --> django_template_context_py
  django_template_engine_py --> django_template_exceptions_py
  django_template_engine_py --> django_template_library_py
  django_template_library_py --> django_template_base_py
  django_template_library_py --> django_template_exceptions_py
  django_template_loader_py --> django_template___init___py
  django_template_loader_py --> django_template_exceptions_py
  django_template_loader_tags_py --> django_template_base_py
  django_template_loader_tags_py --> django_template_library_py
  django_template_loaders_app_directories_py --> django_template_loaders_filesystem_py
  django_template_loaders_app_directories_py --> django_template_utils_py
  django_template_loaders_base_py --> django_template___init___py
  django_template_loaders_cached_py --> django_template___init___py
  django_template_loaders_cached_py --> django_template_backends_django_py
  django_template_loaders_cached_py --> django_template_loaders_base_py
  django_template_loaders_filesystem_py --> django_template___init___py
  django_template_loaders_filesystem_py --> django_template_loaders_base_py
  django_template_loaders_locmem_py --> django_template___init___py
  django_template_loaders_locmem_py --> django_template_loaders_base_py
  django_template_response_py --> django_template_loader_py
  linkStyle 0,7,8,10 stroke:#d32f2f,stroke-width:3px
  linkStyle 1,3,5,6,9,11,13,14,18,19,20,33,36,37,39,53 stroke:#f57c00,stroke-width:2px
  linkStyle 22,31,32 stroke:#f57c00,stroke-width:2px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class django_template___init___py,django_template_autoreload_py,django_template_backends_django_py cycle
```

> Thick red arrows: circular imports that happen as modules load.
> Orange arrows (dotted when the import itself is deferred): circular dependencies that only close through an import inside a function, a type-only import or a dynamic import.

## `django/views` (20 files)

```mermaid
flowchart TD
  django_views___init___py["django/views/__init__.py"]
  django_views_debug_py["django/views/debug.py"]
  django_views_decorators_csp_py["django/views/decorators/csp.py"]
  django_views_decorators_csrf_py["django/views/decorators/csrf.py"]
  django_views_decorators_debug_py["django/views/decorators/debug.py"]
  django_views_defaults_py["django/views/defaults.py"]
  django_views_generic___init___py["django/views/generic/__init__.py"]
  django_views_generic_base_py["django/views/generic/base.py"]
  django_views_generic_dates_py["django/views/generic/dates.py"]
  django_views_generic_detail_py["django/views/generic/detail.py"]
  django_views_generic_edit_py["django/views/generic/edit.py"]
  django_views_generic_list_py["django/views/generic/list.py"]
  django_views_i18n_py["django/views/i18n.py"]
  django_views___init___py --> django_views_generic_base_py
  django_views_debug_py --> django_views_decorators_csp_py
  django_views_debug_py --> django_views_decorators_debug_py
  django_views_defaults_py --> django_views_decorators_csrf_py
  django_views_generic___init___py --> django_views_generic_base_py
  django_views_generic___init___py --> django_views_generic_dates_py
  django_views_generic___init___py --> django_views_generic_detail_py
  django_views_generic___init___py --> django_views_generic_edit_py
  django_views_generic___init___py --> django_views_generic_list_py
  django_views_generic_dates_py --> django_views_generic_base_py
  django_views_generic_dates_py --> django_views_generic_detail_py
  django_views_generic_dates_py --> django_views_generic_list_py
  django_views_generic_detail_py --> django_views_generic_base_py
  django_views_generic_edit_py --> django_views_generic_base_py
  django_views_generic_edit_py --> django_views_generic_detail_py
  django_views_generic_list_py --> django_views_generic_base_py
  django_views_i18n_py --> django_views_generic___init___py
  linkStyle 0,3 stroke:#f57c00,stroke-width:2px
```

> Orange arrows (dotted when the import itself is deferred): circular dependencies that only close through an import inside a function, a type-only import or a dynamic import.

> ℹ️ This file renders the complete Mermaid diagram on GitHub.
> For raw Mermaid source, see [**FLOW-full.mmd**](./FLOW-full.mmd). Every file and import, ungrouped and nothing omitted: [**flow-complete.mmd**](./flow-complete.mmd)

---

<sub>Generated by [GNOST](https://gnost.readthedocs.io) 0.12.0rc1. Try it on your own code: `uvx gnost onboard .`</sub>
