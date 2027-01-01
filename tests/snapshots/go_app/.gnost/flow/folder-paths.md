# Keyword-based Execution Paths

These diagrams show execution flows related to key features, auto-detected from the project structure.

## Feature: `api`

### Representative Paths

#### Path Group 1

```mermaid
flowchart LR
  cmd_server_main_go["cmd/server/main.go"]
  internal_api_handlers_go["internal/api/handlers.go"]
  internal_api_router_go["internal/api/router.go"]
  internal_store_store_go["internal/store/store.go"]
  cmd_server_main_go --> internal_api_router_go
  internal_api_router_go --> internal_api_handlers_go
  internal_api_router_go --> internal_store_store_go
```
**Execution chain:** cmd/server/main.go → internal/api/router.go → internal/api/handlers.go

### Combined Flow (All `api` Paths)

```mermaid
flowchart LR
  cmd_server_main_go["cmd/server/main.go"]
  internal_api_handlers_go["internal/api/handlers.go"]
  internal_api_router_go["internal/api/router.go"]
  internal_store_store_go["internal/store/store.go"]
  cmd_server_main_go --> internal_api_router_go
  internal_api_router_go --> internal_api_handlers_go
  internal_api_router_go --> internal_store_store_go
```

## Feature: `cmd`

### Representative Paths

#### Path Group 1

```mermaid
flowchart LR
  cmd_server_main_go["cmd/server/main.go"]
  internal_api_handlers_go["internal/api/handlers.go"]
  internal_api_router_go["internal/api/router.go"]
  internal_store_store_go["internal/store/store.go"]
  cmd_server_main_go --> internal_api_router_go
  internal_api_router_go --> internal_api_handlers_go
  internal_api_router_go --> internal_store_store_go
```
**Execution chain:** cmd/server/main.go → internal/api/router.go → internal/api/handlers.go

#### Path Group 2

```mermaid
flowchart LR
  cmd_server_main_go["cmd/server/main.go"]
  internal_plugins_names_go["internal/plugins/names.go"]
  internal_plugins_register_go["internal/plugins/register.go"]
  cmd_server_main_go --> internal_plugins_register_go
  internal_plugins_register_go --> internal_plugins_names_go
```
**Execution chain:** cmd/server/main.go → internal/plugins/register.go → internal/plugins/names.go

### Combined Flow (All `cmd` Paths)

```mermaid
flowchart LR
  cmd_server_main_go["cmd/server/main.go"]
  cmd_server_options_go["cmd/server/options.go"]
  internal_api_handlers_go["internal/api/handlers.go"]
  internal_api_router_go["internal/api/router.go"]
  internal_plugins_names_go["internal/plugins/names.go"]
  internal_plugins_register_go["internal/plugins/register.go"]
  internal_store_memory_go["internal/store/memory.go"]
  internal_store_store_go["internal/store/store.go"]
  tools_cmd_seed_main_go["tools/cmd/seed/main.go"]
  cmd_server_main_go --> cmd_server_options_go
  cmd_server_main_go --> internal_api_router_go
  cmd_server_main_go --> internal_plugins_register_go
  cmd_server_main_go --> internal_store_memory_go
  internal_api_router_go --> internal_api_handlers_go
  internal_api_router_go --> internal_store_store_go
  internal_plugins_register_go --> internal_plugins_names_go
  internal_store_memory_go --> internal_store_store_go
  tools_cmd_seed_main_go --> internal_store_memory_go
```

## Feature: `internal`

### Representative Paths

#### Path Group 1

```mermaid
flowchart LR
  cmd_server_main_go["cmd/server/main.go"]
  internal_api_handlers_go["internal/api/handlers.go"]
  internal_api_router_go["internal/api/router.go"]
  internal_store_store_go["internal/store/store.go"]
  cmd_server_main_go --> internal_api_router_go
  internal_api_router_go --> internal_api_handlers_go
  internal_api_router_go --> internal_store_store_go
```
**Execution chain:** cmd/server/main.go → internal/api/router.go → internal/api/handlers.go

#### Path Group 2

```mermaid
flowchart LR
  cmd_server_main_go["cmd/server/main.go"]
  internal_plugins_names_go["internal/plugins/names.go"]
  internal_plugins_register_go["internal/plugins/register.go"]
  cmd_server_main_go --> internal_plugins_register_go
  internal_plugins_register_go --> internal_plugins_names_go
```
**Execution chain:** cmd/server/main.go → internal/plugins/register.go → internal/plugins/names.go

### Combined Flow (All `internal` Paths)

```mermaid
flowchart LR
  cmd_server_main_go["cmd/server/main.go"]
  internal_api_handlers_go["internal/api/handlers.go"]
  internal_api_router_go["internal/api/router.go"]
  internal_plugins_names_go["internal/plugins/names.go"]
  internal_plugins_register_go["internal/plugins/register.go"]
  internal_store_memory_go["internal/store/memory.go"]
  internal_store_store_go["internal/store/store.go"]
  tools_cmd_seed_main_go["tools/cmd/seed/main.go"]
  cmd_server_main_go --> internal_api_router_go
  cmd_server_main_go --> internal_plugins_register_go
  cmd_server_main_go --> internal_store_memory_go
  internal_api_router_go --> internal_api_handlers_go
  internal_api_router_go --> internal_store_store_go
  internal_plugins_register_go --> internal_plugins_names_go
  internal_store_memory_go --> internal_store_store_go
  tools_cmd_seed_main_go --> internal_store_memory_go
```

## Feature: `plugins`

### Representative Paths

#### Path Group 1

```mermaid
flowchart LR
  cmd_server_main_go["cmd/server/main.go"]
  internal_plugins_names_go["internal/plugins/names.go"]
  internal_plugins_register_go["internal/plugins/register.go"]
  cmd_server_main_go --> internal_plugins_register_go
  internal_plugins_register_go --> internal_plugins_names_go
```
**Execution chain:** cmd/server/main.go → internal/plugins/register.go → internal/plugins/names.go

### Combined Flow (All `plugins` Paths)

```mermaid
flowchart LR
  cmd_server_main_go["cmd/server/main.go"]
  internal_plugins_names_go["internal/plugins/names.go"]
  internal_plugins_register_go["internal/plugins/register.go"]
  cmd_server_main_go --> internal_plugins_register_go
  internal_plugins_register_go --> internal_plugins_names_go
```

## Feature: `seed`

### Representative Paths

#### Path Group 1

```mermaid
flowchart LR
  internal_store_memory_go["internal/store/memory.go"]
  internal_store_store_go["internal/store/store.go"]
  tools_cmd_seed_main_go["tools/cmd/seed/main.go"]
  internal_store_memory_go --> internal_store_store_go
  tools_cmd_seed_main_go --> internal_store_memory_go
```
**Execution chain:** tools/cmd/seed/main.go → internal/store/memory.go → internal/store/store.go

### Combined Flow (All `seed` Paths)

```mermaid
flowchart LR
  internal_store_memory_go["internal/store/memory.go"]
  internal_store_store_go["internal/store/store.go"]
  tools_cmd_seed_main_go["tools/cmd/seed/main.go"]
  internal_store_memory_go --> internal_store_store_go
  tools_cmd_seed_main_go --> internal_store_memory_go
```

## Feature: `server`

### Representative Paths

#### Path Group 1

```mermaid
flowchart LR
  cmd_server_main_go["cmd/server/main.go"]
  internal_api_handlers_go["internal/api/handlers.go"]
  internal_api_router_go["internal/api/router.go"]
  internal_store_store_go["internal/store/store.go"]
  cmd_server_main_go --> internal_api_router_go
  internal_api_router_go --> internal_api_handlers_go
  internal_api_router_go --> internal_store_store_go
```
**Execution chain:** cmd/server/main.go → internal/api/router.go → internal/api/handlers.go

#### Path Group 2

```mermaid
flowchart LR
  cmd_server_main_go["cmd/server/main.go"]
  internal_plugins_names_go["internal/plugins/names.go"]
  internal_plugins_register_go["internal/plugins/register.go"]
  cmd_server_main_go --> internal_plugins_register_go
  internal_plugins_register_go --> internal_plugins_names_go
```
**Execution chain:** cmd/server/main.go → internal/plugins/register.go → internal/plugins/names.go

### Combined Flow (All `server` Paths)

```mermaid
flowchart LR
  cmd_server_main_go["cmd/server/main.go"]
  cmd_server_options_go["cmd/server/options.go"]
  internal_api_handlers_go["internal/api/handlers.go"]
  internal_api_router_go["internal/api/router.go"]
  internal_plugins_names_go["internal/plugins/names.go"]
  internal_plugins_register_go["internal/plugins/register.go"]
  internal_store_memory_go["internal/store/memory.go"]
  internal_store_store_go["internal/store/store.go"]
  cmd_server_main_go --> cmd_server_options_go
  cmd_server_main_go --> internal_api_router_go
  cmd_server_main_go --> internal_plugins_register_go
  cmd_server_main_go --> internal_store_memory_go
  internal_api_router_go --> internal_api_handlers_go
  internal_api_router_go --> internal_store_store_go
  internal_plugins_register_go --> internal_plugins_names_go
```

## Feature: `store`

### Representative Paths

#### Path Group 1

```mermaid
flowchart LR
  cmd_server_main_go["cmd/server/main.go"]
  internal_api_router_go["internal/api/router.go"]
  internal_store_store_go["internal/store/store.go"]
  cmd_server_main_go --> internal_api_router_go
  internal_api_router_go --> internal_store_store_go
```
**Execution chain:** cmd/server/main.go → internal/api/router.go → internal/store/store.go

#### Path Group 2

```mermaid
flowchart LR
  internal_store_memory_go["internal/store/memory.go"]
  internal_store_store_go["internal/store/store.go"]
  tools_cmd_seed_main_go["tools/cmd/seed/main.go"]
  internal_store_memory_go --> internal_store_store_go
  tools_cmd_seed_main_go --> internal_store_memory_go
```
**Execution chain:** tools/cmd/seed/main.go → internal/store/memory.go → internal/store/store.go

### Combined Flow (All `store` Paths)

```mermaid
flowchart LR
  cmd_server_main_go["cmd/server/main.go"]
  internal_api_router_go["internal/api/router.go"]
  internal_store_memory_go["internal/store/memory.go"]
  internal_store_store_go["internal/store/store.go"]
  tools_cmd_seed_main_go["tools/cmd/seed/main.go"]
  cmd_server_main_go --> internal_api_router_go
  cmd_server_main_go --> internal_store_memory_go
  internal_api_router_go --> internal_store_store_go
  internal_store_memory_go --> internal_store_store_go
  tools_cmd_seed_main_go --> internal_store_memory_go
```

## Feature: `tools`

### Representative Paths

#### Path Group 1

```mermaid
flowchart LR
  internal_store_memory_go["internal/store/memory.go"]
  internal_store_store_go["internal/store/store.go"]
  tools_cmd_seed_main_go["tools/cmd/seed/main.go"]
  internal_store_memory_go --> internal_store_store_go
  tools_cmd_seed_main_go --> internal_store_memory_go
```
**Execution chain:** tools/cmd/seed/main.go → internal/store/memory.go → internal/store/store.go

### Combined Flow (All `tools` Paths)

```mermaid
flowchart LR
  internal_store_memory_go["internal/store/memory.go"]
  internal_store_store_go["internal/store/store.go"]
  tools_cmd_seed_main_go["tools/cmd/seed/main.go"]
  internal_store_memory_go --> internal_store_store_go
  tools_cmd_seed_main_go --> internal_store_memory_go
```

---

<sub>Generated by [GNOST](https://gnost.readthedocs.io) <VERSION>. Try it on your own code: `npx gnost-cli onboard .`</sub>
