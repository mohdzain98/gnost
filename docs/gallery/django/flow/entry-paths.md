# Entry-based Execution Paths

These diagrams show individual execution paths starting from application entry points. Each path represents one possible flow through the system.

## Path 1 — `django/core/cache/backends/dummy.py`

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
  django_db_migrations_executor_py["django/db/migrations/executor.py"]
  django_db_migrations_operations___init___py["django/db/migrations/operations/__init__.py"]
  django_db_migrations_operations_base_py["django/db/migrations/operations/base.py"]
  django_db_migrations_operations_fields_py["django/db/migrations/operations/fields.py"]
  django_urls___init___py["django/urls/__init__.py"]
  django_urls_resolvers_py["django/urls/resolvers.py"]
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
  django_db_migrations___init___py --> django_db_migrations_operations___init___py
  django_db_migrations_executor_py --> django_db_migrations___init___py
  django_db_migrations_operations___init___py --> django_db_migrations_operations_fields_py
  django_db_migrations_operations_fields_py --> django_db_migrations_operations_base_py
  django_urls___init___py --> django_urls_resolvers_py
  django_urls_resolvers_py --> django_core_checks___init___py
  django_utils_module_loading_py -.-> django_apps___init___py
  linkStyle 0,3,7,9,10,11,12,13,14 stroke:#f57c00,stroke-width:2px
  linkStyle 1,2,6,8,15 stroke:#f57c00,stroke-width:2px
  linkStyle 5 stroke:#d32f2f,stroke-width:3px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class django_core_checks___init___py,django_core_checks_commands_py cycle
```

**Execution chain:** django/core/cache/backends/dummy.py → django/core/cache/backends/base.py → django/utils/module_loading.py → django/apps/__init__.py → django/apps/config.py → django/conf/__init__.py → django/urls/__init__.py → django/urls/resolvers.py → django/core/checks/__init__.py → django/core/checks/commands.py → django/core/management/__init__.py → django/core/management/base.py → django/db/migrations/executor.py → django/db/migrations/__init__.py → django/db/migrations/operations/__init__.py → django/db/migrations/operations/fields.py → django/db/migrations/operations/base.py

## Path 2 — `django/core/cache/backends/dummy.py`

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
  django_db_migrations_executor_py["django/db/migrations/executor.py"]
  django_db_migrations_operations___init___py["django/db/migrations/operations/__init__.py"]
  django_db_migrations_operations_fields_py["django/db/migrations/operations/fields.py"]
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
  django_db_migrations___init___py --> django_db_migrations_operations___init___py
  django_db_migrations_executor_py --> django_db_migrations___init___py
  django_db_migrations_operations___init___py --> django_db_migrations_operations_fields_py
  django_db_migrations_operations_fields_py --> django_utils_copy_py
  django_urls___init___py --> django_urls_resolvers_py
  django_urls_resolvers_py --> django_core_checks___init___py
  django_utils_module_loading_py -.-> django_apps___init___py
  linkStyle 0,3,7,9,10,11,12,13,14 stroke:#f57c00,stroke-width:2px
  linkStyle 1,2,6,8,15 stroke:#f57c00,stroke-width:2px
  linkStyle 5 stroke:#d32f2f,stroke-width:3px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class django_core_checks___init___py,django_core_checks_commands_py cycle
```

**Execution chain:** django/core/cache/backends/dummy.py → django/core/cache/backends/base.py → django/utils/module_loading.py → django/apps/__init__.py → django/apps/config.py → django/conf/__init__.py → django/urls/__init__.py → django/urls/resolvers.py → django/core/checks/__init__.py → django/core/checks/commands.py → django/core/management/__init__.py → django/core/management/base.py → django/db/migrations/executor.py → django/db/migrations/__init__.py → django/db/migrations/operations/__init__.py → django/db/migrations/operations/fields.py → django/utils/copy.py

## Path 3 — `django/core/cache/backends/dummy.py`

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

---

<sub>Generated by [GNOST](https://gnost.readthedocs.io) 0.12.0rc1. Try it on your own code: `uvx gnost onboard .`</sub>
