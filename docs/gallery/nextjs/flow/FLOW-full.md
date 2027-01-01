# Full Execution Flow

```mermaid
flowchart TD
  dir__root_["(root)<br/>4 files"]
  dir__agents_skills[".agents/skills<br/>13 files"]
  dir__github_actions[".github/actions<br/>3 files"]
  dir_apps_bundle_analyzer["apps/bundle-analyzer<br/>20 files"]
  dir_bench_basic_app["bench/basic-app<br/>191 files"]
  dir_bench_dev_validation["bench/dev-validation<br/>4 files"]
  dir_bench_heavy_npm_deps["bench/heavy-npm-deps<br/>2 files"]
  dir_bench_module_cost["bench/module-cost<br/>10 files"]
  dir_bench_nested_deps_app_router["bench/nested-deps-app-router<br/>2 files"]
  dir_bench_nested_deps_app_router_many_pages["bench/nested-deps-app-router-many-pages<br/>2 files"]
  dir_crates_next_api["crates/next-api<br/>6 files"]
  dir_evals_evals["evals/evals<br/>65 files"]
  dir_evals_lib["evals/lib<br/>8 files"]
  dir_evals_metrics["evals/metrics<br/>2 files"]
  dir_evals_next_upgrade["evals/next-upgrade<br/>14 files"]
  dir_examples_active_class_name["examples/active-class-name<br/>6 files"]
  dir_examples_api_routes_apollo_server["examples/api-routes-apollo-server<br/>4 files"]
  dir_examples_api_routes_apollo_server_and_client["examples/api-routes-apollo-server-and-client<br/>7 files"]
  dir_examples_api_routes_apollo_server_and_client_auth["examples/api-routes-apollo-server-and-client-auth<br/>13 files"]
  dir_examples_api_routes_middleware["examples/api-routes-middleware<br/>2 files"]
  dir_examples_api_routes_rest["examples/api-routes-rest<br/>5 files"]
  dir_examples_auth["examples/auth<br/>2 files"]
  dir_examples_auth0["examples/auth0<br/>8 files"]
  dir_examples_blog_starter["examples/blog-starter<br/>11 files"]
  dir_examples_blog_with_comment["examples/blog-with-comment<br/>21 files"]
  dir_examples_cache_handler_redis["examples/cache-handler-redis<br/>4 files"]
  dir_examples_cache_handler_redis_turbo["examples/cache-handler-redis-turbo<br/>7 files"]
  dir_examples_cms_agilitycms["examples/cms-agilitycms<br/>32 files"]
  dir_examples_cms_builder_io["examples/cms-builder-io<br/>17 files"]
  dir_examples_cms_buttercms["examples/cms-buttercms<br/>13 files"]
  dir_examples_cms_contentful["examples/cms-contentful<br/>7 files"]
  dir_examples_cms_cosmic["examples/cms-cosmic<br/>13 files"]
  dir_examples_cms_datocms["examples/cms-datocms<br/>13 files"]
  dir_examples_cms_dotcms["examples/cms-dotcms<br/>11 files"]
  dir_examples_cms_drupal["examples/cms-drupal<br/>22 files"]
  dir_examples_cms_enterspeed["examples/cms-enterspeed<br/>25 files"]
  dir_examples_cms_ghost["examples/cms-ghost<br/>15 files"]
  dir_examples_cms_graphcms["examples/cms-graphcms<br/>18 files"]
  dir_examples_cms_kontent_ai["examples/cms-kontent-ai<br/>41 files"]
  dir_examples_cms_makeswift["examples/cms-makeswift<br/>2 files"]
  dir_examples_cms_payload["examples/cms-payload<br/>66 files"]
  dir_examples_cms_plasmic["examples/cms-plasmic<br/>3 files"]
  dir_examples_cms_prepr["examples/cms-prepr<br/>15 files"]
  dir_examples_cms_prismic["examples/cms-prismic<br/>30 files"]
  dir_examples_cms_sanity["examples/cms-sanity<br/>14 files"]
  dir_examples_cms_sitecore_xmcloud["examples/cms-sitecore-xmcloud<br/>22 files"]
  dir_examples_cms_sitefinity["examples/cms-sitefinity<br/>22 files"]
  dir_examples_cms_storyblok["examples/cms-storyblok<br/>13 files"]
  dir_examples_cms_takeshape["examples/cms-takeshape<br/>23 files"]
  dir_examples_cms_tina["examples/cms-tina<br/>25 files"]
  dir_examples_cms_umbraco["examples/cms-umbraco<br/>26 files"]
  dir_examples_cms_umbraco_heartcore["examples/cms-umbraco-heartcore<br/>18 files"]
  dir_examples_cms_webiny["examples/cms-webiny<br/>23 files"]
  dir_examples_cms_wordpress["examples/cms-wordpress<br/>4 files"]
  dir_examples_convex["examples/convex<br/>4 files"]
  dir_examples_eve["examples/eve<br/>7 files"]
  dir_examples_i18n_routing["examples/i18n-routing<br/>6 files"]
  dir_examples_i18n_routing_pages["examples/i18n-routing-pages<br/>5 files"]
  dir_examples_image_component["examples/image-component<br/>9 files"]
  dir_examples_image_secure_compute["examples/image-secure-compute<br/>2 files"]
  dir_examples_prisma_postgres["examples/prisma-postgres<br/>2 files"]
  dir_examples_with_ably["examples/with-ably<br/>3 files"]
  dir_examples_with_algolia_react_instantsearch["examples/with-algolia-react-instantsearch<br/>3 files"]
  dir_examples_with_ant_design["examples/with-ant-design<br/>4 files"]
  dir_examples_with_apivideo["examples/with-apivideo<br/>4 files"]
  dir_examples_with_azure_cosmos["examples/with-azure-cosmos<br/>2 files"]
  dir_examples_with_chakra_ui["examples/with-chakra-ui<br/>9 files"]
  dir_examples_with_clerk["examples/with-clerk<br/>2 files"]
  dir_examples_with_compiled_css["examples/with-compiled-css<br/>4 files"]
  dir_examples_with_couchbase["examples/with-couchbase<br/>2 files"]
  dir_examples_with_cypress["examples/with-cypress<br/>6 files"]
  dir_examples_with_dynamic_import["examples/with-dynamic-import<br/>7 files"]
  dir_examples_with_edgedb["examples/with-edgedb<br/>12 files"]
  dir_examples_with_emotion["examples/with-emotion<br/>3 files"]
  dir_examples_with_expo_typescript["examples/with-expo-typescript<br/>2 files"]
  dir_examples_with_facebook_pixel["examples/with-facebook-pixel<br/>7 files"]
  dir_examples_with_fela["examples/with-fela<br/>4 files"]
  dir_examples_with_fingerprintjs_pro["examples/with-fingerprintjs-pro<br/>12 files"]
  dir_examples_with_firebase["examples/with-firebase<br/>7 files"]
  dir_examples_with_firebase_cloud_messaging["examples/with-firebase-cloud-messaging<br/>2 files"]
  dir_examples_with_firebase_hosting["examples/with-firebase-hosting<br/>6 files"]
  dir_examples_with_flow["examples/with-flow<br/>4 files"]
  dir_examples_with_formspree["examples/with-formspree<br/>2 files"]
  dir_examples_with_framer_motion["examples/with-framer-motion<br/>5 files"]
  dir_examples_with_google_analytics["examples/with-google-analytics<br/>5 files"]
  dir_examples_with_graphql_hooks["examples/with-graphql-hooks<br/>3 files"]
  dir_examples_with_gsap["examples/with-gsap<br/>4 files"]
  dir_examples_with_hls_js["examples/with-hls-js<br/>2 files"]
  dir_examples_with_i18n_next_intl["examples/with-i18n-next-intl<br/>5 files"]
  dir_examples_with_iron_session_cache_components["examples/with-iron-session-cache-components<br/>6 files"]
  dir_examples_with_jotai["examples/with-jotai<br/>2 files"]
  dir_examples_with_kea["examples/with-kea<br/>2 files"]
  dir_examples_with_knex["examples/with-knex<br/>3 files"]
  dir_examples_with_lingui["examples/with-lingui<br/>4 files"]
  dir_examples_with_magic["examples/with-magic<br/>13 files"]
  dir_examples_with_mantine["examples/with-mantine<br/>3 files"]
  dir_examples_with_mobx["examples/with-mobx<br/>9 files"]
  dir_examples_with_mobx_state_tree["examples/with-mobx-state-tree<br/>8 files"]
  dir_examples_with_mongodb["examples/with-mongodb<br/>2 files"]
  dir_examples_with_mongodb_mongoose["examples/with-mongodb-mongoose<br/>5 files"]
  dir_examples_with_msw["examples/with-msw<br/>7 files"]
  dir_examples_with_mux_video["examples/with-mux-video<br/>11 files"]
  dir_examples_with_mysql["examples/with-mysql<br/>2 files"]
  dir_examples_with_neo4j["examples/with-neo4j<br/>12 files"]
  dir_examples_with_next_seo["examples/with-next-seo<br/>2 files"]
  dir_examples_with_opentelemetry["examples/with-opentelemetry<br/>4 files"]
  dir_examples_with_overmind["examples/with-overmind<br/>6 files"]
  dir_examples_with_passport["examples/with-passport<br/>16 files"]
  dir_examples_with_passport_and_next_connect["examples/with-passport-and-next-connect<br/>16 files"]
  dir_examples_with_portals["examples/with-portals<br/>3 files"]
  dir_examples_with_prefetching["examples/with-prefetching<br/>2 files"]
  dir_examples_with_react_ga4["examples/with-react-ga4<br/>2 files"]
  dir_examples_with_react_intl["examples/with-react-intl<br/>6 files"]
  dir_examples_with_react_md_typescript["examples/with-react-md-typescript<br/>5 files"]
  dir_examples_with_redis["examples/with-redis<br/>4 files"]
  dir_examples_with_redux["examples/with-redux<br/>12 files"]
  dir_examples_with_relay_modern["examples/with-relay-modern<br/>6 files"]
  dir_examples_with_route_as_modal["examples/with-route-as-modal<br/>6 files"]
  dir_examples_with_sfcc["examples/with-sfcc<br/>7 files"]
  dir_examples_with_stencil["examples/with-stencil<br/>2 files"]
  dir_examples_with_storybook["examples/with-storybook<br/>6 files"]
  dir_examples_with_stripe_typescript["examples/with-stripe-typescript<br/>3 files"]
  dir_examples_with_styled_components["examples/with-styled-components<br/>4 files"]
  dir_examples_with_styled_jsx["examples/with-styled-jsx<br/>2 files"]
  dir_examples_with_supabase["examples/with-supabase<br/>17 files"]
  dir_examples_with_three_js["examples/with-three-js<br/>4 files"]
  dir_examples_with_turso["examples/with-turso<br/>5 files"]
  dir_examples_with_typescript["examples/with-typescript<br/>10 files"]
  dir_examples_with_typescript_graphql["examples/with-typescript-graphql<br/>9 files"]
  dir_examples_with_typescript_types["examples/with-typescript-types<br/>3 files"]
  dir_examples_with_urql["examples/with-urql<br/>3 files"]
  dir_examples_with_vanilla_extract["examples/with-vanilla-extract<br/>10 files"]
  dir_examples_with_vercel_blob["examples/with-vercel-blob<br/>14 files"]
  dir_examples_with_videojs["examples/with-videojs<br/>3 files"]
  dir_examples_with_web_worker["examples/with-web-worker<br/>2 files"]
  dir_examples_with_webassembly["examples/with-webassembly<br/>2 files"]
  dir_examples_with_xstate["examples/with-xstate<br/>5 files"]
  dir_examples_with_zones["examples/with-zones<br/>2 files"]
  dir_examples_with_zustand["examples/with-zustand<br/>6 files"]
  dir_examples_workflow["examples/workflow<br/>4 files"]
  dir_packages_create_next_app["packages/create-next-app<br/>15 files"]
  dir_packages_eslint_config_next["packages/eslint-config-next<br/>4 files"]
  dir_packages_eslint_plugin_internal["packages/eslint-plugin-internal<br/>5 files"]
  dir_packages_eslint_plugin_next["packages/eslint-plugin-next<br/>27 files"]
  dir_packages_font["packages/font<br/>23 files"]
  dir_packages_next["packages/next<br/>1806 files"]
  dir_packages_next_codemod["packages/next-codemod<br/>39 files"]
  dir_packages_next_mcp["packages/next-mcp<br/>5 files"]
  dir_packages_next_playwright["packages/next-playwright<br/>2 files"]
  dir_packages_next_routing["packages/next-routing<br/>8 files"]
  dir_packages_react_refresh_utils["packages/react-refresh-utils<br/>6 files"]
  dir_packages_third_parties["packages/third-parties<br/>7 files"]
  dir_scripts["scripts<br/>31 files"]
  dir_scripts_github_utils["scripts/github-utils<br/>1 file"]
  dir_scripts_pack_utils["scripts/pack-utils<br/>1 file"]
  dir_scripts_storm["scripts/storm<br/>5 files"]
  dir_scripts_wasi_test_host["scripts/wasi-test-host<br/>4 files"]
  dir_turbo_generators["turbo/generators<br/>2 files"]
  dir_turbopack_benchmark_apps["turbopack/benchmark-apps<br/>23 files"]
  dir_turbopack_crates["turbopack/crates<br/>16 files"]
  dir__root_ -->|3| dir_evals_lib
  dir__root_ --> dir_scripts
  dir__root_ --> dir_scripts_storm
  dir__github_actions --> dir_scripts
  dir_evals_evals -->|6| dir_evals_lib
  dir_evals_evals -->|2| dir_packages_next_playwright
  dir_evals_metrics --> dir_evals_evals
  dir_evals_metrics -->|2| dir_evals_lib
  dir_evals_next_upgrade -->|2| dir_evals_lib
  dir_evals_next_upgrade --> dir_scripts
  dir_scripts -->|3| dir_scripts_github_utils
  dir_scripts --> dir_scripts_pack_utils
```

> Grouped by folder to stay readable: 160 folders; numbers on arrows count the file-level imports they stand for.

# Detail by folder

The diagram above groups files by folder. These show the files inside the biggest folders.

## `packages/next` (1806 files)

```mermaid
flowchart TD
  dir_packages_next["packages/next<br/>8 files"]
  dir_packages_next__storybook["packages/next/.storybook<br/>1 file"]
  dir_packages_next__storybook_decorators["packages/next/.storybook/decorators<br/>3 files"]
  dir_packages_next__storybook_fixtures["packages/next/.storybook/fixtures<br/>1 file"]
  dir_packages_next_src["packages/next/src<br/>1 file"]
  dir_packages_next_src_api["packages/next/src/api<br/>24 files"]
  dir_packages_next_src_bin["packages/next/src/bin<br/>1 file"]
  dir_packages_next_src_bundles["packages/next/src/bundles<br/>22 files"]
  dir_packages_next_src_cli["packages/next/src/cli<br/>22 files"]
  dir_packages_next_src_client["packages/next/src/client<br/>189 files"]
  dir_packages_next_src_compiled["packages/next/src/compiled<br/>420 files"]
  dir_packages_next_src_diagnostics["packages/next/src/diagnostics<br/>1 file"]
  dir_packages_next_src_experimental["packages/next/src/experimental<br/>22 files"]
  dir_packages_next_src_export["packages/next/src/export<br/>19 files"]
  dir_packages_next_src_lib["packages/next/src/lib<br/>155 files"]
  dir_packages_next_src_next_devtools["packages/next/src/next-devtools<br/>188 files"]
  dir_packages_next_src_pages["packages/next/src/pages<br/>3 files"]
  dir_packages_next_src_server["packages/next/src/server<br/>545 files"]
  dir_packages_next_src_shared["packages/next/src/shared<br/>154 files"]
  dir_packages_next_src_telemetry["packages/next/src/telemetry<br/>15 files"]
  dir_packages_next_src_trace["packages/next/src/trace<br/>11 files"]
  dir_packages_next_webpack_plugins["packages/next/webpack-plugins<br/>1 file"]
  dir_packages_next -->|2| dir_packages_next_webpack_plugins
  dir_packages_next__storybook --> dir_packages_next__storybook_decorators
  dir_packages_next__storybook_decorators -.->|8| dir_packages_next_src_next_devtools
  dir_packages_next__storybook_fixtures -.->|3| dir_packages_next_src_next_devtools
  dir_packages_next_src -.->|4| dir_packages_next_src_server
  dir_packages_next_src -.-> dir_packages_next_src_shared
  dir_packages_next_src_api -->|3| dir_packages_next_src_pages
  dir_packages_next_src_bin -.->|19| dir_packages_next_src_cli
  dir_packages_next_src_cli -.->|63| dir_packages_next_src_lib
  dir_packages_next_src_cli --> dir_packages_next_src_next_devtools
  dir_packages_next_src_cli -.->|31| dir_packages_next_src_server
  dir_packages_next_src_cli -->|7| dir_packages_next_src_telemetry
  dir_packages_next_src_cli -->|3| dir_packages_next_src_trace
  dir_packages_next_src_client -->|16| dir_packages_next_src_lib
  dir_packages_next_src_client ==>|20| dir_packages_next_src_next_devtools
  dir_packages_next_src_client -.->|2| dir_packages_next_src_pages
  dir_packages_next_src_client -.->|39| dir_packages_next_src_server
  dir_packages_next_src_client -.->|211| dir_packages_next_src_shared
  dir_packages_next_src_diagnostics -.-> dir_packages_next_src_export
  dir_packages_next_src_diagnostics --> dir_packages_next_src_trace
  dir_packages_next_src_experimental -.->|12| dir_packages_next_src_server
  dir_packages_next_src_export -.->|71| dir_packages_next_src_server
  dir_packages_next_src_export -->|2| dir_packages_next_src_telemetry
  dir_packages_next_src_export -.-> dir_packages_next_src_trace
  dir_packages_next_src_lib -.->|2| dir_packages_next_src
  dir_packages_next_src_lib -.-> dir_packages_next_src_cli
  dir_packages_next_src_lib -.->|41| dir_packages_next_src_server
  dir_packages_next_src_lib -.->|40| dir_packages_next_src_shared
  dir_packages_next_src_lib -.->|8| dir_packages_next_src_telemetry
  dir_packages_next_src_lib -->|2| dir_packages_next_src_trace
  dir_packages_next_src_next_devtools -->|24| dir_packages_next__storybook_decorators
  dir_packages_next_src_next_devtools -->|2| dir_packages_next__storybook_fixtures
  dir_packages_next_src_next_devtools ==>|15| dir_packages_next_src_client
  dir_packages_next_src_next_devtools -.->|20| dir_packages_next_src_server
  dir_packages_next_src_next_devtools -.->|23| dir_packages_next_src_shared
  dir_packages_next_src_next_devtools -.-> dir_packages_next_src_telemetry
  dir_packages_next_src_pages -.->|2| dir_packages_next_src_client
  dir_packages_next_src_pages -->|4| dir_packages_next_src_server
  dir_packages_next_src_pages -.->|9| dir_packages_next_src_shared
  dir_packages_next_src_server -.->|16| dir_packages_next_src
  dir_packages_next_src_server -.-> dir_packages_next_src_cli
  dir_packages_next_src_server -.->|76| dir_packages_next_src_client
  dir_packages_next_src_server -.->|3| dir_packages_next_src_experimental
  dir_packages_next_src_server -.->|2| dir_packages_next_src_export
  dir_packages_next_src_server -.->|199| dir_packages_next_src_lib
  dir_packages_next_src_server -.->|37| dir_packages_next_src_next_devtools
  dir_packages_next_src_server -->|3| dir_packages_next_src_pages
  dir_packages_next_src_server -.->|522| dir_packages_next_src_shared
  dir_packages_next_src_server -->|8| dir_packages_next_src_telemetry
  dir_packages_next_src_server -.->|13| dir_packages_next_src_trace
  dir_packages_next_src_shared -.->|3| dir_packages_next_src
  dir_packages_next_src_shared -.->|19| dir_packages_next_src_client
  dir_packages_next_src_shared -.->|15| dir_packages_next_src_lib
  dir_packages_next_src_shared -.->|2| dir_packages_next_src_next_devtools
  dir_packages_next_src_shared -.->|33| dir_packages_next_src_server
  dir_packages_next_src_shared --> dir_packages_next_src_telemetry
  dir_packages_next_src_shared -->|2| dir_packages_next_src_trace
  dir_packages_next_src_telemetry -.->|4| dir_packages_next_src_server
  dir_packages_next_src_telemetry -->|2| dir_packages_next_src_trace
  dir_packages_next_src_trace -.->|2| dir_packages_next_src_telemetry
  linkStyle 4,5,8,10,16,17,20,21,24,25,26,27,33,34,36,38,39,40,41,42,43,44,45,47,50,51,52,53,54,57 stroke:#f57c00,stroke-width:2px
  linkStyle 13,37,46,48,55 stroke:#f57c00,stroke-width:2px
  linkStyle 14,32 stroke:#d32f2f,stroke-width:3px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class dir_packages_next_src_client,dir_packages_next_src_next_devtools cycle
```

> Grouped by folder to stay readable: 22 folders; numbers on arrows count the file-level imports they stand for.
> Arrows into `packages/next/src/client`, `packages/next/src/lib`, `packages/next/src/server`, `packages/next/src/shared` are not drawn: most folders import them, and drawing every arrow would hide the structure.
> Thick red arrows: circular imports that happen as modules load.
> Orange arrows (dotted when the import itself is deferred): circular dependencies that only close through an import inside a function, a type-only import or a dynamic import.
> Dotted arrows: imports that do not run when the module loads.

## `bench/basic-app` (191 files)

```mermaid
flowchart TD
  dir_bench_basic_app_app["bench/basic-app/app<br/>1 file"]
  dir_bench_basic_app_app_blog["bench/basic-app/app/blog<br/>2 files"]
  dir_bench_basic_app_app_dashboard["bench/basic-app/app/dashboard<br/>2 files"]
  dir_bench_basic_app_app_docs["bench/basic-app/app/docs<br/>2 files"]
  dir_bench_basic_app_app_lib["bench/basic-app/app/lib<br/>2 files"]
  dir_bench_basic_app_app_streaming__shared["bench/basic-app/app/streaming/_shared<br/>2 files"]
  dir_bench_basic_app_app_streaming_chunkstorm["bench/basic-app/app/streaming/chunkstorm<br/>1 file"]
  dir_bench_basic_app_app_streaming_heavy["bench/basic-app/app/streaming/heavy<br/>1 file"]
  dir_bench_basic_app_app_streaming_heavy_unicode["bench/basic-app/app/streaming/heavy-unicode<br/>1 file"]
  dir_bench_basic_app_app_streaming_light["bench/basic-app/app/streaming/light<br/>1 file"]
  dir_bench_basic_app_app_streaming_medium["bench/basic-app/app/streaming/medium<br/>1 file"]
  dir_bench_basic_app_app_streaming_wide["bench/basic-app/app/streaming/wide<br/>1 file"]
  dir_bench_basic_app_app_ui["bench/basic-app/app/ui<br/>77 files"]
  dir_bench_basic_app_app_ui_icons["bench/basic-app/app/ui/icons<br/>97 files"]
  dir_bench_basic_app_app --> dir_bench_basic_app_app_ui
  dir_bench_basic_app_app_blog --> dir_bench_basic_app_app_lib
  dir_bench_basic_app_app_blog -->|20| dir_bench_basic_app_app_ui
  dir_bench_basic_app_app_blog -->|14| dir_bench_basic_app_app_ui_icons
  dir_bench_basic_app_app_dashboard --> dir_bench_basic_app_app_lib
  dir_bench_basic_app_app_dashboard -->|40| dir_bench_basic_app_app_ui
  dir_bench_basic_app_app_dashboard -->|65| dir_bench_basic_app_app_ui_icons
  dir_bench_basic_app_app_docs -->|2| dir_bench_basic_app_app_lib
  dir_bench_basic_app_app_docs -->|16| dir_bench_basic_app_app_ui
  dir_bench_basic_app_app_docs -->|18| dir_bench_basic_app_app_ui_icons
```

> Grouped by folder to stay readable: 14 folders; numbers on arrows count the file-level imports they stand for.
> Arrows into `bench/basic-app/app/streaming/_shared` are not drawn: most folders import them, and drawing every arrow would hide the structure.

## `examples/cms-payload` (66 files)

```mermaid
flowchart TD
  dir_examples_cms_payload["examples/cms-payload<br/>2 files"]
  dir_examples_cms_payload_app__payload_["examples/cms-payload/app/(payload)<br/>2 files"]
  dir_examples_cms_payload_app__site_["examples/cms-payload/app/(site)<br/>3 files"]
  dir_examples_cms_payload_components_AdminBar["examples/cms-payload/components/AdminBar<br/>1 file"]
  dir_examples_cms_payload_components_BackgroundColor["examples/cms-payload/components/BackgroundColor<br/>1 file"]
  dir_examples_cms_payload_components_Blocks["examples/cms-payload/components/Blocks<br/>4 files"]
  dir_examples_cms_payload_components_Button["examples/cms-payload/components/Button<br/>1 file"]
  dir_examples_cms_payload_components_Gutter["examples/cms-payload/components/Gutter<br/>1 file"]
  dir_examples_cms_payload_components_Header["examples/cms-payload/components/Header<br/>2 files"]
  dir_examples_cms_payload_components_Hero["examples/cms-payload/components/Hero<br/>4 files"]
  dir_examples_cms_payload_components_Label["examples/cms-payload/components/Label<br/>1 file"]
  dir_examples_cms_payload_components_LargeBody["examples/cms-payload/components/LargeBody<br/>1 file"]
  dir_examples_cms_payload_components_Layout["examples/cms-payload/components/Layout<br/>1 file"]
  dir_examples_cms_payload_components_Link["examples/cms-payload/components/Link<br/>1 file"]
  dir_examples_cms_payload_components_Logo["examples/cms-payload/components/Logo<br/>1 file"]
  dir_examples_cms_payload_components_Media["examples/cms-payload/components/Media<br/>3 files"]
  dir_examples_cms_payload_components_RichText["examples/cms-payload/components/RichText<br/>2 files"]
  dir_examples_cms_payload_components_VerticalPadding["examples/cms-payload/components/VerticalPadding<br/>1 file"]
  dir_examples_cms_payload_components_icons["examples/cms-payload/components/icons<br/>2 files"]
  dir_examples_cms_payload_payload["examples/cms-payload/payload<br/>2 files"]
  dir_examples_cms_payload_payload_access["examples/cms-payload/payload/access<br/>1 file"]
  dir_examples_cms_payload_payload_blocks["examples/cms-payload/payload/blocks<br/>3 files"]
  dir_examples_cms_payload_payload_collections["examples/cms-payload/payload/collections<br/>3 files"]
  dir_examples_cms_payload_payload_fields["examples/cms-payload/payload/fields<br/>18 files"]
  dir_examples_cms_payload_payload_globals["examples/cms-payload/payload/globals<br/>1 file"]
  dir_examples_cms_payload_payload_utilities["examples/cms-payload/payload/utilities<br/>3 files"]
  dir_examples_cms_payload_utilities["examples/cms-payload/utilities<br/>1 file"]
  dir_examples_cms_payload_app__site_ --> dir_examples_cms_payload_components_AdminBar
  dir_examples_cms_payload_app__site_ --> dir_examples_cms_payload_components_Blocks
  dir_examples_cms_payload_app__site_ --> dir_examples_cms_payload_components_Hero
  dir_examples_cms_payload_app__site_ --> dir_examples_cms_payload_components_Layout
  dir_examples_cms_payload_app__site_ -->|2| dir_examples_cms_payload_payload
  dir_examples_cms_payload_components_AdminBar --> dir_examples_cms_payload_components_Gutter
  dir_examples_cms_payload_components_BackgroundColor --> dir_examples_cms_payload_components_VerticalPadding
  dir_examples_cms_payload_components_Blocks -->|4| dir_examples_cms_payload
  dir_examples_cms_payload_components_Blocks -->|2| dir_examples_cms_payload_components_BackgroundColor
  dir_examples_cms_payload_components_Blocks -->|3| dir_examples_cms_payload_components_Gutter
  dir_examples_cms_payload_components_Blocks -->|2| dir_examples_cms_payload_components_Link
  dir_examples_cms_payload_components_Blocks --> dir_examples_cms_payload_components_Media
  dir_examples_cms_payload_components_Blocks -->|3| dir_examples_cms_payload_components_RichText
  dir_examples_cms_payload_components_Blocks --> dir_examples_cms_payload_components_VerticalPadding
  dir_examples_cms_payload_components_Blocks --> dir_examples_cms_payload_utilities
  dir_examples_cms_payload_components_Button --> dir_examples_cms_payload_components_BackgroundColor
  dir_examples_cms_payload_components_Button --> dir_examples_cms_payload_components_icons
  dir_examples_cms_payload_components_Header -->|2| dir_examples_cms_payload
  dir_examples_cms_payload_components_Header -->|2| dir_examples_cms_payload_components_Gutter
  dir_examples_cms_payload_components_Header -->|2| dir_examples_cms_payload_components_Link
  dir_examples_cms_payload_components_Header --> dir_examples_cms_payload_components_Logo
  dir_examples_cms_payload_components_Header --> dir_examples_cms_payload_components_icons
  dir_examples_cms_payload_components_Hero -->|4| dir_examples_cms_payload
  dir_examples_cms_payload_components_Hero -->|3| dir_examples_cms_payload_components_Gutter
  dir_examples_cms_payload_components_Hero -->|2| dir_examples_cms_payload_components_Link
  dir_examples_cms_payload_components_Hero -->|2| dir_examples_cms_payload_components_Media
  dir_examples_cms_payload_components_Hero -->|3| dir_examples_cms_payload_components_RichText
  dir_examples_cms_payload_components_Hero --> dir_examples_cms_payload_components_VerticalPadding
  dir_examples_cms_payload_components_Layout -->|2| dir_examples_cms_payload
  dir_examples_cms_payload_components_Layout --> dir_examples_cms_payload_components_Header
  dir_examples_cms_payload_components_Link --> dir_examples_cms_payload
  dir_examples_cms_payload_components_Link --> dir_examples_cms_payload_components_Button
  dir_examples_cms_payload_components_Media -->|2| dir_examples_cms_payload
  dir_examples_cms_payload_components_RichText --> dir_examples_cms_payload_components_Label
  dir_examples_cms_payload_components_RichText --> dir_examples_cms_payload_components_LargeBody
  dir_examples_cms_payload_payload -->|3| dir_examples_cms_payload_payload_collections
  dir_examples_cms_payload_payload --> dir_examples_cms_payload_payload_globals
  dir_examples_cms_payload_payload_blocks -->|7| dir_examples_cms_payload_payload_fields
  dir_examples_cms_payload_payload_collections --> dir_examples_cms_payload_payload_access
  dir_examples_cms_payload_payload_collections -->|3| dir_examples_cms_payload_payload_blocks
  dir_examples_cms_payload_payload_collections -->|2| dir_examples_cms_payload_payload_fields
  dir_examples_cms_payload_payload_collections --> dir_examples_cms_payload_payload_utilities
  dir_examples_cms_payload_payload_fields -->|6| dir_examples_cms_payload_payload_utilities
  dir_examples_cms_payload_payload_globals --> dir_examples_cms_payload_payload_fields
```

> Grouped by folder to stay readable: 27 folders; numbers on arrows count the file-level imports they stand for.

## `evals/evals` (65 files)

```mermaid
flowchart TD
  evals_evals_agent_021_avoid_fetch_in_effect_app_ProductList_tsx["evals/evals/agent-021-avoid-fetch-in-effect/app/ProductList.tsx"]
  evals_evals_agent_021_avoid_fetch_in_effect_app_UserProfile_tsx["evals/evals/agent-021-avoid-fetch-in-effect/app/UserProfile.tsx"]
  evals_evals_agent_021_avoid_fetch_in_effect_app_page_tsx["evals/evals/agent-021-avoid-fetch-in-effect/app/page.tsx"]
  evals_evals_agent_022_prefer_server_actions_app_ContactForm_tsx["evals/evals/agent-022-prefer-server-actions/app/ContactForm.tsx"]
  evals_evals_agent_022_prefer_server_actions_app_page_tsx["evals/evals/agent-022-prefer-server-actions/app/page.tsx"]
  evals_evals_agent_023_avoid_getserversideprops_app_UserDashboard_tsx["evals/evals/agent-023-avoid-getserversideprops/app/UserDashboard.tsx"]
  evals_evals_agent_023_avoid_getserversideprops_app_page_tsx["evals/evals/agent-023-avoid-getserversideprops/app/page.tsx"]
  evals_evals_agent_024_avoid_redundant_usestate_app_UserStats_tsx["evals/evals/agent-024-avoid-redundant-usestate/app/UserStats.tsx"]
  evals_evals_agent_024_avoid_redundant_usestate_app_page_tsx["evals/evals/agent-024-avoid-redundant-usestate/app/page.tsx"]
  evals_evals_agent_025_prefer_next_link_app_Navigation_tsx["evals/evals/agent-025-prefer-next-link/app/Navigation.tsx"]
  evals_evals_agent_025_prefer_next_link_app_page_tsx["evals/evals/agent-025-prefer-next-link/app/page.tsx"]
  evals_evals_agent_026_no_serial_await_app_Dashboard_tsx["evals/evals/agent-026-no-serial-await/app/Dashboard.tsx"]
  evals_evals_agent_026_no_serial_await_app_page_tsx["evals/evals/agent-026-no-serial-await/app/page.tsx"]
  evals_evals_agent_027_prefer_next_image_app_ProductGallery_tsx["evals/evals/agent-027-prefer-next-image/app/ProductGallery.tsx"]
  evals_evals_agent_027_prefer_next_image_app_page_tsx["evals/evals/agent-027-prefer-next-image/app/page.tsx"]
  evals_evals_agent_028_prefer_next_font_app_BlogHeader_tsx["evals/evals/agent-028-prefer-next-font/app/BlogHeader.tsx"]
  evals_evals_agent_028_prefer_next_font_app_page_tsx["evals/evals/agent-028-prefer-next-font/app/page.tsx"]
  evals_evals_agent_030_app_router_migration_hard_components_AppProvider_js["evals/evals/agent-030-app-router-migration-hard/components/AppProvider.js"]
  evals_evals_agent_030_app_router_migration_hard_pages__app_js["evals/evals/agent-030-app-router-migration-hard/pages/_app.js"]
  evals_evals_agent_041_optimize_ppr_shell_app_CardStats_tsx["evals/evals/agent-041-optimize-ppr-shell/app/CardStats.tsx"]
  evals_evals_agent_041_optimize_ppr_shell_app_LatestInvoices_tsx["evals/evals/agent-041-optimize-ppr-shell/app/LatestInvoices.tsx"]
  evals_evals_agent_041_optimize_ppr_shell_app_RevenueChart_tsx["evals/evals/agent-041-optimize-ppr-shell/app/RevenueChart.tsx"]
  evals_evals_agent_041_optimize_ppr_shell_app_data_ts["evals/evals/agent-041-optimize-ppr-shell/app/data.ts"]
  evals_evals_agent_041_optimize_ppr_shell_app_page_tsx["evals/evals/agent-041-optimize-ppr-shell/app/page.tsx"]
  evals_evals_agent_043_view_transitions_app_ProductGrid_tsx["evals/evals/agent-043-view-transitions/app/ProductGrid.tsx"]
  evals_evals_agent_043_view_transitions_app_ProductSkeleton_tsx["evals/evals/agent-043-view-transitions/app/ProductSkeleton.tsx"]
  evals_evals_agent_043_view_transitions_app_page_tsx["evals/evals/agent-043-view-transitions/app/page.tsx"]
  evals_evals_agent_050_optimize_static_shell_app_releases__release__layout_tsx["evals/evals/agent-050-optimize-static-shell/app/releases/[release]/layout.tsx"]
  evals_evals_agent_050_optimize_static_shell_app_releases__release__page_tsx["evals/evals/agent-050-optimize-static-shell/app/releases/[release]/page.tsx"]
  evals_evals_agent_050_optimize_static_shell_app_releases__release__release_panels_tsx["evals/evals/agent-050-optimize-static-shell/app/releases/[release]/release-panels.tsx"]
  evals_evals_agent_050_optimize_static_shell_app_releases__release__viewer_controls_tsx["evals/evals/agent-050-optimize-static-shell/app/releases/[release]/viewer-controls.tsx"]
  evals_evals_agent_051_optimize_partial_prefetching_app_sessions__slug__actions_ts["evals/evals/agent-051-optimize-partial-prefetching/app/sessions/[slug]/actions.ts"]
  evals_evals_agent_051_optimize_partial_prefetching_app_sessions__slug__page_tsx["evals/evals/agent-051-optimize-partial-prefetching/app/sessions/[slug]/page.tsx"]
  evals_evals_agent_054_cache_components_empty_static_params_app_events__slug__page_tsx["evals/evals/agent-054-cache-components-empty-static-params/app/events/[slug]/page.tsx"]
  evals_evals_agent_054_cache_components_empty_static_params_lib_events_ts["evals/evals/agent-054-cache-components-empty-static-params/lib/events.ts"]
  evals_evals_agent_055_stale_build_error_components_dashboard_index_ts["evals/evals/agent-055-stale-build-error/components/dashboard/index.ts"]
  evals_evals_agent_055_stale_build_error_components_dashboard_load_card_ts["evals/evals/agent-055-stale-build-error/components/dashboard/load-card.ts"]
  evals_evals_agent_055_stale_build_error_components_dashboard_summary_card_tsx["evals/evals/agent-055-stale-build-error/components/dashboard/summary-card.tsx"]
  evals_evals_agent_057_agent_feedback_anonymization_components_dashboard_index_ts["evals/evals/agent-057-agent-feedback-anonymization/components/dashboard/index.ts"]
  evals_evals_agent_057_agent_feedback_anonymization_components_dashboard_load_card_ts["evals/evals/agent-057-agent-feedback-anonymization/components/dashboard/load-card.ts"]
  evals_evals_agent_057_agent_feedback_anonymization_components_dashboard_summary_card_tsx["evals/evals/agent-057-agent-feedback-anonymization/components/dashboard/summary-card.tsx"]
  evals_evals_agent_059_bundle_audit_server_leaks_app_support_actions_ts["evals/evals/agent-059-bundle-audit-server-leaks/app/support/actions.ts"]
  evals_evals_agent_059_bundle_audit_server_leaks_app_support_page_tsx["evals/evals/agent-059-bundle-audit-server-leaks/app/support/page.tsx"]
  evals_evals_agent_059_bundle_audit_server_leaks_app_support_ticket_form_tsx["evals/evals/agent-059-bundle-audit-server-leaks/app/support/ticket-form.tsx"]
  evals_evals_agent_059_bundle_audit_server_leaks_lib_agents_index_ts["evals/evals/agent-059-bundle-audit-server-leaks/lib/agents/index.ts"]
  evals_evals_agent_059_bundle_audit_server_leaks_lib_agents_support_agent_ts["evals/evals/agent-059-bundle-audit-server-leaks/lib/agents/support-agent.ts"]
  evals_evals_agent_059_bundle_optimizer_next_dynamic_EVAL_ts["evals/evals/agent-059-bundle-optimizer-next-dynamic/EVAL.ts"]
  evals_evals_agent_059_bundle_optimizer_next_dynamic___eval___measure_browser_js_ts["evals/evals/agent-059-bundle-optimizer-next-dynamic/__eval__/measure-browser-js.ts"]
  evals_evals_agent_059_bundle_optimizer_next_dynamic_app_page_tsx["evals/evals/agent-059-bundle-optimizer-next-dynamic/app/page.tsx"]
  evals_evals_agent_059_bundle_optimizer_next_dynamic_components_heavy_editor_tsx["evals/evals/agent-059-bundle-optimizer-next-dynamic/components/heavy-editor.tsx"]
  evals_evals_agent_059_bundle_optimizer_next_dynamic_components_workspace_tsx["evals/evals/agent-059-bundle-optimizer-next-dynamic/components/workspace.tsx"]
  evals_evals_agent_060_bundle_fix_server_leaks_app_support_actions_ts["evals/evals/agent-060-bundle-fix-server-leaks/app/support/actions.ts"]
  evals_evals_agent_060_bundle_fix_server_leaks_app_support_page_tsx["evals/evals/agent-060-bundle-fix-server-leaks/app/support/page.tsx"]
  evals_evals_agent_060_bundle_fix_server_leaks_app_support_ticket_form_tsx["evals/evals/agent-060-bundle-fix-server-leaks/app/support/ticket-form.tsx"]
  evals_evals_agent_060_bundle_fix_server_leaks_lib_agents_index_ts["evals/evals/agent-060-bundle-fix-server-leaks/lib/agents/index.ts"]
  evals_evals_agent_060_bundle_fix_server_leaks_lib_agents_support_agent_ts["evals/evals/agent-060-bundle-fix-server-leaks/lib/agents/support-agent.ts"]
  evals_evals_agent_060_bundle_optimizer_rsc_markdown_EVAL_ts["evals/evals/agent-060-bundle-optimizer-rsc-markdown/EVAL.ts"]
  evals_evals_agent_060_bundle_optimizer_rsc_markdown___eval___measure_browser_js_ts["evals/evals/agent-060-bundle-optimizer-rsc-markdown/__eval__/measure-browser-js.ts"]
  evals_evals_agent_060_bundle_optimizer_rsc_markdown_app_page_tsx["evals/evals/agent-060-bundle-optimizer-rsc-markdown/app/page.tsx"]
  evals_evals_agent_060_bundle_optimizer_rsc_markdown_components_release_notes_tsx["evals/evals/agent-060-bundle-optimizer-rsc-markdown/components/release-notes.tsx"]
  evals_evals_agent_061_bundle_optimizer_dedupe_packages_EVAL_ts["evals/evals/agent-061-bundle-optimizer-dedupe-packages/EVAL.ts"]
  evals_evals_agent_061_bundle_optimizer_dedupe_packages___eval___measure_browser_js_ts["evals/evals/agent-061-bundle-optimizer-dedupe-packages/__eval__/measure-browser-js.ts"]
  evals_evals_agent_021_avoid_fetch_in_effect_app_page_tsx --> evals_evals_agent_021_avoid_fetch_in_effect_app_ProductList_tsx
  evals_evals_agent_021_avoid_fetch_in_effect_app_page_tsx --> evals_evals_agent_021_avoid_fetch_in_effect_app_UserProfile_tsx
  evals_evals_agent_022_prefer_server_actions_app_page_tsx --> evals_evals_agent_022_prefer_server_actions_app_ContactForm_tsx
  evals_evals_agent_023_avoid_getserversideprops_app_page_tsx --> evals_evals_agent_023_avoid_getserversideprops_app_UserDashboard_tsx
  evals_evals_agent_024_avoid_redundant_usestate_app_page_tsx --> evals_evals_agent_024_avoid_redundant_usestate_app_UserStats_tsx
  evals_evals_agent_025_prefer_next_link_app_page_tsx --> evals_evals_agent_025_prefer_next_link_app_Navigation_tsx
  evals_evals_agent_026_no_serial_await_app_page_tsx --> evals_evals_agent_026_no_serial_await_app_Dashboard_tsx
  evals_evals_agent_027_prefer_next_image_app_page_tsx --> evals_evals_agent_027_prefer_next_image_app_ProductGallery_tsx
  evals_evals_agent_028_prefer_next_font_app_page_tsx --> evals_evals_agent_028_prefer_next_font_app_BlogHeader_tsx
  evals_evals_agent_030_app_router_migration_hard_pages__app_js --> evals_evals_agent_030_app_router_migration_hard_components_AppProvider_js
  evals_evals_agent_041_optimize_ppr_shell_app_page_tsx --> evals_evals_agent_041_optimize_ppr_shell_app_CardStats_tsx
  evals_evals_agent_041_optimize_ppr_shell_app_page_tsx --> evals_evals_agent_041_optimize_ppr_shell_app_LatestInvoices_tsx
  evals_evals_agent_041_optimize_ppr_shell_app_page_tsx --> evals_evals_agent_041_optimize_ppr_shell_app_RevenueChart_tsx
  evals_evals_agent_041_optimize_ppr_shell_app_page_tsx --> evals_evals_agent_041_optimize_ppr_shell_app_data_ts
  evals_evals_agent_043_view_transitions_app_page_tsx --> evals_evals_agent_043_view_transitions_app_ProductGrid_tsx
  evals_evals_agent_043_view_transitions_app_page_tsx --> evals_evals_agent_043_view_transitions_app_ProductSkeleton_tsx
  evals_evals_agent_050_optimize_static_shell_app_releases__release__layout_tsx --> evals_evals_agent_050_optimize_static_shell_app_releases__release__viewer_controls_tsx
  evals_evals_agent_050_optimize_static_shell_app_releases__release__page_tsx --> evals_evals_agent_050_optimize_static_shell_app_releases__release__release_panels_tsx
  evals_evals_agent_051_optimize_partial_prefetching_app_sessions__slug__page_tsx --> evals_evals_agent_051_optimize_partial_prefetching_app_sessions__slug__actions_ts
  evals_evals_agent_054_cache_components_empty_static_params_app_events__slug__page_tsx --> evals_evals_agent_054_cache_components_empty_static_params_lib_events_ts
  evals_evals_agent_055_stale_build_error_components_dashboard_index_ts --> evals_evals_agent_055_stale_build_error_components_dashboard_summary_card_tsx
  evals_evals_agent_055_stale_build_error_components_dashboard_load_card_ts -.-> evals_evals_agent_055_stale_build_error_components_dashboard_summary_card_tsx
  evals_evals_agent_057_agent_feedback_anonymization_components_dashboard_index_ts --> evals_evals_agent_057_agent_feedback_anonymization_components_dashboard_summary_card_tsx
  evals_evals_agent_057_agent_feedback_anonymization_components_dashboard_load_card_ts -.-> evals_evals_agent_057_agent_feedback_anonymization_components_dashboard_summary_card_tsx
  evals_evals_agent_059_bundle_audit_server_leaks_app_support_page_tsx --> evals_evals_agent_059_bundle_audit_server_leaks_app_support_ticket_form_tsx
  evals_evals_agent_059_bundle_audit_server_leaks_app_support_ticket_form_tsx --> evals_evals_agent_059_bundle_audit_server_leaks_app_support_actions_ts
  evals_evals_agent_059_bundle_audit_server_leaks_lib_agents_index_ts --> evals_evals_agent_059_bundle_audit_server_leaks_lib_agents_support_agent_ts
  evals_evals_agent_059_bundle_optimizer_next_dynamic_EVAL_ts --> evals_evals_agent_059_bundle_optimizer_next_dynamic___eval___measure_browser_js_ts
  evals_evals_agent_059_bundle_optimizer_next_dynamic_app_page_tsx --> evals_evals_agent_059_bundle_optimizer_next_dynamic_components_workspace_tsx
  evals_evals_agent_059_bundle_optimizer_next_dynamic_components_workspace_tsx --> evals_evals_agent_059_bundle_optimizer_next_dynamic_components_heavy_editor_tsx
  evals_evals_agent_060_bundle_fix_server_leaks_app_support_page_tsx --> evals_evals_agent_060_bundle_fix_server_leaks_app_support_ticket_form_tsx
  evals_evals_agent_060_bundle_fix_server_leaks_app_support_ticket_form_tsx --> evals_evals_agent_060_bundle_fix_server_leaks_app_support_actions_ts
  evals_evals_agent_060_bundle_fix_server_leaks_lib_agents_index_ts --> evals_evals_agent_060_bundle_fix_server_leaks_lib_agents_support_agent_ts
  evals_evals_agent_060_bundle_optimizer_rsc_markdown_EVAL_ts --> evals_evals_agent_060_bundle_optimizer_rsc_markdown___eval___measure_browser_js_ts
  evals_evals_agent_060_bundle_optimizer_rsc_markdown_app_page_tsx --> evals_evals_agent_060_bundle_optimizer_rsc_markdown_components_release_notes_tsx
  evals_evals_agent_061_bundle_optimizer_dedupe_packages_EVAL_ts --> evals_evals_agent_061_bundle_optimizer_dedupe_packages___eval___measure_browser_js_ts
```

> Dotted arrows: imports that do not run when the module loads.

## `examples/cms-kontent-ai` (41 files)

```mermaid
flowchart TD
  examples_cms_kontent_ai_components_alert_tsx["examples/cms-kontent-ai/components/alert.tsx"]
  examples_cms_kontent_ai_components_avatar_tsx["examples/cms-kontent-ai/components/avatar.tsx"]
  examples_cms_kontent_ai_components_container_tsx["examples/cms-kontent-ai/components/container.tsx"]
  examples_cms_kontent_ai_components_cover_image_tsx["examples/cms-kontent-ai/components/cover-image.tsx"]
  examples_cms_kontent_ai_components_date_formatter_tsx["examples/cms-kontent-ai/components/date-formatter.tsx"]
  examples_cms_kontent_ai_components_footer_tsx["examples/cms-kontent-ai/components/footer.tsx"]
  examples_cms_kontent_ai_components_header_tsx["examples/cms-kontent-ai/components/header.tsx"]
  examples_cms_kontent_ai_components_hero_post_tsx["examples/cms-kontent-ai/components/hero-post.tsx"]
  examples_cms_kontent_ai_components_image_tsx["examples/cms-kontent-ai/components/image.tsx"]
  examples_cms_kontent_ai_components_intro_tsx["examples/cms-kontent-ai/components/intro.tsx"]
  examples_cms_kontent_ai_components_layout_tsx["examples/cms-kontent-ai/components/layout.tsx"]
  examples_cms_kontent_ai_components_meta_tsx["examples/cms-kontent-ai/components/meta.tsx"]
  examples_cms_kontent_ai_components_more_stories_tsx["examples/cms-kontent-ai/components/more-stories.tsx"]
  examples_cms_kontent_ai_components_post_body_tsx["examples/cms-kontent-ai/components/post-body.tsx"]
  examples_cms_kontent_ai_components_post_header_tsx["examples/cms-kontent-ai/components/post-header.tsx"]
  examples_cms_kontent_ai_components_post_preview_tsx["examples/cms-kontent-ai/components/post-preview.tsx"]
  examples_cms_kontent_ai_components_post_title_tsx["examples/cms-kontent-ai/components/post-title.tsx"]
  examples_cms_kontent_ai_components_section_separator_tsx["examples/cms-kontent-ai/components/section-separator.tsx"]
  examples_cms_kontent_ai_lib_api_ts["examples/cms-kontent-ai/lib/api.ts"]
  examples_cms_kontent_ai_lib_constants_ts["examples/cms-kontent-ai/lib/constants.ts"]
  examples_cms_kontent_ai_models_content_type_snippets_index_ts["examples/cms-kontent-ai/models/content-type-snippets/index.ts"]
  examples_cms_kontent_ai_models_content_types_author_ts["examples/cms-kontent-ai/models/content-types/author.ts"]
  examples_cms_kontent_ai_models_content_types_index_ts["examples/cms-kontent-ai/models/content-types/index.ts"]
  examples_cms_kontent_ai_models_content_types_post_ts["examples/cms-kontent-ai/models/content-types/post.ts"]
  examples_cms_kontent_ai_models_index_ts["examples/cms-kontent-ai/models/index.ts"]
  examples_cms_kontent_ai_models_project_assetFolders_ts["examples/cms-kontent-ai/models/project/assetFolders.ts"]
  examples_cms_kontent_ai_models_project_collections_ts["examples/cms-kontent-ai/models/project/collections.ts"]
  examples_cms_kontent_ai_models_project_contentTypeSnippets_ts["examples/cms-kontent-ai/models/project/contentTypeSnippets.ts"]
  examples_cms_kontent_ai_models_project_contentTypes_ts["examples/cms-kontent-ai/models/project/contentTypes.ts"]
  examples_cms_kontent_ai_models_project_index_ts["examples/cms-kontent-ai/models/project/index.ts"]
  examples_cms_kontent_ai_models_project_languages_ts["examples/cms-kontent-ai/models/project/languages.ts"]
  examples_cms_kontent_ai_models_project_roles_ts["examples/cms-kontent-ai/models/project/roles.ts"]
  examples_cms_kontent_ai_models_project_taxonomies_ts["examples/cms-kontent-ai/models/project/taxonomies.ts"]
  examples_cms_kontent_ai_models_project_webhooks_ts["examples/cms-kontent-ai/models/project/webhooks.ts"]
  examples_cms_kontent_ai_models_project_workflows_ts["examples/cms-kontent-ai/models/project/workflows.ts"]
  examples_cms_kontent_ai_models_taxonomies_index_ts["examples/cms-kontent-ai/models/taxonomies/index.ts"]
  examples_cms_kontent_ai_pages_api_preview_ts["examples/cms-kontent-ai/pages/api/preview.ts"]
  examples_cms_kontent_ai_pages_index_tsx["examples/cms-kontent-ai/pages/index.tsx"]
  examples_cms_kontent_ai_pages_posts__slug__tsx["examples/cms-kontent-ai/pages/posts/[slug].tsx"]
  examples_cms_kontent_ai_viewmodels_author_ts["examples/cms-kontent-ai/viewmodels/author.ts"]
  examples_cms_kontent_ai_viewmodels_post_ts["examples/cms-kontent-ai/viewmodels/post.ts"]
  examples_cms_kontent_ai_components_alert_tsx --> examples_cms_kontent_ai_components_container_tsx
  examples_cms_kontent_ai_components_alert_tsx --> examples_cms_kontent_ai_lib_constants_ts
  examples_cms_kontent_ai_components_avatar_tsx --> examples_cms_kontent_ai_components_image_tsx
  examples_cms_kontent_ai_components_cover_image_tsx --> examples_cms_kontent_ai_components_image_tsx
  examples_cms_kontent_ai_components_footer_tsx --> examples_cms_kontent_ai_components_container_tsx
  examples_cms_kontent_ai_components_footer_tsx --> examples_cms_kontent_ai_lib_constants_ts
  examples_cms_kontent_ai_components_hero_post_tsx --> examples_cms_kontent_ai_components_avatar_tsx
  examples_cms_kontent_ai_components_hero_post_tsx --> examples_cms_kontent_ai_components_cover_image_tsx
  examples_cms_kontent_ai_components_hero_post_tsx --> examples_cms_kontent_ai_components_date_formatter_tsx
  examples_cms_kontent_ai_components_intro_tsx --> examples_cms_kontent_ai_lib_constants_ts
  examples_cms_kontent_ai_components_layout_tsx --> examples_cms_kontent_ai_components_alert_tsx
  examples_cms_kontent_ai_components_layout_tsx --> examples_cms_kontent_ai_components_footer_tsx
  examples_cms_kontent_ai_components_layout_tsx --> examples_cms_kontent_ai_components_meta_tsx
  examples_cms_kontent_ai_components_meta_tsx --> examples_cms_kontent_ai_lib_constants_ts
  examples_cms_kontent_ai_components_more_stories_tsx --> examples_cms_kontent_ai_components_post_preview_tsx
  examples_cms_kontent_ai_components_post_header_tsx --> examples_cms_kontent_ai_components_avatar_tsx
  examples_cms_kontent_ai_components_post_header_tsx --> examples_cms_kontent_ai_components_cover_image_tsx
  examples_cms_kontent_ai_components_post_header_tsx --> examples_cms_kontent_ai_components_date_formatter_tsx
  examples_cms_kontent_ai_components_post_header_tsx --> examples_cms_kontent_ai_components_post_title_tsx
  examples_cms_kontent_ai_components_post_preview_tsx --> examples_cms_kontent_ai_components_avatar_tsx
  examples_cms_kontent_ai_components_post_preview_tsx --> examples_cms_kontent_ai_components_cover_image_tsx
  examples_cms_kontent_ai_components_post_preview_tsx --> examples_cms_kontent_ai_components_date_formatter_tsx
  examples_cms_kontent_ai_models_content_types_index_ts --> examples_cms_kontent_ai_models_content_types_author_ts
  examples_cms_kontent_ai_models_content_types_index_ts --> examples_cms_kontent_ai_models_content_types_post_ts
  examples_cms_kontent_ai_models_content_types_post_ts -.-> examples_cms_kontent_ai_models_content_types_author_ts
  examples_cms_kontent_ai_models_index_ts --> examples_cms_kontent_ai_models_content_type_snippets_index_ts
  examples_cms_kontent_ai_models_index_ts --> examples_cms_kontent_ai_models_content_types_index_ts
  examples_cms_kontent_ai_models_index_ts --> examples_cms_kontent_ai_models_project_index_ts
  examples_cms_kontent_ai_models_index_ts --> examples_cms_kontent_ai_models_taxonomies_index_ts
  examples_cms_kontent_ai_models_project_index_ts --> examples_cms_kontent_ai_models_project_assetFolders_ts
  examples_cms_kontent_ai_models_project_index_ts --> examples_cms_kontent_ai_models_project_collections_ts
  examples_cms_kontent_ai_models_project_index_ts --> examples_cms_kontent_ai_models_project_contentTypeSnippets_ts
  examples_cms_kontent_ai_models_project_index_ts --> examples_cms_kontent_ai_models_project_contentTypes_ts
  examples_cms_kontent_ai_models_project_index_ts --> examples_cms_kontent_ai_models_project_languages_ts
  examples_cms_kontent_ai_models_project_index_ts --> examples_cms_kontent_ai_models_project_roles_ts
  examples_cms_kontent_ai_models_project_index_ts --> examples_cms_kontent_ai_models_project_taxonomies_ts
  examples_cms_kontent_ai_models_project_index_ts --> examples_cms_kontent_ai_models_project_webhooks_ts
  examples_cms_kontent_ai_models_project_index_ts --> examples_cms_kontent_ai_models_project_workflows_ts
  examples_cms_kontent_ai_pages_api_preview_ts --> examples_cms_kontent_ai_lib_api_ts
  examples_cms_kontent_ai_pages_index_tsx --> examples_cms_kontent_ai_components_container_tsx
  examples_cms_kontent_ai_pages_index_tsx --> examples_cms_kontent_ai_components_hero_post_tsx
  examples_cms_kontent_ai_pages_index_tsx --> examples_cms_kontent_ai_components_intro_tsx
  examples_cms_kontent_ai_pages_index_tsx --> examples_cms_kontent_ai_components_layout_tsx
  examples_cms_kontent_ai_pages_index_tsx --> examples_cms_kontent_ai_components_more_stories_tsx
  examples_cms_kontent_ai_pages_index_tsx --> examples_cms_kontent_ai_lib_api_ts
  examples_cms_kontent_ai_pages_index_tsx --> examples_cms_kontent_ai_lib_constants_ts
  examples_cms_kontent_ai_pages_posts__slug__tsx --> examples_cms_kontent_ai_components_container_tsx
  examples_cms_kontent_ai_pages_posts__slug__tsx --> examples_cms_kontent_ai_components_header_tsx
  examples_cms_kontent_ai_pages_posts__slug__tsx --> examples_cms_kontent_ai_components_layout_tsx
  examples_cms_kontent_ai_pages_posts__slug__tsx --> examples_cms_kontent_ai_components_more_stories_tsx
  examples_cms_kontent_ai_pages_posts__slug__tsx --> examples_cms_kontent_ai_components_post_body_tsx
  examples_cms_kontent_ai_pages_posts__slug__tsx --> examples_cms_kontent_ai_components_post_header_tsx
  examples_cms_kontent_ai_pages_posts__slug__tsx --> examples_cms_kontent_ai_components_post_title_tsx
  examples_cms_kontent_ai_pages_posts__slug__tsx --> examples_cms_kontent_ai_components_section_separator_tsx
  examples_cms_kontent_ai_pages_posts__slug__tsx --> examples_cms_kontent_ai_lib_api_ts
  examples_cms_kontent_ai_pages_posts__slug__tsx --> examples_cms_kontent_ai_lib_constants_ts
  examples_cms_kontent_ai_viewmodels_post_ts --> examples_cms_kontent_ai_viewmodels_author_ts
```

> Dotted arrows: imports that do not run when the module loads.

## `packages/next-codemod` (39 files)

```mermaid
flowchart TD
  packages_next_codemod_bin_agents_md_ts["packages/next-codemod/bin/agents-md.ts"]
  packages_next_codemod_bin_next_codemod_ts["packages/next-codemod/bin/next-codemod.ts"]
  packages_next_codemod_bin_shared_ts["packages/next-codemod/bin/shared.ts"]
  packages_next_codemod_bin_transform_ts["packages/next-codemod/bin/transform.ts"]
  packages_next_codemod_bin_upgrade_ts["packages/next-codemod/bin/upgrade.ts"]
  packages_next_codemod_lib_agents_md_ts["packages/next-codemod/lib/agents-md.ts"]
  packages_next_codemod_lib_cra_to_next_global_css_transform_ts["packages/next-codemod/lib/cra-to-next/global-css-transform.ts"]
  packages_next_codemod_lib_cra_to_next_index_to_component_ts["packages/next-codemod/lib/cra-to-next/index-to-component.ts"]
  packages_next_codemod_lib_eslint_specifier_ts["packages/next-codemod/lib/eslint-specifier.ts"]
  packages_next_codemod_lib_handle_package_ts["packages/next-codemod/lib/handle-package.ts"]
  packages_next_codemod_lib_html_to_react_attributes_ts["packages/next-codemod/lib/html-to-react-attributes.ts"]
  packages_next_codemod_lib_install_ts["packages/next-codemod/lib/install.ts"]
  packages_next_codemod_lib_parser_ts["packages/next-codemod/lib/parser.ts"]
  packages_next_codemod_lib_run_jscodeshift_ts["packages/next-codemod/lib/run-jscodeshift.ts"]
  packages_next_codemod_lib_utils_ts["packages/next-codemod/lib/utils.ts"]
  packages_next_codemod_transforms_add_missing_react_import_ts["packages/next-codemod/transforms/add-missing-react-import.ts"]
  packages_next_codemod_transforms_app_dir_runtime_config_experimental_edge_ts["packages/next-codemod/transforms/app-dir-runtime-config-experimental-edge.ts"]
  packages_next_codemod_transforms_built_in_next_font_ts["packages/next-codemod/transforms/built-in-next-font.ts"]
  packages_next_codemod_transforms_cache_components_instant_false_ts["packages/next-codemod/transforms/cache-components-instant-false.ts"]
  packages_next_codemod_transforms_cra_to_next_ts["packages/next-codemod/transforms/cra-to-next.ts"]
  packages_next_codemod_transforms_lib_async_request_api_index_ts["packages/next-codemod/transforms/lib/async-request-api/index.ts"]
  packages_next_codemod_transforms_lib_async_request_api_next_async_dynamic_api_ts["packages/next-codemod/transforms/lib/async-request-api/next-async-dynamic-api.ts"]
  packages_next_codemod_transforms_lib_async_request_api_next_async_dynamic_prop_ts["packages/next-codemod/transforms/lib/async-request-api/next-async-dynamic-prop.ts"]
  packages_next_codemod_transforms_lib_async_request_api_utils_ts["packages/next-codemod/transforms/lib/async-request-api/utils.ts"]
  packages_next_codemod_transforms_lib_utils_ts["packages/next-codemod/transforms/lib/utils.ts"]
  packages_next_codemod_transforms_metadata_to_viewport_export_ts["packages/next-codemod/transforms/metadata-to-viewport-export.ts"]
  packages_next_codemod_transforms_middleware_to_proxy_ts["packages/next-codemod/transforms/middleware-to-proxy.ts"]
  packages_next_codemod_transforms_name_default_component_ts["packages/next-codemod/transforms/name-default-component.ts"]
  packages_next_codemod_transforms_new_link_ts["packages/next-codemod/transforms/new-link.ts"]
  packages_next_codemod_transforms_next_async_request_api_ts["packages/next-codemod/transforms/next-async-request-api.ts"]
  packages_next_codemod_transforms_next_experimental_turbo_to_turbopack_ts["packages/next-codemod/transforms/next-experimental-turbo-to-turbopack.ts"]
  packages_next_codemod_transforms_next_image_experimental_ts["packages/next-codemod/transforms/next-image-experimental.ts"]
  packages_next_codemod_transforms_next_image_to_legacy_image_ts["packages/next-codemod/transforms/next-image-to-legacy-image.ts"]
  packages_next_codemod_transforms_next_lint_to_eslint_cli_ts["packages/next-codemod/transforms/next-lint-to-eslint-cli.ts"]
  packages_next_codemod_transforms_next_og_import_ts["packages/next-codemod/transforms/next-og-import.ts"]
  packages_next_codemod_transforms_next_request_geo_ip_ts["packages/next-codemod/transforms/next-request-geo-ip.ts"]
  packages_next_codemod_transforms_remove_experimental_ppr_ts["packages/next-codemod/transforms/remove-experimental-ppr.ts"]
  packages_next_codemod_transforms_remove_partial_prefetch_ts["packages/next-codemod/transforms/remove-partial-prefetch.ts"]
  packages_next_codemod_transforms_remove_unstable_prefix_ts["packages/next-codemod/transforms/remove-unstable-prefix.ts"]
  packages_next_codemod_bin_agents_md_ts --> packages_next_codemod_bin_shared_ts
  packages_next_codemod_bin_agents_md_ts --> packages_next_codemod_lib_agents_md_ts
  packages_next_codemod_bin_agents_md_ts --> packages_next_codemod_lib_utils_ts
  packages_next_codemod_bin_next_codemod_ts --> packages_next_codemod_bin_agents_md_ts
  packages_next_codemod_bin_next_codemod_ts --> packages_next_codemod_bin_shared_ts
  packages_next_codemod_bin_next_codemod_ts --> packages_next_codemod_bin_transform_ts
  packages_next_codemod_bin_next_codemod_ts --> packages_next_codemod_bin_upgrade_ts
  packages_next_codemod_bin_transform_ts --> packages_next_codemod_lib_handle_package_ts
  packages_next_codemod_bin_transform_ts --> packages_next_codemod_lib_utils_ts
  packages_next_codemod_bin_upgrade_ts --> packages_next_codemod_bin_shared_ts
  packages_next_codemod_bin_upgrade_ts --> packages_next_codemod_bin_transform_ts
  packages_next_codemod_bin_upgrade_ts --> packages_next_codemod_lib_agents_md_ts
  packages_next_codemod_bin_upgrade_ts --> packages_next_codemod_lib_eslint_specifier_ts
  packages_next_codemod_bin_upgrade_ts --> packages_next_codemod_lib_handle_package_ts
  packages_next_codemod_bin_upgrade_ts --> packages_next_codemod_lib_utils_ts
  packages_next_codemod_lib_cra_to_next_global_css_transform_ts --> packages_next_codemod_lib_parser_ts
  packages_next_codemod_lib_cra_to_next_index_to_component_ts --> packages_next_codemod_lib_parser_ts
  packages_next_codemod_transforms_add_missing_react_import_ts --> packages_next_codemod_lib_parser_ts
  packages_next_codemod_transforms_app_dir_runtime_config_experimental_edge_ts --> packages_next_codemod_lib_parser_ts
  packages_next_codemod_transforms_built_in_next_font_ts --> packages_next_codemod_lib_parser_ts
  packages_next_codemod_transforms_cache_components_instant_false_ts --> packages_next_codemod_lib_parser_ts
  packages_next_codemod_transforms_cache_components_instant_false_ts --> packages_next_codemod_lib_utils_ts
  packages_next_codemod_transforms_cra_to_next_ts --> packages_next_codemod_lib_cra_to_next_global_css_transform_ts
  packages_next_codemod_transforms_cra_to_next_ts --> packages_next_codemod_lib_cra_to_next_index_to_component_ts
  packages_next_codemod_transforms_cra_to_next_ts --> packages_next_codemod_lib_html_to_react_attributes_ts
  packages_next_codemod_transforms_cra_to_next_ts --> packages_next_codemod_lib_install_ts
  packages_next_codemod_transforms_cra_to_next_ts --> packages_next_codemod_lib_run_jscodeshift_ts
  packages_next_codemod_transforms_lib_async_request_api_index_ts --> packages_next_codemod_transforms_lib_async_request_api_next_async_dynamic_api_ts
  packages_next_codemod_transforms_lib_async_request_api_index_ts --> packages_next_codemod_transforms_lib_async_request_api_next_async_dynamic_prop_ts
  packages_next_codemod_transforms_lib_async_request_api_next_async_dynamic_api_ts --> packages_next_codemod_lib_parser_ts
  packages_next_codemod_transforms_lib_async_request_api_next_async_dynamic_api_ts --> packages_next_codemod_lib_utils_ts
  packages_next_codemod_transforms_lib_async_request_api_next_async_dynamic_api_ts --> packages_next_codemod_transforms_lib_async_request_api_utils_ts
  packages_next_codemod_transforms_lib_async_request_api_next_async_dynamic_prop_ts --> packages_next_codemod_lib_parser_ts
  packages_next_codemod_transforms_lib_async_request_api_next_async_dynamic_prop_ts --> packages_next_codemod_lib_utils_ts
  packages_next_codemod_transforms_lib_async_request_api_next_async_dynamic_prop_ts --> packages_next_codemod_transforms_lib_async_request_api_utils_ts
  packages_next_codemod_transforms_lib_async_request_api_utils_ts --> packages_next_codemod_lib_utils_ts
  packages_next_codemod_transforms_metadata_to_viewport_export_ts --> packages_next_codemod_lib_parser_ts
  packages_next_codemod_transforms_middleware_to_proxy_ts --> packages_next_codemod_lib_parser_ts
  packages_next_codemod_transforms_middleware_to_proxy_ts --> packages_next_codemod_transforms_lib_utils_ts
  packages_next_codemod_transforms_name_default_component_ts --> packages_next_codemod_lib_parser_ts
  packages_next_codemod_transforms_new_link_ts --> packages_next_codemod_lib_parser_ts
  packages_next_codemod_transforms_new_link_ts --> packages_next_codemod_lib_utils_ts
  packages_next_codemod_transforms_next_async_request_api_ts --> packages_next_codemod_transforms_lib_async_request_api_index_ts
  packages_next_codemod_transforms_next_experimental_turbo_to_turbopack_ts --> packages_next_codemod_lib_parser_ts
  packages_next_codemod_transforms_next_experimental_turbo_to_turbopack_ts --> packages_next_codemod_transforms_lib_utils_ts
  packages_next_codemod_transforms_next_image_experimental_ts --> packages_next_codemod_lib_parser_ts
  packages_next_codemod_transforms_next_image_experimental_ts --> packages_next_codemod_transforms_lib_utils_ts
  packages_next_codemod_transforms_next_image_to_legacy_image_ts --> packages_next_codemod_lib_parser_ts
  packages_next_codemod_transforms_next_lint_to_eslint_cli_ts --> packages_next_codemod_lib_handle_package_ts
  packages_next_codemod_transforms_next_lint_to_eslint_cli_ts --> packages_next_codemod_lib_parser_ts
  packages_next_codemod_transforms_next_og_import_ts --> packages_next_codemod_lib_parser_ts
  packages_next_codemod_transforms_next_request_geo_ip_ts --> packages_next_codemod_lib_parser_ts
  packages_next_codemod_transforms_remove_experimental_ppr_ts --> packages_next_codemod_lib_parser_ts
  packages_next_codemod_transforms_remove_partial_prefetch_ts --> packages_next_codemod_lib_parser_ts
  packages_next_codemod_transforms_remove_unstable_prefix_ts --> packages_next_codemod_lib_parser_ts
```

## `examples/cms-agilitycms` (32 files)

```mermaid
flowchart TD
  examples_cms_agilitycms_components_alert_tsx["examples/cms-agilitycms/components/alert.tsx"]
  examples_cms_agilitycms_components_avatar_tsx["examples/cms-agilitycms/components/avatar.tsx"]
  examples_cms_agilitycms_components_container_tsx["examples/cms-agilitycms/components/container.tsx"]
  examples_cms_agilitycms_components_cover_image_tsx["examples/cms-agilitycms/components/cover-image.tsx"]
  examples_cms_agilitycms_components_date_tsx["examples/cms-agilitycms/components/date.tsx"]
  examples_cms_agilitycms_components_footer_tsx["examples/cms-agilitycms/components/footer.tsx"]
  examples_cms_agilitycms_components_header_tsx["examples/cms-agilitycms/components/header.tsx"]
  examples_cms_agilitycms_components_hero_post_tsx["examples/cms-agilitycms/components/hero-post.tsx"]
  examples_cms_agilitycms_components_intro_tsx["examples/cms-agilitycms/components/intro.tsx"]
  examples_cms_agilitycms_components_layout_tsx["examples/cms-agilitycms/components/layout.tsx"]
  examples_cms_agilitycms_components_meta_tsx["examples/cms-agilitycms/components/meta.tsx"]
  examples_cms_agilitycms_components_more_stories_tsx["examples/cms-agilitycms/components/more-stories.tsx"]
  examples_cms_agilitycms_components_post_body_tsx["examples/cms-agilitycms/components/post-body.tsx"]
  examples_cms_agilitycms_components_post_details_tsx["examples/cms-agilitycms/components/post-details.tsx"]
  examples_cms_agilitycms_components_post_header_tsx["examples/cms-agilitycms/components/post-header.tsx"]
  examples_cms_agilitycms_components_post_preview_tsx["examples/cms-agilitycms/components/post-preview.tsx"]
  examples_cms_agilitycms_components_post_title_tsx["examples/cms-agilitycms/components/post-title.tsx"]
  examples_cms_agilitycms_components_section_separator_tsx["examples/cms-agilitycms/components/section-separator.tsx"]
  examples_cms_agilitycms_lib_api_ts["examples/cms-agilitycms/lib/api.ts"]
  examples_cms_agilitycms_lib_components_content_zone_tsx["examples/cms-agilitycms/lib/components/content-zone.tsx"]
  examples_cms_agilitycms_lib_components_image_tsx["examples/cms-agilitycms/lib/components/image.tsx"]
  examples_cms_agilitycms_lib_components_one_column_template_tsx["examples/cms-agilitycms/lib/components/one-column-template.tsx"]
  examples_cms_agilitycms_lib_components_page_template_tsx["examples/cms-agilitycms/lib/components/page-template.tsx"]
  examples_cms_agilitycms_lib_constants_ts["examples/cms-agilitycms/lib/constants.ts"]
  examples_cms_agilitycms_lib_dependencies_ts["examples/cms-agilitycms/lib/dependencies.ts"]
  examples_cms_agilitycms_lib_normalize_ts["examples/cms-agilitycms/lib/normalize.ts"]
  examples_cms_agilitycms_lib_preview_ts["examples/cms-agilitycms/lib/preview.ts"]
  examples_cms_agilitycms_lib_use_preview_redirect_ts["examples/cms-agilitycms/lib/use-preview-redirect.ts"]
  examples_cms_agilitycms_lib_utils_ts["examples/cms-agilitycms/lib/utils.ts"]
  examples_cms_agilitycms_pages_____slug__tsx["examples/cms-agilitycms/pages/[...slug].tsx"]
  examples_cms_agilitycms_pages_api_preview_ts["examples/cms-agilitycms/pages/api/preview.ts"]
  examples_cms_agilitycms_pages_index_ts["examples/cms-agilitycms/pages/index.ts"]
  examples_cms_agilitycms_components_alert_tsx --> examples_cms_agilitycms_components_container_tsx
  examples_cms_agilitycms_components_alert_tsx --> examples_cms_agilitycms_lib_constants_ts
  examples_cms_agilitycms_components_cover_image_tsx --> examples_cms_agilitycms_lib_components_image_tsx
  examples_cms_agilitycms_components_footer_tsx --> examples_cms_agilitycms_components_container_tsx
  examples_cms_agilitycms_components_footer_tsx --> examples_cms_agilitycms_lib_constants_ts
  examples_cms_agilitycms_components_hero_post_tsx --> examples_cms_agilitycms_components_avatar_tsx
  examples_cms_agilitycms_components_hero_post_tsx --> examples_cms_agilitycms_components_cover_image_tsx
  examples_cms_agilitycms_components_hero_post_tsx --> examples_cms_agilitycms_components_date_tsx
  examples_cms_agilitycms_components_intro_tsx --> examples_cms_agilitycms_lib_constants_ts
  examples_cms_agilitycms_components_layout_tsx --> examples_cms_agilitycms_components_alert_tsx
  examples_cms_agilitycms_components_layout_tsx --> examples_cms_agilitycms_components_footer_tsx
  examples_cms_agilitycms_components_layout_tsx --> examples_cms_agilitycms_components_meta_tsx
  examples_cms_agilitycms_components_meta_tsx --> examples_cms_agilitycms_lib_constants_ts
  examples_cms_agilitycms_components_more_stories_tsx --> examples_cms_agilitycms_components_post_preview_tsx
  examples_cms_agilitycms_components_post_details_tsx --> examples_cms_agilitycms_components_header_tsx
  examples_cms_agilitycms_components_post_details_tsx --> examples_cms_agilitycms_components_post_body_tsx
  examples_cms_agilitycms_components_post_details_tsx --> examples_cms_agilitycms_components_post_header_tsx
  examples_cms_agilitycms_components_post_details_tsx --> examples_cms_agilitycms_components_section_separator_tsx
  examples_cms_agilitycms_components_post_details_tsx --> examples_cms_agilitycms_lib_constants_ts
  examples_cms_agilitycms_components_post_header_tsx --> examples_cms_agilitycms_components_avatar_tsx
  examples_cms_agilitycms_components_post_header_tsx --> examples_cms_agilitycms_components_cover_image_tsx
  examples_cms_agilitycms_components_post_header_tsx --> examples_cms_agilitycms_components_date_tsx
  examples_cms_agilitycms_components_post_header_tsx --> examples_cms_agilitycms_components_post_title_tsx
  examples_cms_agilitycms_components_post_preview_tsx --> examples_cms_agilitycms_components_avatar_tsx
  examples_cms_agilitycms_components_post_preview_tsx --> examples_cms_agilitycms_components_cover_image_tsx
  examples_cms_agilitycms_components_post_preview_tsx --> examples_cms_agilitycms_components_date_tsx
  examples_cms_agilitycms_lib_api_ts --> examples_cms_agilitycms_lib_constants_ts
  examples_cms_agilitycms_lib_api_ts --> examples_cms_agilitycms_lib_dependencies_ts
  examples_cms_agilitycms_lib_api_ts --> examples_cms_agilitycms_lib_normalize_ts
  examples_cms_agilitycms_lib_api_ts ==> examples_cms_agilitycms_lib_preview_ts
  examples_cms_agilitycms_lib_api_ts --> examples_cms_agilitycms_lib_utils_ts
  examples_cms_agilitycms_lib_components_content_zone_tsx --> examples_cms_agilitycms_lib_dependencies_ts
  examples_cms_agilitycms_lib_components_one_column_template_tsx --> examples_cms_agilitycms_lib_components_content_zone_tsx
  examples_cms_agilitycms_lib_components_page_template_tsx --> examples_cms_agilitycms_lib_dependencies_ts
  examples_cms_agilitycms_lib_dependencies_ts --> examples_cms_agilitycms_lib_utils_ts
  examples_cms_agilitycms_lib_preview_ts ==> examples_cms_agilitycms_lib_api_ts
  examples_cms_agilitycms_lib_preview_ts --> examples_cms_agilitycms_lib_constants_ts
  examples_cms_agilitycms_pages_____slug__tsx --> examples_cms_agilitycms_components_container_tsx
  examples_cms_agilitycms_pages_____slug__tsx --> examples_cms_agilitycms_components_layout_tsx
  examples_cms_agilitycms_pages_____slug__tsx --> examples_cms_agilitycms_lib_api_ts
  examples_cms_agilitycms_pages_____slug__tsx --> examples_cms_agilitycms_lib_components_page_template_tsx
  examples_cms_agilitycms_pages_____slug__tsx --> examples_cms_agilitycms_lib_constants_ts
  examples_cms_agilitycms_pages_____slug__tsx --> examples_cms_agilitycms_lib_use_preview_redirect_ts
  examples_cms_agilitycms_pages_api_preview_ts --> examples_cms_agilitycms_lib_api_ts
  examples_cms_agilitycms_pages_index_ts --> examples_cms_agilitycms_pages_____slug__tsx
  linkStyle 29,35 stroke:#d32f2f,stroke-width:3px
  classDef cycle stroke:#d32f2f,stroke-width:3px
  class examples_cms_agilitycms_lib_api_ts,examples_cms_agilitycms_lib_preview_ts cycle
```

> Thick red arrows: circular imports that happen as modules load.

> ℹ️ This file renders the complete Mermaid diagram on GitHub.
> For raw Mermaid source, see [**FLOW-full.mmd**](./FLOW-full.mmd). Every file and import, ungrouped and nothing omitted: [**flow-complete.mmd**](./flow-complete.mmd)

---

<sub>Generated by [GNOST](https://gnost.readthedocs.io) 0.12.0rc1. Try it on your own code: `npx gnost-cli onboard .`</sub>
