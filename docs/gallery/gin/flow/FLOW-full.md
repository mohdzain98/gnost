# Full Execution Flow

```mermaid
flowchart TD
  dir__root_["(root)<br/>17 files"]
  dir_binding["binding<br/>17 files"]
  dir_codec_json["codec/json<br/>5 files"]
  dir_ginS["ginS<br/>1 file"]
  dir_internal_bytesconv["internal/bytesconv<br/>1 file"]
  dir_internal_fs["internal/fs<br/>1 file"]
  dir_internal_querybody["internal/querybody<br/>1 file"]
  dir_render["render<br/>14 files"]
  dir__root_ -->|7| dir_binding
  dir__root_ --> dir_codec_json
  dir__root_ -->|4| dir_internal_bytesconv
  dir__root_ --> dir_internal_fs
  dir__root_ --> dir_internal_querybody
  dir__root_ -->|14| dir_render
  dir_binding -->|2| dir_codec_json
  dir_binding -->|2| dir_internal_bytesconv
  dir_binding --> dir_internal_querybody
  dir_ginS -->|2| dir__root_
  dir_render --> dir_codec_json
  dir_render -->|2| dir_internal_bytesconv
  dir_render --> dir_internal_fs
```

> Grouped by folder to stay readable: 8 folders; numbers on arrows count the file-level imports they stand for.

# Detail by folder

The diagram above groups files by folder. These show the files inside the biggest folders.

## `(root)` (17 files)

```mermaid
flowchart TD
  auth_go["auth.go"]
  context_go["context.go"]
  context_appengine_go["context_appengine.go"]
  debug_go["debug.go"]
  deprecated_go["deprecated.go"]
  errors_go["errors.go"]
  fs_go["fs.go"]
  gin_go["gin.go"]
  logger_go["logger.go"]
  mode_go["mode.go"]
  path_go["path.go"]
  recovery_go["recovery.go"]
  response_writer_go["response_writer.go"]
  routergroup_go["routergroup.go"]
  test_helpers_go["test_helpers.go"]
  tree_go["tree.go"]
  utils_go["utils.go"]
  auth_go --> context_go
  auth_go --> gin_go
  auth_go --> utils_go
  context_go --> debug_go
  context_go --> errors_go
  context_go --> gin_go
  context_go --> response_writer_go
  context_go --> tree_go
  context_go --> utils_go
  context_appengine_go --> gin_go
  debug_go --> gin_go
  debug_go --> mode_go
  debug_go --> utils_go
  deprecated_go --> context_go
  errors_go --> utils_go
  gin_go --> context_go
  gin_go --> debug_go
  gin_go --> logger_go
  gin_go --> path_go
  gin_go --> recovery_go
  gin_go --> routergroup_go
  gin_go --> tree_go
  gin_go --> utils_go
  logger_go --> context_go
  logger_go --> errors_go
  logger_go --> gin_go
  logger_go --> mode_go
  recovery_go --> context_go
  recovery_go --> debug_go
  recovery_go --> gin_go
  recovery_go --> logger_go
  recovery_go --> mode_go
  response_writer_go --> debug_go
  routergroup_go --> context_go
  routergroup_go --> fs_go
  routergroup_go --> gin_go
  routergroup_go --> utils_go
  test_helpers_go --> context_go
  test_helpers_go --> gin_go
  tree_go --> gin_go
  tree_go --> utils_go
  utils_go --> context_go
  utils_go --> debug_go
  utils_go --> gin_go
```

## `binding` (17 files)

```mermaid
flowchart TD
  binding_binding_go["binding/binding.go"]
  binding_binding_nomsgpack_go["binding/binding_nomsgpack.go"]
  binding_bson_go["binding/bson.go"]
  binding_default_validator_go["binding/default_validator.go"]
  binding_form_go["binding/form.go"]
  binding_form_mapping_go["binding/form_mapping.go"]
  binding_header_go["binding/header.go"]
  binding_json_go["binding/json.go"]
  binding_msgpack_go["binding/msgpack.go"]
  binding_multipart_form_mapping_go["binding/multipart_form_mapping.go"]
  binding_plain_go["binding/plain.go"]
  binding_protobuf_go["binding/protobuf.go"]
  binding_query_go["binding/query.go"]
  binding_toml_go["binding/toml.go"]
  binding_uri_go["binding/uri.go"]
  binding_xml_go["binding/xml.go"]
  binding_yaml_go["binding/yaml.go"]
  binding_binding_go --> binding_bson_go
  binding_binding_go --> binding_default_validator_go
  binding_binding_go --> binding_form_go
  binding_binding_go --> binding_header_go
  binding_binding_go --> binding_json_go
  binding_binding_go --> binding_msgpack_go
  binding_binding_go --> binding_plain_go
  binding_binding_go --> binding_protobuf_go
  binding_binding_go --> binding_query_go
  binding_binding_go --> binding_toml_go
  binding_binding_go --> binding_uri_go
  binding_binding_go --> binding_xml_go
  binding_binding_go --> binding_yaml_go
  binding_binding_nomsgpack_go --> binding_bson_go
  binding_binding_nomsgpack_go --> binding_default_validator_go
  binding_binding_nomsgpack_go --> binding_form_go
  binding_binding_nomsgpack_go --> binding_header_go
  binding_binding_nomsgpack_go --> binding_json_go
  binding_binding_nomsgpack_go --> binding_plain_go
  binding_binding_nomsgpack_go --> binding_protobuf_go
  binding_binding_nomsgpack_go --> binding_query_go
  binding_binding_nomsgpack_go --> binding_toml_go
  binding_binding_nomsgpack_go --> binding_uri_go
  binding_binding_nomsgpack_go --> binding_xml_go
  binding_binding_nomsgpack_go --> binding_yaml_go
  binding_bson_go --> binding_binding_go
  binding_bson_go --> binding_binding_nomsgpack_go
  binding_bson_go --> binding_json_go
  binding_default_validator_go --> binding_binding_go
  binding_default_validator_go --> binding_binding_nomsgpack_go
  binding_form_go --> binding_binding_go
  binding_form_go --> binding_binding_nomsgpack_go
  binding_form_go --> binding_form_mapping_go
  binding_form_go --> binding_multipart_form_mapping_go
  binding_header_go --> binding_binding_go
  binding_header_go --> binding_binding_nomsgpack_go
  binding_header_go --> binding_form_mapping_go
  binding_json_go --> binding_binding_go
  binding_json_go --> binding_binding_nomsgpack_go
  binding_msgpack_go --> binding_binding_go
  binding_msgpack_go --> binding_binding_nomsgpack_go
  binding_msgpack_go --> binding_json_go
  binding_multipart_form_mapping_go --> binding_form_mapping_go
  binding_plain_go --> binding_json_go
  binding_protobuf_go --> binding_json_go
  binding_query_go --> binding_binding_go
  binding_query_go --> binding_binding_nomsgpack_go
  binding_query_go --> binding_form_mapping_go
  binding_toml_go --> binding_binding_go
  binding_toml_go --> binding_binding_nomsgpack_go
  binding_toml_go --> binding_json_go
  binding_uri_go --> binding_binding_go
  binding_uri_go --> binding_binding_nomsgpack_go
  binding_uri_go --> binding_form_mapping_go
  binding_xml_go --> binding_binding_go
  binding_xml_go --> binding_binding_nomsgpack_go
  binding_xml_go --> binding_json_go
  binding_yaml_go --> binding_binding_go
  binding_yaml_go --> binding_binding_nomsgpack_go
  binding_yaml_go --> binding_json_go
```

## `render` (14 files)

```mermaid
flowchart TD
  render_bson_go["render/bson.go"]
  render_data_go["render/data.go"]
  render_html_go["render/html.go"]
  render_json_go["render/json.go"]
  render_msgpack_go["render/msgpack.go"]
  render_pdf_go["render/pdf.go"]
  render_protobuf_go["render/protobuf.go"]
  render_reader_go["render/reader.go"]
  render_redirect_go["render/redirect.go"]
  render_render_go["render/render.go"]
  render_text_go["render/text.go"]
  render_toml_go["render/toml.go"]
  render_xml_go["render/xml.go"]
  render_yaml_go["render/yaml.go"]
  render_bson_go --> render_render_go
  render_data_go --> render_render_go
  render_html_go --> render_render_go
  render_json_go --> render_render_go
  render_msgpack_go --> render_render_go
  render_pdf_go --> render_render_go
  render_protobuf_go --> render_render_go
  render_reader_go --> render_render_go
  render_render_go --> render_data_go
  render_render_go --> render_html_go
  render_render_go --> render_json_go
  render_render_go --> render_pdf_go
  render_render_go --> render_protobuf_go
  render_render_go --> render_reader_go
  render_render_go --> render_redirect_go
  render_render_go --> render_text_go
  render_render_go --> render_toml_go
  render_render_go --> render_xml_go
  render_render_go --> render_yaml_go
  render_text_go --> render_render_go
  render_toml_go --> render_render_go
  render_xml_go --> render_render_go
  render_yaml_go --> render_render_go
```

## `codec/json` (5 files)

```mermaid
flowchart TD
  codec_json_api_go["codec/json/api.go"]
  codec_json_go_json_go["codec/json/go_json.go"]
  codec_json_json_go["codec/json/json.go"]
  codec_json_jsoniter_go["codec/json/jsoniter.go"]
  codec_json_sonic_go["codec/json/sonic.go"]
  codec_json_go_json_go --> codec_json_api_go
  codec_json_go_json_go --> codec_json_jsoniter_go
  codec_json_go_json_go --> codec_json_sonic_go
  codec_json_json_go --> codec_json_api_go
  codec_json_jsoniter_go --> codec_json_api_go
  codec_json_sonic_go --> codec_json_api_go
```

> ℹ️ This file renders the complete Mermaid diagram on GitHub.
> For raw Mermaid source, see [**FLOW-full.mmd**](./FLOW-full.mmd). Every file and import, ungrouped and nothing omitted: [**flow-complete.mmd**](./flow-complete.mmd)

---

<sub>Generated by [GNOST](https://gnost.readthedocs.io) 0.12.0rc1. Try it on your own code: `npx gnost-cli onboard .`</sub>
