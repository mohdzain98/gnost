# Entry-based Execution Paths

These diagrams show individual execution paths starting from application entry points. Each path represents one possible flow through the system.

## Path 1 — `packages/next/src/api/app-dynamic.ts`

```mermaid
flowchart LR
  packages_next_src_api_app_dynamic_ts["packages/next/src/api/app-dynamic.ts"]
  packages_next_src_client_components_router_reducer_fetch_server_response_ts["packages/next/src/client/components/router-reducer/fetch-server-response.ts"]
  packages_next_src_client_components_router_reducer_set_cache_busting_search_param_ts["packages/next/src/client/components/router-reducer/set-cache-busting-search-param.ts"]
  packages_next_src_client_dev_hot_reloader_app_hot_reloader_app_tsx["packages/next/src/client/dev/hot-reloader/app/hot-reloader-app.tsx"]
  packages_next_src_client_dev_hot_reloader_runtime_error_state_ts["packages/next/src/client/dev/hot-reloader/runtime-error-state.ts"]
  packages_next_src_next_devtools_dev_overlay_ux_ts["packages/next/src/next-devtools/dev-overlay-ux.ts"]
  packages_next_src_next_devtools_dev_overlay_browser_tsx["packages/next/src/next-devtools/dev-overlay.browser.tsx"]
  packages_next_src_next_devtools_dev_overlay_components_devtools_indicator_devtools_indicator_tsx["packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/devtools-indicator.tsx"]
  packages_next_src_next_devtools_dev_overlay_components_devtools_indicator_hooks_use_measure_width_ts["packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/hooks/use-measure-width.ts"]
  packages_next_src_next_devtools_dev_overlay_components_devtools_indicator_next_logo_tsx["packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/next-logo.tsx"]
  packages_next_src_next_devtools_dev_overlay_dev_overlay_tsx["packages/next/src/next-devtools/dev-overlay/dev-overlay.tsx"]
  packages_next_src_server_after_after_context_ts["packages/next/src/server/after/after-context.ts"]
  packages_next_src_server_app_render_work_async_storage_external_ts["packages/next/src/server/app-render/work-async-storage.external.ts"]
  packages_next_src_server_base_server_ts["packages/next/src/server/base-server.ts"]
  packages_next_src_shared_lib_app_dynamic_tsx["packages/next/src/shared/lib/app-dynamic.tsx"]
  packages_next_src_shared_lib_lazy_dynamic_loadable_tsx["packages/next/src/shared/lib/lazy-dynamic/loadable.tsx"]
  packages_next_src_shared_lib_lazy_dynamic_preload_chunks_tsx["packages/next/src/shared/lib/lazy-dynamic/preload-chunks.tsx"]
  packages_next_src_api_app_dynamic_ts --> packages_next_src_shared_lib_app_dynamic_tsx
  packages_next_src_client_components_router_reducer_fetch_server_response_ts ==> packages_next_src_client_dev_hot_reloader_app_hot_reloader_app_tsx
  packages_next_src_client_components_router_reducer_set_cache_busting_search_param_ts -.-> packages_next_src_client_components_router_reducer_fetch_server_response_ts
  packages_next_src_client_dev_hot_reloader_app_hot_reloader_app_tsx --> packages_next_src_client_dev_hot_reloader_runtime_error_state_ts
  packages_next_src_client_dev_hot_reloader_runtime_error_state_ts -.-> packages_next_src_next_devtools_dev_overlay_browser_tsx
  packages_next_src_next_devtools_dev_overlay_ux_ts ==> packages_next_src_next_devtools_dev_overlay_dev_overlay_tsx
  packages_next_src_next_devtools_dev_overlay_browser_tsx ==> packages_next_src_next_devtools_dev_overlay_ux_ts
  packages_next_src_next_devtools_dev_overlay_components_devtools_indicator_devtools_indicator_tsx ==> packages_next_src_next_devtools_dev_overlay_components_devtools_indicator_next_logo_tsx
  packages_next_src_next_devtools_dev_overlay_components_devtools_indicator_next_logo_tsx --> packages_next_src_next_devtools_dev_overlay_components_devtools_indicator_hooks_use_measure_width_ts
  packages_next_src_next_devtools_dev_overlay_dev_overlay_tsx ==> packages_next_src_next_devtools_dev_overlay_components_devtools_indicator_devtools_indicator_tsx
  packages_next_src_server_after_after_context_ts -.-> packages_next_src_server_base_server_ts
  packages_next_src_server_app_render_work_async_storage_external_ts -.-> packages_next_src_server_after_after_context_ts
  packages_next_src_server_base_server_ts --> packages_next_src_client_components_router_reducer_set_cache_busting_search_param_ts
  packages_next_src_shared_lib_app_dynamic_tsx --> packages_next_src_shared_lib_lazy_dynamic_loadable_tsx
  packages_next_src_shared_lib_lazy_dynamic_loadable_tsx --> packages_next_src_shared_lib_lazy_dynamic_preload_chunks_tsx
  packages_next_src_shared_lib_lazy_dynamic_preload_chunks_tsx --> packages_next_src_server_app_render_work_async_storage_external_ts
  linkStyle 1,5,6,7,9 stroke:#d32f2f,stroke-width:3px
  linkStyle 2,4,10,11 stroke:#f57c00,stroke-width:2px
  linkStyle 3,12 stroke:#f57c00,stroke-width:2px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class packages_next_src_client_components_router_reducer_fetch_server_response_ts,packages_next_src_client_dev_hot_reloader_app_hot_reloader_app_tsx,packages_next_src_next_devtools_dev_overlay_ux_ts,packages_next_src_next_devtools_dev_overlay_browser_tsx,packages_next_src_next_devtools_dev_overlay_components_devtools_indicator_devtools_indicator_tsx,packages_next_src_next_devtools_dev_overlay_components_devtools_indicator_next_logo_tsx,packages_next_src_next_devtools_dev_overlay_dev_overlay_tsx cycle
```

**Execution chain:** packages/next/src/api/app-dynamic.ts → packages/next/src/shared/lib/app-dynamic.tsx → packages/next/src/shared/lib/lazy-dynamic/loadable.tsx → packages/next/src/shared/lib/lazy-dynamic/preload-chunks.tsx → packages/next/src/server/app-render/work-async-storage.external.ts → packages/next/src/server/after/after-context.ts → packages/next/src/server/base-server.ts → packages/next/src/client/components/router-reducer/set-cache-busting-search-param.ts → packages/next/src/client/components/router-reducer/fetch-server-response.ts → packages/next/src/client/dev/hot-reloader/app/hot-reloader-app.tsx → packages/next/src/client/dev/hot-reloader/runtime-error-state.ts → packages/next/src/next-devtools/dev-overlay.browser.tsx → packages/next/src/next-devtools/dev-overlay-ux.ts → packages/next/src/next-devtools/dev-overlay/dev-overlay.tsx → packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/devtools-indicator.tsx → packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/next-logo.tsx → packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/hooks/use-measure-width.ts

## Path 2 — `packages/next/src/api/app-dynamic.ts`

```mermaid
flowchart LR
  packages_next_src_api_app_dynamic_ts["packages/next/src/api/app-dynamic.ts"]
  packages_next_src_client_components_router_reducer_fetch_server_response_ts["packages/next/src/client/components/router-reducer/fetch-server-response.ts"]
  packages_next_src_client_components_router_reducer_set_cache_busting_search_param_ts["packages/next/src/client/components/router-reducer/set-cache-busting-search-param.ts"]
  packages_next_src_client_dev_hot_reloader_app_hot_reloader_app_tsx["packages/next/src/client/dev/hot-reloader/app/hot-reloader-app.tsx"]
  packages_next_src_client_dev_hot_reloader_runtime_error_state_ts["packages/next/src/client/dev/hot-reloader/runtime-error-state.ts"]
  packages_next_src_next_devtools_dev_overlay_ux_ts["packages/next/src/next-devtools/dev-overlay-ux.ts"]
  packages_next_src_next_devtools_dev_overlay_browser_tsx["packages/next/src/next-devtools/dev-overlay.browser.tsx"]
  packages_next_src_next_devtools_dev_overlay_components_devtools_indicator_devtools_indicator_tsx["packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/devtools-indicator.tsx"]
  packages_next_src_next_devtools_dev_overlay_components_devtools_indicator_hooks_use_update_animation_ts["packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/hooks/use-update-animation.ts"]
  packages_next_src_next_devtools_dev_overlay_components_devtools_indicator_next_logo_tsx["packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/next-logo.tsx"]
  packages_next_src_next_devtools_dev_overlay_dev_overlay_tsx["packages/next/src/next-devtools/dev-overlay/dev-overlay.tsx"]
  packages_next_src_server_after_after_context_ts["packages/next/src/server/after/after-context.ts"]
  packages_next_src_server_app_render_work_async_storage_external_ts["packages/next/src/server/app-render/work-async-storage.external.ts"]
  packages_next_src_server_base_server_ts["packages/next/src/server/base-server.ts"]
  packages_next_src_shared_lib_app_dynamic_tsx["packages/next/src/shared/lib/app-dynamic.tsx"]
  packages_next_src_shared_lib_lazy_dynamic_loadable_tsx["packages/next/src/shared/lib/lazy-dynamic/loadable.tsx"]
  packages_next_src_shared_lib_lazy_dynamic_preload_chunks_tsx["packages/next/src/shared/lib/lazy-dynamic/preload-chunks.tsx"]
  packages_next_src_api_app_dynamic_ts --> packages_next_src_shared_lib_app_dynamic_tsx
  packages_next_src_client_components_router_reducer_fetch_server_response_ts ==> packages_next_src_client_dev_hot_reloader_app_hot_reloader_app_tsx
  packages_next_src_client_components_router_reducer_set_cache_busting_search_param_ts -.-> packages_next_src_client_components_router_reducer_fetch_server_response_ts
  packages_next_src_client_dev_hot_reloader_app_hot_reloader_app_tsx --> packages_next_src_client_dev_hot_reloader_runtime_error_state_ts
  packages_next_src_client_dev_hot_reloader_runtime_error_state_ts -.-> packages_next_src_next_devtools_dev_overlay_browser_tsx
  packages_next_src_next_devtools_dev_overlay_ux_ts ==> packages_next_src_next_devtools_dev_overlay_dev_overlay_tsx
  packages_next_src_next_devtools_dev_overlay_browser_tsx ==> packages_next_src_next_devtools_dev_overlay_ux_ts
  packages_next_src_next_devtools_dev_overlay_components_devtools_indicator_devtools_indicator_tsx ==> packages_next_src_next_devtools_dev_overlay_components_devtools_indicator_next_logo_tsx
  packages_next_src_next_devtools_dev_overlay_components_devtools_indicator_next_logo_tsx --> packages_next_src_next_devtools_dev_overlay_components_devtools_indicator_hooks_use_update_animation_ts
  packages_next_src_next_devtools_dev_overlay_dev_overlay_tsx ==> packages_next_src_next_devtools_dev_overlay_components_devtools_indicator_devtools_indicator_tsx
  packages_next_src_server_after_after_context_ts -.-> packages_next_src_server_base_server_ts
  packages_next_src_server_app_render_work_async_storage_external_ts -.-> packages_next_src_server_after_after_context_ts
  packages_next_src_server_base_server_ts --> packages_next_src_client_components_router_reducer_set_cache_busting_search_param_ts
  packages_next_src_shared_lib_app_dynamic_tsx --> packages_next_src_shared_lib_lazy_dynamic_loadable_tsx
  packages_next_src_shared_lib_lazy_dynamic_loadable_tsx --> packages_next_src_shared_lib_lazy_dynamic_preload_chunks_tsx
  packages_next_src_shared_lib_lazy_dynamic_preload_chunks_tsx --> packages_next_src_server_app_render_work_async_storage_external_ts
  linkStyle 1,5,6,7,9 stroke:#d32f2f,stroke-width:3px
  linkStyle 2,4,10,11 stroke:#f57c00,stroke-width:2px
  linkStyle 3,12 stroke:#f57c00,stroke-width:2px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class packages_next_src_client_components_router_reducer_fetch_server_response_ts,packages_next_src_client_dev_hot_reloader_app_hot_reloader_app_tsx,packages_next_src_next_devtools_dev_overlay_ux_ts,packages_next_src_next_devtools_dev_overlay_browser_tsx,packages_next_src_next_devtools_dev_overlay_components_devtools_indicator_devtools_indicator_tsx,packages_next_src_next_devtools_dev_overlay_components_devtools_indicator_next_logo_tsx,packages_next_src_next_devtools_dev_overlay_dev_overlay_tsx cycle
```

**Execution chain:** packages/next/src/api/app-dynamic.ts → packages/next/src/shared/lib/app-dynamic.tsx → packages/next/src/shared/lib/lazy-dynamic/loadable.tsx → packages/next/src/shared/lib/lazy-dynamic/preload-chunks.tsx → packages/next/src/server/app-render/work-async-storage.external.ts → packages/next/src/server/after/after-context.ts → packages/next/src/server/base-server.ts → packages/next/src/client/components/router-reducer/set-cache-busting-search-param.ts → packages/next/src/client/components/router-reducer/fetch-server-response.ts → packages/next/src/client/dev/hot-reloader/app/hot-reloader-app.tsx → packages/next/src/client/dev/hot-reloader/runtime-error-state.ts → packages/next/src/next-devtools/dev-overlay.browser.tsx → packages/next/src/next-devtools/dev-overlay-ux.ts → packages/next/src/next-devtools/dev-overlay/dev-overlay.tsx → packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/devtools-indicator.tsx → packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/next-logo.tsx → packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/hooks/use-update-animation.ts

## Path 3 — `packages/next/src/api/app-dynamic.ts`

```mermaid
flowchart LR
  packages_next_src_api_app_dynamic_ts["packages/next/src/api/app-dynamic.ts"]
  packages_next_src_client_components_router_reducer_fetch_server_response_ts["packages/next/src/client/components/router-reducer/fetch-server-response.ts"]
  packages_next_src_client_components_router_reducer_set_cache_busting_search_param_ts["packages/next/src/client/components/router-reducer/set-cache-busting-search-param.ts"]
  packages_next_src_client_dev_hot_reloader_app_hot_reloader_app_tsx["packages/next/src/client/dev/hot-reloader/app/hot-reloader-app.tsx"]
  packages_next_src_client_dev_hot_reloader_runtime_error_state_ts["packages/next/src/client/dev/hot-reloader/runtime-error-state.ts"]
  packages_next_src_next_devtools_dev_overlay_ux_ts["packages/next/src/next-devtools/dev-overlay-ux.ts"]
  packages_next_src_next_devtools_dev_overlay_browser_tsx["packages/next/src/next-devtools/dev-overlay.browser.tsx"]
  packages_next_src_next_devtools_dev_overlay_components_devtools_indicator_devtools_indicator_tsx["packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/devtools-indicator.tsx"]
  packages_next_src_next_devtools_dev_overlay_components_devtools_indicator_next_logo_tsx["packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/next-logo.tsx"]
  packages_next_src_next_devtools_dev_overlay_components_devtools_indicator_status_indicator_tsx["packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/status-indicator.tsx"]
  packages_next_src_next_devtools_dev_overlay_dev_overlay_tsx["packages/next/src/next-devtools/dev-overlay/dev-overlay.tsx"]
  packages_next_src_server_after_after_context_ts["packages/next/src/server/after/after-context.ts"]
  packages_next_src_server_app_render_work_async_storage_external_ts["packages/next/src/server/app-render/work-async-storage.external.ts"]
  packages_next_src_server_base_server_ts["packages/next/src/server/base-server.ts"]
  packages_next_src_shared_lib_app_dynamic_tsx["packages/next/src/shared/lib/app-dynamic.tsx"]
  packages_next_src_shared_lib_lazy_dynamic_loadable_tsx["packages/next/src/shared/lib/lazy-dynamic/loadable.tsx"]
  packages_next_src_shared_lib_lazy_dynamic_preload_chunks_tsx["packages/next/src/shared/lib/lazy-dynamic/preload-chunks.tsx"]
  packages_next_src_api_app_dynamic_ts --> packages_next_src_shared_lib_app_dynamic_tsx
  packages_next_src_client_components_router_reducer_fetch_server_response_ts ==> packages_next_src_client_dev_hot_reloader_app_hot_reloader_app_tsx
  packages_next_src_client_components_router_reducer_set_cache_busting_search_param_ts -.-> packages_next_src_client_components_router_reducer_fetch_server_response_ts
  packages_next_src_client_dev_hot_reloader_app_hot_reloader_app_tsx --> packages_next_src_client_dev_hot_reloader_runtime_error_state_ts
  packages_next_src_client_dev_hot_reloader_runtime_error_state_ts -.-> packages_next_src_next_devtools_dev_overlay_browser_tsx
  packages_next_src_next_devtools_dev_overlay_ux_ts ==> packages_next_src_next_devtools_dev_overlay_dev_overlay_tsx
  packages_next_src_next_devtools_dev_overlay_browser_tsx ==> packages_next_src_next_devtools_dev_overlay_ux_ts
  packages_next_src_next_devtools_dev_overlay_components_devtools_indicator_devtools_indicator_tsx ==> packages_next_src_next_devtools_dev_overlay_components_devtools_indicator_next_logo_tsx
  packages_next_src_next_devtools_dev_overlay_components_devtools_indicator_next_logo_tsx --> packages_next_src_next_devtools_dev_overlay_components_devtools_indicator_status_indicator_tsx
  packages_next_src_next_devtools_dev_overlay_dev_overlay_tsx ==> packages_next_src_next_devtools_dev_overlay_components_devtools_indicator_devtools_indicator_tsx
  packages_next_src_server_after_after_context_ts -.-> packages_next_src_server_base_server_ts
  packages_next_src_server_app_render_work_async_storage_external_ts -.-> packages_next_src_server_after_after_context_ts
  packages_next_src_server_base_server_ts --> packages_next_src_client_components_router_reducer_set_cache_busting_search_param_ts
  packages_next_src_shared_lib_app_dynamic_tsx --> packages_next_src_shared_lib_lazy_dynamic_loadable_tsx
  packages_next_src_shared_lib_lazy_dynamic_loadable_tsx --> packages_next_src_shared_lib_lazy_dynamic_preload_chunks_tsx
  packages_next_src_shared_lib_lazy_dynamic_preload_chunks_tsx --> packages_next_src_server_app_render_work_async_storage_external_ts
  linkStyle 1,5,6,7,9 stroke:#d32f2f,stroke-width:3px
  linkStyle 2,4,10,11 stroke:#f57c00,stroke-width:2px
  linkStyle 3,12 stroke:#f57c00,stroke-width:2px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class packages_next_src_client_components_router_reducer_fetch_server_response_ts,packages_next_src_client_dev_hot_reloader_app_hot_reloader_app_tsx,packages_next_src_next_devtools_dev_overlay_ux_ts,packages_next_src_next_devtools_dev_overlay_browser_tsx,packages_next_src_next_devtools_dev_overlay_components_devtools_indicator_devtools_indicator_tsx,packages_next_src_next_devtools_dev_overlay_components_devtools_indicator_next_logo_tsx,packages_next_src_next_devtools_dev_overlay_dev_overlay_tsx cycle
```

**Execution chain:** packages/next/src/api/app-dynamic.ts → packages/next/src/shared/lib/app-dynamic.tsx → packages/next/src/shared/lib/lazy-dynamic/loadable.tsx → packages/next/src/shared/lib/lazy-dynamic/preload-chunks.tsx → packages/next/src/server/app-render/work-async-storage.external.ts → packages/next/src/server/after/after-context.ts → packages/next/src/server/base-server.ts → packages/next/src/client/components/router-reducer/set-cache-busting-search-param.ts → packages/next/src/client/components/router-reducer/fetch-server-response.ts → packages/next/src/client/dev/hot-reloader/app/hot-reloader-app.tsx → packages/next/src/client/dev/hot-reloader/runtime-error-state.ts → packages/next/src/next-devtools/dev-overlay.browser.tsx → packages/next/src/next-devtools/dev-overlay-ux.ts → packages/next/src/next-devtools/dev-overlay/dev-overlay.tsx → packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/devtools-indicator.tsx → packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/next-logo.tsx → packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/status-indicator.tsx

---

<sub>Generated by [GNOST](https://gnost.readthedocs.io) 0.12.0rc1. Try it on your own code: `npx gnost-cli onboard .`</sub>
