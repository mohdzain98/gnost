# Keyword-based Execution Paths

These diagrams show execution flows related to key features, auto-detected from the project structure.

## Feature: `auth`

### Representative Paths

#### Path Group 1

```mermaid
flowchart LR
  auth_go["auth.go"]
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
  codec_json_api_go["codec/json/api.go"]
  context_go["context.go"]
  debug_go["debug.go"]
  errors_go["errors.go"]
  internal_querybody_querybody_go["internal/querybody/querybody.go"]
  mode_go["mode.go"]
  render_bson_go["render/bson.go"]
  render_data_go["render/data.go"]
  render_html_go["render/html.go"]
  render_json_go["render/json.go"]
  render_pdf_go["render/pdf.go"]
  render_protobuf_go["render/protobuf.go"]
  render_reader_go["render/reader.go"]
  render_redirect_go["render/redirect.go"]
  render_render_go["render/render.go"]
  render_text_go["render/text.go"]
  render_toml_go["render/toml.go"]
  render_xml_go["render/xml.go"]
  render_yaml_go["render/yaml.go"]
  response_writer_go["response_writer.go"]
  tree_go["tree.go"]
  auth_go --> context_go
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
  binding_form_go --> binding_form_mapping_go
  binding_form_go --> binding_multipart_form_mapping_go
  context_go --> binding_binding_go
  context_go --> binding_binding_nomsgpack_go
  context_go --> debug_go
  context_go --> errors_go
  context_go --> internal_querybody_querybody_go
  context_go --> render_bson_go
  context_go --> render_data_go
  context_go --> render_html_go
  context_go --> render_json_go
  context_go --> render_pdf_go
  context_go --> render_protobuf_go
  context_go --> render_reader_go
  context_go --> render_redirect_go
  context_go --> render_render_go
  context_go --> render_text_go
  context_go --> render_toml_go
  context_go --> render_xml_go
  context_go --> render_yaml_go
  context_go --> response_writer_go
  context_go --> tree_go
  debug_go --> mode_go
  errors_go --> codec_json_api_go
```
**Execution chain:** auth.go → context.go → binding/binding.go → binding/form.go → binding/form_mapping.go

#### Path Group 2

```mermaid
flowchart LR
  auth_go["auth.go"]
  fs_go["fs.go"]
  gin_go["gin.go"]
  internal_fs_fs_go["internal/fs/fs.go"]
  logger_go["logger.go"]
  path_go["path.go"]
  recovery_go["recovery.go"]
  routergroup_go["routergroup.go"]
  auth_go --> gin_go
  gin_go --> internal_fs_fs_go
  gin_go --> logger_go
  gin_go --> path_go
  gin_go --> recovery_go
  gin_go --> routergroup_go
  routergroup_go --> fs_go
```
**Execution chain:** auth.go → gin.go → routergroup.go → fs.go

### Combined Flow (All `auth` Paths)

```mermaid
flowchart LR
  auth_go["auth.go"]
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
  codec_json_api_go["codec/json/api.go"]
  context_go["context.go"]
  debug_go["debug.go"]
  errors_go["errors.go"]
  fs_go["fs.go"]
  gin_go["gin.go"]
  internal_bytesconv_bytesconv_go["internal/bytesconv/bytesconv.go"]
  internal_fs_fs_go["internal/fs/fs.go"]
  internal_querybody_querybody_go["internal/querybody/querybody.go"]
  logger_go["logger.go"]
  mode_go["mode.go"]
  path_go["path.go"]
  recovery_go["recovery.go"]
  render_bson_go["render/bson.go"]
  render_data_go["render/data.go"]
  render_html_go["render/html.go"]
  render_json_go["render/json.go"]
  render_pdf_go["render/pdf.go"]
  render_protobuf_go["render/protobuf.go"]
  render_reader_go["render/reader.go"]
  render_redirect_go["render/redirect.go"]
  render_render_go["render/render.go"]
  render_text_go["render/text.go"]
  render_toml_go["render/toml.go"]
  render_xml_go["render/xml.go"]
  render_yaml_go["render/yaml.go"]
  response_writer_go["response_writer.go"]
  routergroup_go["routergroup.go"]
  tree_go["tree.go"]
  utils_go["utils.go"]
  auth_go --> context_go
  auth_go --> gin_go
  auth_go --> internal_bytesconv_bytesconv_go
  auth_go --> utils_go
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
  binding_form_go --> binding_form_mapping_go
  binding_form_go --> binding_multipart_form_mapping_go
  context_go --> binding_binding_go
  context_go --> binding_binding_nomsgpack_go
  context_go --> debug_go
  context_go --> errors_go
  context_go --> internal_querybody_querybody_go
  context_go --> render_bson_go
  context_go --> render_data_go
  context_go --> render_html_go
  context_go --> render_json_go
  context_go --> render_pdf_go
  context_go --> render_protobuf_go
  context_go --> render_reader_go
  context_go --> render_redirect_go
  context_go --> render_render_go
  context_go --> render_text_go
  context_go --> render_toml_go
  context_go --> render_xml_go
  context_go --> render_yaml_go
  context_go --> response_writer_go
  context_go --> tree_go
  debug_go --> mode_go
  errors_go --> codec_json_api_go
  gin_go --> internal_fs_fs_go
  gin_go --> logger_go
  gin_go --> path_go
  gin_go --> recovery_go
  gin_go --> routergroup_go
  routergroup_go --> fs_go
```

## Feature: `binding`

### Representative Paths

#### Path Group 1

```mermaid
flowchart LR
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
  context_go["context.go"]
  context_appengine_go["context_appengine.go"]
  gin_go["gin.go"]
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
  binding_form_go --> binding_form_mapping_go
  binding_form_go --> binding_multipart_form_mapping_go
  context_go --> binding_binding_go
  context_go --> binding_binding_nomsgpack_go
  context_appengine_go --> gin_go
  gin_go --> context_go
```
**Execution chain:** context_appengine.go → gin.go → context.go → binding/binding.go → binding/form.go → binding/form_mapping.go

#### Path Group 2

```mermaid
flowchart LR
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
  context_go["context.go"]
  gin_go["gin.go"]
  ginS_gins_go["ginS/gins.go"]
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
  binding_form_go --> binding_form_mapping_go
  binding_form_go --> binding_multipart_form_mapping_go
  context_go --> binding_binding_go
  context_go --> binding_binding_nomsgpack_go
  gin_go --> context_go
  ginS_gins_go --> gin_go
```
**Execution chain:** ginS/gins.go → gin.go → context.go → binding/binding.go → binding/form.go → binding/form_mapping.go

### Combined Flow (All `binding` Paths)

```mermaid
flowchart LR
  auth_go["auth.go"]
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
  codec_json_api_go["codec/json/api.go"]
  context_go["context.go"]
  context_appengine_go["context_appengine.go"]
  deprecated_go["deprecated.go"]
  gin_go["gin.go"]
  ginS_gins_go["ginS/gins.go"]
  internal_bytesconv_bytesconv_go["internal/bytesconv/bytesconv.go"]
  test_helpers_go["test_helpers.go"]
  auth_go --> context_go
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
  binding_form_go --> binding_form_mapping_go
  binding_form_go --> binding_multipart_form_mapping_go
  binding_json_go --> codec_json_api_go
  binding_plain_go --> internal_bytesconv_bytesconv_go
  context_go --> binding_binding_go
  context_go --> binding_binding_nomsgpack_go
  context_appengine_go --> gin_go
  deprecated_go --> binding_binding_go
  deprecated_go --> binding_binding_nomsgpack_go
  gin_go --> context_go
  ginS_gins_go --> gin_go
  test_helpers_go --> context_go
```

## Feature: `bytesconv`

### Representative Paths

#### Path Group 1

```mermaid
flowchart LR
  binding_binding_go["binding/binding.go"]
  binding_plain_go["binding/plain.go"]
  deprecated_go["deprecated.go"]
  internal_bytesconv_bytesconv_go["internal/bytesconv/bytesconv.go"]
  binding_binding_go --> binding_plain_go
  binding_plain_go --> internal_bytesconv_bytesconv_go
  deprecated_go --> binding_binding_go
```
**Execution chain:** deprecated.go → binding/binding.go → binding/plain.go → internal/bytesconv/bytesconv.go

#### Path Group 2

```mermaid
flowchart LR
  internal_bytesconv_bytesconv_go["internal/bytesconv/bytesconv.go"]
  render_json_go["render/json.go"]
  render_msgpack_go["render/msgpack.go"]
  render_render_go["render/render.go"]
  render_json_go --> internal_bytesconv_bytesconv_go
  render_msgpack_go --> render_render_go
  render_render_go --> render_json_go
```
**Execution chain:** render/msgpack.go → render/render.go → render/json.go → internal/bytesconv/bytesconv.go

### Combined Flow (All `bytesconv` Paths)

```mermaid
flowchart LR
  auth_go["auth.go"]
  binding_binding_go["binding/binding.go"]
  binding_plain_go["binding/plain.go"]
  context_appengine_go["context_appengine.go"]
  deprecated_go["deprecated.go"]
  gin_go["gin.go"]
  ginS_gins_go["ginS/gins.go"]
  internal_bytesconv_bytesconv_go["internal/bytesconv/bytesconv.go"]
  render_json_go["render/json.go"]
  render_msgpack_go["render/msgpack.go"]
  render_render_go["render/render.go"]
  test_helpers_go["test_helpers.go"]
  auth_go --> internal_bytesconv_bytesconv_go
  binding_binding_go --> binding_plain_go
  binding_plain_go --> internal_bytesconv_bytesconv_go
  context_appengine_go --> gin_go
  deprecated_go --> binding_binding_go
  gin_go --> internal_bytesconv_bytesconv_go
  ginS_gins_go --> gin_go
  render_json_go --> internal_bytesconv_bytesconv_go
  render_msgpack_go --> render_render_go
  render_render_go --> render_json_go
  test_helpers_go --> gin_go
```

## Feature: `codec`

### Representative Paths

#### Path Group 1

```mermaid
flowchart LR
  codec_json_api_go["codec/json/api.go"]
  context_go["context.go"]
  context_appengine_go["context_appengine.go"]
  errors_go["errors.go"]
  gin_go["gin.go"]
  context_go --> errors_go
  context_appengine_go --> gin_go
  errors_go --> codec_json_api_go
  gin_go --> context_go
```
**Execution chain:** context_appengine.go → gin.go → context.go → errors.go → codec/json/api.go

#### Path Group 2

```mermaid
flowchart LR
  codec_json_api_go["codec/json/api.go"]
  context_go["context.go"]
  errors_go["errors.go"]
  gin_go["gin.go"]
  ginS_gins_go["ginS/gins.go"]
  context_go --> errors_go
  errors_go --> codec_json_api_go
  gin_go --> context_go
  ginS_gins_go --> gin_go
```
**Execution chain:** ginS/gins.go → gin.go → context.go → errors.go → codec/json/api.go

### Combined Flow (All `codec` Paths)

```mermaid
flowchart LR
  auth_go["auth.go"]
  binding_binding_go["binding/binding.go"]
  binding_json_go["binding/json.go"]
  codec_json_api_go["codec/json/api.go"]
  codec_json_go_json_go["codec/json/go_json.go"]
  codec_json_json_go["codec/json/json.go"]
  codec_json_jsoniter_go["codec/json/jsoniter.go"]
  codec_json_sonic_go["codec/json/sonic.go"]
  context_go["context.go"]
  context_appengine_go["context_appengine.go"]
  deprecated_go["deprecated.go"]
  errors_go["errors.go"]
  gin_go["gin.go"]
  ginS_gins_go["ginS/gins.go"]
  render_json_go["render/json.go"]
  render_msgpack_go["render/msgpack.go"]
  render_render_go["render/render.go"]
  test_helpers_go["test_helpers.go"]
  auth_go --> context_go
  binding_binding_go --> binding_json_go
  binding_json_go --> codec_json_api_go
  codec_json_go_json_go --> codec_json_api_go
  codec_json_go_json_go --> codec_json_jsoniter_go
  codec_json_go_json_go --> codec_json_sonic_go
  codec_json_json_go --> codec_json_api_go
  context_go --> errors_go
  context_appengine_go --> gin_go
  deprecated_go --> binding_binding_go
  errors_go --> codec_json_api_go
  gin_go --> context_go
  ginS_gins_go --> gin_go
  render_json_go --> codec_json_api_go
  render_msgpack_go --> render_render_go
  render_render_go --> render_json_go
  test_helpers_go --> context_go
```

## Feature: `gins`

### Representative Paths

#### Path Group 1

```mermaid
flowchart LR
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
  codec_json_api_go["codec/json/api.go"]
  context_go["context.go"]
  debug_go["debug.go"]
  errors_go["errors.go"]
  gin_go["gin.go"]
  ginS_gins_go["ginS/gins.go"]
  internal_bytesconv_bytesconv_go["internal/bytesconv/bytesconv.go"]
  internal_fs_fs_go["internal/fs/fs.go"]
  internal_querybody_querybody_go["internal/querybody/querybody.go"]
  logger_go["logger.go"]
  mode_go["mode.go"]
  path_go["path.go"]
  recovery_go["recovery.go"]
  render_bson_go["render/bson.go"]
  render_data_go["render/data.go"]
  render_html_go["render/html.go"]
  render_json_go["render/json.go"]
  render_pdf_go["render/pdf.go"]
  render_protobuf_go["render/protobuf.go"]
  render_reader_go["render/reader.go"]
  render_redirect_go["render/redirect.go"]
  render_render_go["render/render.go"]
  render_text_go["render/text.go"]
  render_toml_go["render/toml.go"]
  render_xml_go["render/xml.go"]
  render_yaml_go["render/yaml.go"]
  response_writer_go["response_writer.go"]
  tree_go["tree.go"]
  utils_go["utils.go"]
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
  binding_form_go --> binding_form_mapping_go
  binding_form_go --> binding_multipart_form_mapping_go
  context_go --> binding_binding_go
  context_go --> binding_binding_nomsgpack_go
  context_go --> errors_go
  context_go --> internal_querybody_querybody_go
  context_go --> render_bson_go
  context_go --> render_data_go
  context_go --> render_json_go
  context_go --> render_pdf_go
  context_go --> render_protobuf_go
  context_go --> render_reader_go
  context_go --> render_redirect_go
  context_go --> render_render_go
  context_go --> render_text_go
  context_go --> render_toml_go
  context_go --> render_xml_go
  context_go --> render_yaml_go
  context_go --> response_writer_go
  debug_go --> mode_go
  errors_go --> codec_json_api_go
  gin_go --> context_go
  gin_go --> debug_go
  gin_go --> internal_bytesconv_bytesconv_go
  gin_go --> internal_fs_fs_go
  gin_go --> logger_go
  gin_go --> path_go
  gin_go --> recovery_go
  gin_go --> render_html_go
  gin_go --> tree_go
  gin_go --> utils_go
  ginS_gins_go --> gin_go
```
**Execution chain:** ginS/gins.go → gin.go → context.go → binding/binding.go → binding/form.go → binding/form_mapping.go

#### Path Group 2

```mermaid
flowchart LR
  fs_go["fs.go"]
  ginS_gins_go["ginS/gins.go"]
  routergroup_go["routergroup.go"]
  ginS_gins_go --> routergroup_go
  routergroup_go --> fs_go
```
**Execution chain:** ginS/gins.go → routergroup.go → fs.go

### Combined Flow (All `gins` Paths)

```mermaid
flowchart LR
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
  codec_json_api_go["codec/json/api.go"]
  context_go["context.go"]
  debug_go["debug.go"]
  errors_go["errors.go"]
  fs_go["fs.go"]
  gin_go["gin.go"]
  ginS_gins_go["ginS/gins.go"]
  internal_bytesconv_bytesconv_go["internal/bytesconv/bytesconv.go"]
  internal_fs_fs_go["internal/fs/fs.go"]
  internal_querybody_querybody_go["internal/querybody/querybody.go"]
  logger_go["logger.go"]
  mode_go["mode.go"]
  path_go["path.go"]
  recovery_go["recovery.go"]
  render_bson_go["render/bson.go"]
  render_data_go["render/data.go"]
  render_html_go["render/html.go"]
  render_json_go["render/json.go"]
  render_pdf_go["render/pdf.go"]
  render_protobuf_go["render/protobuf.go"]
  render_reader_go["render/reader.go"]
  render_redirect_go["render/redirect.go"]
  render_render_go["render/render.go"]
  render_text_go["render/text.go"]
  render_toml_go["render/toml.go"]
  render_xml_go["render/xml.go"]
  render_yaml_go["render/yaml.go"]
  response_writer_go["response_writer.go"]
  routergroup_go["routergroup.go"]
  tree_go["tree.go"]
  utils_go["utils.go"]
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
  binding_form_go --> binding_form_mapping_go
  binding_form_go --> binding_multipart_form_mapping_go
  context_go --> binding_binding_go
  context_go --> binding_binding_nomsgpack_go
  context_go --> errors_go
  context_go --> internal_querybody_querybody_go
  context_go --> render_bson_go
  context_go --> render_data_go
  context_go --> render_json_go
  context_go --> render_pdf_go
  context_go --> render_protobuf_go
  context_go --> render_reader_go
  context_go --> render_redirect_go
  context_go --> render_render_go
  context_go --> render_text_go
  context_go --> render_toml_go
  context_go --> render_xml_go
  context_go --> render_yaml_go
  context_go --> response_writer_go
  debug_go --> mode_go
  errors_go --> codec_json_api_go
  gin_go --> context_go
  gin_go --> debug_go
  gin_go --> internal_bytesconv_bytesconv_go
  gin_go --> internal_fs_fs_go
  gin_go --> logger_go
  gin_go --> path_go
  gin_go --> recovery_go
  gin_go --> render_html_go
  gin_go --> tree_go
  gin_go --> utils_go
  ginS_gins_go --> gin_go
  ginS_gins_go --> routergroup_go
  routergroup_go --> fs_go
```

## Feature: `internal`

### Representative Paths

#### Path Group 1

```mermaid
flowchart LR
  context_go["context.go"]
  context_appengine_go["context_appengine.go"]
  gin_go["gin.go"]
  internal_bytesconv_bytesconv_go["internal/bytesconv/bytesconv.go"]
  internal_fs_fs_go["internal/fs/fs.go"]
  internal_querybody_querybody_go["internal/querybody/querybody.go"]
  context_go --> internal_querybody_querybody_go
  context_appengine_go --> gin_go
  gin_go --> context_go
  gin_go --> internal_bytesconv_bytesconv_go
  gin_go --> internal_fs_fs_go
```
**Execution chain:** context_appengine.go → gin.go → context.go → internal/querybody/querybody.go

#### Path Group 2

```mermaid
flowchart LR
  binding_binding_go["binding/binding.go"]
  binding_plain_go["binding/plain.go"]
  deprecated_go["deprecated.go"]
  internal_bytesconv_bytesconv_go["internal/bytesconv/bytesconv.go"]
  binding_binding_go --> binding_plain_go
  binding_plain_go --> internal_bytesconv_bytesconv_go
  deprecated_go --> binding_binding_go
```
**Execution chain:** deprecated.go → binding/binding.go → binding/plain.go → internal/bytesconv/bytesconv.go

### Combined Flow (All `internal` Paths)

```mermaid
flowchart LR
  auth_go["auth.go"]
  binding_binding_go["binding/binding.go"]
  binding_plain_go["binding/plain.go"]
  context_go["context.go"]
  context_appengine_go["context_appengine.go"]
  deprecated_go["deprecated.go"]
  gin_go["gin.go"]
  ginS_gins_go["ginS/gins.go"]
  internal_bytesconv_bytesconv_go["internal/bytesconv/bytesconv.go"]
  internal_fs_fs_go["internal/fs/fs.go"]
  internal_querybody_querybody_go["internal/querybody/querybody.go"]
  render_html_go["render/html.go"]
  render_json_go["render/json.go"]
  render_msgpack_go["render/msgpack.go"]
  render_render_go["render/render.go"]
  test_helpers_go["test_helpers.go"]
  auth_go --> context_go
  auth_go --> gin_go
  auth_go --> internal_bytesconv_bytesconv_go
  binding_binding_go --> binding_plain_go
  binding_plain_go --> internal_bytesconv_bytesconv_go
  context_go --> gin_go
  context_go --> internal_querybody_querybody_go
  context_appengine_go --> gin_go
  deprecated_go --> binding_binding_go
  deprecated_go --> context_go
  gin_go --> context_go
  gin_go --> internal_bytesconv_bytesconv_go
  gin_go --> internal_fs_fs_go
  ginS_gins_go --> gin_go
  render_html_go --> internal_fs_fs_go
  render_json_go --> internal_bytesconv_bytesconv_go
  render_msgpack_go --> render_render_go
  render_render_go --> render_html_go
  render_render_go --> render_json_go
  test_helpers_go --> context_go
  test_helpers_go --> gin_go
```

## Feature: `json`

### Representative Paths

#### Path Group 1

```mermaid
flowchart LR
  binding_binding_go["binding/binding.go"]
  binding_json_go["binding/json.go"]
  codec_json_api_go["codec/json/api.go"]
  context_go["context.go"]
  context_appengine_go["context_appengine.go"]
  errors_go["errors.go"]
  gin_go["gin.go"]
  render_json_go["render/json.go"]
  binding_binding_go --> binding_json_go
  context_go --> binding_binding_go
  context_go --> errors_go
  context_go --> render_json_go
  context_appengine_go --> gin_go
  errors_go --> codec_json_api_go
  gin_go --> context_go
```
**Execution chain:** context_appengine.go → gin.go → context.go → binding/binding.go → binding/json.go

#### Path Group 2

```mermaid
flowchart LR
  binding_binding_go["binding/binding.go"]
  binding_json_go["binding/json.go"]
  codec_json_api_go["codec/json/api.go"]
  context_go["context.go"]
  errors_go["errors.go"]
  gin_go["gin.go"]
  ginS_gins_go["ginS/gins.go"]
  render_json_go["render/json.go"]
  binding_binding_go --> binding_json_go
  context_go --> binding_binding_go
  context_go --> errors_go
  context_go --> render_json_go
  errors_go --> codec_json_api_go
  gin_go --> context_go
  ginS_gins_go --> gin_go
```
**Execution chain:** ginS/gins.go → gin.go → context.go → binding/binding.go → binding/json.go

### Combined Flow (All `json` Paths)

```mermaid
flowchart LR
  auth_go["auth.go"]
  binding_binding_go["binding/binding.go"]
  binding_json_go["binding/json.go"]
  codec_json_api_go["codec/json/api.go"]
  codec_json_go_json_go["codec/json/go_json.go"]
  codec_json_json_go["codec/json/json.go"]
  codec_json_jsoniter_go["codec/json/jsoniter.go"]
  codec_json_sonic_go["codec/json/sonic.go"]
  context_go["context.go"]
  context_appengine_go["context_appengine.go"]
  deprecated_go["deprecated.go"]
  errors_go["errors.go"]
  gin_go["gin.go"]
  ginS_gins_go["ginS/gins.go"]
  internal_bytesconv_bytesconv_go["internal/bytesconv/bytesconv.go"]
  render_json_go["render/json.go"]
  render_msgpack_go["render/msgpack.go"]
  render_render_go["render/render.go"]
  test_helpers_go["test_helpers.go"]
  auth_go --> context_go
  binding_binding_go --> binding_json_go
  binding_json_go --> codec_json_api_go
  codec_json_go_json_go --> codec_json_api_go
  codec_json_go_json_go --> codec_json_jsoniter_go
  codec_json_go_json_go --> codec_json_sonic_go
  codec_json_json_go --> codec_json_api_go
  context_go --> binding_binding_go
  context_go --> errors_go
  context_go --> render_json_go
  context_appengine_go --> gin_go
  deprecated_go --> binding_binding_go
  deprecated_go --> context_go
  errors_go --> codec_json_api_go
  gin_go --> context_go
  ginS_gins_go --> gin_go
  render_json_go --> codec_json_api_go
  render_json_go --> internal_bytesconv_bytesconv_go
  render_msgpack_go --> render_render_go
  render_render_go --> render_json_go
  test_helpers_go --> context_go
```

## Feature: `querybody`

### Representative Paths

#### Path Group 1

```mermaid
flowchart LR
  context_go["context.go"]
  context_appengine_go["context_appengine.go"]
  gin_go["gin.go"]
  internal_querybody_querybody_go["internal/querybody/querybody.go"]
  context_go --> internal_querybody_querybody_go
  context_appengine_go --> gin_go
  gin_go --> context_go
```
**Execution chain:** context_appengine.go → gin.go → context.go → internal/querybody/querybody.go

#### Path Group 2

```mermaid
flowchart LR
  context_go["context.go"]
  gin_go["gin.go"]
  ginS_gins_go["ginS/gins.go"]
  internal_querybody_querybody_go["internal/querybody/querybody.go"]
  context_go --> internal_querybody_querybody_go
  gin_go --> context_go
  ginS_gins_go --> gin_go
```
**Execution chain:** ginS/gins.go → gin.go → context.go → internal/querybody/querybody.go

### Combined Flow (All `querybody` Paths)

```mermaid
flowchart LR
  auth_go["auth.go"]
  context_go["context.go"]
  context_appengine_go["context_appengine.go"]
  deprecated_go["deprecated.go"]
  gin_go["gin.go"]
  ginS_gins_go["ginS/gins.go"]
  internal_querybody_querybody_go["internal/querybody/querybody.go"]
  test_helpers_go["test_helpers.go"]
  auth_go --> context_go
  context_go --> internal_querybody_querybody_go
  context_appengine_go --> gin_go
  deprecated_go --> context_go
  gin_go --> context_go
  ginS_gins_go --> gin_go
  test_helpers_go --> context_go
```

## Feature: `render`

### Representative Paths

#### Path Group 1

```mermaid
flowchart LR
  context_go["context.go"]
  context_appengine_go["context_appengine.go"]
  gin_go["gin.go"]
  render_bson_go["render/bson.go"]
  render_data_go["render/data.go"]
  render_html_go["render/html.go"]
  render_json_go["render/json.go"]
  render_pdf_go["render/pdf.go"]
  render_protobuf_go["render/protobuf.go"]
  render_reader_go["render/reader.go"]
  render_redirect_go["render/redirect.go"]
  render_render_go["render/render.go"]
  render_text_go["render/text.go"]
  render_toml_go["render/toml.go"]
  render_xml_go["render/xml.go"]
  render_yaml_go["render/yaml.go"]
  context_go --> render_bson_go
  context_go --> render_data_go
  context_go --> render_json_go
  context_go --> render_pdf_go
  context_go --> render_protobuf_go
  context_go --> render_reader_go
  context_go --> render_redirect_go
  context_go --> render_render_go
  context_go --> render_text_go
  context_go --> render_toml_go
  context_go --> render_xml_go
  context_go --> render_yaml_go
  context_appengine_go --> gin_go
  gin_go --> context_go
  gin_go --> render_html_go
```
**Execution chain:** context_appengine.go → gin.go → context.go → render/bson.go

#### Path Group 2

```mermaid
flowchart LR
  context_go["context.go"]
  gin_go["gin.go"]
  ginS_gins_go["ginS/gins.go"]
  render_bson_go["render/bson.go"]
  render_data_go["render/data.go"]
  render_html_go["render/html.go"]
  render_json_go["render/json.go"]
  render_pdf_go["render/pdf.go"]
  render_protobuf_go["render/protobuf.go"]
  render_reader_go["render/reader.go"]
  render_redirect_go["render/redirect.go"]
  render_render_go["render/render.go"]
  render_text_go["render/text.go"]
  render_toml_go["render/toml.go"]
  render_xml_go["render/xml.go"]
  render_yaml_go["render/yaml.go"]
  context_go --> render_bson_go
  context_go --> render_data_go
  context_go --> render_json_go
  context_go --> render_pdf_go
  context_go --> render_protobuf_go
  context_go --> render_reader_go
  context_go --> render_redirect_go
  context_go --> render_render_go
  context_go --> render_text_go
  context_go --> render_toml_go
  context_go --> render_xml_go
  context_go --> render_yaml_go
  gin_go --> context_go
  gin_go --> render_html_go
  ginS_gins_go --> gin_go
```
**Execution chain:** ginS/gins.go → gin.go → context.go → render/bson.go

### Combined Flow (All `render` Paths)

```mermaid
flowchart LR
  auth_go["auth.go"]
  codec_json_api_go["codec/json/api.go"]
  context_go["context.go"]
  context_appengine_go["context_appengine.go"]
  deprecated_go["deprecated.go"]
  gin_go["gin.go"]
  ginS_gins_go["ginS/gins.go"]
  internal_bytesconv_bytesconv_go["internal/bytesconv/bytesconv.go"]
  internal_fs_fs_go["internal/fs/fs.go"]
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
  test_helpers_go["test_helpers.go"]
  auth_go --> context_go
  context_go --> render_bson_go
  context_go --> render_data_go
  context_go --> render_html_go
  context_go --> render_json_go
  context_go --> render_pdf_go
  context_go --> render_protobuf_go
  context_go --> render_reader_go
  context_go --> render_redirect_go
  context_go --> render_render_go
  context_go --> render_text_go
  context_go --> render_toml_go
  context_go --> render_xml_go
  context_go --> render_yaml_go
  context_appengine_go --> gin_go
  deprecated_go --> context_go
  gin_go --> context_go
  gin_go --> render_html_go
  ginS_gins_go --> gin_go
  render_html_go --> internal_fs_fs_go
  render_json_go --> codec_json_api_go
  render_json_go --> internal_bytesconv_bytesconv_go
  render_msgpack_go --> render_render_go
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
  test_helpers_go --> context_go
```

---

<sub>Generated by [GNOST](https://gnost.readthedocs.io) 0.12.0rc1. Try it on your own code: `npx gnost-cli onboard .`</sub>
