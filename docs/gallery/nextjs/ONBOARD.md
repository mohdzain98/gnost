# next.js — Project Onboarding Guide

_Generated automatically by <a href='https://gnost.readthedocs.io'>GNOST</a>._

## Project Overview

- **Root:** `https://github.com/vercel/next.js`
- **Languages:** python (2), javascript (2110), typescript (3675)
- **Framework:** Next.js, React

## Summary Table

| Language | Files | LOC |
|---|---:|---:|
| CSS | 744 | 35201 |
| HTML | 15 | 149 |
| JavaScript | 11844 | 1077420 |
| Python | 2 | 369 |
| TypeScript | 15779 | 997482 |

## Stats Table

| Language | Files | Code | Comments | Blanks | LOC |
|---|---:|---:|---:|---:|---:|
| CSS | 744 | 27003 | 4963 | 3235 | 35201 |
| HTML | 15 | 147 | 1 | 1 | 149 |
| JavaScript | 11844 | 1047732 | 8681 | 21007 | 1077420 |
| Python | 2 | 302 | 7 | 60 | 369 |
| TypeScript | 15779 | 845915 | 54014 | 97553 | 997482 |

## Get it running

_Read from this project's own files. Each line names its source; nothing is guessed._

**Prerequisites**

- Node.js >=20.9.0 _(package.json)_

**Install**

- `pnpm install` _(package.json)_

**Build**

- `pnpm build` _(package.json)_

**Run**

- `pnpm dev` _(package.json)_

**Test**

- `pnpm test` _(package.json)_

**Check the code**

- `pnpm lint` _(package.json)_

## Entry Points

- `.github/actions/needs-triage/src/index.ts` — Common JS entry filename
- `.github/actions/next-integration-stat/src/index.ts` — Common JS entry filename
- `.github/actions/pr-auto-label/src/index.ts` — Common JS entry filename
- `.github/actions/pr-stack-ci-gate/src/index.ts` — Common JS entry filename
- `.github/actions/validate-docs-links/src/index.ts` — Common JS entry filename
- `bench/next-minimal-server/bin/minimal-server.js` — Server listen() call
- `evals/evals/agent-041-optimize-ppr-shell/EVAL.ts` — Server listen() call
- `evals/evals/agent-063-request-insights-retrospective/eval-setup.mjs` — Server listen() call
- `examples/custom-server/server.ts` — Server listen() call
- `examples/with-http2/server.js` — Server listen() call
- `examples/with-msw/mocks/index.ts` — Server listen() call
- `examples/with-stencil/packages/test-component/src/index.ts` — Common JS entry filename
- `packages/eslint-config-next/src/index.ts` — Common JS entry filename
- `packages/eslint-plugin-next/src/index.ts` — Common JS entry filename
- `packages/next-mcp/src/index.ts` — Common JS entry filename
- `packages/next-mcp/src/route.ts` — Server listen() call
- `packages/next-playwright/src/index.ts` — Common JS entry filename
- `packages/next-polyfill-module/src/index.js` — Common JS entry filename
- `packages/next-polyfill-nomodule/src/index.js` — Common JS entry filename
- `packages/next-routing/src/index.ts` — Common JS entry filename
- `packages/next/src/cli/internal/turbo-trace-server.ts` — Server listen() call
- `packages/next/src/compiled/edge-runtime/index.js` — Server listen() call
- `packages/next/src/compiled/httpxy/index.js` — Server listen() call
- `packages/next/src/compiled/ws/index.js` — Server listen() call
- `packages/next/src/experimental/testing/server/index.ts` — Common JS entry filename
- `packages/next/src/experimental/testmode/proxy/server.ts` — Server listen() call
- `packages/next/src/server/lib/start-server.ts` — Server listen() call
- `packages/next/src/server/lib/worker-utils.ts` — Server listen() call
- `packages/next/src/server/next.ts` — Server listen() call
- `packages/next/src/server/normalizers/built/app/index.ts` — Common JS entry filename
- `packages/tracing-napi/src/index.ts` — Common JS entry filename
- `scripts/minimal-server.js` — Server listen() call
- `turbopack/crates/turbopack-create-test-app/src/templates/vite-server.mjs` — Server listen() call
- `turbopack/crates/turbopack-ecmascript-runtime/js/src/main.js` — Common JS entry filename
- `turbopack/scripts/analyze_cache_effectiveness.py` — __main__ guard

## Execution Flow (High Level)

- `.github/actions/needs-triage/src/index.ts`
- `.github/actions/next-integration-stat/src/index.ts`
- `.github/actions/pr-auto-label/src/index.ts`
- `.github/actions/pr-stack-ci-gate/src/index.ts` → `.github/actions/pr-stack-ci-gate/src/gate.ts`
- `.github/actions/validate-docs-links/src/index.ts`

_(63790 additional paths omitted for clarity.)_

## Execution Flow (Overview)

```mermaid
flowchart TD
  dir_apps_bundle_analyzer_lib["apps/bundle-analyzer/lib<br/>4 files"]
  dir_bench_basic_app_app["bench/basic-app/app<br/>5 files"]
  dir_evals_evals_agent_059_bundle_optimizer_next_dynamic["evals/evals/agent-059-bundle-optimizer-next-dynamic<br/>1 file"]
  dir_evals_evals_agent_060_bundle_optimizer_rsc_markdown["evals/evals/agent-060-bundle-optimizer-rsc-markdown<br/>1 file"]
  dir_evals_evals_agent_061_bundle_optimizer_dedupe_packages["evals/evals/agent-061-bundle-optimizer-dedupe-packages<br/>1 file"]
  dir_evals_lib_bundle_optimizer["evals/lib/bundle-optimizer<br/>1 file"]
  dir_evals_next_upgrade_runner["evals/next-upgrade/runner<br/>1 file"]
  dir_evals_next_upgrade_verifier["evals/next-upgrade/verifier<br/>1 file"]
  dir_examples_api_routes_apollo_server_and_client_auth_apollo["examples/api-routes-apollo-server-and-client-auth/apollo<br/>3 files"]
  dir_examples_api_routes_apollo_server_and_client_auth_lib["examples/api-routes-apollo-server-and-client-auth/lib<br/>1 file"]
  dir_examples_api_routes_apollo_server_and_client_apollo["examples/api-routes-apollo-server-and-client/apollo<br/>2 files"]
  dir_examples_blog_with_comment_components["examples/blog-with-comment/components<br/>2 files"]
  dir_examples_blog_with_comment_hooks["examples/blog-with-comment/hooks<br/>1 file"]
  dir_examples_cms_agilitycms_components["examples/cms-agilitycms/components<br/>7 files"]
  dir_examples_cms_agilitycms_lib["examples/cms-agilitycms/lib<br/>5 files"]
  dir_examples_cms_agilitycms_pages["examples/cms-agilitycms/pages<br/>1 file"]
  dir_examples_cms_builder_io_components["examples/cms-builder-io/components<br/>3 files"]
  dir_examples_cms_contentful_app["examples/cms-contentful/app<br/>2 files"]
  dir_examples_cms_dotcms_components["examples/cms-dotcms/components<br/>2 files"]
  dir_examples_cms_drupal_components["examples/cms-drupal/components<br/>6 files"]
  dir_examples_cms_enterspeed_components["examples/cms-enterspeed/components<br/>9 files"]
  dir_examples_cms_enterspeed_types["examples/cms-enterspeed/types<br/>1 file"]
  dir_examples_cms_graphcms_components["examples/cms-graphcms/components<br/>6 files"]
  dir_examples_cms_kontent_ai_components["examples/cms-kontent-ai/components<br/>10 files"]
  dir_examples_cms_kontent_ai_models["examples/cms-kontent-ai/models<br/>2 files"]
  dir_examples_cms_payload_app["examples/cms-payload/app<br/>1 file"]
  dir_examples_cms_payload_components["examples/cms-payload/components<br/>20 files"]
  dir_examples_cms_payload_payload["examples/cms-payload/payload<br/>18 files"]
  dir_examples_cms_prismic_components["examples/cms-prismic/components<br/>7 files"]
  dir_examples_cms_prismic_slices["examples/cms-prismic/slices<br/>1 file"]
  dir_examples_cms_sitefinity_components["examples/cms-sitefinity/components<br/>6 files"]
  dir_examples_cms_sitefinity_interfaces["examples/cms-sitefinity/interfaces<br/>1 file"]
  dir_examples_cms_sitefinity_lib["examples/cms-sitefinity/lib<br/>1 file"]
  dir_examples_cms_takeshape_components["examples/cms-takeshape/components<br/>6 files"]
  dir_examples_cms_tina__tina["examples/cms-tina/.tina<br/>2 files"]
  dir_examples_cms_tina_components["examples/cms-tina/components<br/>6 files"]
  dir_examples_cms_umbraco_heartcore_components["examples/cms-umbraco-heartcore/components<br/>6 files"]
  dir_examples_cms_umbraco_components["examples/cms-umbraco/components<br/>10 files"]
  dir_examples_cms_umbraco_lib["examples/cms-umbraco/lib<br/>1 file"]
  dir_examples_cms_umbraco_types["examples/cms-umbraco/types<br/>3 files"]
  dir_examples_cms_webiny_components["examples/cms-webiny/components<br/>6 files"]
  dir_examples_eve_agent["examples/eve/agent<br/>2 files"]
  dir_examples_with_edgedb_components["examples/with-edgedb/components<br/>2 files"]
  dir_examples_with_edgedb_pages["examples/with-edgedb/pages<br/>1 file"]
  dir_examples_with_facebook_pixel_app["examples/with-facebook-pixel/app<br/>2 files"]
  dir_examples_with_magic_components["examples/with-magic/components<br/>2 files"]
  dir_examples_with_mobx_components["examples/with-mobx/components<br/>3 files"]
  dir_examples_with_msw_mocks["examples/with-msw/mocks<br/>4 files"]
  dir_examples_with_passport_and_next_connect_lib["examples/with-passport-and-next-connect/lib<br/>2 files"]
  dir_examples_with_passport_and_next_connect_middleware["examples/with-passport-and-next-connect/middleware<br/>1 file"]
  dir_examples_with_passport_components["examples/with-passport/components<br/>2 files"]
  dir_examples_with_react_md_typescript_components["examples/with-react-md-typescript/components<br/>2 files"]
  dir_examples_with_redis_app["examples/with-redis/app<br/>2 files"]
  dir_examples_with_redux_lib["examples/with-redux/lib<br/>2 files"]
  dir_examples_with_storybook_stories["examples/with-storybook/stories<br/>2 files"]
  dir_examples_with_turso_app["examples/with-turso/app<br/>2 files"]
  dir_examples_with_typescript_components["examples/with-typescript/components<br/>2 files"]
  dir_examples_with_vercel_blob_components["examples/with-vercel-blob/components<br/>3 files"]
  dir_examples_with_zustand_src["examples/with-zustand/src<br/>4 files"]
  dir_packages_create_next_app["packages/create-next-app<br/>1 file"]
  dir_packages_create_next_app_helpers["packages/create-next-app/helpers<br/>2 files"]
  dir_packages_create_next_app_templates["packages/create-next-app/templates<br/>2 files"]
  dir_packages_eslint_plugin_next_src["packages/eslint-plugin-next/src<br/>23 files"]
  dir_packages_font_src["packages/font/src<br/>3 files"]
  dir_packages_next_codemod_bin["packages/next-codemod/bin<br/>2 files"]
  dir_packages_next_codemod_transforms["packages/next-codemod/transforms<br/>4 files"]
  dir_packages_next_mcp_src["packages/next-mcp/src<br/>2 files"]
  dir_packages_next_routing_src["packages/next-routing/src<br/>4 files"]
  dir_packages_next__storybook["packages/next/.storybook<br/>4 files"]
  dir_packages_next_src["packages/next/src<br/>866 files"]
  dir_packages_react_refresh_utils["packages/react-refresh-utils<br/>1 file"]
  dir_packages_react_refresh_utils_internal["packages/react-refresh-utils/internal<br/>1 file"]
  dir_turbopack_crates_turbopack_node["turbopack/crates/turbopack-node<br/>4 files"]
  dir_evals_evals_agent_059_bundle_optimizer_next_dynamic --> dir_evals_lib_bundle_optimizer
  dir_evals_evals_agent_060_bundle_optimizer_rsc_markdown --> dir_evals_lib_bundle_optimizer
  dir_evals_evals_agent_061_bundle_optimizer_dedupe_packages --> dir_evals_lib_bundle_optimizer
  dir_evals_next_upgrade_verifier -.-> dir_evals_next_upgrade_runner
  dir_examples_api_routes_apollo_server_and_client_auth_apollo --> dir_examples_api_routes_apollo_server_and_client_auth_lib
  dir_examples_blog_with_comment_components --> dir_examples_blog_with_comment_hooks
  dir_examples_cms_agilitycms_pages --> dir_examples_cms_agilitycms_components
  dir_examples_cms_agilitycms_pages -->|2| dir_examples_cms_agilitycms_lib
  dir_examples_cms_enterspeed_components --> dir_examples_cms_enterspeed_types
  dir_examples_cms_payload_app -->|3| dir_examples_cms_payload_components
  dir_examples_cms_payload_app --> dir_examples_cms_payload_payload
  dir_examples_cms_prismic_components --> dir_examples_cms_prismic_slices
  dir_examples_cms_sitefinity_components -.-> dir_examples_cms_sitefinity_interfaces
  dir_examples_cms_sitefinity_lib --> dir_examples_cms_sitefinity_interfaces
  dir_examples_cms_umbraco_components -->|5| dir_examples_cms_umbraco_types
  dir_examples_cms_umbraco_lib -->|3| dir_examples_cms_umbraco_types
  dir_examples_with_edgedb_components --> dir_examples_with_edgedb_pages
  dir_examples_with_edgedb_pages --> dir_examples_with_edgedb_components
  dir_examples_with_passport_and_next_connect_middleware -->|2| dir_examples_with_passport_and_next_connect_lib
  dir_packages_create_next_app -->|2| dir_packages_create_next_app_helpers
  dir_packages_create_next_app --> dir_packages_create_next_app_templates
  dir_packages_create_next_app_templates -->|2| dir_packages_create_next_app_helpers
  dir_packages_next__storybook -.->|9| dir_packages_next_src
  dir_packages_react_refresh_utils_internal -.-> dir_packages_react_refresh_utils
```

> Grouped by folder to stay readable: 73 folders; numbers on arrows count the file-level imports they stand for.
> Dotted arrows: imports that do not run when the module loads.

> 📌 This diagram shows the high-level execution flow.<br>For the complete flow, see [**flow/flow-full.md**](./flow/FLOW-full.md)<br>Raw Mermaid: [flow/flow-full.mmd](./flow/FLOW-full.mmd)<br>Every file and import, ungrouped (for tools and AI): [flow/flow-complete.mmd](./flow/flow-complete.mmd)<br>Interactive explorer: run `gnost open flow` (the page is `flow.html` in this folder; it is rebuilt, not committed)

## Recommended Reading Order

### Start Here

- `.agents/skills/docs-diagrams/scripts/gen.mjs`
- `.agents/skills/sandbox-bench/scripts/bench-analyze.mjs`
- `.agents/skills/sandbox-bench/scripts/bench-collect.mjs`
- `.agents/skills/sandbox-bench/scripts/bench-status.mjs`
- `.agents/skills/sandbox-bench/scripts/sandbox-e2e.mjs`
- `.agents/skills/sandbox-bench/scripts/sandbox-gate.mjs`
- `.agents/skills/sandbox-bench/scripts/sandbox-ssr.mjs`
- `.agents/skills/sandbox-bench/scripts/sandbox-sweep.mjs`
- `.github/actions/needs-triage/src/index.ts`
- `.github/actions/next-integration-stat/src/index.ts`
- `.github/actions/pr-auto-label/src/index.ts`
- `.github/actions/pr-stack-ci-gate/src/index.ts`
- `.github/actions/validate-docs-links/src/index.ts`
- `.github/actions/warm-go-build-cache/needs-go.mjs`
- `apps/bundle-analyzer/components/index.ts`
- _...and 890 more (closest to an entry point listed first)_

### Core Logic

- `examples/with-msw/mocks/index.ts`
- `packages/eslint-config-next/src/index.ts`
- `packages/next-playwright/src/index.ts`
- `.agents/skills/sandbox-bench/scripts/bench-common.mjs`
- `.agents/skills/sandbox-bench/scripts/bench-db.mjs`
- `apps/bundle-analyzer/lib/diff.ts`
- `apps/bundle-analyzer/lib/layout-treemap.ts`
- `apps/bundle-analyzer/lib/treemap-layout.ts`
- `apps/bundle-analyzer/lib/utils.ts`
- `bench/basic-app/app/streaming/_shared/stress-page.js`
- `bench/basic-app/app/ui/alert-banner.js`
- `bench/basic-app/app/ui/announcement-banner.js`
- `bench/basic-app/app/ui/api-token.js`
- `bench/basic-app/app/ui/avatar.js`
- `bench/basic-app/app/ui/billing-meter.js`
- _...and 1334 more (closest to an entry point listed first)_

### Supporting / Leaf Code

- `.github/actions/needs-triage/src/index.ts`
- `.github/actions/next-integration-stat/src/index.ts`
- `.github/actions/pr-auto-label/src/index.ts`
- `.github/actions/validate-docs-links/src/index.ts`
- `bench/next-minimal-server/bin/minimal-server.js`
- `evals/evals/agent-041-optimize-ppr-shell/EVAL.ts`
- `evals/evals/agent-063-request-insights-retrospective/eval-setup.mjs`
- `examples/custom-server/server.ts`
- `examples/with-http2/server.js`
- `examples/with-stencil/packages/test-component/src/index.ts`
- `packages/next-polyfill-module/src/index.js`
- `packages/next-polyfill-nomodule/src/index.js`
- `packages/next/src/cli/internal/turbo-trace-server.ts`
- `packages/next/src/compiled/edge-runtime/index.js`
- `packages/next/src/compiled/httpxy/index.js`
- _...and 1214 more (closest to an entry point listed first)_

## 📘 First Files to Read
- **`packages/next/.storybook/decorators/with-shadow-portal.tsx`**
  - Core logic file referenced by multiple execution paths
- **`packages/next/src/next-devtools/dev-overlay/components/shadow-portal.tsx`**
  - Core logic file referenced by multiple execution paths
- **`packages/next/src/server/app-render/work-async-storage.external.ts`**
  - Core logic file referenced by multiple execution paths
- **`packages/next/src/server/config-shared.ts`**
  - Core logic file referenced by multiple execution paths
- **`packages/next/src/lib/constants.ts`**
  - Core logic file referenced by multiple execution paths
- **`packages/next/src/client/index.tsx`**
  - Core logic file referenced by multiple execution paths
- **`packages/next/src/client/app-index.tsx`**
  - Core logic file referenced by multiple execution paths
- **`packages/next/src/next-devtools/dev-overlay/shared.ts`**
  - Core logic file referenced by multiple execution paths
- **`packages/next/src/client/router.ts`**
  - Core logic file referenced by multiple execution paths
- **`packages/next/src/types.ts`**
  - Core logic file referenced by multiple execution paths

## ⚠️ Caution Areas
### `packages/next/src/client/components/segment-cache/cache.ts`
- **Type:** circular_dependency
- **Severity:** 5
- **Caution score:** 99.8/100 (partial: some checks need Python)
- Part of an import-time circular dependency; about 458 branches (estimated); 3,828 lines of code
### `packages/next/src/server/app-render/app-render.tsx`
- **Type:** circular_dependency
- **Severity:** 5
- **Caution score:** 99.8/100 (partial: some checks need Python)
- Part of an import-time circular dependency; about 1113 branches (estimated); 10,517 lines of code
### `packages/next/src/server/config-shared.ts`
- **Type:** circular_dependency
- **Severity:** 5
- **Caution score:** 99.8/100 (partial: some checks need Python)
- Part of an import-time circular dependency; imported by 59 files; about 606 branches (estimated)
### `packages/next/src/server/config.ts`
- **Type:** circular_dependency
- **Severity:** 5
- **Caution score:** 99.8/100 (partial: some checks need Python)
- Part of an import-time circular dependency; about 519 branches (estimated); 2,656 lines of code
### `packages/next/src/server/base-server.ts`
- **Type:** circular_dependency
- **Severity:** 5
- **Caution score:** 99.6/100 (partial: some checks need Python)
- Part of an import-time circular dependency; about 643 branches (estimated); 3,197 lines of code
### `packages/next/src/server/dev/hot-reloader-turbopack.ts`
- **Type:** circular_dependency
- **Severity:** 5
- **Caution score:** 99.6/100 (partial: some checks need Python)
- Part of an import-time circular dependency; about 414 branches (estimated); 2,625 lines of code
### `packages/next/src/server/dev/hot-reloader-webpack.ts`
- **Type:** circular_dependency
- **Severity:** 5
- **Caution score:** 99.6/100 (partial: some checks need Python)
- Part of an import-time circular dependency; about 262 branches (estimated); 1,836 lines of code
### `packages/next/src/server/lib/router-server.ts`
- **Type:** circular_dependency
- **Severity:** 5
- **Caution score:** 99.6/100 (partial: some checks need Python)
- Part of an import-time circular dependency; about 325 branches (estimated); 1,430 lines of code
### `packages/next/src/server/lib/router-utils/setup-dev-bundler.ts`
- **Type:** circular_dependency
- **Severity:** 5
- **Caution score:** 99.6/100 (partial: some checks need Python)
- Part of an import-time circular dependency; about 283 branches (estimated); 1,647 lines of code
### `packages/next/src/server/next-server.ts`
- **Type:** circular_dependency
- **Severity:** 5
- **Caution score:** 99.6/100 (partial: some checks need Python)
- Part of an import-time circular dependency; about 355 branches (estimated); 2,198 lines of code

## Change Hotspots

_Not available: git log took longer than 120 seconds_

## 🔁 Circular Dependencies

7 import-time, 6 deferred. Import-time cycles load as the modules start and can fail there; deferred ones go through an import inside a function, a type-only import or a dynamic `import()` and are usually intentional.

### Import-time

- `packages/next/src/cli/next-test.ts` _(group of 420 files)_
- `examples/cms-payload/components/Media/Image/index.tsx` → `examples/cms-payload/components/Media/index.tsx` → `examples/cms-payload/components/Media/Image/index.tsx` _(group of 3 files)_
- `bench/vercel/bench.js` → `bench/vercel/project-utils.js` → `bench/vercel/bench.js`
- `examples/cms-agilitycms/lib/api.ts` → `examples/cms-agilitycms/lib/preview.ts` → `examples/cms-agilitycms/lib/api.ts`
- `examples/cms-payload/components/Header/MobileMenuModal.tsx` → `examples/cms-payload/components/Header/index.tsx` → `examples/cms-payload/components/Header/MobileMenuModal.tsx`
- `examples/with-iron-session-cache-components/lib/auth.ts` → `examples/with-iron-session-cache-components/lib/data.ts` → `examples/with-iron-session-cache-components/lib/auth.ts`
- `examples/with-zustand/src/lib/StoreProvider.tsx` → `examples/with-zustand/src/lib/store.ts` → `examples/with-zustand/src/lib/StoreProvider.tsx`

### Deferred

- `packages/next/src/export/adaptive/memory-monitor.ts` → `packages/next/src/export/adaptive/worker-session.ts` → `packages/next/src/export/adaptive/types.ts` → `packages/next/src/export/static-generation-profile.ts` → `packages/next/src/export/adaptive/memory-monitor.ts` _(group of 5 files)_
- `packages/next/src/shared/lib/app-router-types.ts` → `packages/next/src/shared/lib/rsc-transport.ts` → `packages/next/src/shared/lib/app-router-types.ts` _(group of 4 files)_
- `apps/bundle-analyzer/lib/layout-treemap.ts` → `apps/bundle-analyzer/lib/treemap-layout.ts` → `apps/bundle-analyzer/lib/layout-treemap.ts`
- `packages/next/src/server/app-render/action-async-storage-instance.ts` → `packages/next/src/server/app-render/action-async-storage.external.ts` → `packages/next/src/server/app-render/action-async-storage-instance.ts`
- `packages/next/src/server/app-render/console-async-storage-instance.ts` → `packages/next/src/server/app-render/console-async-storage.external.ts` → `packages/next/src/server/app-render/console-async-storage-instance.ts`
- `packages/next/src/server/app-render/dynamic-access-async-storage-instance.ts` → `packages/next/src/server/app-render/dynamic-access-async-storage.external.ts` → `packages/next/src/server/app-render/dynamic-access-async-storage-instance.ts`
## Key Execution Paths

To understand specific scenarios, see the entry-based execution paths:

- 📍 [Entry-based Paths](flow/entry-paths.md)

- 🧭 [folder-based Paths](flow/folder-paths.md)

(Whole system: [flow/FLOW-full.md](flow/FLOW-full.md). For a small project it is the same as [flow/flow-complete.mmd](flow/flow-complete.mmd), every file and import; for a big one FLOW-full groups them by folder to stay readable. Interactive: `gnost open flow`.)

---

<sub>Generated by [GNOST](https://gnost.readthedocs.io) 0.10.1. Try it on your own code: `npx gnost-cli onboard .`</sub>
