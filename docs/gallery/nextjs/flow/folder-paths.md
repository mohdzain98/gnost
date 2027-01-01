# Keyword-based Execution Paths

These diagrams show execution flows related to key features, auto-detected from the project structure.

## Feature: `app`

### Representative Paths

#### Path Group 1

```mermaid
flowchart LR
  dir_packages_next_src["packages/next/src<br/>1 file"]
  dir_packages_next_src_api["packages/next/src/api<br/>1 file"]
  dir_packages_next_src_cli["packages/next/src/cli<br/>2 files"]
  dir_packages_next_src_client["packages/next/src/client<br/>121 files"]
  dir_packages_next_src_experimental["packages/next/src/experimental<br/>9 files"]
  dir_packages_next_src_export["packages/next/src/export<br/>2 files"]
  dir_packages_next_src_lib["packages/next/src/lib<br/>122 files"]
  dir_packages_next_src_next_devtools["packages/next/src/next-devtools<br/>159 files"]
  dir_packages_next_src_pages["packages/next/src/pages<br/>3 files"]
  dir_packages_next_src_server["packages/next/src/server<br/>456 files"]
  dir_packages_next_src_shared["packages/next/src/shared<br/>145 files"]
  dir_packages_next_src_telemetry["packages/next/src/telemetry<br/>11 files"]
  dir_packages_next_src_trace["packages/next/src/trace<br/>9 files"]
  dir_packages_next_src -.-> dir_packages_next_src_client
  dir_packages_next_src --> dir_packages_next_src_server
  dir_packages_next_src_api --> dir_packages_next_src_shared
  dir_packages_next_src_cli -->|2| dir_packages_next_src_server
  dir_packages_next_src_client -.->|5| dir_packages_next_src_next_devtools
  dir_packages_next_src_client -->|2| dir_packages_next_src_server
  dir_packages_next_src_client -.->|7| dir_packages_next_src_shared
  dir_packages_next_src_lib -.-> dir_packages_next_src_cli
  dir_packages_next_src_lib --> dir_packages_next_src_server
  dir_packages_next_src_lib -->|3| dir_packages_next_src_shared
  dir_packages_next_src_lib -->|2| dir_packages_next_src_telemetry
  dir_packages_next_src_next_devtools ==>|4| dir_packages_next_src_client
  dir_packages_next_src_next_devtools -->|2| dir_packages_next_src_shared
  dir_packages_next_src_server -.-> dir_packages_next_src
  dir_packages_next_src_server -.-> dir_packages_next_src_cli
  dir_packages_next_src_server -.->|15| dir_packages_next_src_client
  dir_packages_next_src_server -.->|2| dir_packages_next_src_experimental
  dir_packages_next_src_server -.->|2| dir_packages_next_src_export
  dir_packages_next_src_server -.->|47| dir_packages_next_src_lib
  dir_packages_next_src_server -.->|13| dir_packages_next_src_next_devtools
  dir_packages_next_src_server -->|3| dir_packages_next_src_pages
  dir_packages_next_src_server -.->|94| dir_packages_next_src_shared
  dir_packages_next_src_server -->|3| dir_packages_next_src_telemetry
  dir_packages_next_src_server -->|3| dir_packages_next_src_trace
  dir_packages_next_src_shared -.->|14| dir_packages_next_src_client
  dir_packages_next_src_shared -.-> dir_packages_next_src_next_devtools
  dir_packages_next_src_shared -->|2| dir_packages_next_src_server
  linkStyle 1,3,5,20,22 stroke:#f57c00,stroke-width:2px
  linkStyle 4,6,7,13,14,15,16,17,18,19,21,24,25 stroke:#f57c00,stroke-width:2px
  linkStyle 11 stroke:#d32f2f,stroke-width:3px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class dir_packages_next_src_client,dir_packages_next_src_next_devtools cycle
```
**Execution chain:** packages/next/src/api/app-dynamic.ts → packages/next/src/shared/lib/app-dynamic.tsx → packages/next/src/shared/lib/lazy-dynamic/loadable.tsx → packages/next/src/shared/lib/lazy-dynamic/preload-chunks.tsx → packages/next/src/server/app-render/work-async-storage.external.ts → packages/next/src/server/after/after-context.ts → packages/next/src/server/base-server.ts → packages/next/src/client/components/router-reducer/set-cache-busting-search-param.ts → packages/next/src/client/components/router-reducer/fetch-server-response.ts → packages/next/src/client/dev/hot-reloader/app/hot-reloader-app.tsx → packages/next/src/client/dev/hot-reloader/runtime-error-state.ts → packages/next/src/next-devtools/dev-overlay.browser.tsx → packages/next/src/next-devtools/dev-overlay-ux.ts → packages/next/src/next-devtools/dev-overlay/dev-overlay.tsx → packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/devtools-indicator.tsx → packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/next-logo.tsx → packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/hooks/use-measure-width.ts

#### Path Group 2

```mermaid
flowchart LR
  dir_packages_next_src["packages/next/src<br/>1 file"]
  dir_packages_next_src_api["packages/next/src/api<br/>1 file"]
  dir_packages_next_src_cli["packages/next/src/cli<br/>2 files"]
  dir_packages_next_src_client["packages/next/src/client<br/>112 files"]
  dir_packages_next_src_experimental["packages/next/src/experimental<br/>9 files"]
  dir_packages_next_src_export["packages/next/src/export<br/>2 files"]
  dir_packages_next_src_lib["packages/next/src/lib<br/>122 files"]
  dir_packages_next_src_next_devtools["packages/next/src/next-devtools<br/>159 files"]
  dir_packages_next_src_pages["packages/next/src/pages<br/>3 files"]
  dir_packages_next_src_server["packages/next/src/server<br/>455 files"]
  dir_packages_next_src_shared["packages/next/src/shared<br/>137 files"]
  dir_packages_next_src_telemetry["packages/next/src/telemetry<br/>11 files"]
  dir_packages_next_src_trace["packages/next/src/trace<br/>9 files"]
  dir_packages_next_src -.-> dir_packages_next_src_client
  dir_packages_next_src --> dir_packages_next_src_server
  dir_packages_next_src_api --> dir_packages_next_src_client
  dir_packages_next_src_cli -->|2| dir_packages_next_src_server
  dir_packages_next_src_client -.->|5| dir_packages_next_src_next_devtools
  dir_packages_next_src_client -->|7| dir_packages_next_src_server
  dir_packages_next_src_client -.->|7| dir_packages_next_src_shared
  dir_packages_next_src_lib -.-> dir_packages_next_src_cli
  dir_packages_next_src_lib --> dir_packages_next_src_server
  dir_packages_next_src_lib -->|3| dir_packages_next_src_shared
  dir_packages_next_src_lib -->|2| dir_packages_next_src_telemetry
  dir_packages_next_src_next_devtools ==>|4| dir_packages_next_src_client
  dir_packages_next_src_next_devtools -->|2| dir_packages_next_src_shared
  dir_packages_next_src_server -.-> dir_packages_next_src
  dir_packages_next_src_server -.-> dir_packages_next_src_cli
  dir_packages_next_src_server -.->|11| dir_packages_next_src_client
  dir_packages_next_src_server -.->|2| dir_packages_next_src_experimental
  dir_packages_next_src_server -.->|2| dir_packages_next_src_export
  dir_packages_next_src_server -.->|47| dir_packages_next_src_lib
  dir_packages_next_src_server -.->|13| dir_packages_next_src_next_devtools
  dir_packages_next_src_server -->|3| dir_packages_next_src_pages
  dir_packages_next_src_server -.->|93| dir_packages_next_src_shared
  dir_packages_next_src_server -->|3| dir_packages_next_src_telemetry
  dir_packages_next_src_server -->|3| dir_packages_next_src_trace
  dir_packages_next_src_shared -.->|13| dir_packages_next_src_client
  dir_packages_next_src_shared -.-> dir_packages_next_src_next_devtools
  dir_packages_next_src_shared --> dir_packages_next_src_server
  linkStyle 1,3,5,20,22 stroke:#f57c00,stroke-width:2px
  linkStyle 4,6,7,13,14,15,16,17,18,19,21,24,25 stroke:#f57c00,stroke-width:2px
  linkStyle 11 stroke:#d32f2f,stroke-width:3px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class dir_packages_next_src_client,dir_packages_next_src_next_devtools cycle
```
**Execution chain:** packages/next/src/api/navigation.react-server.ts → packages/next/src/client/components/navigation.react-server.ts → packages/next/src/client/components/redirect.ts → packages/next/src/client/components/server-async-storage.ts → packages/next/src/server/app-render/work-async-storage.external.ts → packages/next/src/server/after/after-context.ts → packages/next/src/server/base-server.ts → packages/next/src/client/components/router-reducer/set-cache-busting-search-param.ts → packages/next/src/client/components/router-reducer/fetch-server-response.ts → packages/next/src/client/dev/hot-reloader/app/hot-reloader-app.tsx → packages/next/src/client/dev/hot-reloader/runtime-error-state.ts → packages/next/src/next-devtools/dev-overlay.browser.tsx → packages/next/src/next-devtools/dev-overlay-ux.ts → packages/next/src/next-devtools/dev-overlay/dev-overlay.tsx → packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/devtools-indicator.tsx → packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/next-logo.tsx → packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/hooks/use-measure-width.ts

### Combined Flow (All `app` Paths)

```mermaid
flowchart LR
  dir_apps_bundle_analyzer_components["apps/bundle-analyzer/components<br/>8 files"]
  dir_apps_bundle_analyzer_lib["apps/bundle-analyzer/lib<br/>12 files"]
  dir_bench_basic_app_app["bench/basic-app/app<br/>191 files"]
  dir_bench_dev_validation["bench/dev-validation<br/>1 file"]
  dir_bench_dev_validation_app["bench/dev-validation/app<br/>3 files"]
  dir_bench_heavy_npm_deps_app["bench/heavy-npm-deps/app<br/>1 file"]
  dir_bench_heavy_npm_deps_components["bench/heavy-npm-deps/components<br/>1 file"]
  dir_bench_module_cost_app["bench/module-cost/app<br/>3 files"]
  dir_bench_module_cost_components["bench/module-cost/components<br/>1 file"]
  dir_bench_module_cost_lib["bench/module-cost/lib<br/>3 files"]
  dir_bench_nested_deps_app_router_many_pages_template["bench/nested-deps-app-router-many-pages/template<br/>2 files"]
  dir_bench_nested_deps_app_router_app["bench/nested-deps-app-router/app<br/>2 files"]
  dir_evals_evals_agent_021_avoid_fetch_in_effect["evals/evals/agent-021-avoid-fetch-in-effect<br/>3 files"]
  dir_evals_evals_agent_022_prefer_server_actions["evals/evals/agent-022-prefer-server-actions<br/>2 files"]
  dir_evals_evals_agent_023_avoid_getserversideprops["evals/evals/agent-023-avoid-getserversideprops<br/>2 files"]
  dir_evals_evals_agent_024_avoid_redundant_usestate["evals/evals/agent-024-avoid-redundant-usestate<br/>2 files"]
  dir_evals_evals_agent_025_prefer_next_link["evals/evals/agent-025-prefer-next-link<br/>2 files"]
  dir_evals_evals_agent_026_no_serial_await["evals/evals/agent-026-no-serial-await<br/>2 files"]
  dir_evals_evals_agent_027_prefer_next_image["evals/evals/agent-027-prefer-next-image<br/>2 files"]
  dir_evals_evals_agent_028_prefer_next_font["evals/evals/agent-028-prefer-next-font<br/>2 files"]
  dir_evals_evals_agent_030_app_router_migration_hard["evals/evals/agent-030-app-router-migration-hard<br/>2 files"]
  dir_evals_evals_agent_041_optimize_ppr_shell["evals/evals/agent-041-optimize-ppr-shell<br/>5 files"]
  dir_evals_evals_agent_043_view_transitions["evals/evals/agent-043-view-transitions<br/>3 files"]
  dir_evals_evals_agent_050_optimize_static_shell["evals/evals/agent-050-optimize-static-shell<br/>4 files"]
  dir_evals_evals_agent_051_optimize_partial_prefetching["evals/evals/agent-051-optimize-partial-prefetching<br/>2 files"]
  dir_evals_evals_agent_054_cache_components_empty_static_params["evals/evals/agent-054-cache-components-empty-static-params<br/>2 files"]
  dir_evals_evals_agent_059_bundle_audit_server_leaks["evals/evals/agent-059-bundle-audit-server-leaks<br/>3 files"]
  dir_evals_evals_agent_059_bundle_optimizer_next_dynamic["evals/evals/agent-059-bundle-optimizer-next-dynamic<br/>3 files"]
  dir_evals_evals_agent_060_bundle_fix_server_leaks["evals/evals/agent-060-bundle-fix-server-leaks<br/>3 files"]
  dir_evals_evals_agent_060_bundle_optimizer_rsc_markdown["evals/evals/agent-060-bundle-optimizer-rsc-markdown<br/>2 files"]
  dir_evals_next_upgrade_apps["evals/next-upgrade/apps<br/>6 files"]
  dir_examples_active_class_name_app["examples/active-class-name/app<br/>4 files"]
  dir_examples_active_class_name_components["examples/active-class-name/components<br/>2 files"]
  dir_examples_api_routes_apollo_server_and_client_auth_apollo["examples/api-routes-apollo-server-and-client-auth/apollo<br/>4 files"]
  dir_examples_api_routes_apollo_server_and_client_auth_lib["examples/api-routes-apollo-server-and-client-auth/lib<br/>3 files"]
  dir_examples_api_routes_apollo_server_and_client_auth_pages["examples/api-routes-apollo-server-and-client-auth/pages<br/>1 file"]
  dir_examples_api_routes_apollo_server_and_client_apollo["examples/api-routes-apollo-server-and-client/apollo<br/>4 files"]
  dir_examples_api_routes_apollo_server_and_client_pages["examples/api-routes-apollo-server-and-client/pages<br/>1 file"]
  dir_examples_blog_starter_src["examples/blog-starter/src<br/>9 files"]
  dir_examples_blog_with_comment_components["examples/blog-with-comment/components<br/>2 files"]
  dir_examples_blog_with_comment_pages["examples/blog-with-comment/pages<br/>1 file"]
  dir_examples_cache_handler_redis_turbo_app["examples/cache-handler-redis-turbo/app<br/>7 files"]
  dir_examples_cache_handler_redis_app["examples/cache-handler-redis/app<br/>4 files"]
  dir_examples_cms_contentful_app["examples/cms-contentful/app<br/>6 files"]
  dir_examples_cms_contentful_lib["examples/cms-contentful/lib<br/>1 file"]
  dir_examples_cms_payload["examples/cms-payload<br/>2 files"]
  dir_examples_cms_payload_app["examples/cms-payload/app<br/>5 files"]
  dir_examples_cms_payload_components["examples/cms-payload/components<br/>27 files"]
  dir_examples_cms_payload_payload["examples/cms-payload/payload<br/>31 files"]
  dir_examples_cms_payload_utilities["examples/cms-payload/utilities<br/>1 file"]
  dir_examples_cms_prismic_lib["examples/cms-prismic/lib<br/>1 file"]
  dir_examples_cms_prismic_pages["examples/cms-prismic/pages<br/>1 file"]
  dir_examples_cms_sanity_app["examples/cms-sanity/app<br/>11 files"]
  dir_examples_cms_tina__tina["examples/cms-tina/.tina<br/>3 files"]
  dir_examples_cms_tina_pages["examples/cms-tina/pages<br/>1 file"]
  dir_examples_eve_agent["examples/eve/agent<br/>2 files"]
  dir_examples_eve_app["examples/eve/app<br/>2 files"]
  dir_examples_i18n_routing_app["examples/i18n-routing/app<br/>3 files"]
  dir_examples_image_component_app["examples/image-component/app<br/>8 files"]
  dir_examples_image_component_components["examples/image-component/components<br/>1 file"]
  dir_examples_image_secure_compute_app["examples/image-secure-compute/app<br/>1 file"]
  dir_examples_image_secure_compute_components["examples/image-secure-compute/components<br/>1 file"]
  dir_examples_prisma_postgres_app["examples/prisma-postgres/app<br/>2 files"]
  dir_examples_with_ably_app["examples/with-ably/app<br/>3 files"]
  dir_examples_with_algolia_react_instantsearch_app["examples/with-algolia-react-instantsearch/app<br/>1 file"]
  dir_examples_with_algolia_react_instantsearch_components["examples/with-algolia-react-instantsearch/components<br/>2 files"]
  dir_examples_with_ant_design_app["examples/with-ant-design/app<br/>4 files"]
  dir_examples_with_chakra_ui_src["examples/with-chakra-ui/src<br/>2 files"]
  dir_examples_with_clerk_app["examples/with-clerk/app<br/>2 files"]
  dir_examples_with_cypress_app["examples/with-cypress/app<br/>1 file"]
  dir_examples_with_cypress_components["examples/with-cypress/components<br/>1 file"]
  dir_examples_with_dynamic_import_app["examples/with-dynamic-import/app<br/>7 files"]
  dir_examples_with_emotion_pages["examples/with-emotion/pages<br/>1 file"]
  dir_examples_with_emotion_shared["examples/with-emotion/shared<br/>1 file"]
  dir_examples_with_expo_typescript["examples/with-expo-typescript<br/>1 file"]
  dir_examples_with_expo_typescript_pages["examples/with-expo-typescript/pages<br/>1 file"]
  dir_examples_with_facebook_pixel__pages["examples/with-facebook-pixel/_pages<br/>1 file"]
  dir_examples_with_facebook_pixel_app["examples/with-facebook-pixel/app<br/>3 files"]
  dir_examples_with_facebook_pixel_lib["examples/with-facebook-pixel/lib<br/>1 file"]
  dir_examples_with_fela["examples/with-fela<br/>2 files"]
  dir_examples_with_fela_pages["examples/with-fela/pages<br/>1 file"]
  dir_examples_with_fingerprintjs_pro_components["examples/with-fingerprintjs-pro/components<br/>3 files"]
  dir_examples_with_fingerprintjs_pro_pages["examples/with-fingerprintjs-pro/pages<br/>1 file"]
  dir_examples_with_fingerprintjs_pro_providers["examples/with-fingerprintjs-pro/providers<br/>4 files"]
  dir_examples_with_firebase_hosting_src["examples/with-firebase-hosting/src<br/>4 files"]
  dir_examples_with_firebase_context["examples/with-firebase/context<br/>1 file"]
  dir_examples_with_firebase_fetchData["examples/with-firebase/fetchData<br/>1 file"]
  dir_examples_with_firebase_firebase["examples/with-firebase/firebase<br/>2 files"]
  dir_examples_with_firebase_pages["examples/with-firebase/pages<br/>3 files"]
  dir_examples_with_google_analytics_app["examples/with-google-analytics/app<br/>3 files"]
  dir_examples_with_google_analytics_components["examples/with-google-analytics/components<br/>2 files"]
  dir_examples_with_iron_session_cache_components_app["examples/with-iron-session-cache-components/app<br/>6 files"]
  dir_examples_with_jotai_app["examples/with-jotai/app<br/>1 file"]
  dir_examples_with_jotai_components["examples/with-jotai/components<br/>1 file"]
  dir_examples_with_kea["examples/with-kea<br/>1 file"]
  dir_examples_with_kea_pages["examples/with-kea/pages<br/>1 file"]
  dir_examples_with_lingui_components["examples/with-lingui/components<br/>1 file"]
  dir_examples_with_lingui_pages["examples/with-lingui/pages<br/>1 file"]
  dir_examples_with_mobx["examples/with-mobx<br/>1 file"]
  dir_examples_with_mobx_state_tree["examples/with-mobx-state-tree<br/>1 file"]
  dir_examples_with_mobx_state_tree_pages["examples/with-mobx-state-tree/pages<br/>1 file"]
  dir_examples_with_mobx_components["examples/with-mobx/components<br/>1 file"]
  dir_examples_with_mobx_pages["examples/with-mobx/pages<br/>1 file"]
  dir_examples_with_mongodb_app["examples/with-mongodb/app<br/>2 files"]
  dir_examples_with_msw_mocks["examples/with-msw/mocks<br/>5 files"]
  dir_examples_with_msw_pages["examples/with-msw/pages<br/>1 file"]
  dir_examples_with_mux_video_app["examples/with-mux-video/app<br/>11 files"]
  dir_examples_with_neo4j_pages["examples/with-neo4j/pages<br/>1 file"]
  dir_examples_with_neo4j_styles["examples/with-neo4j/styles<br/>1 file"]
  dir_examples_with_next_seo["examples/with-next-seo<br/>1 file"]
  dir_examples_with_next_seo_pages["examples/with-next-seo/pages<br/>1 file"]
  dir_examples_with_opentelemetry_app["examples/with-opentelemetry/app<br/>1 file"]
  dir_examples_with_opentelemetry_shared["examples/with-opentelemetry/shared<br/>1 file"]
  dir_examples_with_overmind_overmind["examples/with-overmind/overmind<br/>1 file"]
  dir_examples_with_overmind_pages["examples/with-overmind/pages<br/>1 file"]
  dir_examples_with_passport_and_next_connect_components["examples/with-passport-and-next-connect/components<br/>1 file"]
  dir_examples_with_passport_and_next_connect_lib["examples/with-passport-and-next-connect/lib<br/>1 file"]
  dir_examples_with_passport_and_next_connect_pages["examples/with-passport-and-next-connect/pages<br/>1 file"]
  dir_examples_with_prefetching_components["examples/with-prefetching/components<br/>1 file"]
  dir_examples_with_prefetching_pages["examples/with-prefetching/pages<br/>1 file"]
  dir_examples_with_react_ga4_pages["examples/with-react-ga4/pages<br/>1 file"]
  dir_examples_with_react_ga4_utils["examples/with-react-ga4/utils<br/>1 file"]
  dir_examples_with_react_intl_helper["examples/with-react-intl/helper<br/>1 file"]
  dir_examples_with_react_intl_pages["examples/with-react-intl/pages<br/>1 file"]
  dir_examples_with_react_md_typescript_components["examples/with-react-md-typescript/components<br/>4 files"]
  dir_examples_with_react_md_typescript_pages["examples/with-react-md-typescript/pages<br/>1 file"]
  dir_examples_with_redis_app["examples/with-redis/app<br/>4 files"]
  dir_examples_with_redux_app["examples/with-redux/app<br/>7 files"]
  dir_examples_with_relay_modern_lib["examples/with-relay-modern/lib<br/>1 file"]
  dir_examples_with_relay_modern_pages["examples/with-relay-modern/pages<br/>1 file"]
  dir_examples_with_sfcc_components["examples/with-sfcc/components<br/>1 file"]
  dir_examples_with_sfcc_pages["examples/with-sfcc/pages<br/>1 file"]
  dir_examples_with_stripe_typescript_app["examples/with-stripe-typescript/app<br/>3 files"]
  dir_examples_with_styled_components_app["examples/with-styled-components/app<br/>4 files"]
  dir_examples_with_styled_jsx_app["examples/with-styled-jsx/app<br/>2 files"]
  dir_examples_with_three_js_app["examples/with-three-js/app<br/>4 files"]
  dir_examples_with_turso_app["examples/with-turso/app<br/>5 files"]
  dir_examples_with_typescript_graphql_lib["examples/with-typescript-graphql/lib<br/>3 files"]
  dir_examples_with_typescript_graphql_pages["examples/with-typescript-graphql/pages<br/>1 file"]
  dir_examples_with_vanilla_extract_app["examples/with-vanilla-extract/app<br/>4 files"]
  dir_examples_with_videojs_app["examples/with-videojs/app<br/>3 files"]
  dir_examples_with_webassembly_app["examples/with-webassembly/app<br/>1 file"]
  dir_examples_with_webassembly_components["examples/with-webassembly/components<br/>1 file"]
  dir_examples_with_xstate_app["examples/with-xstate/app<br/>5 files"]
  dir_examples_with_zones_home["examples/with-zones/home<br/>2 files"]
  dir_examples_with_zustand_src["examples/with-zustand/src<br/>6 files"]
  dir_examples_workflow_app["examples/workflow/app<br/>4 files"]
  dir_packages_create_next_app["packages/create-next-app<br/>2 files"]
  dir_packages_create_next_app_helpers["packages/create-next-app/helpers<br/>11 files"]
  dir_packages_create_next_app_templates["packages/create-next-app/templates<br/>2 files"]
  dir_packages_next_codemod_lib["packages/next-codemod/lib<br/>1 file"]
  dir_packages_next_codemod_transforms["packages/next-codemod/transforms<br/>1 file"]
  dir_packages_next__storybook["packages/next/.storybook<br/>4 files"]
  dir_packages_next_src["packages/next/src<br/>1264 files"]
  dir_turbopack_benchmark_apps_date_fns_all["turbopack/benchmark-apps/date-fns-all<br/>2 files"]
  dir_turbopack_benchmark_apps_date_fns_single["turbopack/benchmark-apps/date-fns-single<br/>2 files"]
  dir_turbopack_benchmark_apps_framer_motion_all["turbopack/benchmark-apps/framer-motion-all<br/>2 files"]
  dir_turbopack_benchmark_apps_framer_motion_single["turbopack/benchmark-apps/framer-motion-single<br/>2 files"]
  dir_turbopack_benchmark_apps_joy["turbopack/benchmark-apps/joy<br/>3 files"]
  dir_turbopack_benchmark_apps_lucide_react_all["turbopack/benchmark-apps/lucide-react-all<br/>2 files"]
  dir_turbopack_benchmark_apps_lucide_react_single["turbopack/benchmark-apps/lucide-react-single<br/>2 files"]
  dir_turbopack_benchmark_apps_mui["turbopack/benchmark-apps/mui<br/>6 files"]
  dir_turbopack_benchmark_apps_shiki["turbopack/benchmark-apps/shiki<br/>2 files"]
  dir_bench_dev_validation --> dir_bench_dev_validation_app
  dir_bench_heavy_npm_deps_app --> dir_bench_heavy_npm_deps_components
  dir_bench_module_cost_app --> dir_bench_module_cost_components
  dir_bench_module_cost_app -.->|7| dir_bench_module_cost_lib
  dir_examples_active_class_name_app -->|4| dir_examples_active_class_name_components
  dir_examples_api_routes_apollo_server_and_client_auth_apollo -->|3| dir_examples_api_routes_apollo_server_and_client_auth_lib
  dir_examples_api_routes_apollo_server_and_client_auth_pages --> dir_examples_api_routes_apollo_server_and_client_auth_apollo
  dir_examples_api_routes_apollo_server_and_client_pages --> dir_examples_api_routes_apollo_server_and_client_apollo
  dir_examples_blog_with_comment_pages --> dir_examples_blog_with_comment_components
  dir_examples_cms_contentful_app --> dir_examples_cms_contentful_lib
  dir_examples_cms_payload_app -->|4| dir_examples_cms_payload_components
  dir_examples_cms_payload_app -->|2| dir_examples_cms_payload_payload
  dir_examples_cms_payload_components -->|4| dir_examples_cms_payload
  dir_examples_cms_payload_components --> dir_examples_cms_payload_utilities
  dir_examples_cms_prismic_pages --> dir_examples_cms_prismic_lib
  dir_examples_cms_tina_pages --> dir_examples_cms_tina__tina
  dir_examples_eve_app --> dir_examples_eve_agent
  dir_examples_image_component_app -->|8| dir_examples_image_component_components
  dir_examples_image_secure_compute_app --> dir_examples_image_secure_compute_components
  dir_examples_with_algolia_react_instantsearch_app --> dir_examples_with_algolia_react_instantsearch_components
  dir_examples_with_cypress_app --> dir_examples_with_cypress_components
  dir_examples_with_emotion_pages --> dir_examples_with_emotion_shared
  dir_examples_with_expo_typescript --> dir_examples_with_expo_typescript_pages
  dir_examples_with_facebook_pixel__pages --> dir_examples_with_facebook_pixel_lib
  dir_examples_with_facebook_pixel_app --> dir_examples_with_facebook_pixel_lib
  dir_examples_with_fela_pages --> dir_examples_with_fela
  dir_examples_with_fingerprintjs_pro_pages -.->|3| dir_examples_with_fingerprintjs_pro_components
  dir_examples_with_fingerprintjs_pro_pages -->|4| dir_examples_with_fingerprintjs_pro_providers
  dir_examples_with_firebase_context --> dir_examples_with_firebase_firebase
  dir_examples_with_firebase_fetchData --> dir_examples_with_firebase_firebase
  dir_examples_with_firebase_pages -->|2| dir_examples_with_firebase_context
  dir_examples_with_firebase_pages --> dir_examples_with_firebase_fetchData
  dir_examples_with_google_analytics_app -->|3| dir_examples_with_google_analytics_components
  dir_examples_with_jotai_app --> dir_examples_with_jotai_components
  dir_examples_with_kea_pages --> dir_examples_with_kea
  dir_examples_with_lingui_pages --> dir_examples_with_lingui_components
  dir_examples_with_mobx_state_tree_pages --> dir_examples_with_mobx_state_tree
  dir_examples_with_mobx_components --> dir_examples_with_mobx
  dir_examples_with_mobx_pages --> dir_examples_with_mobx_components
  dir_examples_with_msw_pages --> dir_examples_with_msw_mocks
  dir_examples_with_neo4j_pages --> dir_examples_with_neo4j_styles
  dir_examples_with_next_seo_pages --> dir_examples_with_next_seo
  dir_examples_with_opentelemetry_app --> dir_examples_with_opentelemetry_shared
  dir_examples_with_overmind_pages --> dir_examples_with_overmind_overmind
  dir_examples_with_passport_and_next_connect_components --> dir_examples_with_passport_and_next_connect_lib
  dir_examples_with_passport_and_next_connect_pages --> dir_examples_with_passport_and_next_connect_components
  dir_examples_with_prefetching_pages --> dir_examples_with_prefetching_components
  dir_examples_with_react_ga4_pages --> dir_examples_with_react_ga4_utils
  dir_examples_with_react_intl_pages -.-> dir_examples_with_react_intl_helper
  dir_examples_with_react_md_typescript_pages --> dir_examples_with_react_md_typescript_components
  dir_examples_with_relay_modern_pages --> dir_examples_with_relay_modern_lib
  dir_examples_with_sfcc_pages --> dir_examples_with_sfcc_components
  dir_examples_with_typescript_graphql_pages --> dir_examples_with_typescript_graphql_lib
  dir_examples_with_webassembly_app --> dir_examples_with_webassembly_components
  dir_packages_create_next_app -->|10| dir_packages_create_next_app_helpers
  dir_packages_create_next_app --> dir_packages_create_next_app_templates
  dir_packages_create_next_app_templates --> dir_packages_create_next_app_helpers
  dir_packages_next_codemod_transforms --> dir_packages_next_codemod_lib
  dir_packages_next__storybook -.->|5| dir_packages_next_src
  dir_packages_next_src -->|22| dir_packages_next__storybook
```

## Feature: `components`

### Representative Paths

#### Path Group 1

```mermaid
flowchart LR
  dir_packages_next_src_api["packages/next/src/api<br/>1 file"]
  dir_packages_next_src_client["packages/next/src/client<br/>8 files"]
  dir_packages_next_src_client_components["packages/next/src/client/components<br/>79 files"]
  dir_packages_next_src_client_dev["packages/next/src/client/dev<br/>5 files"]
  dir_packages_next_src_client_lib["packages/next/src/client/lib<br/>1 file"]
  dir_packages_next_src_lib["packages/next/src/lib<br/>3 files"]
  dir_packages_next_src_lib_framework["packages/next/src/lib/framework<br/>1 file"]
  dir_packages_next_src_lib_metadata["packages/next/src/lib/metadata<br/>1 file"]
  dir_packages_next_src_next_devtools["packages/next/src/next-devtools<br/>2 files"]
  dir_packages_next_src_next_devtools_dev_overlay["packages/next/src/next-devtools/dev-overlay<br/>114 files"]
  dir_packages_next_src_next_devtools_shared["packages/next/src/next-devtools/shared<br/>2 files"]
  dir_packages_next_src_next_devtools_userspace["packages/next/src/next-devtools/userspace<br/>6 files"]
  dir_packages_next_src_pages["packages/next/src/pages<br/>3 files"]
  dir_packages_next_src_server["packages/next/src/server<br/>8 files"]
  dir_packages_next_src_server_after["packages/next/src/server/after<br/>1 file"]
  dir_packages_next_src_server_app_render["packages/next/src/server/app-render<br/>8 files"]
  dir_packages_next_src_server_base_http["packages/next/src/server/base-http<br/>1 file"]
  dir_packages_next_src_server_dev["packages/next/src/server/dev<br/>1 file"]
  dir_packages_next_src_server_lib["packages/next/src/server/lib<br/>1 file"]
  dir_packages_next_src_server_route_modules["packages/next/src/server/route-modules<br/>5 files"]
  dir_packages_next_src_server_use_cache["packages/next/src/server/use-cache<br/>1 file"]
  dir_packages_next_src_shared_lib["packages/next/src/shared/lib<br/>9 files"]
  dir_packages_next_src_api --> dir_packages_next_src_shared_lib
  dir_packages_next_src_client --> dir_packages_next_src_shared_lib
  dir_packages_next_src_client_components -->|6| dir_packages_next_src_client
  dir_packages_next_src_client_components ==>|2| dir_packages_next_src_client_dev
  dir_packages_next_src_client_components --> dir_packages_next_src_lib_framework
  dir_packages_next_src_client_components --> dir_packages_next_src_next_devtools_userspace
  dir_packages_next_src_client_components -->|2| dir_packages_next_src_server_app_render
  dir_packages_next_src_client_dev --> dir_packages_next_src_client
  dir_packages_next_src_client_dev --> dir_packages_next_src_client_components
  dir_packages_next_src_client_dev -.-> dir_packages_next_src_next_devtools
  dir_packages_next_src_client_dev -->|3| dir_packages_next_src_next_devtools_userspace
  dir_packages_next_src_client_dev -.-> dir_packages_next_src_shared_lib
  dir_packages_next_src_next_devtools ==>|3| dir_packages_next_src_next_devtools_dev_overlay
  dir_packages_next_src_next_devtools_dev_overlay --> dir_packages_next_src_next_devtools_shared
  dir_packages_next_src_next_devtools_dev_overlay -->|2| dir_packages_next_src_shared_lib
  dir_packages_next_src_next_devtools_userspace --> dir_packages_next_src_client_lib
  dir_packages_next_src_next_devtools_userspace --> dir_packages_next_src_next_devtools_shared
  dir_packages_next_src_pages --> dir_packages_next_src_lib
  dir_packages_next_src_server --> dir_packages_next_src_client_components
  dir_packages_next_src_server -->|2| dir_packages_next_src_lib
  dir_packages_next_src_server --> dir_packages_next_src_lib_metadata
  dir_packages_next_src_server -.->|3| dir_packages_next_src_server_route_modules
  dir_packages_next_src_server -->|2| dir_packages_next_src_shared_lib
  dir_packages_next_src_server_after -.-> dir_packages_next_src_server
  dir_packages_next_src_server_app_render -.->|12| dir_packages_next_src_client_components
  dir_packages_next_src_server_app_render -.-> dir_packages_next_src_server
  dir_packages_next_src_server_app_render -.-> dir_packages_next_src_server_after
  dir_packages_next_src_server_app_render -.-> dir_packages_next_src_server_base_http
  dir_packages_next_src_server_app_render -.-> dir_packages_next_src_server_use_cache
  dir_packages_next_src_server_base_http --> dir_packages_next_src_client_components
  dir_packages_next_src_server_dev -.-> dir_packages_next_src_next_devtools_dev_overlay
  dir_packages_next_src_server_lib --> dir_packages_next_src_server_dev
  dir_packages_next_src_server_route_modules -->|3| dir_packages_next_src_pages
  dir_packages_next_src_server_route_modules --> dir_packages_next_src_server_app_render
  dir_packages_next_src_server_route_modules -.-> dir_packages_next_src_server_lib
  dir_packages_next_src_server_use_cache --> dir_packages_next_src_client_components
  dir_packages_next_src_shared_lib -.->|3| dir_packages_next_src_client_components
  dir_packages_next_src_shared_lib --> dir_packages_next_src_server_app_render
  linkStyle 2,6,8,10,18,22,31,32,33 stroke:#f57c00,stroke-width:2px
  linkStyle 3,12 stroke:#d32f2f,stroke-width:3px
  linkStyle 9,11,21,23,24,25,26,27,28,30,34,36 stroke:#f57c00,stroke-width:2px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class dir_packages_next_src_client_components,dir_packages_next_src_client_dev,dir_packages_next_src_next_devtools,dir_packages_next_src_next_devtools_dev_overlay cycle
```
**Execution chain:** packages/next/src/api/app-dynamic.ts → packages/next/src/shared/lib/app-dynamic.tsx → packages/next/src/shared/lib/lazy-dynamic/loadable.tsx → packages/next/src/shared/lib/lazy-dynamic/preload-chunks.tsx → packages/next/src/server/app-render/work-async-storage.external.ts → packages/next/src/server/after/after-context.ts → packages/next/src/server/base-server.ts → packages/next/src/client/components/router-reducer/set-cache-busting-search-param.ts → packages/next/src/client/components/router-reducer/fetch-server-response.ts → packages/next/src/client/dev/hot-reloader/app/hot-reloader-app.tsx → packages/next/src/client/dev/hot-reloader/runtime-error-state.ts → packages/next/src/next-devtools/dev-overlay.browser.tsx → packages/next/src/next-devtools/dev-overlay-ux.ts → packages/next/src/next-devtools/dev-overlay/dev-overlay.tsx → packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/devtools-indicator.tsx → packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/next-logo.tsx → packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/hooks/use-measure-width.ts

#### Path Group 2

```mermaid
flowchart LR
  dir_packages_next_src["packages/next/src<br/>1 file"]
  dir_packages_next_src_api["packages/next/src/api<br/>1 file"]
  dir_packages_next_src_cli["packages/next/src/cli<br/>2 files"]
  dir_packages_next_src_client["packages/next/src/client<br/>121 files"]
  dir_packages_next_src_experimental["packages/next/src/experimental<br/>9 files"]
  dir_packages_next_src_export["packages/next/src/export<br/>2 files"]
  dir_packages_next_src_lib["packages/next/src/lib<br/>122 files"]
  dir_packages_next_src_next_devtools["packages/next/src/next-devtools<br/>159 files"]
  dir_packages_next_src_pages["packages/next/src/pages<br/>3 files"]
  dir_packages_next_src_server["packages/next/src/server<br/>456 files"]
  dir_packages_next_src_shared["packages/next/src/shared<br/>140 files"]
  dir_packages_next_src_telemetry["packages/next/src/telemetry<br/>11 files"]
  dir_packages_next_src_trace["packages/next/src/trace<br/>9 files"]
  dir_packages_next_src -.-> dir_packages_next_src_client
  dir_packages_next_src --> dir_packages_next_src_server
  dir_packages_next_src_api --> dir_packages_next_src_client
  dir_packages_next_src_cli -->|2| dir_packages_next_src_server
  dir_packages_next_src_client -.->|5| dir_packages_next_src_next_devtools
  dir_packages_next_src_client -->|7| dir_packages_next_src_server
  dir_packages_next_src_client -.->|8| dir_packages_next_src_shared
  dir_packages_next_src_lib -.-> dir_packages_next_src_cli
  dir_packages_next_src_lib --> dir_packages_next_src_server
  dir_packages_next_src_lib -->|3| dir_packages_next_src_shared
  dir_packages_next_src_lib -->|2| dir_packages_next_src_telemetry
  dir_packages_next_src_next_devtools ==>|4| dir_packages_next_src_client
  dir_packages_next_src_next_devtools -->|2| dir_packages_next_src_shared
  dir_packages_next_src_server -.-> dir_packages_next_src
  dir_packages_next_src_server -.-> dir_packages_next_src_cli
  dir_packages_next_src_server -.->|11| dir_packages_next_src_client
  dir_packages_next_src_server -.->|2| dir_packages_next_src_experimental
  dir_packages_next_src_server -.->|2| dir_packages_next_src_export
  dir_packages_next_src_server -.->|47| dir_packages_next_src_lib
  dir_packages_next_src_server -.->|13| dir_packages_next_src_next_devtools
  dir_packages_next_src_server -->|3| dir_packages_next_src_pages
  dir_packages_next_src_server -.->|95| dir_packages_next_src_shared
  dir_packages_next_src_server -->|3| dir_packages_next_src_telemetry
  dir_packages_next_src_server -->|3| dir_packages_next_src_trace
  dir_packages_next_src_shared -.->|13| dir_packages_next_src_client
  dir_packages_next_src_shared -.-> dir_packages_next_src_next_devtools
  dir_packages_next_src_shared --> dir_packages_next_src_server
  linkStyle 1,3,5,20,22 stroke:#f57c00,stroke-width:2px
  linkStyle 4,6,7,13,14,15,16,17,18,19,21,24,25 stroke:#f57c00,stroke-width:2px
  linkStyle 11 stroke:#d32f2f,stroke-width:3px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class dir_packages_next_src_client,dir_packages_next_src_next_devtools cycle
```
**Execution chain:** packages/next/src/api/navigation.react-server.ts → packages/next/src/client/components/navigation.react-server.ts → packages/next/src/client/components/redirect.ts → packages/next/src/client/components/server-async-storage.ts → packages/next/src/server/app-render/work-async-storage.external.ts → packages/next/src/server/after/after-context.ts → packages/next/src/server/base-server.ts → packages/next/src/client/components/router-reducer/set-cache-busting-search-param.ts → packages/next/src/client/components/router-reducer/fetch-server-response.ts → packages/next/src/client/dev/hot-reloader/app/hot-reloader-app.tsx → packages/next/src/client/dev/hot-reloader/runtime-error-state.ts → packages/next/src/next-devtools/dev-overlay.browser.tsx → packages/next/src/next-devtools/dev-overlay-ux.ts → packages/next/src/next-devtools/dev-overlay/dev-overlay.tsx → packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/devtools-indicator.tsx → packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/next-logo.tsx → packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/hooks/use-measure-width.ts

### Combined Flow (All `components` Paths)

```mermaid
flowchart LR
```

## Feature: `context`

### Representative Paths

#### Path Group 1

```mermaid
flowchart LR
  dir_packages_next_src["packages/next/src<br/>1 file"]
  dir_packages_next_src_api["packages/next/src/api<br/>1 file"]
  dir_packages_next_src_cli["packages/next/src/cli<br/>1 file"]
  dir_packages_next_src_client["packages/next/src/client<br/>30 files"]
  dir_packages_next_src_experimental["packages/next/src/experimental<br/>7 files"]
  dir_packages_next_src_lib["packages/next/src/lib<br/>48 files"]
  dir_packages_next_src_next_devtools["packages/next/src/next-devtools<br/>146 files"]
  dir_packages_next_src_pages["packages/next/src/pages<br/>3 files"]
  dir_packages_next_src_server["packages/next/src/server<br/>224 files"]
  dir_packages_next_src_shared["packages/next/src/shared<br/>86 files"]
  dir_packages_next_src_telemetry["packages/next/src/telemetry<br/>10 files"]
  dir_packages_next_src_trace["packages/next/src/trace<br/>3 files"]
  dir_packages_next_src --> dir_packages_next_src_server
  dir_packages_next_src_api --> dir_packages_next_src_shared
  dir_packages_next_src_cli -->|4| dir_packages_next_src_lib
  dir_packages_next_src_client -.->|4| dir_packages_next_src_next_devtools
  dir_packages_next_src_client -.->|2| dir_packages_next_src_shared
  dir_packages_next_src_lib -.-> dir_packages_next_src_cli
  dir_packages_next_src_lib -->|2| dir_packages_next_src_telemetry
  dir_packages_next_src_next_devtools --> dir_packages_next_src_client
  dir_packages_next_src_next_devtools -->|2| dir_packages_next_src_shared
  dir_packages_next_src_pages --> dir_packages_next_src_lib
  dir_packages_next_src_server -.-> dir_packages_next_src
  dir_packages_next_src_server -->|2| dir_packages_next_src_client
  dir_packages_next_src_server -.-> dir_packages_next_src_experimental
  dir_packages_next_src_server -->|28| dir_packages_next_src_lib
  dir_packages_next_src_server -.->|12| dir_packages_next_src_next_devtools
  dir_packages_next_src_server -->|3| dir_packages_next_src_pages
  dir_packages_next_src_server -.->|62| dir_packages_next_src_shared
  dir_packages_next_src_server -->|2| dir_packages_next_src_telemetry
  dir_packages_next_src_server -->|2| dir_packages_next_src_trace
  dir_packages_next_src_shared -.->|3| dir_packages_next_src_client
  dir_packages_next_src_shared -->|2| dir_packages_next_src_lib
  dir_packages_next_src_shared -->|2| dir_packages_next_src_server
  dir_packages_next_src_trace --> dir_packages_next_src_lib
  linkStyle 0,11,13,15,17 stroke:#f57c00,stroke-width:2px
  linkStyle 3,4,5,10,14,16,19 stroke:#f57c00,stroke-width:2px
```
**Execution chain:** packages/next/src/api/app-dynamic.ts → packages/next/src/shared/lib/app-dynamic.tsx → packages/next/src/shared/lib/lazy-dynamic/loadable.tsx → packages/next/src/shared/lib/lazy-dynamic/preload-chunks.tsx → packages/next/src/server/app-render/work-async-storage.external.ts → packages/next/src/server/after/after-context.ts → packages/next/src/server/base-server.ts → packages/next/src/client/components/router-reducer/set-cache-busting-search-param.ts → packages/next/src/client/components/router-reducer/fetch-server-response.ts → packages/next/src/client/dev/hot-reloader/app/hot-reloader-app.tsx → packages/next/src/client/dev/hot-reloader/runtime-error-state.ts → packages/next/src/next-devtools/dev-overlay.browser.tsx → packages/next/src/next-devtools/dev-overlay-ux.ts → packages/next/src/next-devtools/dev-overlay/dev-overlay.tsx → packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/devtools-indicator.tsx → packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/next-logo.tsx → packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/hooks/use-measure-width.ts

#### Path Group 2

```mermaid
flowchart LR
  dir_packages_next_src["packages/next/src<br/>1 file"]
  dir_packages_next_src_api["packages/next/src/api<br/>1 file"]
  dir_packages_next_src_cli["packages/next/src/cli<br/>1 file"]
  dir_packages_next_src_client["packages/next/src/client<br/>33 files"]
  dir_packages_next_src_experimental["packages/next/src/experimental<br/>7 files"]
  dir_packages_next_src_lib["packages/next/src/lib<br/>47 files"]
  dir_packages_next_src_next_devtools["packages/next/src/next-devtools<br/>146 files"]
  dir_packages_next_src_pages["packages/next/src/pages<br/>3 files"]
  dir_packages_next_src_server["packages/next/src/server<br/>210 files"]
  dir_packages_next_src_shared["packages/next/src/shared<br/>75 files"]
  dir_packages_next_src_telemetry["packages/next/src/telemetry<br/>10 files"]
  dir_packages_next_src_trace["packages/next/src/trace<br/>3 files"]
  dir_packages_next_src --> dir_packages_next_src_server
  dir_packages_next_src_api --> dir_packages_next_src_client
  dir_packages_next_src_cli -->|4| dir_packages_next_src_lib
  dir_packages_next_src_client -.->|4| dir_packages_next_src_next_devtools
  dir_packages_next_src_client --> dir_packages_next_src_server
  dir_packages_next_src_client -.->|2| dir_packages_next_src_shared
  dir_packages_next_src_lib -.-> dir_packages_next_src_cli
  dir_packages_next_src_lib -->|2| dir_packages_next_src_telemetry
  dir_packages_next_src_next_devtools --> dir_packages_next_src_client
  dir_packages_next_src_next_devtools -->|2| dir_packages_next_src_shared
  dir_packages_next_src_pages --> dir_packages_next_src_lib
  dir_packages_next_src_server -.-> dir_packages_next_src
  dir_packages_next_src_server --> dir_packages_next_src_client
  dir_packages_next_src_server -.-> dir_packages_next_src_experimental
  dir_packages_next_src_server -->|27| dir_packages_next_src_lib
  dir_packages_next_src_server -.->|12| dir_packages_next_src_next_devtools
  dir_packages_next_src_server -->|3| dir_packages_next_src_pages
  dir_packages_next_src_server -.->|56| dir_packages_next_src_shared
  dir_packages_next_src_server -->|2| dir_packages_next_src_telemetry
  dir_packages_next_src_server -->|2| dir_packages_next_src_trace
  dir_packages_next_src_shared -.->|2| dir_packages_next_src_client
  dir_packages_next_src_shared -->|2| dir_packages_next_src_lib
  dir_packages_next_src_shared --> dir_packages_next_src_server
  dir_packages_next_src_trace --> dir_packages_next_src_lib
  linkStyle 0,4,12,14,16,18 stroke:#f57c00,stroke-width:2px
  linkStyle 3,5,6,11,15,17,20 stroke:#f57c00,stroke-width:2px
```
**Execution chain:** packages/next/src/api/navigation.react-server.ts → packages/next/src/client/components/navigation.react-server.ts → packages/next/src/client/components/redirect.ts → packages/next/src/client/components/server-async-storage.ts → packages/next/src/server/app-render/work-async-storage.external.ts → packages/next/src/server/after/after-context.ts → packages/next/src/server/base-server.ts → packages/next/src/client/components/router-reducer/set-cache-busting-search-param.ts → packages/next/src/client/components/router-reducer/fetch-server-response.ts → packages/next/src/client/dev/hot-reloader/app/hot-reloader-app.tsx → packages/next/src/client/dev/hot-reloader/runtime-error-state.ts → packages/next/src/next-devtools/dev-overlay.browser.tsx → packages/next/src/next-devtools/dev-overlay-ux.ts → packages/next/src/next-devtools/dev-overlay/dev-overlay.tsx → packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/devtools-indicator.tsx → packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/next-logo.tsx → packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/hooks/use-measure-width.ts

### Combined Flow (All `context` Paths)

```mermaid
flowchart LR
  dir_examples_with_firebase_context["examples/with-firebase/context<br/>1 file"]
  dir_examples_with_firebase_firebase["examples/with-firebase/firebase<br/>1 file"]
  dir_examples_with_firebase_pages["examples/with-firebase/pages<br/>2 files"]
  dir_examples_with_graphql_hooks_src_client_components["examples/with-graphql-hooks/src/client-components<br/>2 files"]
  dir_packages_eslint_config_next_src["packages/eslint-config-next/src<br/>3 files"]
  dir_packages_next__storybook["packages/next/.storybook<br/>1 file"]
  dir_packages_next__storybook_decorators["packages/next/.storybook/decorators<br/>2 files"]
  dir_packages_next__storybook_fixtures["packages/next/.storybook/fixtures<br/>1 file"]
  dir_packages_next_src["packages/next/src<br/>1 file"]
  dir_packages_next_src_api["packages/next/src/api<br/>20 files"]
  dir_packages_next_src_bin["packages/next/src/bin<br/>1 file"]
  dir_packages_next_src_cli["packages/next/src/cli<br/>5 files"]
  dir_packages_next_src_client["packages/next/src/client<br/>154 files"]
  dir_packages_next_src_diagnostics["packages/next/src/diagnostics<br/>1 file"]
  dir_packages_next_src_experimental["packages/next/src/experimental<br/>11 files"]
  dir_packages_next_src_export["packages/next/src/export<br/>9 files"]
  dir_packages_next_src_lib["packages/next/src/lib<br/>125 files"]
  dir_packages_next_src_next_devtools["packages/next/src/next-devtools<br/>183 files"]
  dir_packages_next_src_pages["packages/next/src/pages<br/>3 files"]
  dir_packages_next_src_server["packages/next/src/server<br/>494 files"]
  dir_packages_next_src_shared["packages/next/src/shared<br/>146 files"]
  dir_packages_next_src_telemetry["packages/next/src/telemetry<br/>12 files"]
  dir_packages_next_src_trace["packages/next/src/trace<br/>9 files"]
  dir_examples_with_firebase_context --> dir_examples_with_firebase_firebase
  dir_examples_with_firebase_pages -->|2| dir_examples_with_firebase_context
  dir_packages_next__storybook --> dir_packages_next__storybook_decorators
  dir_packages_next__storybook_decorators -.->|6| dir_packages_next_src_next_devtools
  dir_packages_next__storybook_fixtures -.-> dir_packages_next_src_next_devtools
  dir_packages_next_src -.-> dir_packages_next_src_client
  dir_packages_next_src -.->|4| dir_packages_next_src_server
  dir_packages_next_src -.-> dir_packages_next_src_shared
  dir_packages_next_src_api -.->|12| dir_packages_next_src_client
  dir_packages_next_src_api -->|3| dir_packages_next_src_pages
  dir_packages_next_src_api -->|3| dir_packages_next_src_shared
  dir_packages_next_src_bin -.->|3| dir_packages_next_src_cli
  dir_packages_next_src_cli -.->|5| dir_packages_next_src_server
  dir_packages_next_src_client -->|5| dir_packages_next_src_lib
  dir_packages_next_src_client -.->|7| dir_packages_next_src_next_devtools
  dir_packages_next_src_client -.-> dir_packages_next_src_pages
  dir_packages_next_src_client -->|11| dir_packages_next_src_server
  dir_packages_next_src_client -.->|75| dir_packages_next_src_shared
  dir_packages_next_src_diagnostics -.-> dir_packages_next_src_export
  dir_packages_next_src_export --> dir_packages_next_src_client
  dir_packages_next_src_export --> dir_packages_next_src_shared
  dir_packages_next_src_lib -.->|2| dir_packages_next_src
  dir_packages_next_src_lib -.-> dir_packages_next_src_cli
  dir_packages_next_src_lib -->|5| dir_packages_next_src_shared
  dir_packages_next_src_lib -->|2| dir_packages_next_src_telemetry
  dir_packages_next_src_next_devtools -->|21| dir_packages_next__storybook_decorators
  dir_packages_next_src_next_devtools --> dir_packages_next__storybook_fixtures
  dir_packages_next_src_next_devtools ==>|7| dir_packages_next_src_client
  dir_packages_next_src_next_devtools -.->|6| dir_packages_next_src_server
  dir_packages_next_src_next_devtools -.->|16| dir_packages_next_src_shared
  dir_packages_next_src_pages -.->|2| dir_packages_next_src_client
  dir_packages_next_src_pages -->|2| dir_packages_next_src_server
  dir_packages_next_src_pages -.->|5| dir_packages_next_src_shared
  dir_packages_next_src_server -.->|3| dir_packages_next_src
  dir_packages_next_src_server -.-> dir_packages_next_src_cli
  dir_packages_next_src_server -.->|29| dir_packages_next_src_client
  dir_packages_next_src_server -.->|3| dir_packages_next_src_experimental
  dir_packages_next_src_server -.->|2| dir_packages_next_src_export
  dir_packages_next_src_server -.->|77| dir_packages_next_src_lib
  dir_packages_next_src_server -.->|16| dir_packages_next_src_next_devtools
  dir_packages_next_src_server -->|3| dir_packages_next_src_pages
  dir_packages_next_src_server -.->|165| dir_packages_next_src_shared
  dir_packages_next_src_server -->|3| dir_packages_next_src_telemetry
  dir_packages_next_src_server -->|3| dir_packages_next_src_trace
  dir_packages_next_src_shared -.->|2| dir_packages_next_src
  dir_packages_next_src_shared -.->|15| dir_packages_next_src_client
  dir_packages_next_src_shared -.->|8| dir_packages_next_src_lib
  dir_packages_next_src_shared -.-> dir_packages_next_src_next_devtools
  dir_packages_next_src_shared -.->|13| dir_packages_next_src_server
  dir_packages_next_src_telemetry --> dir_packages_next_src_trace
  linkStyle 6,7,12,14,17,21,22,28,29,30,32,33,34,35,36,37,38,39,41,44,45,46,47,48 stroke:#f57c00,stroke-width:2px
  linkStyle 13,16,23,31,40,42 stroke:#f57c00,stroke-width:2px
  linkStyle 27 stroke:#d32f2f,stroke-width:3px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class dir_packages_next_src_client,dir_packages_next_src_next_devtools cycle
```

## Feature: `errors`

### Representative Paths

#### Path Group 1

```mermaid
flowchart LR
  dir_packages_next_src_api["packages/next/src/api<br/>1 file"]
  dir_packages_next_src_cli["packages/next/src/cli<br/>1 file"]
  dir_packages_next_src_client_components["packages/next/src/client/components<br/>2 files"]
  dir_packages_next_src_client_components_errors["packages/next/src/client/components/errors<br/>2 files"]
  dir_packages_next_src_client_components_router_reducer["packages/next/src/client/components/router-reducer<br/>2 files"]
  dir_packages_next_src_client_dev_hot_reloader["packages/next/src/client/dev/hot-reloader<br/>2 files"]
  dir_packages_next_src_client_lib["packages/next/src/client/lib<br/>1 file"]
  dir_packages_next_src_lib["packages/next/src/lib<br/>1 file"]
  dir_packages_next_src_lib_typescript["packages/next/src/lib/typescript<br/>2 files"]
  dir_packages_next_src_next_devtools["packages/next/src/next-devtools<br/>2 files"]
  dir_packages_next_src_next_devtools_dev_overlay["packages/next/src/next-devtools/dev-overlay<br/>2 files"]
  dir_packages_next_src_next_devtools_dev_overlay_components["packages/next/src/next-devtools/dev-overlay/components<br/>52 files"]
  dir_packages_next_src_next_devtools_dev_overlay_container["packages/next/src/next-devtools/dev-overlay/container<br/>7 files"]
  dir_packages_next_src_next_devtools_dev_overlay_hooks["packages/next/src/next-devtools/dev-overlay/hooks<br/>3 files"]
  dir_packages_next_src_next_devtools_dev_overlay_icons["packages/next/src/next-devtools/dev-overlay/icons<br/>10 files"]
  dir_packages_next_src_next_devtools_dev_overlay_menu["packages/next/src/next-devtools/dev-overlay/menu<br/>1 file"]
  dir_packages_next_src_next_devtools_dev_overlay_styles["packages/next/src/next-devtools/dev-overlay/styles<br/>1 file"]
  dir_packages_next_src_next_devtools_dev_overlay_utils["packages/next/src/next-devtools/dev-overlay/utils<br/>6 files"]
  dir_packages_next_src_next_devtools_shared["packages/next/src/next-devtools/shared<br/>3 files"]
  dir_packages_next_src_next_devtools_userspace_app["packages/next/src/next-devtools/userspace/app<br/>4 files"]
  dir_packages_next_src_next_devtools_userspace_pages["packages/next/src/next-devtools/userspace/pages<br/>1 file"]
  dir_packages_next_src_server["packages/next/src/server<br/>5 files"]
  dir_packages_next_src_server_after["packages/next/src/server/after<br/>1 file"]
  dir_packages_next_src_server_app_render["packages/next/src/server/app-render<br/>3 files"]
  dir_packages_next_src_server_dev["packages/next/src/server/dev<br/>3 files"]
  dir_packages_next_src_server_lib_router_utils["packages/next/src/server/lib/router-utils<br/>1 file"]
  dir_packages_next_src_server_mcp_tools["packages/next/src/server/mcp/tools<br/>3 files"]
  dir_packages_next_src_server_route_modules["packages/next/src/server/route-modules<br/>1 file"]
  dir_packages_next_src_server_route_modules_app_page["packages/next/src/server/route-modules/app-page<br/>1 file"]
  dir_packages_next_src_server_stream_utils["packages/next/src/server/stream-utils<br/>1 file"]
  dir_packages_next_src_server_use_cache["packages/next/src/server/use-cache<br/>2 files"]
  dir_packages_next_src_shared_lib["packages/next/src/shared/lib<br/>1 file"]
  dir_packages_next_src_shared_lib_errors["packages/next/src/shared/lib/errors<br/>7 files"]
  dir_packages_next_src_shared_lib_lazy_dynamic["packages/next/src/shared/lib/lazy-dynamic<br/>2 files"]
  dir_packages_next_src_api --> dir_packages_next_src_shared_lib
  dir_packages_next_src_cli --> dir_packages_next_src_lib
  dir_packages_next_src_cli --> dir_packages_next_src_server
  dir_packages_next_src_client_components --> dir_packages_next_src_client_components_errors
  dir_packages_next_src_client_components_errors --> dir_packages_next_src_client_components
  dir_packages_next_src_client_components_router_reducer ==> dir_packages_next_src_client_dev_hot_reloader
  dir_packages_next_src_client_dev_hot_reloader -.-> dir_packages_next_src_next_devtools
  dir_packages_next_src_client_dev_hot_reloader -->|2| dir_packages_next_src_next_devtools_userspace_app
  dir_packages_next_src_lib --> dir_packages_next_src_lib_typescript
  dir_packages_next_src_lib_typescript --> dir_packages_next_src_shared_lib_errors
  dir_packages_next_src_next_devtools ==> dir_packages_next_src_next_devtools_dev_overlay
  dir_packages_next_src_next_devtools_dev_overlay ==> dir_packages_next_src_next_devtools_dev_overlay_components
  dir_packages_next_src_next_devtools_dev_overlay --> dir_packages_next_src_next_devtools_dev_overlay_container
  dir_packages_next_src_next_devtools_dev_overlay ==> dir_packages_next_src_next_devtools_dev_overlay_menu
  dir_packages_next_src_next_devtools_dev_overlay ==> dir_packages_next_src_next_devtools_dev_overlay_styles
  dir_packages_next_src_next_devtools_dev_overlay_components --> dir_packages_next_src_next_devtools_dev_overlay_container
  dir_packages_next_src_next_devtools_dev_overlay_components -->|2| dir_packages_next_src_next_devtools_dev_overlay_hooks
  dir_packages_next_src_next_devtools_dev_overlay_components -->|10| dir_packages_next_src_next_devtools_dev_overlay_icons
  dir_packages_next_src_next_devtools_dev_overlay_components -->|4| dir_packages_next_src_next_devtools_dev_overlay_utils
  dir_packages_next_src_next_devtools_dev_overlay_components --> dir_packages_next_src_next_devtools_shared
  dir_packages_next_src_next_devtools_dev_overlay_container -.->|13| dir_packages_next_src_next_devtools_dev_overlay_components
  dir_packages_next_src_next_devtools_dev_overlay_container ==> dir_packages_next_src_next_devtools_dev_overlay_hooks
  dir_packages_next_src_next_devtools_dev_overlay_container -->|2| dir_packages_next_src_next_devtools_dev_overlay_utils
  dir_packages_next_src_next_devtools_dev_overlay_container -.-> dir_packages_next_src_next_devtools_shared
  dir_packages_next_src_next_devtools_dev_overlay_menu ==>|5| dir_packages_next_src_next_devtools_dev_overlay_components
  dir_packages_next_src_next_devtools_dev_overlay_styles --> dir_packages_next_src_next_devtools_dev_overlay_components
  dir_packages_next_src_next_devtools_userspace_app --> dir_packages_next_src_client_lib
  dir_packages_next_src_next_devtools_userspace_app --> dir_packages_next_src_next_devtools_shared
  dir_packages_next_src_next_devtools_userspace_pages --> dir_packages_next_src_next_devtools_userspace_app
  dir_packages_next_src_server -.-> dir_packages_next_src_cli
  dir_packages_next_src_server --> dir_packages_next_src_client_components_router_reducer
  dir_packages_next_src_server -.-> dir_packages_next_src_next_devtools_userspace_pages
  dir_packages_next_src_server -.-> dir_packages_next_src_server_route_modules
  dir_packages_next_src_server -.-> dir_packages_next_src_server_route_modules_app_page
  dir_packages_next_src_server -->|2| dir_packages_next_src_shared_lib_errors
  dir_packages_next_src_server_after -.-> dir_packages_next_src_server
  dir_packages_next_src_server_app_render --> dir_packages_next_src_client_components
  dir_packages_next_src_server_app_render -.->|2| dir_packages_next_src_server
  dir_packages_next_src_server_app_render -.-> dir_packages_next_src_server_after
  dir_packages_next_src_server_app_render --> dir_packages_next_src_server_stream_utils
  dir_packages_next_src_server_app_render -.-> dir_packages_next_src_server_use_cache
  dir_packages_next_src_server_dev -.-> dir_packages_next_src_next_devtools_dev_overlay
  dir_packages_next_src_server_dev -->|2| dir_packages_next_src_server_mcp_tools
  dir_packages_next_src_server_lib_router_utils ==>|2| dir_packages_next_src_server_dev
  dir_packages_next_src_server_lib_router_utils -->|3| dir_packages_next_src_shared_lib_errors
  dir_packages_next_src_server_mcp_tools -.-> dir_packages_next_src_next_devtools_dev_overlay_container
  dir_packages_next_src_server_route_modules -.-> dir_packages_next_src_server_lib_router_utils
  dir_packages_next_src_server_route_modules_app_page --> dir_packages_next_src_server_app_render
  dir_packages_next_src_server_stream_utils --> dir_packages_next_src_shared_lib_errors
  dir_packages_next_src_server_use_cache --> dir_packages_next_src_server_app_render
  dir_packages_next_src_shared_lib --> dir_packages_next_src_shared_lib_lazy_dynamic
  dir_packages_next_src_shared_lib_lazy_dynamic --> dir_packages_next_src_server_app_render
  linkStyle 2,3,4,7,12,15,22,30,36,39,42,47,49 stroke:#f57c00,stroke-width:2px
  linkStyle 5,10,11,13,14,21,24,43 stroke:#d32f2f,stroke-width:3px
  linkStyle 6,20,29,31,32,33,35,37,38,40,41,45,46 stroke:#f57c00,stroke-width:2px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class dir_packages_next_src_client_components_router_reducer,dir_packages_next_src_client_dev_hot_reloader,dir_packages_next_src_next_devtools,dir_packages_next_src_next_devtools_dev_overlay,dir_packages_next_src_next_devtools_dev_overlay_components,dir_packages_next_src_next_devtools_dev_overlay_container,dir_packages_next_src_next_devtools_dev_overlay_hooks,dir_packages_next_src_next_devtools_dev_overlay_menu,dir_packages_next_src_next_devtools_dev_overlay_styles,dir_packages_next_src_server_dev,dir_packages_next_src_server_lib_router_utils cycle
```
**Execution chain:** packages/next/src/api/app-dynamic.ts → packages/next/src/shared/lib/app-dynamic.tsx → packages/next/src/shared/lib/lazy-dynamic/loadable.tsx → packages/next/src/shared/lib/lazy-dynamic/preload-chunks.tsx → packages/next/src/server/app-render/work-async-storage.external.ts → packages/next/src/server/after/after-context.ts → packages/next/src/server/base-server.ts → packages/next/src/client/components/router-reducer/set-cache-busting-search-param.ts → packages/next/src/client/components/router-reducer/fetch-server-response.ts → packages/next/src/client/dev/hot-reloader/app/hot-reloader-app.tsx → packages/next/src/client/dev/hot-reloader/runtime-error-state.ts → packages/next/src/next-devtools/dev-overlay.browser.tsx → packages/next/src/next-devtools/dev-overlay-ux.ts → packages/next/src/next-devtools/dev-overlay/dev-overlay.tsx → packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/devtools-indicator.tsx → packages/next/src/next-devtools/dev-overlay/components/errors/dev-tools-indicator/draggable.tsx → packages/next/src/next-devtools/dev-overlay/components/errors/dev-tools-indicator/drag-context.tsx

#### Path Group 2

```mermaid
flowchart LR
  dir_packages_next_src_api["packages/next/src/api<br/>1 file"]
  dir_packages_next_src_cli["packages/next/src/cli<br/>1 file"]
  dir_packages_next_src_client_components["packages/next/src/client/components<br/>5 files"]
  dir_packages_next_src_client_components_errors["packages/next/src/client/components/errors<br/>2 files"]
  dir_packages_next_src_client_components_router_reducer["packages/next/src/client/components/router-reducer<br/>2 files"]
  dir_packages_next_src_client_dev_hot_reloader["packages/next/src/client/dev/hot-reloader<br/>2 files"]
  dir_packages_next_src_client_lib["packages/next/src/client/lib<br/>1 file"]
  dir_packages_next_src_lib["packages/next/src/lib<br/>1 file"]
  dir_packages_next_src_lib_typescript["packages/next/src/lib/typescript<br/>2 files"]
  dir_packages_next_src_next_devtools["packages/next/src/next-devtools<br/>2 files"]
  dir_packages_next_src_next_devtools_dev_overlay["packages/next/src/next-devtools/dev-overlay<br/>2 files"]
  dir_packages_next_src_next_devtools_dev_overlay_components["packages/next/src/next-devtools/dev-overlay/components<br/>52 files"]
  dir_packages_next_src_next_devtools_dev_overlay_container["packages/next/src/next-devtools/dev-overlay/container<br/>7 files"]
  dir_packages_next_src_next_devtools_dev_overlay_hooks["packages/next/src/next-devtools/dev-overlay/hooks<br/>3 files"]
  dir_packages_next_src_next_devtools_dev_overlay_icons["packages/next/src/next-devtools/dev-overlay/icons<br/>10 files"]
  dir_packages_next_src_next_devtools_dev_overlay_menu["packages/next/src/next-devtools/dev-overlay/menu<br/>1 file"]
  dir_packages_next_src_next_devtools_dev_overlay_styles["packages/next/src/next-devtools/dev-overlay/styles<br/>1 file"]
  dir_packages_next_src_next_devtools_dev_overlay_utils["packages/next/src/next-devtools/dev-overlay/utils<br/>6 files"]
  dir_packages_next_src_next_devtools_shared["packages/next/src/next-devtools/shared<br/>3 files"]
  dir_packages_next_src_next_devtools_userspace_app["packages/next/src/next-devtools/userspace/app<br/>4 files"]
  dir_packages_next_src_next_devtools_userspace_pages["packages/next/src/next-devtools/userspace/pages<br/>1 file"]
  dir_packages_next_src_server["packages/next/src/server<br/>5 files"]
  dir_packages_next_src_server_after["packages/next/src/server/after<br/>1 file"]
  dir_packages_next_src_server_app_render["packages/next/src/server/app-render<br/>3 files"]
  dir_packages_next_src_server_dev["packages/next/src/server/dev<br/>3 files"]
  dir_packages_next_src_server_lib_router_utils["packages/next/src/server/lib/router-utils<br/>1 file"]
  dir_packages_next_src_server_mcp_tools["packages/next/src/server/mcp/tools<br/>3 files"]
  dir_packages_next_src_server_route_modules["packages/next/src/server/route-modules<br/>1 file"]
  dir_packages_next_src_server_route_modules_app_page["packages/next/src/server/route-modules/app-page<br/>1 file"]
  dir_packages_next_src_server_stream_utils["packages/next/src/server/stream-utils<br/>1 file"]
  dir_packages_next_src_server_use_cache["packages/next/src/server/use-cache<br/>2 files"]
  dir_packages_next_src_shared_lib_errors["packages/next/src/shared/lib/errors<br/>7 files"]
  dir_packages_next_src_api --> dir_packages_next_src_client_components
  dir_packages_next_src_cli --> dir_packages_next_src_lib
  dir_packages_next_src_cli --> dir_packages_next_src_server
  dir_packages_next_src_client_components --> dir_packages_next_src_client_components_errors
  dir_packages_next_src_client_components --> dir_packages_next_src_server_app_render
  dir_packages_next_src_client_components_errors --> dir_packages_next_src_client_components
  dir_packages_next_src_client_components_router_reducer ==> dir_packages_next_src_client_dev_hot_reloader
  dir_packages_next_src_client_dev_hot_reloader -.-> dir_packages_next_src_next_devtools
  dir_packages_next_src_client_dev_hot_reloader -->|2| dir_packages_next_src_next_devtools_userspace_app
  dir_packages_next_src_lib --> dir_packages_next_src_lib_typescript
  dir_packages_next_src_lib_typescript --> dir_packages_next_src_shared_lib_errors
  dir_packages_next_src_next_devtools ==> dir_packages_next_src_next_devtools_dev_overlay
  dir_packages_next_src_next_devtools_dev_overlay ==> dir_packages_next_src_next_devtools_dev_overlay_components
  dir_packages_next_src_next_devtools_dev_overlay --> dir_packages_next_src_next_devtools_dev_overlay_container
  dir_packages_next_src_next_devtools_dev_overlay ==> dir_packages_next_src_next_devtools_dev_overlay_menu
  dir_packages_next_src_next_devtools_dev_overlay ==> dir_packages_next_src_next_devtools_dev_overlay_styles
  dir_packages_next_src_next_devtools_dev_overlay_components --> dir_packages_next_src_next_devtools_dev_overlay_container
  dir_packages_next_src_next_devtools_dev_overlay_components -->|2| dir_packages_next_src_next_devtools_dev_overlay_hooks
  dir_packages_next_src_next_devtools_dev_overlay_components -->|10| dir_packages_next_src_next_devtools_dev_overlay_icons
  dir_packages_next_src_next_devtools_dev_overlay_components -->|4| dir_packages_next_src_next_devtools_dev_overlay_utils
  dir_packages_next_src_next_devtools_dev_overlay_components --> dir_packages_next_src_next_devtools_shared
  dir_packages_next_src_next_devtools_dev_overlay_container -.->|13| dir_packages_next_src_next_devtools_dev_overlay_components
  dir_packages_next_src_next_devtools_dev_overlay_container ==> dir_packages_next_src_next_devtools_dev_overlay_hooks
  dir_packages_next_src_next_devtools_dev_overlay_container -->|2| dir_packages_next_src_next_devtools_dev_overlay_utils
  dir_packages_next_src_next_devtools_dev_overlay_container -.-> dir_packages_next_src_next_devtools_shared
  dir_packages_next_src_next_devtools_dev_overlay_menu ==>|5| dir_packages_next_src_next_devtools_dev_overlay_components
  dir_packages_next_src_next_devtools_dev_overlay_styles --> dir_packages_next_src_next_devtools_dev_overlay_components
  dir_packages_next_src_next_devtools_userspace_app --> dir_packages_next_src_client_lib
  dir_packages_next_src_next_devtools_userspace_app --> dir_packages_next_src_next_devtools_shared
  dir_packages_next_src_next_devtools_userspace_pages --> dir_packages_next_src_next_devtools_userspace_app
  dir_packages_next_src_server -.-> dir_packages_next_src_cli
  dir_packages_next_src_server --> dir_packages_next_src_client_components_router_reducer
  dir_packages_next_src_server -.-> dir_packages_next_src_next_devtools_userspace_pages
  dir_packages_next_src_server -.-> dir_packages_next_src_server_route_modules
  dir_packages_next_src_server -.-> dir_packages_next_src_server_route_modules_app_page
  dir_packages_next_src_server -->|2| dir_packages_next_src_shared_lib_errors
  dir_packages_next_src_server_after -.-> dir_packages_next_src_server
  dir_packages_next_src_server_app_render --> dir_packages_next_src_client_components
  dir_packages_next_src_server_app_render -.->|2| dir_packages_next_src_server
  dir_packages_next_src_server_app_render -.-> dir_packages_next_src_server_after
  dir_packages_next_src_server_app_render --> dir_packages_next_src_server_stream_utils
  dir_packages_next_src_server_app_render -.-> dir_packages_next_src_server_use_cache
  dir_packages_next_src_server_dev -.-> dir_packages_next_src_next_devtools_dev_overlay
  dir_packages_next_src_server_dev -->|2| dir_packages_next_src_server_mcp_tools
  dir_packages_next_src_server_lib_router_utils ==>|2| dir_packages_next_src_server_dev
  dir_packages_next_src_server_lib_router_utils -->|3| dir_packages_next_src_shared_lib_errors
  dir_packages_next_src_server_mcp_tools -.-> dir_packages_next_src_next_devtools_dev_overlay_container
  dir_packages_next_src_server_route_modules -.-> dir_packages_next_src_server_lib_router_utils
  dir_packages_next_src_server_route_modules_app_page --> dir_packages_next_src_server_app_render
  dir_packages_next_src_server_stream_utils --> dir_packages_next_src_shared_lib_errors
  dir_packages_next_src_server_use_cache --> dir_packages_next_src_server_app_render
  linkStyle 2,3,4,5,8,13,16,23,31,37,40,43,48,50 stroke:#f57c00,stroke-width:2px
  linkStyle 6,11,12,14,15,22,25,44 stroke:#d32f2f,stroke-width:3px
  linkStyle 7,21,30,32,33,34,36,38,39,41,42,46,47 stroke:#f57c00,stroke-width:2px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class dir_packages_next_src_client_components_router_reducer,dir_packages_next_src_client_dev_hot_reloader,dir_packages_next_src_next_devtools,dir_packages_next_src_next_devtools_dev_overlay,dir_packages_next_src_next_devtools_dev_overlay_components,dir_packages_next_src_next_devtools_dev_overlay_container,dir_packages_next_src_next_devtools_dev_overlay_hooks,dir_packages_next_src_next_devtools_dev_overlay_menu,dir_packages_next_src_next_devtools_dev_overlay_styles,dir_packages_next_src_server_dev,dir_packages_next_src_server_lib_router_utils cycle
```
**Execution chain:** packages/next/src/api/navigation.react-server.ts → packages/next/src/client/components/navigation.react-server.ts → packages/next/src/client/components/redirect.ts → packages/next/src/client/components/server-async-storage.ts → packages/next/src/server/app-render/work-async-storage.external.ts → packages/next/src/server/after/after-context.ts → packages/next/src/server/base-server.ts → packages/next/src/client/components/router-reducer/set-cache-busting-search-param.ts → packages/next/src/client/components/router-reducer/fetch-server-response.ts → packages/next/src/client/dev/hot-reloader/app/hot-reloader-app.tsx → packages/next/src/client/dev/hot-reloader/runtime-error-state.ts → packages/next/src/next-devtools/dev-overlay.browser.tsx → packages/next/src/next-devtools/dev-overlay-ux.ts → packages/next/src/next-devtools/dev-overlay/dev-overlay.tsx → packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/devtools-indicator.tsx → packages/next/src/next-devtools/dev-overlay/components/errors/dev-tools-indicator/draggable.tsx → packages/next/src/next-devtools/dev-overlay/components/errors/dev-tools-indicator/drag-context.tsx

### Combined Flow (All `errors` Paths)

```mermaid
flowchart LR
  dir_apps_bundle_analyzer_lib["apps/bundle-analyzer/lib<br/>5 files"]
  dir_packages_next__storybook["packages/next/.storybook<br/>1 file"]
  dir_packages_next__storybook_decorators["packages/next/.storybook/decorators<br/>2 files"]
  dir_packages_next__storybook_fixtures["packages/next/.storybook/fixtures<br/>1 file"]
  dir_packages_next_src["packages/next/src<br/>1 file"]
  dir_packages_next_src_api["packages/next/src/api<br/>17 files"]
  dir_packages_next_src_bin["packages/next/src/bin<br/>1 file"]
  dir_packages_next_src_cli["packages/next/src/cli<br/>6 files"]
  dir_packages_next_src_client["packages/next/src/client<br/>153 files"]
  dir_packages_next_src_diagnostics["packages/next/src/diagnostics<br/>1 file"]
  dir_packages_next_src_experimental["packages/next/src/experimental<br/>11 files"]
  dir_packages_next_src_export["packages/next/src/export<br/>7 files"]
  dir_packages_next_src_lib["packages/next/src/lib<br/>125 files"]
  dir_packages_next_src_next_devtools["packages/next/src/next-devtools<br/>187 files"]
  dir_packages_next_src_pages["packages/next/src/pages<br/>3 files"]
  dir_packages_next_src_server["packages/next/src/server<br/>478 files"]
  dir_packages_next_src_shared["packages/next/src/shared<br/>147 files"]
  dir_packages_next_src_telemetry["packages/next/src/telemetry<br/>12 files"]
  dir_packages_next_src_trace["packages/next/src/trace<br/>9 files"]
  dir_packages_next__storybook --> dir_packages_next__storybook_decorators
  dir_packages_next__storybook_decorators -.->|6| dir_packages_next_src_next_devtools
  dir_packages_next__storybook_fixtures -.->|3| dir_packages_next_src_next_devtools
  dir_packages_next_src -.-> dir_packages_next_src_client
  dir_packages_next_src -.->|4| dir_packages_next_src_server
  dir_packages_next_src -.-> dir_packages_next_src_shared
  dir_packages_next_src_api -.->|11| dir_packages_next_src_client
  dir_packages_next_src_api -->|3| dir_packages_next_src_pages
  dir_packages_next_src_bin -.->|4| dir_packages_next_src_cli
  dir_packages_next_src_cli -.->|6| dir_packages_next_src_server
  dir_packages_next_src_client -->|5| dir_packages_next_src_lib
  dir_packages_next_src_client -.->|13| dir_packages_next_src_next_devtools
  dir_packages_next_src_client -->|12| dir_packages_next_src_server
  dir_packages_next_src_client -.->|34| dir_packages_next_src_shared
  dir_packages_next_src_diagnostics -.-> dir_packages_next_src_export
  dir_packages_next_src_lib -.->|2| dir_packages_next_src
  dir_packages_next_src_lib -.-> dir_packages_next_src_cli
  dir_packages_next_src_lib -.->|2| dir_packages_next_src_server
  dir_packages_next_src_lib -->|3| dir_packages_next_src_shared
  dir_packages_next_src_lib --> dir_packages_next_src_telemetry
  dir_packages_next_src_next_devtools -->|23| dir_packages_next__storybook_decorators
  dir_packages_next_src_next_devtools -->|2| dir_packages_next__storybook_fixtures
  dir_packages_next_src_next_devtools ==>|6| dir_packages_next_src_client
  dir_packages_next_src_next_devtools -.->|11| dir_packages_next_src_server
  dir_packages_next_src_next_devtools -.->|17| dir_packages_next_src_shared
  dir_packages_next_src_pages -.-> dir_packages_next_src_client
  dir_packages_next_src_pages -->|2| dir_packages_next_src_server
  dir_packages_next_src_pages -.->|4| dir_packages_next_src_shared
  dir_packages_next_src_server -.-> dir_packages_next_src
  dir_packages_next_src_server -.-> dir_packages_next_src_cli
  dir_packages_next_src_server -.->|15| dir_packages_next_src_client
  dir_packages_next_src_server -.->|2| dir_packages_next_src_experimental
  dir_packages_next_src_server -.->|2| dir_packages_next_src_export
  dir_packages_next_src_server -.->|54| dir_packages_next_src_lib
  dir_packages_next_src_server -.->|12| dir_packages_next_src_next_devtools
  dir_packages_next_src_server -->|3| dir_packages_next_src_pages
  dir_packages_next_src_server -.->|84| dir_packages_next_src_shared
  dir_packages_next_src_server -->|2| dir_packages_next_src_telemetry
  dir_packages_next_src_server -->|2| dir_packages_next_src_trace
  dir_packages_next_src_shared -.->|2| dir_packages_next_src
  dir_packages_next_src_shared -.->|11| dir_packages_next_src_client
  dir_packages_next_src_shared -->|4| dir_packages_next_src_lib
  dir_packages_next_src_shared -.->|11| dir_packages_next_src_server
  dir_packages_next_src_telemetry --> dir_packages_next_src_trace
  linkStyle 4,5,9,11,13,15,16,17,23,24,25,27,28,29,30,31,32,33,34,36,39,40,42 stroke:#f57c00,stroke-width:2px
  linkStyle 10,12,18,26,35,37,41 stroke:#f57c00,stroke-width:2px
  linkStyle 22 stroke:#d32f2f,stroke-width:3px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class dir_packages_next_src_client,dir_packages_next_src_next_devtools cycle
```

## Feature: `helper`

### Representative Paths

#### Path Group 1

```mermaid
flowchart LR
  dir_packages_next_src["packages/next/src<br/>1 file"]
  dir_packages_next_src_cli["packages/next/src/cli<br/>2 files"]
  dir_packages_next_src_client["packages/next/src/client<br/>121 files"]
  dir_packages_next_src_experimental["packages/next/src/experimental<br/>9 files"]
  dir_packages_next_src_export["packages/next/src/export<br/>2 files"]
  dir_packages_next_src_lib["packages/next/src/lib<br/>122 files"]
  dir_packages_next_src_next_devtools["packages/next/src/next-devtools<br/>159 files"]
  dir_packages_next_src_pages["packages/next/src/pages<br/>3 files"]
  dir_packages_next_src_server["packages/next/src/server<br/>453 files"]
  dir_packages_next_src_shared["packages/next/src/shared<br/>140 files"]
  dir_packages_next_src_telemetry["packages/next/src/telemetry<br/>11 files"]
  dir_packages_next_src_trace["packages/next/src/trace<br/>9 files"]
  dir_packages_next_src -.-> dir_packages_next_src_client
  dir_packages_next_src --> dir_packages_next_src_server
  dir_packages_next_src_cli -->|2| dir_packages_next_src_server
  dir_packages_next_src_cli --> dir_packages_next_src_shared
  dir_packages_next_src_client -.->|5| dir_packages_next_src_next_devtools
  dir_packages_next_src_client -->|3| dir_packages_next_src_server
  dir_packages_next_src_client -.->|11| dir_packages_next_src_shared
  dir_packages_next_src_lib -.-> dir_packages_next_src_cli
  dir_packages_next_src_lib -->|2| dir_packages_next_src_shared
  dir_packages_next_src_lib --> dir_packages_next_src_telemetry
  dir_packages_next_src_next_devtools ==>|4| dir_packages_next_src_client
  dir_packages_next_src_next_devtools -->|3| dir_packages_next_src_shared
  dir_packages_next_src_server -.-> dir_packages_next_src
  dir_packages_next_src_server -.-> dir_packages_next_src_cli
  dir_packages_next_src_server -.->|17| dir_packages_next_src_client
  dir_packages_next_src_server -.->|2| dir_packages_next_src_experimental
  dir_packages_next_src_server -.->|2| dir_packages_next_src_export
  dir_packages_next_src_server -.->|45| dir_packages_next_src_lib
  dir_packages_next_src_server -.->|12| dir_packages_next_src_next_devtools
  dir_packages_next_src_server -->|3| dir_packages_next_src_pages
  dir_packages_next_src_server -.->|88| dir_packages_next_src_shared
  dir_packages_next_src_server -->|2| dir_packages_next_src_telemetry
  dir_packages_next_src_server -->|2| dir_packages_next_src_trace
  dir_packages_next_src_shared -.->|8| dir_packages_next_src_client
  dir_packages_next_src_shared -.-> dir_packages_next_src_next_devtools
  dir_packages_next_src_telemetry --> dir_packages_next_src_trace
  linkStyle 1,2,5,19,21 stroke:#f57c00,stroke-width:2px
  linkStyle 4,6,7,12,13,14,15,16,17,18,20,23,24 stroke:#f57c00,stroke-width:2px
  linkStyle 10 stroke:#d32f2f,stroke-width:3px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class dir_packages_next_src_client,dir_packages_next_src_next_devtools cycle
```
**Execution chain:** packages/next/src/server/lib/cache-handlers/default.external.ts → packages/next/src/server/lib/cache-handlers/default.ts → packages/next/src/server/stream-utils/node-web-streams-helper.ts → packages/next/src/server/app-render/stream-ops.ts → packages/next/src/server/app-render/stream-ops.node.ts → packages/next/src/server/app-render/use-flight-response.tsx → packages/next/src/server/app-render/app-render.tsx → packages/next/src/client/components/app-router.tsx → packages/next/src/client/dev/hot-reloader/app/hot-reloader-app.tsx → packages/next/src/client/dev/hot-reloader/runtime-error-state.ts → packages/next/src/next-devtools/dev-overlay.browser.tsx → packages/next/src/next-devtools/dev-overlay-ux.ts → packages/next/src/next-devtools/dev-overlay/dev-overlay.tsx → packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/devtools-indicator.tsx → packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/next-logo.tsx → packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/hooks/use-measure-width.ts

#### Path Group 2

```mermaid
flowchart LR
  dir_packages_next__storybook_decorators["packages/next/.storybook/decorators<br/>1 file"]
  dir_packages_next_src["packages/next/src<br/>1 file"]
  dir_packages_next_src_cli["packages/next/src/cli<br/>2 files"]
  dir_packages_next_src_client["packages/next/src/client<br/>1 file"]
  dir_packages_next_src_client_components_segment_cache["packages/next/src/client/components/segment-cache<br/>1 file"]
  dir_packages_next_src_export_helpers["packages/next/src/export/helpers<br/>1 file"]
  dir_packages_next_src_lib["packages/next/src/lib<br/>4 files"]
  dir_packages_next_src_lib_helpers["packages/next/src/lib/helpers<br/>6 files"]
  dir_packages_next_src_lib_upgrade["packages/next/src/lib/upgrade<br/>1 file"]
  dir_packages_next_src_next_devtools["packages/next/src/next-devtools<br/>1 file"]
  dir_packages_next_src_next_devtools_dev_overlay["packages/next/src/next-devtools/dev-overlay<br/>1 file"]
  dir_packages_next_src_next_devtools_dev_overlay_components["packages/next/src/next-devtools/dev-overlay/components<br/>1 file"]
  dir_packages_next_src_next_devtools_dev_overlay_components_call_stack_frame["packages/next/src/next-devtools/dev-overlay/components/call-stack-frame<br/>1 file"]
  dir_packages_next_src_next_devtools_userspace_app["packages/next/src/next-devtools/userspace/app<br/>1 file"]
  dir_packages_next_src_server["packages/next/src/server<br/>3 files"]
  dir_packages_next_src_server_after["packages/next/src/server/after<br/>1 file"]
  dir_packages_next_src_server_app_render["packages/next/src/server/app-render<br/>4 files"]
  dir_packages_next_src_server_base_http["packages/next/src/server/base-http<br/>1 file"]
  dir_packages_next_src_server_dev["packages/next/src/server/dev<br/>6 files"]
  dir_packages_next_src_server_lib["packages/next/src/server/lib<br/>2 files"]
  dir_packages_next_src_server_lib_router_utils["packages/next/src/server/lib/router-utils<br/>1 file"]
  dir_packages_next_src_server_lib_trace["packages/next/src/server/lib/trace<br/>1 file"]
  dir_packages_next_src_server_node_environment_extensions["packages/next/src/server/node-environment-extensions<br/>1 file"]
  dir_packages_next_src_server_request["packages/next/src/server/request<br/>1 file"]
  dir_packages_next_src_server_route_modules["packages/next/src/server/route-modules<br/>1 file"]
  dir_packages_next_src_server_route_modules_app_page["packages/next/src/server/route-modules/app-page<br/>1 file"]
  dir_packages_next_src_server_route_modules_app_page_helpers["packages/next/src/server/route-modules/app-page/helpers<br/>1 file"]
  dir_packages_next_src_server_route_modules_app_route["packages/next/src/server/route-modules/app-route<br/>1 file"]
  dir_packages_next_src_server_route_modules_app_route_helpers["packages/next/src/server/route-modules/app-route/helpers<br/>4 files"]
  dir_packages_next_src_server_stream_utils["packages/next/src/server/stream-utils<br/>2 files"]
  dir_packages_next_src_server_web["packages/next/src/server/web<br/>1 file"]
  dir_packages_next_src_server_web_spec_extension["packages/next/src/server/web/spec-extension<br/>1 file"]
  dir_packages_next_src_server_web_spec_extension_adapters["packages/next/src/server/web/spec-extension/adapters<br/>1 file"]
  dir_packages_next_src_shared_lib["packages/next/src/shared/lib<br/>2 files"]
  dir_packages_next_src_shared_lib_router_utils["packages/next/src/shared/lib/router/utils<br/>3 files"]
  dir_packages_next__storybook_decorators --> dir_packages_next_src_next_devtools_dev_overlay_components
  dir_packages_next_src --> dir_packages_next_src_server
  dir_packages_next_src_cli --> dir_packages_next_src_lib
  dir_packages_next_src_cli --> dir_packages_next_src_lib_helpers
  dir_packages_next_src_client_components_segment_cache --> dir_packages_next_src_client
  dir_packages_next_src_lib -.-> dir_packages_next_src
  dir_packages_next_src_lib -->|4| dir_packages_next_src_lib_helpers
  dir_packages_next_src_lib_upgrade -.-> dir_packages_next_src_cli
  dir_packages_next_src_next_devtools --> dir_packages_next_src_next_devtools_dev_overlay
  dir_packages_next_src_next_devtools -.-> dir_packages_next_src_next_devtools_userspace_app
  dir_packages_next_src_next_devtools -.-> dir_packages_next_src_server_dev
  dir_packages_next_src_next_devtools_dev_overlay --> dir_packages_next_src_shared_lib_router_utils
  dir_packages_next_src_next_devtools_dev_overlay_components ==> dir_packages_next_src_next_devtools
  dir_packages_next_src_next_devtools_dev_overlay_components_call_stack_frame --> dir_packages_next__storybook_decorators
  dir_packages_next_src_next_devtools_userspace_app --> dir_packages_next_src_shared_lib
  dir_packages_next_src_server -.-> dir_packages_next_src_cli
  dir_packages_next_src_server --> dir_packages_next_src_server_dev
  dir_packages_next_src_server ==> dir_packages_next_src_server_lib
  dir_packages_next_src_server -.-> dir_packages_next_src_server_lib_router_utils
  dir_packages_next_src_server --> dir_packages_next_src_server_route_modules
  dir_packages_next_src_server_after -.-> dir_packages_next_src_server
  dir_packages_next_src_server_app_render -.-> dir_packages_next_src_server
  dir_packages_next_src_server_app_render --> dir_packages_next_src_server_after
  dir_packages_next_src_server_app_render --> dir_packages_next_src_server_lib_trace
  dir_packages_next_src_server_app_render -.-> dir_packages_next_src_server_route_modules_app_page
  dir_packages_next_src_server_app_render --> dir_packages_next_src_server_stream_utils
  dir_packages_next_src_server_app_render --> dir_packages_next_src_server_web_spec_extension_adapters
  dir_packages_next_src_server_dev --> dir_packages_next_src_export_helpers
  dir_packages_next_src_server_dev --> dir_packages_next_src_lib_helpers
  dir_packages_next_src_server_dev -.-> dir_packages_next_src_server_app_render
  dir_packages_next_src_server_dev --> dir_packages_next_src_server_stream_utils
  dir_packages_next_src_server_lib -.-> dir_packages_next_src_lib
  dir_packages_next_src_server_lib --> dir_packages_next_src_lib_upgrade
  dir_packages_next_src_server_lib_router_utils --> dir_packages_next_src_lib
  dir_packages_next_src_server_lib_router_utils ==> dir_packages_next_src_server_dev
  dir_packages_next_src_server_lib_router_utils -.-> dir_packages_next_src_server_lib
  dir_packages_next_src_server_lib_trace -.-> dir_packages_next_src_server_web
  dir_packages_next_src_server_request --> dir_packages_next_src_server_app_render
  dir_packages_next_src_server_route_modules -.-> dir_packages_next_src_server_route_modules_app_route
  dir_packages_next_src_server_route_modules_app_page --> dir_packages_next_src_server_route_modules_app_page_helpers
  dir_packages_next_src_server_route_modules_app_route -->|4| dir_packages_next_src_server_route_modules_app_route_helpers
  dir_packages_next_src_server_stream_utils --> dir_packages_next_src_shared_lib_router_utils
  dir_packages_next_src_server_web -.-> dir_packages_next_src_server_web_spec_extension
  dir_packages_next_src_server_web_spec_extension --> dir_packages_next_src_server_node_environment_extensions
  dir_packages_next_src_server_web_spec_extension_adapters --> dir_packages_next_src_server_base_http
  dir_packages_next_src_shared_lib -.-> dir_packages_next_src_client_components_segment_cache
  dir_packages_next_src_shared_lib -.-> dir_packages_next_src_server_request
  dir_packages_next_src_shared_lib_router_utils --> dir_packages_next_src_lib
  dir_packages_next_src_shared_lib_router_utils -.-> dir_packages_next_src_server_app_render
  dir_packages_next_src_shared_lib_router_utils --> dir_packages_next_src_shared_lib
  linkStyle 1,4,8,11,14,16,19,22,23,26,27,30,32,37,39,40,44,47 stroke:#f57c00,stroke-width:2px
  linkStyle 5,7,9,10,15,18,20,21,24,29,35,36,38,42,45,46,48 stroke:#f57c00,stroke-width:2px
  linkStyle 12,17,34 stroke:#d32f2f,stroke-width:3px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class dir_packages_next_src_next_devtools,dir_packages_next_src_next_devtools_dev_overlay_components,dir_packages_next_src_server,dir_packages_next_src_server_dev,dir_packages_next_src_server_lib,dir_packages_next_src_server_lib_router_utils cycle
```
**Execution chain:** packages/next/src/next-devtools/dev-overlay/components/call-stack-frame/call-stack-frame.stories.tsx → packages/next/.storybook/decorators/with-shadow-portal.tsx → packages/next/src/next-devtools/dev-overlay/components/shadow-portal.tsx → packages/next/src/next-devtools/dev-overlay.browser.tsx → packages/next/src/next-devtools/dev-overlay/shared.ts → packages/next/src/shared/lib/router/utils/route-regex.ts → packages/next/src/lib/constants.ts → packages/next/src/types.ts → packages/next/src/server/next.ts → packages/next/src/server/lib/router-utils/setup-dev-bundler.ts → packages/next/src/server/lib/router-server.ts → packages/next/src/lib/upgrade/nudge.ts → packages/next/src/cli/next-upgrade.ts → packages/next/src/lib/helpers/get-npx-command.ts

### Combined Flow (All `helper` Paths)

```mermaid
flowchart LR
  dir_examples_with_react_intl_helper["examples/with-react-intl/helper<br/>1 file"]
  dir_examples_with_react_intl_pages["examples/with-react-intl/pages<br/>3 files"]
  dir_packages_create_next_app["packages/create-next-app<br/>2 files"]
  dir_packages_create_next_app_helpers["packages/create-next-app/helpers<br/>11 files"]
  dir_packages_create_next_app_templates["packages/create-next-app/templates<br/>1 file"]
  dir_packages_next__storybook["packages/next/.storybook<br/>1 file"]
  dir_packages_next__storybook_decorators["packages/next/.storybook/decorators<br/>2 files"]
  dir_packages_next__storybook_fixtures["packages/next/.storybook/fixtures<br/>1 file"]
  dir_packages_next_src["packages/next/src<br/>1 file"]
  dir_packages_next_src_api["packages/next/src/api<br/>17 files"]
  dir_packages_next_src_bin["packages/next/src/bin<br/>1 file"]
  dir_packages_next_src_bundles["packages/next/src/bundles<br/>3 files"]
  dir_packages_next_src_cli["packages/next/src/cli<br/>5 files"]
  dir_packages_next_src_client["packages/next/src/client<br/>151 files"]
  dir_packages_next_src_compiled["packages/next/src/compiled<br/>169 files"]
  dir_packages_next_src_diagnostics["packages/next/src/diagnostics<br/>1 file"]
  dir_packages_next_src_experimental["packages/next/src/experimental<br/>11 files"]
  dir_packages_next_src_export["packages/next/src/export<br/>11 files"]
  dir_packages_next_src_lib["packages/next/src/lib<br/>129 files"]
  dir_packages_next_src_next_devtools["packages/next/src/next-devtools<br/>183 files"]
  dir_packages_next_src_pages["packages/next/src/pages<br/>3 files"]
  dir_packages_next_src_server["packages/next/src/server<br/>476 files"]
  dir_packages_next_src_shared["packages/next/src/shared<br/>145 files"]
  dir_packages_next_src_telemetry["packages/next/src/telemetry<br/>12 files"]
  dir_packages_next_src_trace["packages/next/src/trace<br/>10 files"]
  dir_packages_react_refresh_utils["packages/react-refresh-utils<br/>3 files"]
  dir_packages_react_refresh_utils_internal["packages/react-refresh-utils/internal<br/>3 files"]
  dir_turbo_generators["turbo/generators<br/>2 files"]
  dir_examples_with_react_intl_pages -.->|3| dir_examples_with_react_intl_helper
  dir_packages_create_next_app -->|10| dir_packages_create_next_app_helpers
  dir_packages_create_next_app --> dir_packages_create_next_app_templates
  dir_packages_create_next_app_templates --> dir_packages_create_next_app_helpers
  dir_packages_next__storybook --> dir_packages_next__storybook_decorators
  dir_packages_next__storybook_decorators -->|3| dir_packages_next_src_next_devtools
  dir_packages_next__storybook_fixtures -.-> dir_packages_next_src_next_devtools
  dir_packages_next_src -.-> dir_packages_next_src_client
  dir_packages_next_src -.->|2| dir_packages_next_src_lib
  dir_packages_next_src -.->|3| dir_packages_next_src_server
  dir_packages_next_src_api -.->|11| dir_packages_next_src_client
  dir_packages_next_src_api -->|3| dir_packages_next_src_pages
  dir_packages_next_src_api --> dir_packages_next_src_shared
  dir_packages_next_src_bin -.->|4| dir_packages_next_src_cli
  dir_packages_next_src_cli -->|16| dir_packages_next_src_lib
  dir_packages_next_src_cli -->|4| dir_packages_next_src_server
  dir_packages_next_src_cli --> dir_packages_next_src_shared
  dir_packages_next_src_client -->|5| dir_packages_next_src_lib
  dir_packages_next_src_client -.->|5| dir_packages_next_src_next_devtools
  dir_packages_next_src_client -.-> dir_packages_next_src_pages
  dir_packages_next_src_client -->|11| dir_packages_next_src_server
  dir_packages_next_src_client -.->|31| dir_packages_next_src_shared
  dir_packages_next_src_diagnostics -.-> dir_packages_next_src_export
  dir_packages_next_src_export -->|2| dir_packages_next_src_client
  dir_packages_next_src_export -->|3| dir_packages_next_src_lib
  dir_packages_next_src_export -->|16| dir_packages_next_src_server
  dir_packages_next_src_export -->|2| dir_packages_next_src_shared
  dir_packages_next_src_lib -.->|2| dir_packages_next_src
  dir_packages_next_src_lib -.-> dir_packages_next_src_cli
  dir_packages_next_src_lib -->|2| dir_packages_next_src_shared
  dir_packages_next_src_lib --> dir_packages_next_src_telemetry
  dir_packages_next_src_next_devtools -->|21| dir_packages_next__storybook_decorators
  dir_packages_next_src_next_devtools --> dir_packages_next__storybook_fixtures
  dir_packages_next_src_next_devtools ==>|4| dir_packages_next_src_client
  dir_packages_next_src_next_devtools -.->|4| dir_packages_next_src_server
  dir_packages_next_src_next_devtools -->|5| dir_packages_next_src_shared
  dir_packages_next_src_pages -.-> dir_packages_next_src_client
  dir_packages_next_src_pages --> dir_packages_next_src_lib
  dir_packages_next_src_pages -->|2| dir_packages_next_src_server
  dir_packages_next_src_pages -.->|3| dir_packages_next_src_shared
  dir_packages_next_src_server -.->|4| dir_packages_next_src
  dir_packages_next_src_server -.-> dir_packages_next_src_cli
  dir_packages_next_src_server -.->|20| dir_packages_next_src_client
  dir_packages_next_src_server -.->|2| dir_packages_next_src_experimental
  dir_packages_next_src_server -.->|2| dir_packages_next_src_export
  dir_packages_next_src_server -.->|51| dir_packages_next_src_lib
  dir_packages_next_src_server -.->|12| dir_packages_next_src_next_devtools
  dir_packages_next_src_server -->|3| dir_packages_next_src_pages
  dir_packages_next_src_server -.->|91| dir_packages_next_src_shared
  dir_packages_next_src_server -->|2| dir_packages_next_src_telemetry
  dir_packages_next_src_server -->|2| dir_packages_next_src_trace
  dir_packages_next_src_shared -.->|2| dir_packages_next_src
  dir_packages_next_src_shared -.->|9| dir_packages_next_src_client
  dir_packages_next_src_shared -->|6| dir_packages_next_src_lib
  dir_packages_next_src_shared -.-> dir_packages_next_src_next_devtools
  dir_packages_next_src_shared -.->|10| dir_packages_next_src_server
  dir_packages_next_src_telemetry --> dir_packages_next_src_trace
  dir_packages_next_src_trace -->|2| dir_packages_next_src_lib
  dir_packages_react_refresh_utils -->|2| dir_packages_react_refresh_utils_internal
  dir_packages_react_refresh_utils_internal -.-> dir_packages_react_refresh_utils
  linkStyle 9,18,21,27,28,34,36,39,40,41,42,43,44,45,46,48,51,52,54,55 stroke:#f57c00,stroke-width:2px
  linkStyle 15,17,20,25,35,38,47,49,53 stroke:#f57c00,stroke-width:2px
  linkStyle 33 stroke:#d32f2f,stroke-width:3px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class dir_packages_next_src_client,dir_packages_next_src_next_devtools cycle
```

## Feature: `pages`

### Representative Paths

#### Path Group 1

```mermaid
flowchart LR
  dir_packages_next_src["packages/next/src<br/>1 file"]
  dir_packages_next_src_cli["packages/next/src/cli<br/>2 files"]
  dir_packages_next_src_client["packages/next/src/client<br/>121 files"]
  dir_packages_next_src_experimental["packages/next/src/experimental<br/>9 files"]
  dir_packages_next_src_export["packages/next/src/export<br/>2 files"]
  dir_packages_next_src_lib["packages/next/src/lib<br/>122 files"]
  dir_packages_next_src_next_devtools["packages/next/src/next-devtools<br/>159 files"]
  dir_packages_next_src_pages["packages/next/src/pages<br/>3 files"]
  dir_packages_next_src_server["packages/next/src/server<br/>454 files"]
  dir_packages_next_src_shared["packages/next/src/shared<br/>140 files"]
  dir_packages_next_src_telemetry["packages/next/src/telemetry<br/>11 files"]
  dir_packages_next_src_trace["packages/next/src/trace<br/>9 files"]
  dir_packages_next_src -.-> dir_packages_next_src_client
  dir_packages_next_src --> dir_packages_next_src_server
  dir_packages_next_src_cli --> dir_packages_next_src_server
  dir_packages_next_src_client -.->|5| dir_packages_next_src_next_devtools
  dir_packages_next_src_client -->|2| dir_packages_next_src_server
  dir_packages_next_src_client -.->|8| dir_packages_next_src_shared
  dir_packages_next_src_lib -.-> dir_packages_next_src_cli
  dir_packages_next_src_lib -->|3| dir_packages_next_src_shared
  dir_packages_next_src_lib --> dir_packages_next_src_telemetry
  dir_packages_next_src_next_devtools ==>|3| dir_packages_next_src_client
  dir_packages_next_src_next_devtools -->|2| dir_packages_next_src_shared
  dir_packages_next_src_server -.-> dir_packages_next_src
  dir_packages_next_src_server -.-> dir_packages_next_src_cli
  dir_packages_next_src_server -.->|15| dir_packages_next_src_client
  dir_packages_next_src_server -.->|2| dir_packages_next_src_experimental
  dir_packages_next_src_server -.->|2| dir_packages_next_src_export
  dir_packages_next_src_server -.->|47| dir_packages_next_src_lib
  dir_packages_next_src_server -.->|13| dir_packages_next_src_next_devtools
  dir_packages_next_src_server -->|3| dir_packages_next_src_pages
  dir_packages_next_src_server -.->|90| dir_packages_next_src_shared
  dir_packages_next_src_server -->|2| dir_packages_next_src_telemetry
  dir_packages_next_src_server -->|2| dir_packages_next_src_trace
  dir_packages_next_src_shared -.->|15| dir_packages_next_src_client
  dir_packages_next_src_shared -.-> dir_packages_next_src_next_devtools
  dir_packages_next_src_shared -.->|3| dir_packages_next_src_server
  dir_packages_next_src_telemetry --> dir_packages_next_src_trace
  linkStyle 1,4,18,20 stroke:#f57c00,stroke-width:2px
  linkStyle 3,5,6,11,12,13,14,15,16,17,19,22,23,24 stroke:#f57c00,stroke-width:2px
  linkStyle 9 stroke:#d32f2f,stroke-width:3px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class dir_packages_next_src_client,dir_packages_next_src_next_devtools cycle
```
**Execution chain:** packages/next/src/server/route-matches/pages-route-match.ts → packages/next/src/server/route-matches/locale-route-match.ts → packages/next/src/server/route-matches/route-match.ts → packages/next/src/server/request/params.ts → packages/next/src/server/app-render/work-async-storage.external.ts → packages/next/src/server/after/after-context.ts → packages/next/src/server/base-server.ts → packages/next/src/client/components/router-reducer/set-cache-busting-search-param.ts → packages/next/src/client/components/router-reducer/fetch-server-response.ts → packages/next/src/client/dev/hot-reloader/app/hot-reloader-app.tsx → packages/next/src/client/dev/hot-reloader/runtime-error-state.ts → packages/next/src/next-devtools/dev-overlay.browser.tsx → packages/next/src/next-devtools/dev-overlay-ux.ts → packages/next/src/next-devtools/dev-overlay/dev-overlay.tsx → packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/devtools-indicator.tsx → packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/next-logo.tsx → packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/hooks/use-measure-width.ts

#### Path Group 2

```mermaid
flowchart LR
  dir_packages_next_src["packages/next/src<br/>1 file"]
  dir_packages_next_src_api["packages/next/src/api<br/>1 file"]
  dir_packages_next_src_cli["packages/next/src/cli<br/>2 files"]
  dir_packages_next_src_client["packages/next/src/client<br/>121 files"]
  dir_packages_next_src_experimental["packages/next/src/experimental<br/>9 files"]
  dir_packages_next_src_export["packages/next/src/export<br/>2 files"]
  dir_packages_next_src_lib["packages/next/src/lib<br/>122 files"]
  dir_packages_next_src_next_devtools["packages/next/src/next-devtools<br/>159 files"]
  dir_packages_next_src_pages["packages/next/src/pages<br/>3 files"]
  dir_packages_next_src_server["packages/next/src/server<br/>456 files"]
  dir_packages_next_src_shared["packages/next/src/shared<br/>140 files"]
  dir_packages_next_src_telemetry["packages/next/src/telemetry<br/>11 files"]
  dir_packages_next_src_trace["packages/next/src/trace<br/>9 files"]
  dir_packages_next_src -.-> dir_packages_next_src_client
  dir_packages_next_src -.->|3| dir_packages_next_src_server
  dir_packages_next_src_api --> dir_packages_next_src_pages
  dir_packages_next_src_cli --> dir_packages_next_src_server
  dir_packages_next_src_client -.->|5| dir_packages_next_src_next_devtools
  dir_packages_next_src_client -->|2| dir_packages_next_src_server
  dir_packages_next_src_client -.->|16| dir_packages_next_src_shared
  dir_packages_next_src_lib -.-> dir_packages_next_src_cli
  dir_packages_next_src_lib -->|2| dir_packages_next_src_shared
  dir_packages_next_src_lib --> dir_packages_next_src_telemetry
  dir_packages_next_src_next_devtools ==>|2| dir_packages_next_src_client
  dir_packages_next_src_next_devtools --> dir_packages_next_src_server
  dir_packages_next_src_next_devtools -->|3| dir_packages_next_src_shared
  dir_packages_next_src_pages -.-> dir_packages_next_src_client
  dir_packages_next_src_pages --> dir_packages_next_src_shared
  dir_packages_next_src_server -.-> dir_packages_next_src_cli
  dir_packages_next_src_server -.->|19| dir_packages_next_src_client
  dir_packages_next_src_server -.->|2| dir_packages_next_src_experimental
  dir_packages_next_src_server -.->|2| dir_packages_next_src_export
  dir_packages_next_src_server -.->|44| dir_packages_next_src_lib
  dir_packages_next_src_server -.->|13| dir_packages_next_src_next_devtools
  dir_packages_next_src_server -->|2| dir_packages_next_src_pages
  dir_packages_next_src_server -->|65| dir_packages_next_src_shared
  dir_packages_next_src_server -->|2| dir_packages_next_src_telemetry
  dir_packages_next_src_server -->|2| dir_packages_next_src_trace
  dir_packages_next_src_shared -.-> dir_packages_next_src
  dir_packages_next_src_shared -.->|12| dir_packages_next_src_client
  dir_packages_next_src_shared -.->|6| dir_packages_next_src_lib
  dir_packages_next_src_shared -.->|8| dir_packages_next_src_server
  dir_packages_next_src_telemetry --> dir_packages_next_src_trace
  linkStyle 1,4,6,7,13,15,16,17,18,19,20,25,26,27,28 stroke:#f57c00,stroke-width:2px
  linkStyle 5,14,21,22,23 stroke:#f57c00,stroke-width:2px
  linkStyle 10 stroke:#d32f2f,stroke-width:3px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class dir_packages_next_src_client,dir_packages_next_src_next_devtools cycle
```
**Execution chain:** packages/next/src/api/app.tsx → packages/next/src/pages/_app.tsx → packages/next/src/client/router.ts → packages/next/src/shared/lib/router/router.ts → packages/next/src/shared/lib/router/utils/route-regex.ts → packages/next/src/shared/lib/router/utils/get-dynamic-param.ts → packages/next/src/server/app-render/app-render.tsx → packages/next/src/client/components/app-router.tsx → packages/next/src/client/dev/hot-reloader/app/hot-reloader-app.tsx → packages/next/src/client/dev/hot-reloader/runtime-error-state.ts → packages/next/src/next-devtools/dev-overlay.browser.tsx → packages/next/src/next-devtools/dev-overlay-ux.ts → packages/next/src/next-devtools/dev-overlay/dev-overlay.tsx → packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/devtools-indicator.tsx → packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/next-logo.tsx → packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/hooks/use-measure-width.ts

### Combined Flow (All `pages` Paths)

```mermaid
flowchart LR
```

## Feature: `stories`

### Representative Paths

#### Path Group 1

```mermaid
flowchart LR
  dir_packages_next__storybook_decorators["packages/next/.storybook/decorators<br/>1 file"]
  dir_packages_next_src["packages/next/src<br/>1 file"]
  dir_packages_next_src_cli["packages/next/src/cli<br/>2 files"]
  dir_packages_next_src_client["packages/next/src/client<br/>121 files"]
  dir_packages_next_src_experimental["packages/next/src/experimental<br/>9 files"]
  dir_packages_next_src_export["packages/next/src/export<br/>2 files"]
  dir_packages_next_src_lib["packages/next/src/lib<br/>121 files"]
  dir_packages_next_src_next_devtools["packages/next/src/next-devtools<br/>152 files"]
  dir_packages_next_src_pages["packages/next/src/pages<br/>3 files"]
  dir_packages_next_src_server["packages/next/src/server<br/>453 files"]
  dir_packages_next_src_shared["packages/next/src/shared<br/>138 files"]
  dir_packages_next_src_telemetry["packages/next/src/telemetry<br/>11 files"]
  dir_packages_next_src_trace["packages/next/src/trace<br/>9 files"]
  dir_packages_next__storybook_decorators -->|2| dir_packages_next_src_next_devtools
  dir_packages_next_src -.-> dir_packages_next_src_client
  dir_packages_next_src -.->|4| dir_packages_next_src_server
  dir_packages_next_src -.-> dir_packages_next_src_shared
  dir_packages_next_src_client -->|5| dir_packages_next_src_next_devtools
  dir_packages_next_src_client -->|2| dir_packages_next_src_server
  dir_packages_next_src_client -.->|10| dir_packages_next_src_shared
  dir_packages_next_src_lib -.-> dir_packages_next_src
  dir_packages_next_src_lib -.-> dir_packages_next_src_cli
  dir_packages_next_src_lib --> dir_packages_next_src_shared
  dir_packages_next_src_lib --> dir_packages_next_src_telemetry
  dir_packages_next_src_next_devtools --> dir_packages_next__storybook_decorators
  dir_packages_next_src_next_devtools ==>|4| dir_packages_next_src_client
  dir_packages_next_src_next_devtools -.->|4| dir_packages_next_src_server
  dir_packages_next_src_next_devtools -.->|12| dir_packages_next_src_shared
  dir_packages_next_src_server -.-> dir_packages_next_src_cli
  dir_packages_next_src_server -.->|12| dir_packages_next_src_client
  dir_packages_next_src_server -.->|2| dir_packages_next_src_experimental
  dir_packages_next_src_server -.->|2| dir_packages_next_src_export
  dir_packages_next_src_server -.->|49| dir_packages_next_src_lib
  dir_packages_next_src_server -.->|7| dir_packages_next_src_next_devtools
  dir_packages_next_src_server -->|3| dir_packages_next_src_pages
  dir_packages_next_src_server -.->|76| dir_packages_next_src_shared
  dir_packages_next_src_server -->|2| dir_packages_next_src_telemetry
  dir_packages_next_src_server -->|2| dir_packages_next_src_trace
  dir_packages_next_src_shared -.->|11| dir_packages_next_src_client
  dir_packages_next_src_shared -->|3| dir_packages_next_src_lib
  dir_packages_next_src_shared -.->|5| dir_packages_next_src_server
  dir_packages_next_src_telemetry --> dir_packages_next_src_trace
  linkStyle 2,3,6,7,8,13,14,15,16,17,18,19,20,22,25,27 stroke:#f57c00,stroke-width:2px
  linkStyle 4,5,21,23,26 stroke:#f57c00,stroke-width:2px
  linkStyle 12 stroke:#d32f2f,stroke-width:3px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class dir_packages_next_src_client,dir_packages_next_src_next_devtools cycle
```
**Execution chain:** packages/next/src/next-devtools/dev-overlay/components/call-stack-frame/call-stack-frame.stories.tsx → packages/next/.storybook/decorators/with-shadow-portal.tsx → packages/next/src/next-devtools/dev-overlay/components/shadow-portal.tsx → packages/next/src/next-devtools/dev-overlay.browser.tsx → packages/next/src/next-devtools/dev-overlay/shared.ts → packages/next/src/shared/lib/router/utils/route-regex.ts → packages/next/src/lib/constants.ts → packages/next/src/types.ts → packages/next/src/server/next.ts → packages/next/src/server/lib/router-utils/setup-dev-bundler.ts → packages/next/src/server/lib/router-server.ts → packages/next/src/lib/upgrade/nudge.ts → packages/next/src/cli/next-upgrade.ts → packages/next/src/lib/upgrade/harness.ts → packages/next/src/lib/upgrade/choose-option.ts

#### Path Group 2

```mermaid
flowchart LR
  dir_packages_next__storybook_decorators["packages/next/.storybook/decorators<br/>1 file"]
  dir_packages_next_src["packages/next/src<br/>1 file"]
  dir_packages_next_src_cli["packages/next/src/cli<br/>2 files"]
  dir_packages_next_src_client["packages/next/src/client<br/>121 files"]
  dir_packages_next_src_experimental["packages/next/src/experimental<br/>9 files"]
  dir_packages_next_src_export["packages/next/src/export<br/>2 files"]
  dir_packages_next_src_lib["packages/next/src/lib<br/>121 files"]
  dir_packages_next_src_next_devtools["packages/next/src/next-devtools<br/>149 files"]
  dir_packages_next_src_pages["packages/next/src/pages<br/>3 files"]
  dir_packages_next_src_server["packages/next/src/server<br/>453 files"]
  dir_packages_next_src_shared["packages/next/src/shared<br/>138 files"]
  dir_packages_next_src_telemetry["packages/next/src/telemetry<br/>11 files"]
  dir_packages_next_src_trace["packages/next/src/trace<br/>9 files"]
  dir_packages_next__storybook_decorators -->|2| dir_packages_next_src_next_devtools
  dir_packages_next_src -.-> dir_packages_next_src_client
  dir_packages_next_src -.->|4| dir_packages_next_src_server
  dir_packages_next_src -.-> dir_packages_next_src_shared
  dir_packages_next_src_client -->|5| dir_packages_next_src_next_devtools
  dir_packages_next_src_client -->|2| dir_packages_next_src_server
  dir_packages_next_src_client -.->|10| dir_packages_next_src_shared
  dir_packages_next_src_lib -.-> dir_packages_next_src
  dir_packages_next_src_lib -.-> dir_packages_next_src_cli
  dir_packages_next_src_lib --> dir_packages_next_src_shared
  dir_packages_next_src_lib --> dir_packages_next_src_telemetry
  dir_packages_next_src_next_devtools --> dir_packages_next__storybook_decorators
  dir_packages_next_src_next_devtools ==>|4| dir_packages_next_src_client
  dir_packages_next_src_next_devtools -.->|4| dir_packages_next_src_server
  dir_packages_next_src_next_devtools -.->|12| dir_packages_next_src_shared
  dir_packages_next_src_server -.-> dir_packages_next_src_cli
  dir_packages_next_src_server -.->|12| dir_packages_next_src_client
  dir_packages_next_src_server -.->|2| dir_packages_next_src_experimental
  dir_packages_next_src_server -.->|2| dir_packages_next_src_export
  dir_packages_next_src_server -.->|49| dir_packages_next_src_lib
  dir_packages_next_src_server -.->|7| dir_packages_next_src_next_devtools
  dir_packages_next_src_server -->|3| dir_packages_next_src_pages
  dir_packages_next_src_server -.->|76| dir_packages_next_src_shared
  dir_packages_next_src_server -->|2| dir_packages_next_src_telemetry
  dir_packages_next_src_server -->|2| dir_packages_next_src_trace
  dir_packages_next_src_shared -.->|11| dir_packages_next_src_client
  dir_packages_next_src_shared -->|3| dir_packages_next_src_lib
  dir_packages_next_src_shared -.->|5| dir_packages_next_src_server
  dir_packages_next_src_telemetry --> dir_packages_next_src_trace
  linkStyle 2,3,6,7,8,13,14,15,16,17,18,19,20,22,25,27 stroke:#f57c00,stroke-width:2px
  linkStyle 4,5,21,23,26 stroke:#f57c00,stroke-width:2px
  linkStyle 12 stroke:#d32f2f,stroke-width:3px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class dir_packages_next_src_client,dir_packages_next_src_next_devtools cycle
```
**Execution chain:** packages/next/src/next-devtools/dev-overlay/components/call-stack/call-stack.stories.tsx → packages/next/.storybook/decorators/with-shadow-portal.tsx → packages/next/src/next-devtools/dev-overlay/components/shadow-portal.tsx → packages/next/src/next-devtools/dev-overlay.browser.tsx → packages/next/src/next-devtools/dev-overlay/shared.ts → packages/next/src/shared/lib/router/utils/route-regex.ts → packages/next/src/lib/constants.ts → packages/next/src/types.ts → packages/next/src/server/next.ts → packages/next/src/server/lib/router-utils/setup-dev-bundler.ts → packages/next/src/server/lib/router-server.ts → packages/next/src/lib/upgrade/nudge.ts → packages/next/src/cli/next-upgrade.ts → packages/next/src/lib/upgrade/harness.ts → packages/next/src/lib/upgrade/choose-option.ts

### Combined Flow (All `stories` Paths)

```mermaid
flowchart LR
  dir_examples_blog_starter_src_app["examples/blog-starter/src/app<br/>5 files"]
  dir_examples_cms_agilitycms_components["examples/cms-agilitycms/components<br/>5 files"]
  dir_examples_cms_agilitycms_lib_components["examples/cms-agilitycms/lib/components<br/>1 file"]
  dir_examples_cms_builder_io_components["examples/cms-builder-io/components<br/>6 files"]
  dir_examples_cms_contentful_app["examples/cms-contentful/app<br/>2 files"]
  dir_examples_cms_contentful_app_posts["examples/cms-contentful/app/posts<br/>1 file"]
  dir_examples_cms_cosmic_components["examples/cms-cosmic/components<br/>5 files"]
  dir_examples_cms_datocms_components["examples/cms-datocms/components<br/>5 files"]
  dir_examples_cms_drupal_components["examples/cms-drupal/components<br/>2 files"]
  dir_examples_cms_drupal_pages["examples/cms-drupal/pages<br/>2 files"]
  dir_examples_cms_enterspeed_components["examples/cms-enterspeed/components<br/>2 files"]
  dir_examples_cms_enterspeed_pages["examples/cms-enterspeed/pages<br/>1 file"]
  dir_examples_cms_ghost_components["examples/cms-ghost/components<br/>5 files"]
  dir_examples_cms_graphcms_components["examples/cms-graphcms/components<br/>2 files"]
  dir_examples_cms_graphcms_pages["examples/cms-graphcms/pages<br/>1 file"]
  dir_examples_cms_kontent_ai_components["examples/cms-kontent-ai/components<br/>2 files"]
  dir_examples_cms_kontent_ai_pages["examples/cms-kontent-ai/pages<br/>1 file"]
  dir_examples_cms_kontent_ai_pages_posts["examples/cms-kontent-ai/pages/posts<br/>1 file"]
  dir_examples_cms_prepr_components["examples/cms-prepr/components<br/>5 files"]
  dir_examples_cms_prismic__slicemachine_assets["examples/cms-prismic/.slicemachine/assets<br/>2 files"]
  dir_examples_cms_prismic_components["examples/cms-prismic/components<br/>2 files"]
  dir_examples_cms_prismic_pages["examples/cms-prismic/pages<br/>1 file"]
  dir_examples_cms_prismic_pages_posts["examples/cms-prismic/pages/posts<br/>1 file"]
  dir_examples_cms_prismic_slices_Image["examples/cms-prismic/slices/Image<br/>1 file"]
  dir_examples_cms_prismic_slices_Text["examples/cms-prismic/slices/Text<br/>1 file"]
  dir_examples_cms_sanity_app__blog_["examples/cms-sanity/app/(blog)<br/>3 files"]
  dir_examples_cms_sitefinity_components["examples/cms-sitefinity/components<br/>2 files"]
  dir_examples_cms_sitefinity_pages["examples/cms-sitefinity/pages<br/>1 file"]
  dir_examples_cms_storyblok_components["examples/cms-storyblok/components<br/>5 files"]
  dir_examples_cms_takeshape_components["examples/cms-takeshape/components<br/>2 files"]
  dir_examples_cms_takeshape_pages["examples/cms-takeshape/pages<br/>1 file"]
  dir_examples_cms_takeshape_pages_posts["examples/cms-takeshape/pages/posts<br/>1 file"]
  dir_examples_cms_tina_components["examples/cms-tina/components<br/>2 files"]
  dir_examples_cms_tina_pages["examples/cms-tina/pages<br/>1 file"]
  dir_examples_cms_umbraco_heartcore_components["examples/cms-umbraco-heartcore/components<br/>2 files"]
  dir_examples_cms_umbraco_heartcore_pages["examples/cms-umbraco-heartcore/pages<br/>1 file"]
  dir_examples_cms_umbraco_components["examples/cms-umbraco/components<br/>2 files"]
  dir_examples_cms_umbraco_pages["examples/cms-umbraco/pages<br/>1 file"]
  dir_examples_cms_umbraco_pages_posts["examples/cms-umbraco/pages/posts<br/>1 file"]
  dir_examples_cms_webiny_components["examples/cms-webiny/components<br/>2 files"]
  dir_examples_cms_webiny_pages["examples/cms-webiny/pages<br/>1 file"]
  dir_examples_cms_webiny_pages_posts["examples/cms-webiny/pages/posts<br/>1 file"]
  dir_examples_with_storybook_stories["examples/with-storybook/stories<br/>6 files"]
  dir_packages_next__storybook_decorators["packages/next/.storybook/decorators<br/>3 files"]
  dir_packages_next__storybook_fixtures["packages/next/.storybook/fixtures<br/>1 file"]
  dir_packages_next_src["packages/next/src<br/>1 file"]
  dir_packages_next_src_cli["packages/next/src/cli<br/>2 files"]
  dir_packages_next_src_client["packages/next/src/client<br/>121 files"]
  dir_packages_next_src_experimental["packages/next/src/experimental<br/>9 files"]
  dir_packages_next_src_export["packages/next/src/export<br/>2 files"]
  dir_packages_next_src_lib["packages/next/src/lib<br/>122 files"]
  dir_packages_next_src_next_devtools["packages/next/src/next-devtools<br/>183 files"]
  dir_packages_next_src_pages["packages/next/src/pages<br/>3 files"]
  dir_packages_next_src_server["packages/next/src/server<br/>456 files"]
  dir_packages_next_src_shared["packages/next/src/shared<br/>140 files"]
  dir_packages_next_src_telemetry["packages/next/src/telemetry<br/>11 files"]
  dir_packages_next_src_trace["packages/next/src/trace<br/>9 files"]
  dir_examples_cms_agilitycms_components --> dir_examples_cms_agilitycms_lib_components
  dir_examples_cms_contentful_app_posts --> dir_examples_cms_contentful_app
  dir_examples_cms_drupal_pages -->|2| dir_examples_cms_drupal_components
  dir_examples_cms_enterspeed_pages --> dir_examples_cms_enterspeed_components
  dir_examples_cms_graphcms_pages --> dir_examples_cms_graphcms_components
  dir_examples_cms_kontent_ai_pages --> dir_examples_cms_kontent_ai_components
  dir_examples_cms_kontent_ai_pages_posts --> dir_examples_cms_kontent_ai_components
  dir_examples_cms_prismic__slicemachine_assets --> dir_examples_cms_prismic_slices_Image
  dir_examples_cms_prismic__slicemachine_assets --> dir_examples_cms_prismic_slices_Text
  dir_examples_cms_prismic_pages --> dir_examples_cms_prismic_components
  dir_examples_cms_prismic_pages_posts --> dir_examples_cms_prismic_components
  dir_examples_cms_sitefinity_pages --> dir_examples_cms_sitefinity_components
  dir_examples_cms_takeshape_pages --> dir_examples_cms_takeshape_components
  dir_examples_cms_takeshape_pages_posts --> dir_examples_cms_takeshape_components
  dir_examples_cms_tina_pages --> dir_examples_cms_tina_components
  dir_examples_cms_umbraco_heartcore_pages --> dir_examples_cms_umbraco_heartcore_components
  dir_examples_cms_umbraco_pages --> dir_examples_cms_umbraco_components
  dir_examples_cms_umbraco_pages_posts --> dir_examples_cms_umbraco_components
  dir_examples_cms_webiny_pages --> dir_examples_cms_webiny_components
  dir_examples_cms_webiny_pages_posts --> dir_examples_cms_webiny_components
  dir_packages_next__storybook_decorators -.->|7| dir_packages_next_src_next_devtools
  dir_packages_next__storybook_fixtures -.->|3| dir_packages_next_src_next_devtools
  dir_packages_next__storybook_fixtures --> dir_packages_next_src_shared
  dir_packages_next_src -.-> dir_packages_next_src_client
  dir_packages_next_src -.->|2| dir_packages_next_src_lib
  dir_packages_next_src -.->|4| dir_packages_next_src_server
  dir_packages_next_src -.-> dir_packages_next_src_shared
  dir_packages_next_src_cli -->|8| dir_packages_next_src_lib
  dir_packages_next_src_client --> dir_packages_next_src_lib
  dir_packages_next_src_client -->|5| dir_packages_next_src_next_devtools
  dir_packages_next_src_client -->|2| dir_packages_next_src_server
  dir_packages_next_src_client -.->|11| dir_packages_next_src_shared
  dir_packages_next_src_lib -.-> dir_packages_next_src
  dir_packages_next_src_lib -.-> dir_packages_next_src_cli
  dir_packages_next_src_lib --> dir_packages_next_src_server
  dir_packages_next_src_lib -->|2| dir_packages_next_src_shared
  dir_packages_next_src_lib --> dir_packages_next_src_telemetry
  dir_packages_next_src_next_devtools -->|24| dir_packages_next__storybook_decorators
  dir_packages_next_src_next_devtools -->|2| dir_packages_next__storybook_fixtures
  dir_packages_next_src_next_devtools ==>|4| dir_packages_next_src_client
  dir_packages_next_src_next_devtools --> dir_packages_next_src_lib
  dir_packages_next_src_next_devtools -.->|14| dir_packages_next_src_server
  dir_packages_next_src_next_devtools -.->|17| dir_packages_next_src_shared
  dir_packages_next_src_pages --> dir_packages_next_src_lib
  dir_packages_next_src_server -.-> dir_packages_next_src_cli
  dir_packages_next_src_server -.->|15| dir_packages_next_src_client
  dir_packages_next_src_server -.->|2| dir_packages_next_src_experimental
  dir_packages_next_src_server -.->|2| dir_packages_next_src_export
  dir_packages_next_src_server -.->|50| dir_packages_next_src_lib
  dir_packages_next_src_server -.->|7| dir_packages_next_src_next_devtools
  dir_packages_next_src_server -->|3| dir_packages_next_src_pages
  dir_packages_next_src_server -.->|82| dir_packages_next_src_shared
  dir_packages_next_src_server -->|2| dir_packages_next_src_telemetry
  dir_packages_next_src_server -->|2| dir_packages_next_src_trace
  dir_packages_next_src_shared -.->|11| dir_packages_next_src_client
  dir_packages_next_src_shared -->|3| dir_packages_next_src_lib
  dir_packages_next_src_shared -.->|6| dir_packages_next_src_server
  dir_packages_next_src_telemetry --> dir_packages_next_src_trace
  dir_packages_next_src_trace --> dir_packages_next_src_lib
  linkStyle 25,26,31,32,33,41,42,44,45,46,47,48,49,51,54,56 stroke:#f57c00,stroke-width:2px
  linkStyle 29,30,50,52,55 stroke:#f57c00,stroke-width:2px
  linkStyle 39 stroke:#d32f2f,stroke-width:3px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class dir_packages_next_src_client,dir_packages_next_src_next_devtools cycle
```

## Feature: `turbo`

### Representative Paths

#### Path Group 1

```mermaid
flowchart LR
  dir_packages_next__storybook_decorators["packages/next/.storybook/decorators<br/>1 file"]
  dir_packages_next_src["packages/next/src<br/>1 file"]
  dir_packages_next_src_client_components_router_reducer["packages/next/src/client/components/router-reducer<br/>2 files"]
  dir_packages_next_src_client_dev_hot_reloader["packages/next/src/client/dev/hot-reloader<br/>1 file"]
  dir_packages_next_src_client_dev_hot_reloader_app["packages/next/src/client/dev/hot-reloader/app<br/>1 file"]
  dir_packages_next_src_lib["packages/next/src/lib<br/>7 files"]
  dir_packages_next_src_lib_fs["packages/next/src/lib/fs<br/>2 files"]
  dir_packages_next_src_lib_helpers["packages/next/src/lib/helpers<br/>1 file"]
  dir_packages_next_src_lib_memory["packages/next/src/lib/memory<br/>1 file"]
  dir_packages_next_src_next_devtools["packages/next/src/next-devtools<br/>1 file"]
  dir_packages_next_src_next_devtools_dev_overlay["packages/next/src/next-devtools/dev-overlay<br/>1 file"]
  dir_packages_next_src_next_devtools_dev_overlay_components["packages/next/src/next-devtools/dev-overlay/components<br/>1 file"]
  dir_packages_next_src_next_devtools_dev_overlay_components_call_stack_frame["packages/next/src/next-devtools/dev-overlay/components/call-stack-frame<br/>1 file"]
  dir_packages_next_src_next_devtools_server["packages/next/src/next-devtools/server<br/>6 files"]
  dir_packages_next_src_next_devtools_server_font["packages/next/src/next-devtools/server/font<br/>1 file"]
  dir_packages_next_src_next_devtools_userspace_app["packages/next/src/next-devtools/userspace/app<br/>1 file"]
  dir_packages_next_src_server["packages/next/src/server<br/>1 file"]
  dir_packages_next_src_server_api_utils_node["packages/next/src/server/api-utils/node<br/>1 file"]
  dir_packages_next_src_server_app_render["packages/next/src/server/app-render<br/>2 files"]
  dir_packages_next_src_server_dev["packages/next/src/server/dev<br/>8 files"]
  dir_packages_next_src_server_dev_browser_logs["packages/next/src/server/dev/browser-logs<br/>3 files"]
  dir_packages_next_src_server_lib["packages/next/src/server/lib<br/>1 file"]
  dir_packages_next_src_server_lib_router_utils["packages/next/src/server/lib/router-utils<br/>1 file"]
  dir_packages_next_src_server_mcp["packages/next/src/server/mcp<br/>3 files"]
  dir_packages_next_src_server_mcp_tools["packages/next/src/server/mcp/tools<br/>9 files"]
  dir_packages_next_src_server_mcp_tools_utils["packages/next/src/server/mcp/tools/utils<br/>4 files"]
  dir_packages_next_src_shared_lib["packages/next/src/shared/lib<br/>2 files"]
  dir_packages_next_src_shared_lib_router_utils["packages/next/src/shared/lib/router/utils<br/>2 files"]
  dir_packages_next_src_shared_lib_turbopack["packages/next/src/shared/lib/turbopack<br/>6 files"]
  dir_packages_next__storybook_decorators --> dir_packages_next_src_next_devtools_dev_overlay_components
  dir_packages_next_src --> dir_packages_next_src_server
  dir_packages_next_src_client_components_router_reducer ==> dir_packages_next_src_client_dev_hot_reloader_app
  dir_packages_next_src_client_dev_hot_reloader --> dir_packages_next_src_shared_lib_turbopack
  dir_packages_next_src_client_dev_hot_reloader_app --> dir_packages_next_src_client_dev_hot_reloader
  dir_packages_next_src_lib -.-> dir_packages_next_src
  dir_packages_next_src_next_devtools --> dir_packages_next_src_next_devtools_dev_overlay
  dir_packages_next_src_next_devtools -.-> dir_packages_next_src_next_devtools_userspace_app
  dir_packages_next_src_next_devtools_dev_overlay --> dir_packages_next_src_shared_lib_router_utils
  dir_packages_next_src_next_devtools_dev_overlay_components ==> dir_packages_next_src_next_devtools
  dir_packages_next_src_next_devtools_dev_overlay_components_call_stack_frame --> dir_packages_next__storybook_decorators
  dir_packages_next_src_next_devtools_userspace_app --> dir_packages_next_src_shared_lib
  dir_packages_next_src_server ==> dir_packages_next_src_server_lib
  dir_packages_next_src_server -.-> dir_packages_next_src_server_lib_router_utils
  dir_packages_next_src_server_dev -->|3| dir_packages_next_src_lib
  dir_packages_next_src_server_dev --> dir_packages_next_src_lib_helpers
  dir_packages_next_src_server_dev -->|5| dir_packages_next_src_next_devtools_server
  dir_packages_next_src_server_dev --> dir_packages_next_src_next_devtools_server_font
  dir_packages_next_src_server_dev -->|2| dir_packages_next_src_server_dev_browser_logs
  dir_packages_next_src_server_dev -->|2| dir_packages_next_src_server_mcp
  dir_packages_next_src_server_dev -->|2| dir_packages_next_src_server_mcp_tools
  dir_packages_next_src_server_dev -->|3| dir_packages_next_src_server_mcp_tools_utils
  dir_packages_next_src_server_dev --> dir_packages_next_src_shared_lib
  dir_packages_next_src_server_dev -->|3| dir_packages_next_src_shared_lib_turbopack
  dir_packages_next_src_server_lib --> dir_packages_next_src_lib
  dir_packages_next_src_server_lib_router_utils ==> dir_packages_next_src_server_dev
  dir_packages_next_src_server_lib_router_utils -->|2| dir_packages_next_src_shared_lib_turbopack
  dir_packages_next_src_server_mcp --> dir_packages_next_src_server_api_utils_node
  dir_packages_next_src_server_mcp -->|7| dir_packages_next_src_server_mcp_tools
  dir_packages_next_src_server_mcp_tools --> dir_packages_next_src_server_mcp_tools_utils
  dir_packages_next_src_shared_lib -.-> dir_packages_next_src_client_components_router_reducer
  dir_packages_next_src_shared_lib_router_utils --> dir_packages_next_src_lib
  dir_packages_next_src_shared_lib_router_utils -.-> dir_packages_next_src_server_app_render
  dir_packages_next_src_shared_lib_turbopack --> dir_packages_next_src_lib_fs
  dir_packages_next_src_shared_lib_turbopack --> dir_packages_next_src_lib_memory
  linkStyle 1,4,6,8,11,16,19,20,21,23,24,26,27,28,29,31 stroke:#f57c00,stroke-width:2px
  linkStyle 2,9,12,25 stroke:#d32f2f,stroke-width:3px
  linkStyle 5,7,13,30,32 stroke:#f57c00,stroke-width:2px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class dir_packages_next_src_client_components_router_reducer,dir_packages_next_src_client_dev_hot_reloader_app,dir_packages_next_src_next_devtools,dir_packages_next_src_next_devtools_dev_overlay_components,dir_packages_next_src_server,dir_packages_next_src_server_dev,dir_packages_next_src_server_lib,dir_packages_next_src_server_lib_router_utils cycle
```
**Execution chain:** packages/next/src/next-devtools/dev-overlay/components/call-stack-frame/call-stack-frame.stories.tsx → packages/next/.storybook/decorators/with-shadow-portal.tsx → packages/next/src/next-devtools/dev-overlay/components/shadow-portal.tsx → packages/next/src/next-devtools/dev-overlay.browser.tsx → packages/next/src/next-devtools/dev-overlay/shared.ts → packages/next/src/shared/lib/router/utils/route-regex.ts → packages/next/src/lib/constants.ts → packages/next/src/types.ts → packages/next/src/server/next.ts → packages/next/src/server/lib/router-utils/setup-dev-bundler.ts → packages/next/src/server/dev/hot-reloader-turbopack.ts → packages/next/src/server/mcp/get-mcp-middleware.ts → packages/next/src/server/mcp/get-or-create-mcp-server.ts → packages/next/src/server/mcp/tools/compile-route.ts

#### Path Group 2

```mermaid
flowchart LR
  dir_packages_next__storybook_decorators["packages/next/.storybook/decorators<br/>1 file"]
  dir_packages_next_src["packages/next/src<br/>1 file"]
  dir_packages_next_src_client_components_router_reducer["packages/next/src/client/components/router-reducer<br/>2 files"]
  dir_packages_next_src_client_dev_hot_reloader["packages/next/src/client/dev/hot-reloader<br/>1 file"]
  dir_packages_next_src_client_dev_hot_reloader_app["packages/next/src/client/dev/hot-reloader/app<br/>1 file"]
  dir_packages_next_src_lib["packages/next/src/lib<br/>7 files"]
  dir_packages_next_src_lib_fs["packages/next/src/lib/fs<br/>2 files"]
  dir_packages_next_src_lib_helpers["packages/next/src/lib/helpers<br/>1 file"]
  dir_packages_next_src_lib_memory["packages/next/src/lib/memory<br/>1 file"]
  dir_packages_next_src_next_devtools["packages/next/src/next-devtools<br/>1 file"]
  dir_packages_next_src_next_devtools_dev_overlay["packages/next/src/next-devtools/dev-overlay<br/>1 file"]
  dir_packages_next_src_next_devtools_dev_overlay_components["packages/next/src/next-devtools/dev-overlay/components<br/>1 file"]
  dir_packages_next_src_next_devtools_dev_overlay_components_call_stack["packages/next/src/next-devtools/dev-overlay/components/call-stack<br/>1 file"]
  dir_packages_next_src_next_devtools_server["packages/next/src/next-devtools/server<br/>6 files"]
  dir_packages_next_src_next_devtools_server_font["packages/next/src/next-devtools/server/font<br/>1 file"]
  dir_packages_next_src_next_devtools_userspace_app["packages/next/src/next-devtools/userspace/app<br/>1 file"]
  dir_packages_next_src_server["packages/next/src/server<br/>1 file"]
  dir_packages_next_src_server_api_utils_node["packages/next/src/server/api-utils/node<br/>1 file"]
  dir_packages_next_src_server_app_render["packages/next/src/server/app-render<br/>2 files"]
  dir_packages_next_src_server_dev["packages/next/src/server/dev<br/>8 files"]
  dir_packages_next_src_server_dev_browser_logs["packages/next/src/server/dev/browser-logs<br/>3 files"]
  dir_packages_next_src_server_lib["packages/next/src/server/lib<br/>1 file"]
  dir_packages_next_src_server_lib_router_utils["packages/next/src/server/lib/router-utils<br/>1 file"]
  dir_packages_next_src_server_mcp["packages/next/src/server/mcp<br/>3 files"]
  dir_packages_next_src_server_mcp_tools["packages/next/src/server/mcp/tools<br/>9 files"]
  dir_packages_next_src_server_mcp_tools_utils["packages/next/src/server/mcp/tools/utils<br/>4 files"]
  dir_packages_next_src_shared_lib["packages/next/src/shared/lib<br/>2 files"]
  dir_packages_next_src_shared_lib_router_utils["packages/next/src/shared/lib/router/utils<br/>2 files"]
  dir_packages_next_src_shared_lib_turbopack["packages/next/src/shared/lib/turbopack<br/>6 files"]
  dir_packages_next__storybook_decorators --> dir_packages_next_src_next_devtools_dev_overlay_components
  dir_packages_next_src --> dir_packages_next_src_server
  dir_packages_next_src_client_components_router_reducer ==> dir_packages_next_src_client_dev_hot_reloader_app
  dir_packages_next_src_client_dev_hot_reloader --> dir_packages_next_src_shared_lib_turbopack
  dir_packages_next_src_client_dev_hot_reloader_app --> dir_packages_next_src_client_dev_hot_reloader
  dir_packages_next_src_lib -.-> dir_packages_next_src
  dir_packages_next_src_next_devtools --> dir_packages_next_src_next_devtools_dev_overlay
  dir_packages_next_src_next_devtools -.-> dir_packages_next_src_next_devtools_userspace_app
  dir_packages_next_src_next_devtools_dev_overlay --> dir_packages_next_src_shared_lib_router_utils
  dir_packages_next_src_next_devtools_dev_overlay_components ==> dir_packages_next_src_next_devtools
  dir_packages_next_src_next_devtools_dev_overlay_components_call_stack --> dir_packages_next__storybook_decorators
  dir_packages_next_src_next_devtools_userspace_app --> dir_packages_next_src_shared_lib
  dir_packages_next_src_server ==> dir_packages_next_src_server_lib
  dir_packages_next_src_server -.-> dir_packages_next_src_server_lib_router_utils
  dir_packages_next_src_server_dev -->|3| dir_packages_next_src_lib
  dir_packages_next_src_server_dev --> dir_packages_next_src_lib_helpers
  dir_packages_next_src_server_dev -->|5| dir_packages_next_src_next_devtools_server
  dir_packages_next_src_server_dev --> dir_packages_next_src_next_devtools_server_font
  dir_packages_next_src_server_dev -->|2| dir_packages_next_src_server_dev_browser_logs
  dir_packages_next_src_server_dev -->|2| dir_packages_next_src_server_mcp
  dir_packages_next_src_server_dev -->|2| dir_packages_next_src_server_mcp_tools
  dir_packages_next_src_server_dev -->|3| dir_packages_next_src_server_mcp_tools_utils
  dir_packages_next_src_server_dev --> dir_packages_next_src_shared_lib
  dir_packages_next_src_server_dev -->|3| dir_packages_next_src_shared_lib_turbopack
  dir_packages_next_src_server_lib --> dir_packages_next_src_lib
  dir_packages_next_src_server_lib_router_utils ==> dir_packages_next_src_server_dev
  dir_packages_next_src_server_lib_router_utils -->|2| dir_packages_next_src_shared_lib_turbopack
  dir_packages_next_src_server_mcp --> dir_packages_next_src_server_api_utils_node
  dir_packages_next_src_server_mcp -->|7| dir_packages_next_src_server_mcp_tools
  dir_packages_next_src_server_mcp_tools --> dir_packages_next_src_server_mcp_tools_utils
  dir_packages_next_src_shared_lib -.-> dir_packages_next_src_client_components_router_reducer
  dir_packages_next_src_shared_lib_router_utils --> dir_packages_next_src_lib
  dir_packages_next_src_shared_lib_router_utils -.-> dir_packages_next_src_server_app_render
  dir_packages_next_src_shared_lib_turbopack --> dir_packages_next_src_lib_fs
  dir_packages_next_src_shared_lib_turbopack --> dir_packages_next_src_lib_memory
  linkStyle 1,4,6,8,11,16,19,20,21,23,24,26,27,28,29,31 stroke:#f57c00,stroke-width:2px
  linkStyle 2,9,12,25 stroke:#d32f2f,stroke-width:3px
  linkStyle 5,7,13,30,32 stroke:#f57c00,stroke-width:2px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class dir_packages_next_src_client_components_router_reducer,dir_packages_next_src_client_dev_hot_reloader_app,dir_packages_next_src_next_devtools,dir_packages_next_src_next_devtools_dev_overlay_components,dir_packages_next_src_server,dir_packages_next_src_server_dev,dir_packages_next_src_server_lib,dir_packages_next_src_server_lib_router_utils cycle
```
**Execution chain:** packages/next/src/next-devtools/dev-overlay/components/call-stack/call-stack.stories.tsx → packages/next/.storybook/decorators/with-shadow-portal.tsx → packages/next/src/next-devtools/dev-overlay/components/shadow-portal.tsx → packages/next/src/next-devtools/dev-overlay.browser.tsx → packages/next/src/next-devtools/dev-overlay/shared.ts → packages/next/src/shared/lib/router/utils/route-regex.ts → packages/next/src/lib/constants.ts → packages/next/src/types.ts → packages/next/src/server/next.ts → packages/next/src/server/lib/router-utils/setup-dev-bundler.ts → packages/next/src/server/dev/hot-reloader-turbopack.ts → packages/next/src/server/mcp/get-mcp-middleware.ts → packages/next/src/server/mcp/get-or-create-mcp-server.ts → packages/next/src/server/mcp/tools/compile-route.ts

### Combined Flow (All `turbo` Paths)

```mermaid
flowchart LR
  dir__root_["(root)<br/>2 files"]
  dir_examples_cache_handler_redis_turbo_app["examples/cache-handler-redis-turbo/app<br/>7 files"]
  dir_packages_next_codemod_lib["packages/next-codemod/lib<br/>1 file"]
  dir_packages_next_codemod_transforms["packages/next-codemod/transforms<br/>2 files"]
  dir_packages_next__storybook["packages/next/.storybook<br/>4 files"]
  dir_packages_next_src["packages/next/src<br/>1211 files"]
  dir_scripts_storm["scripts/storm<br/>1 file"]
  dir_turbo_generators["turbo/generators<br/>2 files"]
  dir_turbopack_benchmark_apps_date_fns_all["turbopack/benchmark-apps/date-fns-all<br/>2 files"]
  dir_turbopack_benchmark_apps_date_fns_single["turbopack/benchmark-apps/date-fns-single<br/>2 files"]
  dir_turbopack_benchmark_apps_framer_motion_all["turbopack/benchmark-apps/framer-motion-all<br/>2 files"]
  dir_turbopack_benchmark_apps_framer_motion_single["turbopack/benchmark-apps/framer-motion-single<br/>2 files"]
  dir_turbopack_benchmark_apps_joy["turbopack/benchmark-apps/joy<br/>3 files"]
  dir_turbopack_benchmark_apps_lucide_react_all["turbopack/benchmark-apps/lucide-react-all<br/>2 files"]
  dir_turbopack_benchmark_apps_lucide_react_single["turbopack/benchmark-apps/lucide-react-single<br/>2 files"]
  dir_turbopack_benchmark_apps_mui["turbopack/benchmark-apps/mui<br/>6 files"]
  dir_turbopack_benchmark_apps_shiki["turbopack/benchmark-apps/shiki<br/>2 files"]
  dir_turbopack_crates_turbopack_cli["turbopack/crates/turbopack-cli<br/>3 files"]
  dir_turbopack_crates_turbopack_node["turbopack/crates/turbopack-node<br/>13 files"]
  dir__root_ --> dir_scripts_storm
  dir_packages_next_codemod_transforms --> dir_packages_next_codemod_lib
  dir_packages_next__storybook -.->|4| dir_packages_next_src
  dir_packages_next_src -->|21| dir_packages_next__storybook
```

## Feature: `turbopack`

### Representative Paths

#### Path Group 1

```mermaid
flowchart LR
  dir_packages_next__storybook_decorators["packages/next/.storybook/decorators<br/>1 file"]
  dir_packages_next_src["packages/next/src<br/>1 file"]
  dir_packages_next_src_client_components_router_reducer["packages/next/src/client/components/router-reducer<br/>2 files"]
  dir_packages_next_src_client_dev_hot_reloader["packages/next/src/client/dev/hot-reloader<br/>1 file"]
  dir_packages_next_src_client_dev_hot_reloader_app["packages/next/src/client/dev/hot-reloader/app<br/>1 file"]
  dir_packages_next_src_lib["packages/next/src/lib<br/>7 files"]
  dir_packages_next_src_lib_fs["packages/next/src/lib/fs<br/>2 files"]
  dir_packages_next_src_lib_helpers["packages/next/src/lib/helpers<br/>1 file"]
  dir_packages_next_src_lib_memory["packages/next/src/lib/memory<br/>1 file"]
  dir_packages_next_src_next_devtools["packages/next/src/next-devtools<br/>1 file"]
  dir_packages_next_src_next_devtools_dev_overlay["packages/next/src/next-devtools/dev-overlay<br/>1 file"]
  dir_packages_next_src_next_devtools_dev_overlay_components["packages/next/src/next-devtools/dev-overlay/components<br/>1 file"]
  dir_packages_next_src_next_devtools_dev_overlay_components_call_stack_frame["packages/next/src/next-devtools/dev-overlay/components/call-stack-frame<br/>1 file"]
  dir_packages_next_src_next_devtools_server["packages/next/src/next-devtools/server<br/>6 files"]
  dir_packages_next_src_next_devtools_server_font["packages/next/src/next-devtools/server/font<br/>1 file"]
  dir_packages_next_src_next_devtools_userspace_app["packages/next/src/next-devtools/userspace/app<br/>1 file"]
  dir_packages_next_src_server["packages/next/src/server<br/>1 file"]
  dir_packages_next_src_server_api_utils_node["packages/next/src/server/api-utils/node<br/>1 file"]
  dir_packages_next_src_server_app_render["packages/next/src/server/app-render<br/>2 files"]
  dir_packages_next_src_server_dev["packages/next/src/server/dev<br/>8 files"]
  dir_packages_next_src_server_dev_browser_logs["packages/next/src/server/dev/browser-logs<br/>3 files"]
  dir_packages_next_src_server_lib["packages/next/src/server/lib<br/>1 file"]
  dir_packages_next_src_server_lib_router_utils["packages/next/src/server/lib/router-utils<br/>1 file"]
  dir_packages_next_src_server_mcp["packages/next/src/server/mcp<br/>3 files"]
  dir_packages_next_src_server_mcp_tools["packages/next/src/server/mcp/tools<br/>9 files"]
  dir_packages_next_src_server_mcp_tools_utils["packages/next/src/server/mcp/tools/utils<br/>4 files"]
  dir_packages_next_src_shared_lib["packages/next/src/shared/lib<br/>2 files"]
  dir_packages_next_src_shared_lib_router_utils["packages/next/src/shared/lib/router/utils<br/>2 files"]
  dir_packages_next_src_shared_lib_turbopack["packages/next/src/shared/lib/turbopack<br/>6 files"]
  dir_packages_next__storybook_decorators --> dir_packages_next_src_next_devtools_dev_overlay_components
  dir_packages_next_src --> dir_packages_next_src_server
  dir_packages_next_src_client_components_router_reducer ==> dir_packages_next_src_client_dev_hot_reloader_app
  dir_packages_next_src_client_dev_hot_reloader --> dir_packages_next_src_shared_lib_turbopack
  dir_packages_next_src_client_dev_hot_reloader_app --> dir_packages_next_src_client_dev_hot_reloader
  dir_packages_next_src_lib -.-> dir_packages_next_src
  dir_packages_next_src_next_devtools --> dir_packages_next_src_next_devtools_dev_overlay
  dir_packages_next_src_next_devtools -.-> dir_packages_next_src_next_devtools_userspace_app
  dir_packages_next_src_next_devtools_dev_overlay --> dir_packages_next_src_shared_lib_router_utils
  dir_packages_next_src_next_devtools_dev_overlay_components ==> dir_packages_next_src_next_devtools
  dir_packages_next_src_next_devtools_dev_overlay_components_call_stack_frame --> dir_packages_next__storybook_decorators
  dir_packages_next_src_next_devtools_userspace_app --> dir_packages_next_src_shared_lib
  dir_packages_next_src_server ==> dir_packages_next_src_server_lib
  dir_packages_next_src_server -.-> dir_packages_next_src_server_lib_router_utils
  dir_packages_next_src_server_dev -->|3| dir_packages_next_src_lib
  dir_packages_next_src_server_dev --> dir_packages_next_src_lib_helpers
  dir_packages_next_src_server_dev -->|5| dir_packages_next_src_next_devtools_server
  dir_packages_next_src_server_dev --> dir_packages_next_src_next_devtools_server_font
  dir_packages_next_src_server_dev -->|2| dir_packages_next_src_server_dev_browser_logs
  dir_packages_next_src_server_dev -->|2| dir_packages_next_src_server_mcp
  dir_packages_next_src_server_dev -->|2| dir_packages_next_src_server_mcp_tools
  dir_packages_next_src_server_dev -->|3| dir_packages_next_src_server_mcp_tools_utils
  dir_packages_next_src_server_dev --> dir_packages_next_src_shared_lib
  dir_packages_next_src_server_dev -->|3| dir_packages_next_src_shared_lib_turbopack
  dir_packages_next_src_server_lib --> dir_packages_next_src_lib
  dir_packages_next_src_server_lib_router_utils ==> dir_packages_next_src_server_dev
  dir_packages_next_src_server_lib_router_utils -->|2| dir_packages_next_src_shared_lib_turbopack
  dir_packages_next_src_server_mcp --> dir_packages_next_src_server_api_utils_node
  dir_packages_next_src_server_mcp -->|7| dir_packages_next_src_server_mcp_tools
  dir_packages_next_src_server_mcp_tools --> dir_packages_next_src_server_mcp_tools_utils
  dir_packages_next_src_shared_lib -.-> dir_packages_next_src_client_components_router_reducer
  dir_packages_next_src_shared_lib_router_utils --> dir_packages_next_src_lib
  dir_packages_next_src_shared_lib_router_utils -.-> dir_packages_next_src_server_app_render
  dir_packages_next_src_shared_lib_turbopack --> dir_packages_next_src_lib_fs
  dir_packages_next_src_shared_lib_turbopack --> dir_packages_next_src_lib_memory
  linkStyle 1,4,6,8,11,16,19,20,21,23,24,26,27,28,29,31 stroke:#f57c00,stroke-width:2px
  linkStyle 2,9,12,25 stroke:#d32f2f,stroke-width:3px
  linkStyle 5,7,13,30,32 stroke:#f57c00,stroke-width:2px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class dir_packages_next_src_client_components_router_reducer,dir_packages_next_src_client_dev_hot_reloader_app,dir_packages_next_src_next_devtools,dir_packages_next_src_next_devtools_dev_overlay_components,dir_packages_next_src_server,dir_packages_next_src_server_dev,dir_packages_next_src_server_lib,dir_packages_next_src_server_lib_router_utils cycle
```
**Execution chain:** packages/next/src/next-devtools/dev-overlay/components/call-stack-frame/call-stack-frame.stories.tsx → packages/next/.storybook/decorators/with-shadow-portal.tsx → packages/next/src/next-devtools/dev-overlay/components/shadow-portal.tsx → packages/next/src/next-devtools/dev-overlay.browser.tsx → packages/next/src/next-devtools/dev-overlay/shared.ts → packages/next/src/shared/lib/router/utils/route-regex.ts → packages/next/src/lib/constants.ts → packages/next/src/types.ts → packages/next/src/server/next.ts → packages/next/src/server/lib/router-utils/setup-dev-bundler.ts → packages/next/src/server/dev/hot-reloader-turbopack.ts → packages/next/src/server/mcp/get-mcp-middleware.ts → packages/next/src/server/mcp/get-or-create-mcp-server.ts → packages/next/src/server/mcp/tools/compile-route.ts

#### Path Group 2

```mermaid
flowchart LR
  dir_packages_next__storybook_decorators["packages/next/.storybook/decorators<br/>1 file"]
  dir_packages_next_src["packages/next/src<br/>1 file"]
  dir_packages_next_src_client_components_router_reducer["packages/next/src/client/components/router-reducer<br/>2 files"]
  dir_packages_next_src_client_dev_hot_reloader["packages/next/src/client/dev/hot-reloader<br/>1 file"]
  dir_packages_next_src_client_dev_hot_reloader_app["packages/next/src/client/dev/hot-reloader/app<br/>1 file"]
  dir_packages_next_src_lib["packages/next/src/lib<br/>7 files"]
  dir_packages_next_src_lib_fs["packages/next/src/lib/fs<br/>2 files"]
  dir_packages_next_src_lib_helpers["packages/next/src/lib/helpers<br/>1 file"]
  dir_packages_next_src_lib_memory["packages/next/src/lib/memory<br/>1 file"]
  dir_packages_next_src_next_devtools["packages/next/src/next-devtools<br/>1 file"]
  dir_packages_next_src_next_devtools_dev_overlay["packages/next/src/next-devtools/dev-overlay<br/>1 file"]
  dir_packages_next_src_next_devtools_dev_overlay_components["packages/next/src/next-devtools/dev-overlay/components<br/>1 file"]
  dir_packages_next_src_next_devtools_dev_overlay_components_call_stack["packages/next/src/next-devtools/dev-overlay/components/call-stack<br/>1 file"]
  dir_packages_next_src_next_devtools_server["packages/next/src/next-devtools/server<br/>6 files"]
  dir_packages_next_src_next_devtools_server_font["packages/next/src/next-devtools/server/font<br/>1 file"]
  dir_packages_next_src_next_devtools_userspace_app["packages/next/src/next-devtools/userspace/app<br/>1 file"]
  dir_packages_next_src_server["packages/next/src/server<br/>1 file"]
  dir_packages_next_src_server_api_utils_node["packages/next/src/server/api-utils/node<br/>1 file"]
  dir_packages_next_src_server_app_render["packages/next/src/server/app-render<br/>2 files"]
  dir_packages_next_src_server_dev["packages/next/src/server/dev<br/>8 files"]
  dir_packages_next_src_server_dev_browser_logs["packages/next/src/server/dev/browser-logs<br/>3 files"]
  dir_packages_next_src_server_lib["packages/next/src/server/lib<br/>1 file"]
  dir_packages_next_src_server_lib_router_utils["packages/next/src/server/lib/router-utils<br/>1 file"]
  dir_packages_next_src_server_mcp["packages/next/src/server/mcp<br/>3 files"]
  dir_packages_next_src_server_mcp_tools["packages/next/src/server/mcp/tools<br/>9 files"]
  dir_packages_next_src_server_mcp_tools_utils["packages/next/src/server/mcp/tools/utils<br/>4 files"]
  dir_packages_next_src_shared_lib["packages/next/src/shared/lib<br/>2 files"]
  dir_packages_next_src_shared_lib_router_utils["packages/next/src/shared/lib/router/utils<br/>2 files"]
  dir_packages_next_src_shared_lib_turbopack["packages/next/src/shared/lib/turbopack<br/>6 files"]
  dir_packages_next__storybook_decorators --> dir_packages_next_src_next_devtools_dev_overlay_components
  dir_packages_next_src --> dir_packages_next_src_server
  dir_packages_next_src_client_components_router_reducer ==> dir_packages_next_src_client_dev_hot_reloader_app
  dir_packages_next_src_client_dev_hot_reloader --> dir_packages_next_src_shared_lib_turbopack
  dir_packages_next_src_client_dev_hot_reloader_app --> dir_packages_next_src_client_dev_hot_reloader
  dir_packages_next_src_lib -.-> dir_packages_next_src
  dir_packages_next_src_next_devtools --> dir_packages_next_src_next_devtools_dev_overlay
  dir_packages_next_src_next_devtools -.-> dir_packages_next_src_next_devtools_userspace_app
  dir_packages_next_src_next_devtools_dev_overlay --> dir_packages_next_src_shared_lib_router_utils
  dir_packages_next_src_next_devtools_dev_overlay_components ==> dir_packages_next_src_next_devtools
  dir_packages_next_src_next_devtools_dev_overlay_components_call_stack --> dir_packages_next__storybook_decorators
  dir_packages_next_src_next_devtools_userspace_app --> dir_packages_next_src_shared_lib
  dir_packages_next_src_server ==> dir_packages_next_src_server_lib
  dir_packages_next_src_server -.-> dir_packages_next_src_server_lib_router_utils
  dir_packages_next_src_server_dev -->|3| dir_packages_next_src_lib
  dir_packages_next_src_server_dev --> dir_packages_next_src_lib_helpers
  dir_packages_next_src_server_dev -->|5| dir_packages_next_src_next_devtools_server
  dir_packages_next_src_server_dev --> dir_packages_next_src_next_devtools_server_font
  dir_packages_next_src_server_dev -->|2| dir_packages_next_src_server_dev_browser_logs
  dir_packages_next_src_server_dev -->|2| dir_packages_next_src_server_mcp
  dir_packages_next_src_server_dev -->|2| dir_packages_next_src_server_mcp_tools
  dir_packages_next_src_server_dev -->|3| dir_packages_next_src_server_mcp_tools_utils
  dir_packages_next_src_server_dev --> dir_packages_next_src_shared_lib
  dir_packages_next_src_server_dev -->|3| dir_packages_next_src_shared_lib_turbopack
  dir_packages_next_src_server_lib --> dir_packages_next_src_lib
  dir_packages_next_src_server_lib_router_utils ==> dir_packages_next_src_server_dev
  dir_packages_next_src_server_lib_router_utils -->|2| dir_packages_next_src_shared_lib_turbopack
  dir_packages_next_src_server_mcp --> dir_packages_next_src_server_api_utils_node
  dir_packages_next_src_server_mcp -->|7| dir_packages_next_src_server_mcp_tools
  dir_packages_next_src_server_mcp_tools --> dir_packages_next_src_server_mcp_tools_utils
  dir_packages_next_src_shared_lib -.-> dir_packages_next_src_client_components_router_reducer
  dir_packages_next_src_shared_lib_router_utils --> dir_packages_next_src_lib
  dir_packages_next_src_shared_lib_router_utils -.-> dir_packages_next_src_server_app_render
  dir_packages_next_src_shared_lib_turbopack --> dir_packages_next_src_lib_fs
  dir_packages_next_src_shared_lib_turbopack --> dir_packages_next_src_lib_memory
  linkStyle 1,4,6,8,11,16,19,20,21,23,24,26,27,28,29,31 stroke:#f57c00,stroke-width:2px
  linkStyle 2,9,12,25 stroke:#d32f2f,stroke-width:3px
  linkStyle 5,7,13,30,32 stroke:#f57c00,stroke-width:2px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class dir_packages_next_src_client_components_router_reducer,dir_packages_next_src_client_dev_hot_reloader_app,dir_packages_next_src_next_devtools,dir_packages_next_src_next_devtools_dev_overlay_components,dir_packages_next_src_server,dir_packages_next_src_server_dev,dir_packages_next_src_server_lib,dir_packages_next_src_server_lib_router_utils cycle
```
**Execution chain:** packages/next/src/next-devtools/dev-overlay/components/call-stack/call-stack.stories.tsx → packages/next/.storybook/decorators/with-shadow-portal.tsx → packages/next/src/next-devtools/dev-overlay/components/shadow-portal.tsx → packages/next/src/next-devtools/dev-overlay.browser.tsx → packages/next/src/next-devtools/dev-overlay/shared.ts → packages/next/src/shared/lib/router/utils/route-regex.ts → packages/next/src/lib/constants.ts → packages/next/src/types.ts → packages/next/src/server/next.ts → packages/next/src/server/lib/router-utils/setup-dev-bundler.ts → packages/next/src/server/dev/hot-reloader-turbopack.ts → packages/next/src/server/mcp/get-mcp-middleware.ts → packages/next/src/server/mcp/get-or-create-mcp-server.ts → packages/next/src/server/mcp/tools/compile-route.ts

### Combined Flow (All `turbopack` Paths)

```mermaid
flowchart LR
  dir__root_["(root)<br/>2 files"]
  dir_packages_next_codemod_lib["packages/next-codemod/lib<br/>1 file"]
  dir_packages_next_codemod_transforms["packages/next-codemod/transforms<br/>2 files"]
  dir_packages_next__storybook["packages/next/.storybook<br/>4 files"]
  dir_packages_next_src["packages/next/src<br/>1210 files"]
  dir_scripts_storm["scripts/storm<br/>1 file"]
  dir_turbopack_benchmark_apps_date_fns_all["turbopack/benchmark-apps/date-fns-all<br/>2 files"]
  dir_turbopack_benchmark_apps_date_fns_single["turbopack/benchmark-apps/date-fns-single<br/>2 files"]
  dir_turbopack_benchmark_apps_framer_motion_all["turbopack/benchmark-apps/framer-motion-all<br/>2 files"]
  dir_turbopack_benchmark_apps_framer_motion_single["turbopack/benchmark-apps/framer-motion-single<br/>2 files"]
  dir_turbopack_benchmark_apps_joy["turbopack/benchmark-apps/joy<br/>3 files"]
  dir_turbopack_benchmark_apps_lucide_react_all["turbopack/benchmark-apps/lucide-react-all<br/>2 files"]
  dir_turbopack_benchmark_apps_lucide_react_single["turbopack/benchmark-apps/lucide-react-single<br/>2 files"]
  dir_turbopack_benchmark_apps_mui["turbopack/benchmark-apps/mui<br/>6 files"]
  dir_turbopack_benchmark_apps_shiki["turbopack/benchmark-apps/shiki<br/>2 files"]
  dir_turbopack_crates_turbopack_cli["turbopack/crates/turbopack-cli<br/>3 files"]
  dir_turbopack_crates_turbopack_node["turbopack/crates/turbopack-node<br/>13 files"]
  dir__root_ --> dir_scripts_storm
  dir_packages_next_codemod_transforms --> dir_packages_next_codemod_lib
  dir_packages_next__storybook -.->|4| dir_packages_next_src
  dir_packages_next_src -->|21| dir_packages_next__storybook
```

## Feature: `types`

### Representative Paths

#### Path Group 1

```mermaid
flowchart LR
  dir_packages_next_src["packages/next/src<br/>1 file"]
  dir_packages_next_src_api["packages/next/src/api<br/>1 file"]
  dir_packages_next_src_cli["packages/next/src/cli<br/>1 file"]
  dir_packages_next_src_client["packages/next/src/client<br/>9 files"]
  dir_packages_next_src_experimental["packages/next/src/experimental<br/>6 files"]
  dir_packages_next_src_export["packages/next/src/export<br/>2 files"]
  dir_packages_next_src_lib["packages/next/src/lib<br/>41 files"]
  dir_packages_next_src_next_devtools["packages/next/src/next-devtools<br/>75 files"]
  dir_packages_next_src_server["packages/next/src/server<br/>116 files"]
  dir_packages_next_src_shared["packages/next/src/shared<br/>15 files"]
  dir_packages_next_src_trace["packages/next/src/trace<br/>8 files"]
  dir_packages_next_src -.-> dir_packages_next_src_client
  dir_packages_next_src -.-> dir_packages_next_src_lib
  dir_packages_next_src --> dir_packages_next_src_server
  dir_packages_next_src_api --> dir_packages_next_src_shared
  dir_packages_next_src_cli --> dir_packages_next_src_lib
  dir_packages_next_src_client -.->|2| dir_packages_next_src_shared
  dir_packages_next_src_lib --> dir_packages_next_src_server
  dir_packages_next_src_lib --> dir_packages_next_src_shared
  dir_packages_next_src_next_devtools ==> dir_packages_next_src_client
  dir_packages_next_src_next_devtools --> dir_packages_next_src_shared
  dir_packages_next_src_server -.-> dir_packages_next_src
  dir_packages_next_src_server -.-> dir_packages_next_src_cli
  dir_packages_next_src_server -->|2| dir_packages_next_src_client
  dir_packages_next_src_server -.->|2| dir_packages_next_src_experimental
  dir_packages_next_src_server -.->|2| dir_packages_next_src_export
  dir_packages_next_src_server -.->|11| dir_packages_next_src_lib
  dir_packages_next_src_server -.->|4| dir_packages_next_src_next_devtools
  dir_packages_next_src_server -.->|6| dir_packages_next_src_shared
  dir_packages_next_src_server -->|2| dir_packages_next_src_trace
  dir_packages_next_src_shared -.->|2| dir_packages_next_src_client
  dir_packages_next_src_shared -.-> dir_packages_next_src_next_devtools
  dir_packages_next_src_shared --> dir_packages_next_src_server
  linkStyle 2,12 stroke:#f57c00,stroke-width:2px
  linkStyle 5,10,11,13,14,15,16,17,19,20 stroke:#f57c00,stroke-width:2px
  linkStyle 8 stroke:#d32f2f,stroke-width:3px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class dir_packages_next_src_client,dir_packages_next_src_next_devtools cycle
```
**Execution chain:** packages/next/src/api/app-dynamic.ts → packages/next/src/shared/lib/app-dynamic.tsx → packages/next/src/shared/lib/lazy-dynamic/loadable.tsx → packages/next/src/shared/lib/lazy-dynamic/preload-chunks.tsx → packages/next/src/server/app-render/work-async-storage.external.ts → packages/next/src/server/after/after-context.ts → packages/next/src/server/base-server.ts → packages/next/src/server/route-modules/route-module.ts → packages/next/src/server/lib/router-utils/setup-dev-bundler.ts → packages/next/src/server/dev/hot-reloader-types.ts → packages/next/src/next-devtools/dev-overlay/shared.ts → packages/next/src/next-devtools/dev-overlay/container/errors.tsx → packages/next/src/next-devtools/dev-overlay/components/code-frame/code-frame.tsx → packages/next/src/next-devtools/dev-overlay/components/code-frame/code-frame-shell.tsx → packages/next/src/next-devtools/dev-overlay/components/open-in-editor-button.tsx → packages/next/src/next-devtools/dev-overlay/icons/code.tsx

#### Path Group 2

```mermaid
flowchart LR
  dir_packages_next_src["packages/next/src<br/>1 file"]
  dir_packages_next_src_api["packages/next/src/api<br/>1 file"]
  dir_packages_next_src_cli["packages/next/src/cli<br/>1 file"]
  dir_packages_next_src_client["packages/next/src/client<br/>12 files"]
  dir_packages_next_src_experimental["packages/next/src/experimental<br/>6 files"]
  dir_packages_next_src_export["packages/next/src/export<br/>2 files"]
  dir_packages_next_src_lib["packages/next/src/lib<br/>41 files"]
  dir_packages_next_src_next_devtools["packages/next/src/next-devtools<br/>75 files"]
  dir_packages_next_src_server["packages/next/src/server<br/>118 files"]
  dir_packages_next_src_shared["packages/next/src/shared<br/>12 files"]
  dir_packages_next_src_trace["packages/next/src/trace<br/>8 files"]
  dir_packages_next_src -.-> dir_packages_next_src_client
  dir_packages_next_src -.-> dir_packages_next_src_lib
  dir_packages_next_src --> dir_packages_next_src_server
  dir_packages_next_src_api --> dir_packages_next_src_client
  dir_packages_next_src_cli --> dir_packages_next_src_lib
  dir_packages_next_src_client -->|2| dir_packages_next_src_server
  dir_packages_next_src_client -.->|2| dir_packages_next_src_shared
  dir_packages_next_src_lib --> dir_packages_next_src_server
  dir_packages_next_src_lib --> dir_packages_next_src_shared
  dir_packages_next_src_next_devtools ==> dir_packages_next_src_client
  dir_packages_next_src_next_devtools --> dir_packages_next_src_shared
  dir_packages_next_src_server -.-> dir_packages_next_src
  dir_packages_next_src_server -.-> dir_packages_next_src_cli
  dir_packages_next_src_server -->|2| dir_packages_next_src_client
  dir_packages_next_src_server -.->|2| dir_packages_next_src_experimental
  dir_packages_next_src_server -.->|2| dir_packages_next_src_export
  dir_packages_next_src_server -.->|11| dir_packages_next_src_lib
  dir_packages_next_src_server -.->|4| dir_packages_next_src_next_devtools
  dir_packages_next_src_server -.->|6| dir_packages_next_src_shared
  dir_packages_next_src_server -->|2| dir_packages_next_src_trace
  dir_packages_next_src_shared -.->|2| dir_packages_next_src_client
  dir_packages_next_src_shared -.-> dir_packages_next_src_next_devtools
  linkStyle 2,5,13 stroke:#f57c00,stroke-width:2px
  linkStyle 6,11,12,14,15,16,17,18,20,21 stroke:#f57c00,stroke-width:2px
  linkStyle 9 stroke:#d32f2f,stroke-width:3px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class dir_packages_next_src_client,dir_packages_next_src_next_devtools cycle
```
**Execution chain:** packages/next/src/api/navigation.react-server.ts → packages/next/src/client/components/navigation.react-server.ts → packages/next/src/client/components/redirect.ts → packages/next/src/client/components/server-async-storage.ts → packages/next/src/server/app-render/work-async-storage.external.ts → packages/next/src/server/after/after-context.ts → packages/next/src/server/base-server.ts → packages/next/src/server/route-modules/route-module.ts → packages/next/src/server/lib/router-utils/setup-dev-bundler.ts → packages/next/src/server/dev/hot-reloader-types.ts → packages/next/src/next-devtools/dev-overlay/shared.ts → packages/next/src/next-devtools/dev-overlay/container/errors.tsx → packages/next/src/next-devtools/dev-overlay/components/code-frame/code-frame.tsx → packages/next/src/next-devtools/dev-overlay/components/code-frame/code-frame-shell.tsx → packages/next/src/next-devtools/dev-overlay/components/open-in-editor-button.tsx → packages/next/src/next-devtools/dev-overlay/icons/code.tsx

### Combined Flow (All `types` Paths)

```mermaid
flowchart LR
  dir_apps_bundle_analyzer_lib["apps/bundle-analyzer/lib<br/>5 files"]
  dir_examples_cms_enterspeed_components["examples/cms-enterspeed/components<br/>2 files"]
  dir_examples_cms_enterspeed_pages["examples/cms-enterspeed/pages<br/>2 files"]
  dir_examples_cms_enterspeed_types["examples/cms-enterspeed/types<br/>2 files"]
  dir_examples_cms_kontent_ai_models["examples/cms-kontent-ai/models<br/>7 files"]
  dir_examples_cms_payload["examples/cms-payload<br/>1 file"]
  dir_examples_cms_payload_app["examples/cms-payload/app<br/>3 files"]
  dir_examples_cms_payload_components["examples/cms-payload/components<br/>2 files"]
  dir_examples_cms_prismic_lib["examples/cms-prismic/lib<br/>1 file"]
  dir_examples_cms_prismic_pages["examples/cms-prismic/pages<br/>2 files"]
  dir_examples_cms_umbraco_components["examples/cms-umbraco/components<br/>2 files"]
  dir_examples_cms_umbraco_lib["examples/cms-umbraco/lib<br/>1 file"]
  dir_examples_cms_umbraco_pages["examples/cms-umbraco/pages<br/>2 files"]
  dir_examples_cms_umbraco_types["examples/cms-umbraco/types<br/>4 files"]
  dir_examples_with_expo_typescript["examples/with-expo-typescript<br/>1 file"]
  dir_examples_with_expo_typescript_pages["examples/with-expo-typescript/pages<br/>1 file"]
  dir_examples_with_fingerprintjs_pro_components["examples/with-fingerprintjs-pro/components<br/>1 file"]
  dir_examples_with_fingerprintjs_pro_pages["examples/with-fingerprintjs-pro/pages<br/>1 file"]
  dir_examples_with_msw_mocks["examples/with-msw/mocks<br/>4 files"]
  dir_examples_with_msw_pages["examples/with-msw/pages<br/>2 files"]
  dir_examples_with_mux_video_app["examples/with-mux-video/app<br/>2 files"]
  dir_examples_with_react_md_typescript_components["examples/with-react-md-typescript/components<br/>4 files"]
  dir_examples_with_react_md_typescript_pages["examples/with-react-md-typescript/pages<br/>1 file"]
  dir_examples_with_redis_app["examples/with-redis/app<br/>2 files"]
  dir_examples_with_stripe_typescript_app["examples/with-stripe-typescript/app<br/>3 files"]
  dir_examples_with_typescript_graphql_lib["examples/with-typescript-graphql/lib<br/>7 files"]
  dir_examples_with_typescript_graphql_pages["examples/with-typescript-graphql/pages<br/>2 files"]
  dir_examples_with_typescript_types_pages["examples/with-typescript-types/pages<br/>1 file"]
  dir_examples_with_typescript_types_types["examples/with-typescript-types/types<br/>2 files"]
  dir_examples_with_typescript_components["examples/with-typescript/components<br/>4 files"]
  dir_examples_with_typescript_interfaces["examples/with-typescript/interfaces<br/>1 file"]
  dir_examples_with_typescript_pages["examples/with-typescript/pages<br/>4 files"]
  dir_examples_with_typescript_utils["examples/with-typescript/utils<br/>1 file"]
  dir_examples_with_vercel_blob_pages["examples/with-vercel-blob/pages<br/>2 files"]
  dir_examples_with_vercel_blob_utils["examples/with-vercel-blob/utils<br/>1 file"]
  dir_packages_create_next_app["packages/create-next-app<br/>1 file"]
  dir_packages_create_next_app_templates["packages/create-next-app/templates<br/>2 files"]
  dir_packages_font_src["packages/font/src<br/>3 files"]
  dir_packages_next_routing_src["packages/next-routing/src<br/>2 files"]
  dir_packages_next__storybook["packages/next/.storybook<br/>4 files"]
  dir_packages_next_src["packages/next/src<br/>1173 files"]
  dir_packages_third_parties_src["packages/third-parties/src<br/>3 files"]
  dir_turbopack_crates_turbopack_node["turbopack/crates/turbopack-node<br/>6 files"]
  dir_examples_cms_enterspeed_components -->|2| dir_examples_cms_enterspeed_types
  dir_examples_cms_enterspeed_pages -->|2| dir_examples_cms_enterspeed_components
  dir_examples_cms_enterspeed_pages -->|2| dir_examples_cms_enterspeed_types
  dir_examples_cms_payload_app -->|2| dir_examples_cms_payload_components
  dir_examples_cms_payload_components -->|2| dir_examples_cms_payload
  dir_examples_cms_prismic_pages -->|2| dir_examples_cms_prismic_lib
  dir_examples_cms_umbraco_components -->|4| dir_examples_cms_umbraco_types
  dir_examples_cms_umbraco_lib --> dir_examples_cms_umbraco_types
  dir_examples_cms_umbraco_pages -->|2| dir_examples_cms_umbraco_components
  dir_examples_cms_umbraco_pages -->|2| dir_examples_cms_umbraco_lib
  dir_examples_cms_umbraco_pages -->|2| dir_examples_cms_umbraco_types
  dir_examples_with_expo_typescript --> dir_examples_with_expo_typescript_pages
  dir_examples_with_fingerprintjs_pro_pages -.-> dir_examples_with_fingerprintjs_pro_components
  dir_examples_with_msw_pages -->|2| dir_examples_with_msw_mocks
  dir_examples_with_react_md_typescript_pages --> dir_examples_with_react_md_typescript_components
  dir_examples_with_typescript_graphql_pages -->|2| dir_examples_with_typescript_graphql_lib
  dir_examples_with_typescript_types_pages -.-> dir_examples_with_typescript_types_types
  dir_examples_with_typescript_pages -->|6| dir_examples_with_typescript_components
  dir_examples_with_typescript_pages -->|2| dir_examples_with_typescript_interfaces
  dir_examples_with_typescript_pages -->|2| dir_examples_with_typescript_utils
  dir_examples_with_vercel_blob_pages -.->|2| dir_examples_with_vercel_blob_utils
  dir_packages_create_next_app --> dir_packages_create_next_app_templates
  dir_packages_next__storybook -.->|4| dir_packages_next_src
  dir_packages_next_src -->|22| dir_packages_next__storybook
```

## Feature: `user`

### Representative Paths

#### Path Group 1

```mermaid
flowchart LR
  packages_next_src_api_app_dynamic_ts["packages/next/src/api/app-dynamic.ts"]
  packages_next_src_client_components_app_router_instance_ts["packages/next/src/client/components/app-router-instance.ts"]
  packages_next_src_client_components_router_reducer_fetch_server_response_ts["packages/next/src/client/components/router-reducer/fetch-server-response.ts"]
  packages_next_src_client_components_router_reducer_set_cache_busting_search_param_ts["packages/next/src/client/components/router-reducer/set-cache-busting-search-param.ts"]
  packages_next_src_client_components_use_action_queue_ts["packages/next/src/client/components/use-action-queue.ts"]
  packages_next_src_client_dev_hot_reloader_app_hot_reloader_app_tsx["packages/next/src/client/dev/hot-reloader/app/hot-reloader-app.tsx"]
  packages_next_src_client_dev_hot_reloader_get_socket_url_ts["packages/next/src/client/dev/hot-reloader/get-socket-url.ts"]
  packages_next_src_client_dev_hot_reloader_pages_hot_reloader_pages_ts["packages/next/src/client/dev/hot-reloader/pages/hot-reloader-pages.ts"]
  packages_next_src_client_dev_hot_reloader_pages_websocket_ts["packages/next/src/client/dev/hot-reloader/pages/websocket.ts"]
  packages_next_src_client_dev_hot_reloader_runtime_error_state_ts["packages/next/src/client/dev/hot-reloader/runtime-error-state.ts"]
  packages_next_src_client_dev_hot_reloader_shared_ts["packages/next/src/client/dev/hot-reloader/shared.ts"]
  packages_next_src_client_dev_hot_reloader_turbopack_hot_reloader_common_ts["packages/next/src/client/dev/hot-reloader/turbopack-hot-reloader-common.ts"]
  packages_next_src_client_dev_report_hmr_latency_ts["packages/next/src/client/dev/report-hmr-latency.ts"]
  packages_next_src_client_dev_runtime_error_handler_ts["packages/next/src/client/dev/runtime-error-handler.ts"]
  packages_next_src_client_lib_console_ts["packages/next/src/client/lib/console.ts"]
  packages_next_src_client_react_client_callbacks_on_recoverable_error_ts["packages/next/src/client/react-client-callbacks/on-recoverable-error.ts"]
  packages_next_src_client_react_client_callbacks_report_global_error_ts["packages/next/src/client/react-client-callbacks/report-global-error.ts"]
  packages_next_src_client_router_ts["packages/next/src/client/router.ts"]
  packages_next_src_client_with_router_tsx["packages/next/src/client/with-router.tsx"]
  packages_next_src_next_devtools_dev_overlay_ux_ts["packages/next/src/next-devtools/dev-overlay-ux.ts"]
  packages_next_src_next_devtools_dev_overlay_browser_tsx["packages/next/src/next-devtools/dev-overlay.browser.tsx"]
  packages_next_src_next_devtools_dev_overlay_components_errors_dev_tools_indicator_dev_tools_info_user_preferences_tsx["packages/next/src/next-devtools/dev-overlay/components/errors/dev-tools-indicator/dev-tools-info/user-preferences.tsx"]
  packages_next_src_next_devtools_dev_overlay_components_errors_error_overlay_toolbar_use_restart_server_ts["packages/next/src/next-devtools/dev-overlay/components/errors/error-overlay-toolbar/use-restart-server.ts"]
  packages_next_src_next_devtools_dev_overlay_dev_overlay_tsx["packages/next/src/next-devtools/dev-overlay/dev-overlay.tsx"]
  packages_next_src_next_devtools_dev_overlay_menu_panel_router_tsx["packages/next/src/next-devtools/dev-overlay/menu/panel-router.tsx"]
  packages_next_src_next_devtools_dev_overlay_segment_explorer_trie_ts["packages/next/src/next-devtools/dev-overlay/segment-explorer-trie.ts"]
  packages_next_src_next_devtools_shared_console_error_ts["packages/next/src/next-devtools/shared/console-error.ts"]
  packages_next_src_next_devtools_shared_forward_logs_shared_ts["packages/next/src/next-devtools/shared/forward-logs-shared.ts"]
  packages_next_src_next_devtools_shared_hydration_error_ts["packages/next/src/next-devtools/shared/hydration-error.ts"]
  packages_next_src_next_devtools_shared_react_18_hydration_error_ts["packages/next/src/next-devtools/shared/react-18-hydration-error.ts"]
  packages_next_src_next_devtools_shared_react_19_hydration_error_ts["packages/next/src/next-devtools/shared/react-19-hydration-error.ts"]
  packages_next_src_next_devtools_userspace_app_app_dev_overlay_error_boundary_tsx["packages/next/src/next-devtools/userspace/app/app-dev-overlay-error-boundary.tsx"]
  packages_next_src_next_devtools_userspace_app_errors_replay_ssr_only_errors_tsx["packages/next/src/next-devtools/userspace/app/errors/replay-ssr-only-errors.tsx"]
  packages_next_src_next_devtools_userspace_app_errors_runtime_error_metadata_ts["packages/next/src/next-devtools/userspace/app/errors/runtime-error-metadata.ts"]
  packages_next_src_next_devtools_userspace_app_errors_stitched_error_ts["packages/next/src/next-devtools/userspace/app/errors/stitched-error.ts"]
  packages_next_src_next_devtools_userspace_app_errors_use_error_handler_ts["packages/next/src/next-devtools/userspace/app/errors/use-error-handler.ts"]
  packages_next_src_next_devtools_userspace_app_forward_logs_utils_ts["packages/next/src/next-devtools/userspace/app/forward-logs-utils.ts"]
  packages_next_src_next_devtools_userspace_app_forward_logs_ts["packages/next/src/next-devtools/userspace/app/forward-logs.ts"]
  packages_next_src_next_devtools_userspace_app_segment_explorer_node_tsx["packages/next/src/next-devtools/userspace/app/segment-explorer-node.tsx"]
  packages_next_src_next_devtools_userspace_app_terminal_logging_config_ts["packages/next/src/next-devtools/userspace/app/terminal-logging-config.ts"]
  packages_next_src_next_devtools_userspace_pages_hydration_error_state_ts["packages/next/src/next-devtools/userspace/pages/hydration-error-state.ts"]
  packages_next_src_next_devtools_userspace_pages_pages_dev_overlay_error_boundary_tsx["packages/next/src/next-devtools/userspace/pages/pages-dev-overlay-error-boundary.tsx"]
  packages_next_src_next_devtools_userspace_pages_pages_dev_overlay_setup_tsx["packages/next/src/next-devtools/userspace/pages/pages-dev-overlay-setup.tsx"]
  packages_next_src_next_devtools_userspace_use_app_dev_rendering_indicator_tsx["packages/next/src/next-devtools/userspace/use-app-dev-rendering-indicator.tsx"]
  packages_next_src_server_after_after_context_ts["packages/next/src/server/after/after-context.ts"]
  packages_next_src_server_app_render_app_render_tsx["packages/next/src/server/app-render/app-render.tsx"]
  packages_next_src_server_app_render_work_async_storage_external_ts["packages/next/src/server/app-render/work-async-storage.external.ts"]
  packages_next_src_server_base_server_ts["packages/next/src/server/base-server.ts"]
  packages_next_src_server_client_component_renderer_logger_ts["packages/next/src/server/client-component-renderer-logger.ts"]
  packages_next_src_server_config_shared_ts["packages/next/src/server/config-shared.ts"]
  packages_next_src_server_request_meta_ts["packages/next/src/server/request-meta.ts"]
  packages_next_src_server_route_modules_app_page_module_ts["packages/next/src/server/route-modules/app-page/module.ts"]
  packages_next_src_server_web_exports_index_ts["packages/next/src/server/web/exports/index.ts"]
  packages_next_src_server_web_spec_extension_user_agent_ts["packages/next/src/server/web/spec-extension/user-agent.ts"]
  packages_next_src_shared_lib_allowed_dev_origins_docs_ts["packages/next/src/shared/lib/allowed-dev-origins-docs.ts"]
  packages_next_src_shared_lib_app_dynamic_tsx["packages/next/src/shared/lib/app-dynamic.tsx"]
  packages_next_src_shared_lib_format_webpack_messages_ts["packages/next/src/shared/lib/format-webpack-messages.ts"]
  packages_next_src_shared_lib_lazy_dynamic_loadable_tsx["packages/next/src/shared/lib/lazy-dynamic/loadable.tsx"]
  packages_next_src_shared_lib_lazy_dynamic_preload_chunks_tsx["packages/next/src/shared/lib/lazy-dynamic/preload-chunks.tsx"]
  packages_next_src_shared_lib_mcp_page_metadata_types_ts["packages/next/src/shared/lib/mcp-page-metadata-types.ts"]
  packages_next_src_api_app_dynamic_ts --> packages_next_src_shared_lib_app_dynamic_tsx
  packages_next_src_client_components_app_router_instance_ts --> packages_next_src_client_components_use_action_queue_ts
  packages_next_src_client_components_router_reducer_fetch_server_response_ts ==> packages_next_src_client_dev_hot_reloader_app_hot_reloader_app_tsx
  packages_next_src_client_components_router_reducer_set_cache_busting_search_param_ts -.-> packages_next_src_client_components_router_reducer_fetch_server_response_ts
  packages_next_src_client_components_use_action_queue_ts --> packages_next_src_next_devtools_userspace_use_app_dev_rendering_indicator_tsx
  packages_next_src_client_dev_hot_reloader_app_hot_reloader_app_tsx --> packages_next_src_client_dev_hot_reloader_runtime_error_state_ts
  packages_next_src_client_dev_hot_reloader_app_hot_reloader_app_tsx --> packages_next_src_next_devtools_userspace_app_app_dev_overlay_error_boundary_tsx
  packages_next_src_client_dev_hot_reloader_app_hot_reloader_app_tsx --> packages_next_src_next_devtools_userspace_app_errors_replay_ssr_only_errors_tsx
  packages_next_src_client_dev_hot_reloader_app_hot_reloader_app_tsx --> packages_next_src_next_devtools_userspace_app_errors_use_error_handler_ts
  packages_next_src_client_dev_hot_reloader_pages_hot_reloader_pages_ts --> packages_next_src_client_dev_hot_reloader_pages_websocket_ts
  packages_next_src_client_dev_hot_reloader_pages_hot_reloader_pages_ts --> packages_next_src_client_dev_hot_reloader_shared_ts
  packages_next_src_client_dev_hot_reloader_pages_hot_reloader_pages_ts --> packages_next_src_client_dev_hot_reloader_turbopack_hot_reloader_common_ts
  packages_next_src_client_dev_hot_reloader_pages_hot_reloader_pages_ts --> packages_next_src_client_dev_report_hmr_latency_ts
  packages_next_src_client_dev_hot_reloader_pages_hot_reloader_pages_ts --> packages_next_src_client_dev_runtime_error_handler_ts
  packages_next_src_client_dev_hot_reloader_pages_hot_reloader_pages_ts --> packages_next_src_shared_lib_format_webpack_messages_ts
  packages_next_src_client_dev_hot_reloader_pages_hot_reloader_pages_ts -.-> packages_next_src_shared_lib_mcp_page_metadata_types_ts
  packages_next_src_client_dev_hot_reloader_pages_websocket_ts --> packages_next_src_client_dev_hot_reloader_get_socket_url_ts
  packages_next_src_client_dev_hot_reloader_runtime_error_state_ts -.-> packages_next_src_next_devtools_dev_overlay_browser_tsx
  packages_next_src_client_dev_hot_reloader_shared_ts --> packages_next_src_shared_lib_allowed_dev_origins_docs_ts
  packages_next_src_client_react_client_callbacks_on_recoverable_error_ts --> packages_next_src_client_react_client_callbacks_report_global_error_ts
  packages_next_src_client_router_ts ==> packages_next_src_client_with_router_tsx
  packages_next_src_next_devtools_dev_overlay_ux_ts ==> packages_next_src_next_devtools_dev_overlay_dev_overlay_tsx
  packages_next_src_next_devtools_dev_overlay_browser_tsx ==> packages_next_src_next_devtools_dev_overlay_ux_ts
  packages_next_src_next_devtools_dev_overlay_components_errors_dev_tools_indicator_dev_tools_info_user_preferences_tsx --> packages_next_src_next_devtools_dev_overlay_components_errors_error_overlay_toolbar_use_restart_server_ts
  packages_next_src_next_devtools_dev_overlay_dev_overlay_tsx ==> packages_next_src_next_devtools_dev_overlay_menu_panel_router_tsx
  packages_next_src_next_devtools_dev_overlay_menu_panel_router_tsx ==> packages_next_src_next_devtools_dev_overlay_components_errors_dev_tools_indicator_dev_tools_info_user_preferences_tsx
  packages_next_src_next_devtools_userspace_app_app_dev_overlay_error_boundary_tsx --> packages_next_src_next_devtools_userspace_app_segment_explorer_node_tsx
  packages_next_src_next_devtools_userspace_app_errors_use_error_handler_ts --> packages_next_src_client_lib_console_ts
  packages_next_src_next_devtools_userspace_app_errors_use_error_handler_ts --> packages_next_src_next_devtools_shared_console_error_ts
  packages_next_src_next_devtools_userspace_app_errors_use_error_handler_ts --> packages_next_src_next_devtools_userspace_app_errors_runtime_error_metadata_ts
  packages_next_src_next_devtools_userspace_app_forward_logs_ts --> packages_next_src_next_devtools_shared_forward_logs_shared_ts
  packages_next_src_next_devtools_userspace_app_forward_logs_ts --> packages_next_src_next_devtools_userspace_app_forward_logs_utils_ts
  packages_next_src_next_devtools_userspace_app_forward_logs_ts --> packages_next_src_next_devtools_userspace_app_terminal_logging_config_ts
  packages_next_src_next_devtools_userspace_pages_hydration_error_state_ts -.-> packages_next_src_next_devtools_shared_hydration_error_ts
  packages_next_src_next_devtools_userspace_pages_hydration_error_state_ts --> packages_next_src_next_devtools_shared_react_18_hydration_error_ts
  packages_next_src_next_devtools_userspace_pages_hydration_error_state_ts --> packages_next_src_next_devtools_shared_react_19_hydration_error_ts
  packages_next_src_next_devtools_userspace_pages_pages_dev_overlay_setup_tsx ==> packages_next_src_client_dev_hot_reloader_pages_hot_reloader_pages_ts
  packages_next_src_next_devtools_userspace_pages_pages_dev_overlay_setup_tsx --> packages_next_src_client_react_client_callbacks_on_recoverable_error_ts
  packages_next_src_next_devtools_userspace_pages_pages_dev_overlay_setup_tsx --> packages_next_src_client_router_ts
  packages_next_src_next_devtools_userspace_pages_pages_dev_overlay_setup_tsx --> packages_next_src_next_devtools_userspace_app_errors_stitched_error_ts
  packages_next_src_next_devtools_userspace_pages_pages_dev_overlay_setup_tsx --> packages_next_src_next_devtools_userspace_app_forward_logs_ts
  packages_next_src_next_devtools_userspace_pages_pages_dev_overlay_setup_tsx --> packages_next_src_next_devtools_userspace_pages_hydration_error_state_ts
  packages_next_src_next_devtools_userspace_pages_pages_dev_overlay_setup_tsx --> packages_next_src_next_devtools_userspace_pages_pages_dev_overlay_error_boundary_tsx
  packages_next_src_server_after_after_context_ts -.-> packages_next_src_server_base_server_ts
  packages_next_src_server_app_render_app_render_tsx --> packages_next_src_client_components_app_router_instance_ts
  packages_next_src_server_app_render_work_async_storage_external_ts -.-> packages_next_src_server_after_after_context_ts
  packages_next_src_server_app_render_work_async_storage_external_ts -.-> packages_next_src_server_client_component_renderer_logger_ts
  packages_next_src_server_app_render_work_async_storage_external_ts -.-> packages_next_src_server_config_shared_ts
  packages_next_src_server_base_server_ts --> packages_next_src_client_components_router_reducer_set_cache_busting_search_param_ts
  packages_next_src_server_client_component_renderer_logger_ts -.-> packages_next_src_server_route_modules_app_page_module_ts
  packages_next_src_server_config_shared_ts -.-> packages_next_src_server_request_meta_ts
  packages_next_src_server_request_meta_ts -.-> packages_next_src_next_devtools_userspace_pages_pages_dev_overlay_setup_tsx
  packages_next_src_server_request_meta_ts -.-> packages_next_src_server_web_exports_index_ts
  packages_next_src_server_route_modules_app_page_module_ts --> packages_next_src_server_app_render_app_render_tsx
  packages_next_src_server_web_exports_index_ts --> packages_next_src_server_web_spec_extension_user_agent_ts
  packages_next_src_shared_lib_app_dynamic_tsx --> packages_next_src_shared_lib_lazy_dynamic_loadable_tsx
  packages_next_src_shared_lib_lazy_dynamic_loadable_tsx --> packages_next_src_shared_lib_lazy_dynamic_preload_chunks_tsx
  packages_next_src_shared_lib_lazy_dynamic_preload_chunks_tsx --> packages_next_src_server_app_render_work_async_storage_external_ts
  packages_next_src_shared_lib_mcp_page_metadata_types_ts -.-> packages_next_src_next_devtools_dev_overlay_segment_explorer_trie_ts
  linkStyle 1,5,6,7,8,9,10,11,26,29,38,44,48,53 stroke:#f57c00,stroke-width:2px
  linkStyle 2,20,21,22,24,25,36 stroke:#d32f2f,stroke-width:3px
  linkStyle 3,15,17,43,45,46,47,49,50,51,52,58 stroke:#f57c00,stroke-width:2px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class packages_next_src_client_components_router_reducer_fetch_server_response_ts,packages_next_src_client_dev_hot_reloader_app_hot_reloader_app_tsx,packages_next_src_client_dev_hot_reloader_pages_hot_reloader_pages_ts,packages_next_src_client_router_ts,packages_next_src_client_with_router_tsx,packages_next_src_next_devtools_dev_overlay_ux_ts,packages_next_src_next_devtools_dev_overlay_browser_tsx,packages_next_src_next_devtools_dev_overlay_components_errors_dev_tools_indicator_dev_tools_info_user_preferences_tsx,packages_next_src_next_devtools_dev_overlay_dev_overlay_tsx,packages_next_src_next_devtools_dev_overlay_menu_panel_router_tsx,packages_next_src_next_devtools_userspace_pages_pages_dev_overlay_setup_tsx cycle
```
**Execution chain:** packages/next/src/api/app-dynamic.ts → packages/next/src/shared/lib/app-dynamic.tsx → packages/next/src/shared/lib/lazy-dynamic/loadable.tsx → packages/next/src/shared/lib/lazy-dynamic/preload-chunks.tsx → packages/next/src/server/app-render/work-async-storage.external.ts → packages/next/src/server/after/after-context.ts → packages/next/src/server/base-server.ts → packages/next/src/client/components/router-reducer/set-cache-busting-search-param.ts → packages/next/src/client/components/router-reducer/fetch-server-response.ts → packages/next/src/client/dev/hot-reloader/app/hot-reloader-app.tsx → packages/next/src/client/dev/hot-reloader/runtime-error-state.ts → packages/next/src/next-devtools/dev-overlay.browser.tsx → packages/next/src/next-devtools/dev-overlay-ux.ts → packages/next/src/next-devtools/dev-overlay/dev-overlay.tsx → packages/next/src/next-devtools/dev-overlay/menu/panel-router.tsx → packages/next/src/next-devtools/dev-overlay/components/errors/dev-tools-indicator/dev-tools-info/user-preferences.tsx → packages/next/src/next-devtools/dev-overlay/components/errors/error-overlay-toolbar/use-restart-server.ts

#### Path Group 2

```mermaid
flowchart LR
  packages_next_src_api_navigation_react_server_ts["packages/next/src/api/navigation.react-server.ts"]
  packages_next_src_client_components_app_router_instance_ts["packages/next/src/client/components/app-router-instance.ts"]
  packages_next_src_client_components_navigation_react_server_ts["packages/next/src/client/components/navigation.react-server.ts"]
  packages_next_src_client_components_redirect_ts["packages/next/src/client/components/redirect.ts"]
  packages_next_src_client_components_router_reducer_fetch_server_response_ts["packages/next/src/client/components/router-reducer/fetch-server-response.ts"]
  packages_next_src_client_components_router_reducer_set_cache_busting_search_param_ts["packages/next/src/client/components/router-reducer/set-cache-busting-search-param.ts"]
  packages_next_src_client_components_server_async_storage_ts["packages/next/src/client/components/server-async-storage.ts"]
  packages_next_src_client_components_use_action_queue_ts["packages/next/src/client/components/use-action-queue.ts"]
  packages_next_src_client_dev_hot_reloader_app_hot_reloader_app_tsx["packages/next/src/client/dev/hot-reloader/app/hot-reloader-app.tsx"]
  packages_next_src_client_dev_hot_reloader_get_socket_url_ts["packages/next/src/client/dev/hot-reloader/get-socket-url.ts"]
  packages_next_src_client_dev_hot_reloader_pages_hot_reloader_pages_ts["packages/next/src/client/dev/hot-reloader/pages/hot-reloader-pages.ts"]
  packages_next_src_client_dev_hot_reloader_pages_websocket_ts["packages/next/src/client/dev/hot-reloader/pages/websocket.ts"]
  packages_next_src_client_dev_hot_reloader_runtime_error_state_ts["packages/next/src/client/dev/hot-reloader/runtime-error-state.ts"]
  packages_next_src_client_dev_hot_reloader_shared_ts["packages/next/src/client/dev/hot-reloader/shared.ts"]
  packages_next_src_client_dev_hot_reloader_turbopack_hot_reloader_common_ts["packages/next/src/client/dev/hot-reloader/turbopack-hot-reloader-common.ts"]
  packages_next_src_client_dev_report_hmr_latency_ts["packages/next/src/client/dev/report-hmr-latency.ts"]
  packages_next_src_client_dev_runtime_error_handler_ts["packages/next/src/client/dev/runtime-error-handler.ts"]
  packages_next_src_client_lib_console_ts["packages/next/src/client/lib/console.ts"]
  packages_next_src_client_react_client_callbacks_on_recoverable_error_ts["packages/next/src/client/react-client-callbacks/on-recoverable-error.ts"]
  packages_next_src_client_react_client_callbacks_report_global_error_ts["packages/next/src/client/react-client-callbacks/report-global-error.ts"]
  packages_next_src_client_router_ts["packages/next/src/client/router.ts"]
  packages_next_src_client_with_router_tsx["packages/next/src/client/with-router.tsx"]
  packages_next_src_next_devtools_dev_overlay_ux_ts["packages/next/src/next-devtools/dev-overlay-ux.ts"]
  packages_next_src_next_devtools_dev_overlay_browser_tsx["packages/next/src/next-devtools/dev-overlay.browser.tsx"]
  packages_next_src_next_devtools_dev_overlay_components_errors_dev_tools_indicator_dev_tools_info_user_preferences_tsx["packages/next/src/next-devtools/dev-overlay/components/errors/dev-tools-indicator/dev-tools-info/user-preferences.tsx"]
  packages_next_src_next_devtools_dev_overlay_components_errors_error_overlay_toolbar_use_restart_server_ts["packages/next/src/next-devtools/dev-overlay/components/errors/error-overlay-toolbar/use-restart-server.ts"]
  packages_next_src_next_devtools_dev_overlay_dev_overlay_tsx["packages/next/src/next-devtools/dev-overlay/dev-overlay.tsx"]
  packages_next_src_next_devtools_dev_overlay_menu_panel_router_tsx["packages/next/src/next-devtools/dev-overlay/menu/panel-router.tsx"]
  packages_next_src_next_devtools_dev_overlay_segment_explorer_trie_ts["packages/next/src/next-devtools/dev-overlay/segment-explorer-trie.ts"]
  packages_next_src_next_devtools_shared_console_error_ts["packages/next/src/next-devtools/shared/console-error.ts"]
  packages_next_src_next_devtools_shared_forward_logs_shared_ts["packages/next/src/next-devtools/shared/forward-logs-shared.ts"]
  packages_next_src_next_devtools_shared_hydration_error_ts["packages/next/src/next-devtools/shared/hydration-error.ts"]
  packages_next_src_next_devtools_shared_react_18_hydration_error_ts["packages/next/src/next-devtools/shared/react-18-hydration-error.ts"]
  packages_next_src_next_devtools_shared_react_19_hydration_error_ts["packages/next/src/next-devtools/shared/react-19-hydration-error.ts"]
  packages_next_src_next_devtools_userspace_app_app_dev_overlay_error_boundary_tsx["packages/next/src/next-devtools/userspace/app/app-dev-overlay-error-boundary.tsx"]
  packages_next_src_next_devtools_userspace_app_errors_replay_ssr_only_errors_tsx["packages/next/src/next-devtools/userspace/app/errors/replay-ssr-only-errors.tsx"]
  packages_next_src_next_devtools_userspace_app_errors_runtime_error_metadata_ts["packages/next/src/next-devtools/userspace/app/errors/runtime-error-metadata.ts"]
  packages_next_src_next_devtools_userspace_app_errors_stitched_error_ts["packages/next/src/next-devtools/userspace/app/errors/stitched-error.ts"]
  packages_next_src_next_devtools_userspace_app_errors_use_error_handler_ts["packages/next/src/next-devtools/userspace/app/errors/use-error-handler.ts"]
  packages_next_src_next_devtools_userspace_app_forward_logs_utils_ts["packages/next/src/next-devtools/userspace/app/forward-logs-utils.ts"]
  packages_next_src_next_devtools_userspace_app_forward_logs_ts["packages/next/src/next-devtools/userspace/app/forward-logs.ts"]
  packages_next_src_next_devtools_userspace_app_segment_explorer_node_tsx["packages/next/src/next-devtools/userspace/app/segment-explorer-node.tsx"]
  packages_next_src_next_devtools_userspace_app_terminal_logging_config_ts["packages/next/src/next-devtools/userspace/app/terminal-logging-config.ts"]
  packages_next_src_next_devtools_userspace_pages_hydration_error_state_ts["packages/next/src/next-devtools/userspace/pages/hydration-error-state.ts"]
  packages_next_src_next_devtools_userspace_pages_pages_dev_overlay_error_boundary_tsx["packages/next/src/next-devtools/userspace/pages/pages-dev-overlay-error-boundary.tsx"]
  packages_next_src_next_devtools_userspace_pages_pages_dev_overlay_setup_tsx["packages/next/src/next-devtools/userspace/pages/pages-dev-overlay-setup.tsx"]
  packages_next_src_next_devtools_userspace_use_app_dev_rendering_indicator_tsx["packages/next/src/next-devtools/userspace/use-app-dev-rendering-indicator.tsx"]
  packages_next_src_server_after_after_context_ts["packages/next/src/server/after/after-context.ts"]
  packages_next_src_server_app_render_app_render_tsx["packages/next/src/server/app-render/app-render.tsx"]
  packages_next_src_server_app_render_work_async_storage_external_ts["packages/next/src/server/app-render/work-async-storage.external.ts"]
  packages_next_src_server_base_server_ts["packages/next/src/server/base-server.ts"]
  packages_next_src_server_client_component_renderer_logger_ts["packages/next/src/server/client-component-renderer-logger.ts"]
  packages_next_src_server_config_shared_ts["packages/next/src/server/config-shared.ts"]
  packages_next_src_server_request_meta_ts["packages/next/src/server/request-meta.ts"]
  packages_next_src_server_route_modules_app_page_module_ts["packages/next/src/server/route-modules/app-page/module.ts"]
  packages_next_src_server_web_exports_index_ts["packages/next/src/server/web/exports/index.ts"]
  packages_next_src_server_web_spec_extension_user_agent_ts["packages/next/src/server/web/spec-extension/user-agent.ts"]
  packages_next_src_shared_lib_allowed_dev_origins_docs_ts["packages/next/src/shared/lib/allowed-dev-origins-docs.ts"]
  packages_next_src_shared_lib_format_webpack_messages_ts["packages/next/src/shared/lib/format-webpack-messages.ts"]
  packages_next_src_shared_lib_mcp_page_metadata_types_ts["packages/next/src/shared/lib/mcp-page-metadata-types.ts"]
  packages_next_src_api_navigation_react_server_ts --> packages_next_src_client_components_navigation_react_server_ts
  packages_next_src_client_components_app_router_instance_ts --> packages_next_src_client_components_use_action_queue_ts
  packages_next_src_client_components_navigation_react_server_ts --> packages_next_src_client_components_redirect_ts
  packages_next_src_client_components_redirect_ts --> packages_next_src_client_components_server_async_storage_ts
  packages_next_src_client_components_router_reducer_fetch_server_response_ts ==> packages_next_src_client_dev_hot_reloader_app_hot_reloader_app_tsx
  packages_next_src_client_components_router_reducer_set_cache_busting_search_param_ts -.-> packages_next_src_client_components_router_reducer_fetch_server_response_ts
  packages_next_src_client_components_server_async_storage_ts --> packages_next_src_server_app_render_work_async_storage_external_ts
  packages_next_src_client_components_use_action_queue_ts --> packages_next_src_next_devtools_userspace_use_app_dev_rendering_indicator_tsx
  packages_next_src_client_dev_hot_reloader_app_hot_reloader_app_tsx --> packages_next_src_client_dev_hot_reloader_runtime_error_state_ts
  packages_next_src_client_dev_hot_reloader_app_hot_reloader_app_tsx --> packages_next_src_next_devtools_userspace_app_app_dev_overlay_error_boundary_tsx
  packages_next_src_client_dev_hot_reloader_app_hot_reloader_app_tsx --> packages_next_src_next_devtools_userspace_app_errors_replay_ssr_only_errors_tsx
  packages_next_src_client_dev_hot_reloader_app_hot_reloader_app_tsx --> packages_next_src_next_devtools_userspace_app_errors_use_error_handler_ts
  packages_next_src_client_dev_hot_reloader_pages_hot_reloader_pages_ts --> packages_next_src_client_dev_hot_reloader_pages_websocket_ts
  packages_next_src_client_dev_hot_reloader_pages_hot_reloader_pages_ts --> packages_next_src_client_dev_hot_reloader_shared_ts
  packages_next_src_client_dev_hot_reloader_pages_hot_reloader_pages_ts --> packages_next_src_client_dev_hot_reloader_turbopack_hot_reloader_common_ts
  packages_next_src_client_dev_hot_reloader_pages_hot_reloader_pages_ts --> packages_next_src_client_dev_report_hmr_latency_ts
  packages_next_src_client_dev_hot_reloader_pages_hot_reloader_pages_ts --> packages_next_src_client_dev_runtime_error_handler_ts
  packages_next_src_client_dev_hot_reloader_pages_hot_reloader_pages_ts --> packages_next_src_shared_lib_format_webpack_messages_ts
  packages_next_src_client_dev_hot_reloader_pages_hot_reloader_pages_ts -.-> packages_next_src_shared_lib_mcp_page_metadata_types_ts
  packages_next_src_client_dev_hot_reloader_pages_websocket_ts --> packages_next_src_client_dev_hot_reloader_get_socket_url_ts
  packages_next_src_client_dev_hot_reloader_runtime_error_state_ts -.-> packages_next_src_next_devtools_dev_overlay_browser_tsx
  packages_next_src_client_dev_hot_reloader_shared_ts --> packages_next_src_shared_lib_allowed_dev_origins_docs_ts
  packages_next_src_client_react_client_callbacks_on_recoverable_error_ts --> packages_next_src_client_react_client_callbacks_report_global_error_ts
  packages_next_src_client_router_ts ==> packages_next_src_client_with_router_tsx
  packages_next_src_next_devtools_dev_overlay_ux_ts ==> packages_next_src_next_devtools_dev_overlay_dev_overlay_tsx
  packages_next_src_next_devtools_dev_overlay_browser_tsx ==> packages_next_src_next_devtools_dev_overlay_ux_ts
  packages_next_src_next_devtools_dev_overlay_components_errors_dev_tools_indicator_dev_tools_info_user_preferences_tsx --> packages_next_src_next_devtools_dev_overlay_components_errors_error_overlay_toolbar_use_restart_server_ts
  packages_next_src_next_devtools_dev_overlay_dev_overlay_tsx ==> packages_next_src_next_devtools_dev_overlay_menu_panel_router_tsx
  packages_next_src_next_devtools_dev_overlay_menu_panel_router_tsx ==> packages_next_src_next_devtools_dev_overlay_components_errors_dev_tools_indicator_dev_tools_info_user_preferences_tsx
  packages_next_src_next_devtools_userspace_app_app_dev_overlay_error_boundary_tsx --> packages_next_src_next_devtools_userspace_app_segment_explorer_node_tsx
  packages_next_src_next_devtools_userspace_app_errors_use_error_handler_ts --> packages_next_src_client_lib_console_ts
  packages_next_src_next_devtools_userspace_app_errors_use_error_handler_ts --> packages_next_src_next_devtools_shared_console_error_ts
  packages_next_src_next_devtools_userspace_app_errors_use_error_handler_ts --> packages_next_src_next_devtools_userspace_app_errors_runtime_error_metadata_ts
  packages_next_src_next_devtools_userspace_app_forward_logs_ts --> packages_next_src_next_devtools_shared_forward_logs_shared_ts
  packages_next_src_next_devtools_userspace_app_forward_logs_ts --> packages_next_src_next_devtools_userspace_app_forward_logs_utils_ts
  packages_next_src_next_devtools_userspace_app_forward_logs_ts --> packages_next_src_next_devtools_userspace_app_terminal_logging_config_ts
  packages_next_src_next_devtools_userspace_pages_hydration_error_state_ts -.-> packages_next_src_next_devtools_shared_hydration_error_ts
  packages_next_src_next_devtools_userspace_pages_hydration_error_state_ts --> packages_next_src_next_devtools_shared_react_18_hydration_error_ts
  packages_next_src_next_devtools_userspace_pages_hydration_error_state_ts --> packages_next_src_next_devtools_shared_react_19_hydration_error_ts
  packages_next_src_next_devtools_userspace_pages_pages_dev_overlay_setup_tsx ==> packages_next_src_client_dev_hot_reloader_pages_hot_reloader_pages_ts
  packages_next_src_next_devtools_userspace_pages_pages_dev_overlay_setup_tsx --> packages_next_src_client_react_client_callbacks_on_recoverable_error_ts
  packages_next_src_next_devtools_userspace_pages_pages_dev_overlay_setup_tsx --> packages_next_src_client_router_ts
  packages_next_src_next_devtools_userspace_pages_pages_dev_overlay_setup_tsx --> packages_next_src_next_devtools_userspace_app_errors_stitched_error_ts
  packages_next_src_next_devtools_userspace_pages_pages_dev_overlay_setup_tsx --> packages_next_src_next_devtools_userspace_app_forward_logs_ts
  packages_next_src_next_devtools_userspace_pages_pages_dev_overlay_setup_tsx --> packages_next_src_next_devtools_userspace_pages_hydration_error_state_ts
  packages_next_src_next_devtools_userspace_pages_pages_dev_overlay_setup_tsx --> packages_next_src_next_devtools_userspace_pages_pages_dev_overlay_error_boundary_tsx
  packages_next_src_server_after_after_context_ts -.-> packages_next_src_server_base_server_ts
  packages_next_src_server_app_render_app_render_tsx --> packages_next_src_client_components_app_router_instance_ts
  packages_next_src_server_app_render_work_async_storage_external_ts -.-> packages_next_src_server_after_after_context_ts
  packages_next_src_server_app_render_work_async_storage_external_ts -.-> packages_next_src_server_client_component_renderer_logger_ts
  packages_next_src_server_app_render_work_async_storage_external_ts -.-> packages_next_src_server_config_shared_ts
  packages_next_src_server_base_server_ts --> packages_next_src_client_components_router_reducer_set_cache_busting_search_param_ts
  packages_next_src_server_client_component_renderer_logger_ts -.-> packages_next_src_server_route_modules_app_page_module_ts
  packages_next_src_server_config_shared_ts -.-> packages_next_src_server_request_meta_ts
  packages_next_src_server_request_meta_ts -.-> packages_next_src_next_devtools_userspace_pages_pages_dev_overlay_setup_tsx
  packages_next_src_server_request_meta_ts -.-> packages_next_src_server_web_exports_index_ts
  packages_next_src_server_route_modules_app_page_module_ts --> packages_next_src_server_app_render_app_render_tsx
  packages_next_src_server_web_exports_index_ts --> packages_next_src_server_web_spec_extension_user_agent_ts
  packages_next_src_shared_lib_mcp_page_metadata_types_ts -.-> packages_next_src_next_devtools_dev_overlay_segment_explorer_trie_ts
  linkStyle 1,2,3,6,8,9,10,11,12,13,14,29,32,41,47,51,56 stroke:#f57c00,stroke-width:2px
  linkStyle 4,23,24,25,27,28,39 stroke:#d32f2f,stroke-width:3px
  linkStyle 5,18,20,46,48,49,50,52,53,54,55,58 stroke:#f57c00,stroke-width:2px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class packages_next_src_client_components_router_reducer_fetch_server_response_ts,packages_next_src_client_dev_hot_reloader_app_hot_reloader_app_tsx,packages_next_src_client_dev_hot_reloader_pages_hot_reloader_pages_ts,packages_next_src_client_router_ts,packages_next_src_client_with_router_tsx,packages_next_src_next_devtools_dev_overlay_ux_ts,packages_next_src_next_devtools_dev_overlay_browser_tsx,packages_next_src_next_devtools_dev_overlay_components_errors_dev_tools_indicator_dev_tools_info_user_preferences_tsx,packages_next_src_next_devtools_dev_overlay_dev_overlay_tsx,packages_next_src_next_devtools_dev_overlay_menu_panel_router_tsx,packages_next_src_next_devtools_userspace_pages_pages_dev_overlay_setup_tsx cycle
```
**Execution chain:** packages/next/src/api/navigation.react-server.ts → packages/next/src/client/components/navigation.react-server.ts → packages/next/src/client/components/redirect.ts → packages/next/src/client/components/server-async-storage.ts → packages/next/src/server/app-render/work-async-storage.external.ts → packages/next/src/server/after/after-context.ts → packages/next/src/server/base-server.ts → packages/next/src/client/components/router-reducer/set-cache-busting-search-param.ts → packages/next/src/client/components/router-reducer/fetch-server-response.ts → packages/next/src/client/dev/hot-reloader/app/hot-reloader-app.tsx → packages/next/src/client/dev/hot-reloader/runtime-error-state.ts → packages/next/src/next-devtools/dev-overlay.browser.tsx → packages/next/src/next-devtools/dev-overlay-ux.ts → packages/next/src/next-devtools/dev-overlay/dev-overlay.tsx → packages/next/src/next-devtools/dev-overlay/menu/panel-router.tsx → packages/next/src/next-devtools/dev-overlay/components/errors/dev-tools-indicator/dev-tools-info/user-preferences.tsx → packages/next/src/next-devtools/dev-overlay/components/errors/error-overlay-toolbar/use-restart-server.ts

### Combined Flow (All `user` Paths)

```mermaid
flowchart LR
  dir_bench_basic_app_app["bench/basic-app/app<br/>2 files"]
  dir_evals_evals_agent_021_avoid_fetch_in_effect["evals/evals/agent-021-avoid-fetch-in-effect<br/>2 files"]
  dir_evals_evals_agent_023_avoid_getserversideprops["evals/evals/agent-023-avoid-getserversideprops<br/>2 files"]
  dir_evals_evals_agent_024_avoid_redundant_usestate["evals/evals/agent-024-avoid-redundant-usestate<br/>2 files"]
  dir_examples_api_routes_apollo_server_and_client_auth_apollo["examples/api-routes-apollo-server-and-client-auth/apollo<br/>3 files"]
  dir_examples_api_routes_apollo_server_and_client_auth_lib["examples/api-routes-apollo-server-and-client-auth/lib<br/>1 file"]
  dir_examples_api_routes_apollo_server_and_client_auth_pages["examples/api-routes-apollo-server-and-client-auth/pages<br/>2 files"]
  dir_examples_api_routes_apollo_server_pages["examples/api-routes-apollo-server/pages<br/>2 files"]
  dir_examples_api_routes_apollo_server_shared["examples/api-routes-apollo-server/shared<br/>1 file"]
  dir_examples_api_routes_rest_interfaces["examples/api-routes-rest/interfaces<br/>1 file"]
  dir_examples_api_routes_rest_pages["examples/api-routes-rest/pages<br/>3 files"]
  dir_examples_blog_with_comment_lib["examples/blog-with-comment/lib<br/>2 files"]
  dir_examples_blog_with_comment_pages["examples/blog-with-comment/pages<br/>1 file"]
  dir_examples_cms_payload_app["examples/cms-payload/app<br/>3 files"]
  dir_examples_cms_payload_payload["examples/cms-payload/payload<br/>3 files"]
  dir_examples_with_firebase_context["examples/with-firebase/context<br/>1 file"]
  dir_examples_with_firebase_fetchData["examples/with-firebase/fetchData<br/>1 file"]
  dir_examples_with_firebase_firebase["examples/with-firebase/firebase<br/>2 files"]
  dir_examples_with_firebase_pages["examples/with-firebase/pages<br/>3 files"]
  dir_examples_with_iron_session_cache_components_app["examples/with-iron-session-cache-components/app<br/>3 files"]
  dir_examples_with_magic_lib["examples/with-magic/lib<br/>2 files"]
  dir_examples_with_magic_pages["examples/with-magic/pages<br/>1 file"]
  dir_examples_with_passport_and_next_connect_lib["examples/with-passport-and-next-connect/lib<br/>4 files"]
  dir_examples_with_passport_and_next_connect_middleware["examples/with-passport-and-next-connect/middleware<br/>1 file"]
  dir_examples_with_passport_and_next_connect_pages["examples/with-passport-and-next-connect/pages<br/>2 files"]
  dir_examples_with_passport_lib["examples/with-passport/lib<br/>4 files"]
  dir_examples_with_passport_pages["examples/with-passport/pages<br/>3 files"]
  dir_examples_with_supabase_components["examples/with-supabase/components<br/>3 files"]
  dir_examples_with_typescript_components["examples/with-typescript/components<br/>4 files"]
  dir_examples_with_typescript_interfaces["examples/with-typescript/interfaces<br/>1 file"]
  dir_examples_with_typescript_pages["examples/with-typescript/pages<br/>2 files"]
  dir_examples_with_typescript_utils["examples/with-typescript/utils<br/>1 file"]
  dir_packages_next__storybook["packages/next/.storybook<br/>4 files"]
  dir_packages_next_src["packages/next/src<br/>454 files"]
  dir_examples_api_routes_apollo_server_and_client_auth_apollo --> dir_examples_api_routes_apollo_server_and_client_auth_lib
  dir_examples_api_routes_apollo_server_and_client_auth_pages -->|2| dir_examples_api_routes_apollo_server_and_client_auth_apollo
  dir_examples_api_routes_apollo_server_pages --> dir_examples_api_routes_apollo_server_shared
  dir_examples_api_routes_apollo_server_shared --> dir_examples_api_routes_apollo_server_pages
  dir_examples_api_routes_rest_pages -.->|3| dir_examples_api_routes_rest_interfaces
  dir_examples_blog_with_comment_pages --> dir_examples_blog_with_comment_lib
  dir_examples_cms_payload_app -->|2| dir_examples_cms_payload_payload
  dir_examples_with_firebase_context --> dir_examples_with_firebase_firebase
  dir_examples_with_firebase_fetchData --> dir_examples_with_firebase_firebase
  dir_examples_with_firebase_pages -->|2| dir_examples_with_firebase_context
  dir_examples_with_firebase_pages --> dir_examples_with_firebase_fetchData
  dir_examples_with_magic_pages --> dir_examples_with_magic_lib
  dir_examples_with_passport_and_next_connect_middleware -->|2| dir_examples_with_passport_and_next_connect_lib
  dir_examples_with_passport_and_next_connect_pages -->|2| dir_examples_with_passport_and_next_connect_lib
  dir_examples_with_passport_and_next_connect_pages -->|2| dir_examples_with_passport_and_next_connect_middleware
  dir_examples_with_passport_pages -->|4| dir_examples_with_passport_lib
  dir_examples_with_typescript_pages -->|4| dir_examples_with_typescript_components
  dir_examples_with_typescript_pages -->|2| dir_examples_with_typescript_interfaces
  dir_examples_with_typescript_pages -->|2| dir_examples_with_typescript_utils
  dir_packages_next__storybook -.->|6| dir_packages_next_src
  dir_packages_next_src -->|24| dir_packages_next__storybook
```

## Feature: `util`

### Representative Paths

#### Path Group 1

```mermaid
flowchart LR
  dir_packages_next_src["packages/next/src<br/>1 file"]
  dir_packages_next_src_api["packages/next/src/api<br/>1 file"]
  dir_packages_next_src_cli["packages/next/src/cli<br/>2 files"]
  dir_packages_next_src_client["packages/next/src/client<br/>22 files"]
  dir_packages_next_src_lib["packages/next/src/lib<br/>33 files"]
  dir_packages_next_src_next_devtools["packages/next/src/next-devtools<br/>96 files"]
  dir_packages_next_src_server["packages/next/src/server<br/>157 files"]
  dir_packages_next_src_shared["packages/next/src/shared<br/>80 files"]
  dir_packages_next_src_telemetry["packages/next/src/telemetry<br/>10 files"]
  dir_packages_next_src_trace["packages/next/src/trace<br/>3 files"]
  dir_packages_next_src --> dir_packages_next_src_server
  dir_packages_next_src_api --> dir_packages_next_src_shared
  dir_packages_next_src_cli -->|4| dir_packages_next_src_lib
  dir_packages_next_src_cli -->|2| dir_packages_next_src_server
  dir_packages_next_src_client -.-> dir_packages_next_src_next_devtools
  dir_packages_next_src_client -->|2| dir_packages_next_src_shared
  dir_packages_next_src_lib -.-> dir_packages_next_src_cli
  dir_packages_next_src_lib -->|2| dir_packages_next_src_telemetry
  dir_packages_next_src_next_devtools --> dir_packages_next_src_shared
  dir_packages_next_src_server -.-> dir_packages_next_src
  dir_packages_next_src_server -.-> dir_packages_next_src_cli
  dir_packages_next_src_server -->|2| dir_packages_next_src_client
  dir_packages_next_src_server -.->|13| dir_packages_next_src_lib
  dir_packages_next_src_server -.->|12| dir_packages_next_src_next_devtools
  dir_packages_next_src_server -.->|47| dir_packages_next_src_shared
  dir_packages_next_src_server -->|2| dir_packages_next_src_telemetry
  dir_packages_next_src_server -->|2| dir_packages_next_src_trace
  dir_packages_next_src_shared -.->|11| dir_packages_next_src_client
  dir_packages_next_src_shared -->|2| dir_packages_next_src_lib
  dir_packages_next_src_shared -->|2| dir_packages_next_src_server
  dir_packages_next_src_trace --> dir_packages_next_src_lib
  linkStyle 0,3,11,15 stroke:#f57c00,stroke-width:2px
  linkStyle 4,6,9,10,12,13,14,17 stroke:#f57c00,stroke-width:2px
```
**Execution chain:** packages/next/src/api/app-dynamic.ts → packages/next/src/shared/lib/app-dynamic.tsx → packages/next/src/shared/lib/lazy-dynamic/loadable.tsx → packages/next/src/shared/lib/lazy-dynamic/preload-chunks.tsx → packages/next/src/server/app-render/work-async-storage.external.ts → packages/next/src/server/after/after-context.ts → packages/next/src/server/base-server.ts → packages/next/src/client/components/router-reducer/set-cache-busting-search-param.ts → packages/next/src/client/components/router-reducer/fetch-server-response.ts → packages/next/src/client/dev/hot-reloader/app/hot-reloader-app.tsx → packages/next/src/client/dev/hot-reloader/runtime-error-state.ts → packages/next/src/next-devtools/dev-overlay.browser.tsx → packages/next/src/next-devtools/dev-overlay-ux.ts → packages/next/src/next-devtools/dev-overlay/dev-overlay.tsx → packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/devtools-indicator.tsx → packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/next-logo.tsx → packages/next/src/next-devtools/dev-overlay/utils/indicator-metrics.ts

#### Path Group 2

```mermaid
flowchart LR
  dir_packages_next_src["packages/next/src<br/>1 file"]
  dir_packages_next_src_api["packages/next/src/api<br/>1 file"]
  dir_packages_next_src_cli["packages/next/src/cli<br/>2 files"]
  dir_packages_next_src_client["packages/next/src/client<br/>26 files"]
  dir_packages_next_src_lib["packages/next/src/lib<br/>33 files"]
  dir_packages_next_src_next_devtools["packages/next/src/next-devtools<br/>96 files"]
  dir_packages_next_src_server["packages/next/src/server<br/>158 files"]
  dir_packages_next_src_shared["packages/next/src/shared<br/>81 files"]
  dir_packages_next_src_telemetry["packages/next/src/telemetry<br/>10 files"]
  dir_packages_next_src_trace["packages/next/src/trace<br/>3 files"]
  dir_packages_next_src --> dir_packages_next_src_server
  dir_packages_next_src_api --> dir_packages_next_src_client
  dir_packages_next_src_cli -->|4| dir_packages_next_src_lib
  dir_packages_next_src_cli -->|2| dir_packages_next_src_server
  dir_packages_next_src_client -.-> dir_packages_next_src_next_devtools
  dir_packages_next_src_client -->|3| dir_packages_next_src_server
  dir_packages_next_src_client -->|2| dir_packages_next_src_shared
  dir_packages_next_src_lib -.-> dir_packages_next_src_cli
  dir_packages_next_src_lib -->|2| dir_packages_next_src_telemetry
  dir_packages_next_src_next_devtools --> dir_packages_next_src_shared
  dir_packages_next_src_server -.-> dir_packages_next_src
  dir_packages_next_src_server -.-> dir_packages_next_src_cli
  dir_packages_next_src_server -->|2| dir_packages_next_src_client
  dir_packages_next_src_server -.->|13| dir_packages_next_src_lib
  dir_packages_next_src_server -.->|12| dir_packages_next_src_next_devtools
  dir_packages_next_src_server -.->|50| dir_packages_next_src_shared
  dir_packages_next_src_server -->|2| dir_packages_next_src_telemetry
  dir_packages_next_src_server -->|2| dir_packages_next_src_trace
  dir_packages_next_src_shared -.->|11| dir_packages_next_src_client
  dir_packages_next_src_shared -->|2| dir_packages_next_src_lib
  dir_packages_next_src_shared --> dir_packages_next_src_server
  dir_packages_next_src_trace --> dir_packages_next_src_lib
  linkStyle 0,3,5,12,16 stroke:#f57c00,stroke-width:2px
  linkStyle 4,7,10,11,13,14,15,18 stroke:#f57c00,stroke-width:2px
```
**Execution chain:** packages/next/src/api/navigation.react-server.ts → packages/next/src/client/components/navigation.react-server.ts → packages/next/src/client/components/redirect.ts → packages/next/src/client/components/server-async-storage.ts → packages/next/src/server/app-render/work-async-storage.external.ts → packages/next/src/server/after/after-context.ts → packages/next/src/server/base-server.ts → packages/next/src/client/components/router-reducer/set-cache-busting-search-param.ts → packages/next/src/client/components/router-reducer/fetch-server-response.ts → packages/next/src/client/dev/hot-reloader/app/hot-reloader-app.tsx → packages/next/src/client/dev/hot-reloader/runtime-error-state.ts → packages/next/src/next-devtools/dev-overlay.browser.tsx → packages/next/src/next-devtools/dev-overlay-ux.ts → packages/next/src/next-devtools/dev-overlay/dev-overlay.tsx → packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/devtools-indicator.tsx → packages/next/src/next-devtools/dev-overlay/components/devtools-indicator/next-logo.tsx → packages/next/src/next-devtools/dev-overlay/utils/indicator-metrics.ts

### Combined Flow (All `util` Paths)

```mermaid
flowchart LR
  dir_apps_bundle_analyzer_lib["apps/bundle-analyzer/lib<br/>6 files"]
  dir_bench_basic_app_app["bench/basic-app/app<br/>6 files"]
  dir_evals_evals_agent_059_bundle_optimizer_next_dynamic["evals/evals/agent-059-bundle-optimizer-next-dynamic<br/>1 file"]
  dir_evals_evals_agent_060_bundle_optimizer_rsc_markdown["evals/evals/agent-060-bundle-optimizer-rsc-markdown<br/>1 file"]
  dir_evals_evals_agent_061_bundle_optimizer_dedupe_packages["evals/evals/agent-061-bundle-optimizer-dedupe-packages<br/>1 file"]
  dir_evals_lib["evals/lib<br/>1 file"]
  dir_evals_lib_bundle_optimizer["evals/lib/bundle-optimizer<br/>2 files"]
  dir_examples_api_routes_middleware_pages["examples/api-routes-middleware/pages<br/>1 file"]
  dir_examples_api_routes_middleware_utils["examples/api-routes-middleware/utils<br/>1 file"]
  dir_examples_cms_agilitycms_lib["examples/cms-agilitycms/lib<br/>5 files"]
  dir_examples_cms_agilitycms_pages["examples/cms-agilitycms/pages<br/>3 files"]
  dir_examples_cms_payload_app["examples/cms-payload/app<br/>3 files"]
  dir_examples_cms_payload_components["examples/cms-payload/components<br/>1 file"]
  dir_examples_cms_payload_payload["examples/cms-payload/payload<br/>7 files"]
  dir_examples_cms_payload_utilities["examples/cms-payload/utilities<br/>1 file"]
  dir_examples_cms_sitecore_xmcloud_scripts["examples/cms-sitecore-xmcloud/scripts<br/>3 files"]
  dir_examples_with_couchbase_pages["examples/with-couchbase/pages<br/>1 file"]
  dir_examples_with_couchbase_util["examples/with-couchbase/util<br/>1 file"]
  dir_examples_with_firebase_cloud_messaging_pages["examples/with-firebase-cloud-messaging/pages<br/>1 file"]
  dir_examples_with_firebase_cloud_messaging_utils["examples/with-firebase-cloud-messaging/utils<br/>1 file"]
  dir_examples_with_neo4j_pages["examples/with-neo4j/pages<br/>3 files"]
  dir_examples_with_neo4j_util["examples/with-neo4j/util<br/>1 file"]
  dir_examples_with_react_ga4_pages["examples/with-react-ga4/pages<br/>1 file"]
  dir_examples_with_react_ga4_utils["examples/with-react-ga4/utils<br/>1 file"]
  dir_examples_with_stencil_packages["examples/with-stencil/packages<br/>2 files"]
  dir_examples_with_supabase_lib["examples/with-supabase/lib<br/>2 files"]
  dir_examples_with_typescript_pages["examples/with-typescript/pages<br/>2 files"]
  dir_examples_with_typescript_utils["examples/with-typescript/utils<br/>1 file"]
  dir_examples_with_vercel_blob_components["examples/with-vercel-blob/components<br/>3 files"]
  dir_examples_with_vercel_blob_pages["examples/with-vercel-blob/pages<br/>2 files"]
  dir_examples_with_vercel_blob_utils["examples/with-vercel-blob/utils<br/>6 files"]
  dir_examples_with_web_worker["examples/with-web-worker<br/>1 file"]
  dir_examples_with_web_worker_utils["examples/with-web-worker/utils<br/>1 file"]
  dir_packages_eslint_plugin_next_src["packages/eslint-plugin-next/src<br/>7 files"]
  dir_packages_next_codemod_bin["packages/next-codemod/bin<br/>2 files"]
  dir_packages_next_codemod_lib["packages/next-codemod/lib<br/>1 file"]
  dir_packages_next_codemod_transforms["packages/next-codemod/transforms<br/>10 files"]
  dir_packages_next__storybook["packages/next/.storybook<br/>4 files"]
  dir_packages_next_src["packages/next/src<br/>1170 files"]
  dir_packages_react_refresh_utils["packages/react-refresh-utils<br/>3 files"]
  dir_packages_react_refresh_utils_internal["packages/react-refresh-utils/internal<br/>3 files"]
  dir_scripts["scripts<br/>10 files"]
  dir_scripts_github_utils["scripts/github-utils<br/>1 file"]
  dir_scripts_pack_utils["scripts/pack-utils<br/>1 file"]
  dir_turbopack_crates_turbopack_node["turbopack/crates/turbopack-node<br/>2 files"]
  dir_evals_evals_agent_059_bundle_optimizer_next_dynamic --> dir_evals_lib_bundle_optimizer
  dir_evals_evals_agent_060_bundle_optimizer_rsc_markdown --> dir_evals_lib_bundle_optimizer
  dir_evals_evals_agent_061_bundle_optimizer_dedupe_packages --> dir_evals_lib_bundle_optimizer
  dir_evals_lib_bundle_optimizer --> dir_evals_lib
  dir_examples_api_routes_middleware_pages --> dir_examples_api_routes_middleware_utils
  dir_examples_cms_agilitycms_pages -->|2| dir_examples_cms_agilitycms_lib
  dir_examples_cms_payload_app --> dir_examples_cms_payload_components
  dir_examples_cms_payload_app -->|2| dir_examples_cms_payload_payload
  dir_examples_cms_payload_components --> dir_examples_cms_payload_utilities
  dir_examples_with_couchbase_pages --> dir_examples_with_couchbase_util
  dir_examples_with_firebase_cloud_messaging_pages --> dir_examples_with_firebase_cloud_messaging_utils
  dir_examples_with_neo4j_pages -->|3| dir_examples_with_neo4j_util
  dir_examples_with_react_ga4_pages --> dir_examples_with_react_ga4_utils
  dir_examples_with_typescript_pages -->|2| dir_examples_with_typescript_utils
  dir_examples_with_vercel_blob_components -->|4| dir_examples_with_vercel_blob_utils
  dir_examples_with_vercel_blob_pages -->|2| dir_examples_with_vercel_blob_components
  dir_examples_with_vercel_blob_pages -.->|5| dir_examples_with_vercel_blob_utils
  dir_examples_with_web_worker --> dir_examples_with_web_worker_utils
  dir_packages_next_codemod_bin --> dir_packages_next_codemod_lib
  dir_packages_next_codemod_transforms -->|3| dir_packages_next_codemod_lib
  dir_packages_next__storybook -.->|9| dir_packages_next_src
  dir_packages_next_src -->|25| dir_packages_next__storybook
  dir_packages_react_refresh_utils -->|2| dir_packages_react_refresh_utils_internal
  dir_packages_react_refresh_utils_internal -.-> dir_packages_react_refresh_utils
  dir_scripts -->|3| dir_scripts_github_utils
  dir_scripts --> dir_scripts_pack_utils
```

---

<sub>Generated by [GNOST](https://gnost.readthedocs.io) 0.12.0rc1. Try it on your own code: `npx gnost-cli onboard .`</sub>
