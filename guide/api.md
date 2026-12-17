# The REST API

The REST API lets you read, write and manage records programmatically, look after their quality, and set up the data model. All endpoints are under `/api/v1` and require an [API key](api-keys.md). The API is available to workspaces whose plan includes API access.

Interactive API documentation with request and response examples is available at `/api/docs` (Swagger UI). The API is also described in OpenAPI format, for code generators and AI coding tools: see [OpenAPI descriptions](#openapi-descriptions).

To load data into Power BI, Microsoft Fabric or other reporting tools, use the read-only [OData feed](odata.md) instead. It uses the same API keys.

## Authentication

Include your API key as a Bearer token in the `Authorization` header:

```http
Authorization: Bearer mdm_your_api_key_here
```

All `POST` and `PUT` requests must send `Content-Type: application/json`. The only exception is [file upload](#upload-a-file), which uses `multipart/form-data`.

A missing, unknown or disabled key returns `401 Unauthorized`. A valid key for a workspace that doesn't have API access returns `403 Forbidden`.

What a key may do depends on its [role](api-keys.md#api-key-roles): a **Viewer** key can only read, so every `POST`, `PUT`, `PATCH` and `DELETE` request with it returns `403 Forbidden`. An **Editor** key can also create, change and delete records and answer [stewardship](#stewardship) questions. An **Admin** key can also change [the data model](#the-data-model).

## Checking before you write: dry runs

Every request that changes something takes `?dryRun=true`. The request is checked in full, as it would be when saved, and the answer says what would be saved, but nothing is written: no record changes, no enrichments run, and nothing appears in the audit log. Errors come back exactly as they would without `dryRun`.

Use it to try a change before making it, for example to see how values would be stored after [transformations](validation-and-lookups.md), or what a change to a field would affect. AI agents should dry-run every change first and show it to a person before writing.

The few requests that can't be checked without carrying them out (running a merge, uploading a file) refuse `dryRun` with `400 Bad Request` rather than ignore it.

## OpenAPI descriptions

The API is described in [OpenAPI 3.0](https://spec.openapis.org/oas/v3.0.3) format, which code generators (such as OpenAPI Generator or NSwag), API tools (such as Postman) and AI coding assistants can read. There are two descriptions:

| Address | Key | What it describes |
|---|---|---|
| `/api/openapi.json` | Not needed | The API in general. Records are shown as free-form objects, since their fields depend on the workspace. This is what `/api/docs` shows. |
| `/api/v1/openapi.json` | Required | Your workspace's API. Every entity type has its own endpoints (`/api/v1/company`, `/api/v1/company/{recordId}`, …) and typed schemas of its fields. |

**Use the workspace description** when you generate code or ask an AI tool to build an integration. In it:

- Each entity type has a record schema (for example `CompanyRecord`) with one property per field, typed after the field: amounts and units as objects, enum fields with their allowed values, dates, numbers and booleans as such. Lookup fields such as country refer to a list of the valid codes (for example `CountryCode`).
- The request schemas for creating, updating and upserting records (`CompanyCreate`, `CompanyUpdate`, `CompanyUpsert`) mark the fields that must be present: the required fields when creating, and the unique fields when upserting. The upsert endpoint is left out for entity types without a unique field.
- The list and export endpoints have one filter parameter per field.
- `source` lists your workspace's sources, and for writes only the ones the API can write to.
- Field descriptions explain how values are written, for example that a reference field takes the referenced record's ID or its unique key value, and that a unit field's value is converted to the field's unit.

Like the rest of the API, the workspace description only includes the entity types and fields within the key's [sensitivity clearance](sensitivity.md), and only the endpoints its [role](api-keys.md#api-key-roles) may call: a Viewer key's description has no endpoints that write. It reflects the data model when you fetch it: fetch it again after adding or changing entity types, fields or sources.

```bash
curl -s "https://<your Grein address>/api/v1/openapi.json" \
  -H "Authorization: Bearer $GREIN_API_KEY" -o grein-openapi.json
```

See [Working with AI Tools](ai-integrations.md) for how to use it with an AI coding assistant.

## The data model

These endpoints describe the workspace's entity types, fields, sources and lookup values, and with an Admin key change them. They make the same changes as the pages under **Entity Types** and **Sources**, with the same rules, and every change is recorded in the [audit log](audit.md) in the API key's name.

### List entity types and fields

```http
GET /api/v1/entities
GET /api/v1/entities?detail=full
GET /api/v1/entities/{entityType}
```

Returns the active entity types with their fields. Only entity types and fields within the API key's [sensitivity clearance](sensitivity.md) are included; an entity type with no visible fields is left out. `GET /api/v1/entities/{entityType}` returns one entity type, in full.

```json
{
  "data": [
    {
      "slug": "company",
      "name": "Company",
      "description": null,
      "fields": [
        {
          "slug": "company_name",
          "name": "Company name",
          "description": null,
          "datatype": "text",
          "is_unique": true,
          "is_required": true
        }
      ]
    }
  ]
}
```

`slug` is the machine name you use in URLs and request bodies. The [data dictionary](data-dictionary.md) in the web interface shows the same names.

With `detail=full`, each entity type and field is described completely, in the same form the endpoints below accept:

- **Entity type:** `sensitivity`, `auto_merge`, `retention_days`, the number of `records`, and `duplicate_detection` (its status and minimum match).
- **Field:** `sensitivity`, `default_value`, `validation` (the rules, such as `maxLength` or `allowedValues`), `transformations`, `survivorship` (how the merged value is chosen), `retention_days` and `embeddings`.
- **Depending on the field's type:** `reference` (the entity type it references and the unique field a value may name it by), `soft_reference` (for text fields that suggest links), `lookup` (the lookup type, its number of values and where to list them), `unit` (the unit type, its units and the unit values are stored in) and `format` (for [custom field types](entities-and-fields.md)).
- **Per source:** `source_keys`, the required and unique settings that differ for one source.
- **Duplicates:** `duplicates`, how the field is used to [find duplicates](stewardship.md#finding-duplicates).

### Change the data model

These endpoints need an **Admin** key. Changes to entity types and fields regenerate what the [OData feed](odata.md) and [AI query](ai-query.md) read, as changes in the web interface do.

| Request | What it does |
|---|---|
| `POST /api/v1/entities` | Creates an entity type: `{ "name": "Supplier" }`, optionally with `slug`, `description`, `sensitivity`, `auto_merge` and `retention_days`. Without a `slug`, one is made from the name. |
| `PATCH /api/v1/entities/{entityType}` | Changes an entity type. Only the properties you send change; the slug can't. |
| `POST /api/v1/entities/{entityType}/fields` | Adds a field: at least `name` and `datatype`, plus any of the properties listed above. |
| `PATCH /api/v1/entities/{entityType}/fields/{field}` | Changes a field. Only the properties you send change. The slug and datatype can't change: add a new field and remove the old one instead. |
| `DELETE /api/v1/entities/{entityType}/fields/{field}` | Removes a field, as **Remove** does in the web interface. Its values are kept but no longer shown, and its slug is free to use again. |
| `PUT /api/v1/entities/{entityType}/field-order` | Puts the fields in order: `{ "fields": ["name", "org_number", "country"] }`, every field once. |
| `GET` and `PUT /api/v1/entities/{entityType}/duplicates` | Reads and changes how [duplicates are found](stewardship.md#finding-duplicates): `{ "min_match": 0.8, "fields": { "name": { "match": "similar" }, "org_number": { "match": "same" } } }`. Add `"check": true` to check every record again at once. |
| `POST /api/v1/sources` | Creates a [source](sources.md): `{ "name": "Warehouse system" }`, optionally with a `slug`. |
| `PUT /api/v1/source-order` | Puts the sources in priority order: `{ "sources": ["manual", "erp", "crm"] }`, every source but merged once. |

A field definition looks like this:

```json
{
  "name": "Organisation number",
  "datatype": "text",
  "is_unique": true,
  "transformations": ["trim", "remove_whitespace"],
  "validation": { "pattern": "^\\d{6}-?\\d{4}$", "customMessage": "Use the form 556677-8899." }
}
```

`datatype` is one of `text`, `number`, `percent`, `date`, `boolean`, `enum`, `reference`, `amount`, `unit:<unit type>` (for example `unit:mass`), a lookup type such as `country` or `currency` (see [Lookup values](#lookup-values)), or `custom:<name>`: [`GET /api/v1/datatypes`](#datatypes) lists them. A unique field is always required.

A successful change returns `{ "data": …, "warnings": [] }` with what was saved, as `GET` describes it (`201 Created` when something was created). `warnings` says what the change does for others, for example that renaming a field renames its column in the OData feed, so reports that use it must be updated. Try a change with [`?dryRun=true`](#checking-before-you-write-dry-runs) first to see them.

A definition that can't be saved returns `422` with every problem at once, keyed by property:

```json
{
  "errors": {
    "validation": "Unknown validation rule(s) for a number field: maxLength. It can have: min, max, precision, customMessage.",
    "colour": "Unknown property."
  }
}
```

Unknown properties are refused rather than ignored. Read-only properties sent back unchanged from `GET` (such as `records` or `lookup`) are ignored. A key can't give anything a sensitivity above its own level, and settings that the workspace's plan doesn't include (sensitivity labels, retention periods) can't be changed.

Nothing here deletes data: entity types are deactivated in the web interface, and removing a field keeps its values.

### List sources

```http
GET /api/v1/sources
```

Returns all data sources ordered by priority, each with `slug`, `name` and `priority`.

### Datatypes

```http
GET /api/v1/datatypes
```

Lists every `datatype` a field can have in this workspace, with a description of how its values are written: the built-in types, the lookup types, the unit types (`unit:mass`, with their units and the unit values are stored in) and the custom types (`custom:<name>`, with the format they check).

```json
{
  "data": [
    { "datatype": "amount", "kind": "builtin", "description": "An amount of money: { \"amount\": 1500, \"currency\": \"SEK\" }. Rules as for number." },
    { "datatype": "country", "kind": "lookup", "name": "Country", "values": 249, "url": "/api/v1/lookups/country" },
    { "datatype": "unit:mass", "kind": "unit", "units": ["kg", "g", "lb"], "stored_in": "kg" },
    { "datatype": "custom:iban", "kind": "custom", "name": "IBAN", "format": { "pattern": "…", "message": "…" } }
  ]
}
```

### Lookup values

```http
GET /api/v1/lookups
GET /api/v1/lookups/{lookupType}
GET /api/v1/lookups/{lookupType}?q=Sweden
```

Fields such as country, currency or language take a code from a list that Grein maintains. `GET /api/v1/lookups` lists the lookup types. `GET /api/v1/lookups/{lookupType}` lists a type's values with their codes, names and properties. With `q`, it finds the value a name or alternative code stands for, as a write would translate it: `?q=Sweden` and `?q=SWE` both find `SE`.

### A description for AI tools

```http
GET /api/v1/context.md
```

Returns a short description of the workspace in Markdown, written for AI assistants and agents: what Grein does, what the key may do, the sources in priority order, and every entity type with its fields, types, unique key and rules. It is much shorter than the OpenAPI description, so it fits easily in an AI tool's context. Like everything else, it only includes what the key may see.

## Reading records

### List records

```http
GET /api/v1/{entityTypeName}
```

Returns a paginated list of records. Supports the following query parameters:

| Parameter | Default | Description |
|---|---|---|
| `page` | 1 | Page number (starts at 1). |
| `pageSize` | 50 | Records per page (1–200). |
| `source` | `merged` | Which source's values to return. With a source other than `merged`, only records that have values from that source are listed. An unknown source name returns `400`. |
| `since` | *none* | ISO 8601 timestamp. Only returns records created or changed after this time. See [Incremental sync](#incremental-sync). |
| `q` | *none* | Text search: only records with a text value that contains this, in any field the key may see. |

**Field filtering:** any other query parameter is treated as a filter on the field with that machine name. For example, `?country=US&status=active` returns only records where the `country` field equals "US" and the `status` field equals "active". Filters are exact matches. Dates are written as `YYYY-MM-DD` and booleans as `true`/`false` (or `1`/`0`). A percent field is filtered on the percentage as the API returns it: `?rate=12.5` for 12.5%. On an amount field the filter matches the currency code, and on a unit field it matches the unit. An unknown field name, a field outside the key's clearance, or a value that doesn't fit the field type returns `400 Bad Request`.

**Conditions:** for more than exact matches, add a dot and an operator to the field's machine name. These are the conditions of the record grid's advanced filters, and they mean the same:

| Operator | Matches | Example |
|---|---|---|
| `eq`, `ne` | Equal, not equal | `?status.ne=closed` |
| `gt`, `gte`, `lt`, `lte` | Greater, greater or equal, less, less or equal | `?employees.gte=50` |
| `like` | Contains the text (text fields only) | `?name.like=logistics` |
| `starts` | Begins with the text (text fields only) | `?postcode.starts=11` |
| `null`, `notnull` | Has no value, has a value (give no value) | `?vat_number.null` |

Conditions and filters are combined with AND: `?country=SE&employees.gte=50&vat_number.null` finds Swedish companies with 50 or more employees and no VAT number. With a source other than `merged`, they apply to that source's values. An unknown operator, or `like` on a field that isn't text, returns `400 Bad Request`.

Response format:

```json
{
  "data": [
    {
      "id": 1,
      "createdAt": "2026-01-15T10:30:00.000Z",
      "updatedAt": "2026-03-19T14:22:00.000Z",
      "company_name": "Acme Corp",
      "country": "US"
    }
  ],
  "page": 1,
  "pageSize": 50,
  "total": 128,
  "totalPages": 3
}
```

Field values are returned under the field's machine name. Most types are plain JSON values; a few have a specific shape:

| Field type | Value |
|---|---|
| Amount | `{ "currency": "SEK", "amount": 1500 }` |
| Unit | `{ "unit": "kg", "value": 12.5 }` |
| Percent | The percentage as a number: 25% is `25`. |
| Reference | The ID of the referenced record. |

A field that has no value may be missing from the record object, so treat a missing field the same as `null`.

### Get a single record

```http
GET /api/v1/{entityTypeName}/{recordId}
```

Returns a single record by ID, in the same format as the items in the list. Supports the `source` query parameter.

### Count records

```http
GET /api/v1/{entityTypeName}/count
```

Returns how many records match, as `{ "count": 128 }`, without reading them. Takes the same `source`, `since`, `q`, filter and condition parameters as the list.

### A record's values in every source

```http
GET /api/v1/{entityTypeName}/{recordId}/sources
```

Returns the record's merged values, with the source each one came from, and its values in every source that has any, in priority order. Use it to explain why a merged value is what it is.

```json
{
  "id": 42,
  "merged": {
    "values": { "company_name": "Acme Corp", "employees": 120 },
    "from": { "company_name": "crm", "employees": "erp" }
  },
  "sources": [
    {
      "name": "crm",
      "displayName": "CRM",
      "priority": 2,
      "values": { "company_name": "Acme Corp", "employees": 115 },
      "invalid": [],
      "updatedAt": { "company_name": "2026-03-01T09:12:00.000Z", "employees": "2026-03-01T09:12:00.000Z" }
    }
  ]
}
```

`from` is `null` for a value computed from several sources, such as an average. `invalid` lists values that break a field's rule; merging leaves them out until they are corrected.

### A record's history

```http
GET /api/v1/{entityTypeName}/{recordId}/history
```

Returns every change to the record's values, the newest first: the field, the source, the value it got (`null` when it was cleared), when, and who made it. Changes made with an API key are shown as made by "API — " followed by the key's label.

```json
{
  "data": [
    { "field": "employees", "source": "erp", "value": 120, "changedAt": "2026-03-02T10:00:00.000Z", "changedBy": "API — ERP sync" }
  ]
}
```

### Export records as Parquet

```http
GET /api/v1/{entityTypeName}/export
```

Downloads all matching records as an Apache Parquet file. Supports the same `source`, `since`, `q`, filter and condition parameters as the list endpoint. If no records match, the endpoint returns `404 Not Found`.

The file has the columns `_record_id`, `_created_at` and `_updated_at`, followed by one column per field, named after the field's machine name. Amount and unit values are written as text, currency first and unit last (`SEK 1500`, `12.5 kg`), and reference fields hold the referenced record's ID.

## Creating records

### Create a record

```http
POST /api/v1/{entityTypeName}
```

Creates a new record. The request body must include a `source` field naming the [source](sources.md) the data belongs to (it can't be `merged` or `manual`), plus the field values:

```json
{
  "source": "crm_salesforce",
  "company_name": "Acme Corp",
  "country": "US",
  "revenue": 1500000
}
```

Returns `201 Created` with the new record, including its `id`. The values in the response are the ones stored for that source.

Amount and unit fields take an object, for example `{ "currency": "EUR", "amount": 99.5 }` or `{ "unit": "kg", "value": 12.5 }`. A reference field accepts either the referenced record's ID or its unique key value, for example the referenced product's SKU.

[Transformations and validation rules](validation-and-lookups.md) are applied as in the web interface. If a value fails validation, the request returns `422` with a map of field errors, unless the field is set to [defer validation errors](validation-and-lookups.md#deferred-validation-errors). The unique key is checked too, also when another field's error is deferred.

### Upsert (create or update)

```http
PUT /api/v1/{entityTypeName}
```

Creates a new record or updates an existing one, matched by the entity type's [unique fields](entities-and-fields.md). Every unique field must be present in the body. If exactly one record matches, it is updated (fields left out of the body keep their current values). If no record matches, a new one is created. If several records match, the request fails with `409 Conflict`. An entity type without a unique field can't be upserted (`422`).

A single object returns `200 OK` (updated) or `201 Created` (created) with the record.

You can also send an **array** of objects to upsert many records in one call. Each row is processed on its own, and the response is an array with one result per row, in the same order: either the record, or an object with `error` or `errors` for a row that failed. The status is `200 OK` when every row succeeded and `207 Multi-Status` when at least one failed. Each row is written to the source in its own `source` field. A row without one uses the `?source=` query parameter, or else the first object's source.

This is the recommended endpoint for data integrations, as it handles both new and existing records in a single call.

### Checking records before writing them

Add `?dryRun=true` to create, upsert or update requests to check the records without writing them. Each record is transformed and validated as it would be, and the answer says what would happen instead of returning the record:

```json
{
  "dryRun": true,
  "action": "update",
  "id": 42,
  "values": { "company_name": "ACME CORP", "country": "SE" },
  "warnings": {}
}
```

`action` is `create` or `update`, `id` the record that would be updated, and `values` the values as they would be stored for the source, after transformations and lookups (here, "Sweden" became `SE`). `warnings` lists values that break a rule of a field set to [defer validation errors](validation-and-lookups.md#deferred-validation-errors): they would be saved, but left out of the merged record until corrected. Values that would be refused return `422` as usual.

An upsert of an array is answered with one such result per row. Rows are checked against the records already stored, not against each other, so two rows with the same unique key both show as `create`.

### Upload a file

```http
POST /api/v1/{entityTypeName}/upload
```

Bulk-imports a CSV, TSV or other delimited text file, or an Apache Parquet file. Send it as `multipart/form-data` with the file in a `file` part and the source name in a `source` part (or as a `?source=` query parameter).

- For delimited files, the delimiter is detected automatically.
- Column headers are matched to field machine names, ignoring case. Columns that don't match a field, or that belong to a field outside the key's clearance, are ignored.
- Rows are matched to existing records by unique key, so existing records are updated and new ones created.
- Files can be up to 50 MB. Parquet files can have up to 100,000 rows; nested column types (arrays, maps, structs) are skipped. A Parquet file that is too large or can't be read returns `422` with the reason.

Valid rows are imported and invalid rows are skipped. The response reports what happened:

```json
{
  "created": 120,
  "updated": 8,
  "skipped": 1,
  "errors": [
    { "row": 42, "messages": ["Email must be a valid email address"] }
  ]
}
```

## Updating records

### Update by ID

```http
PUT /api/v1/{entityTypeName}/{recordId}
```

Updates an existing record's values for the source given in `source`. This is a **partial update**: fields not included in the request body keep their current values. Only the specified fields are overwritten.

## Deleting records

### Delete a record

```http
DELETE /api/v1/{entityTypeName}/{recordId}
```

Deletes the record's values for one source. The source is required, as a `source` query parameter or a `source` field in a JSON body. When no other source has values for the record, the record itself is deleted. Returns `{ "ok": true }`. With `?dryRun=true`, it only checks that the record could be deleted.

If other records reference this record, the request fails with `409 Conflict` and lists the referencing fields:

```json
{
  "error": "Record has references and cannot be deleted.",
  "dependents": [
    { "fieldId": 17, "fieldDisplayName": "Product", "entityTypeName": "Order", "count": 3 }
  ]
}
```

## Merging

### Trigger a merge

```http
POST /api/v1/{entityTypeName}/merge
```

Runs the merge for the specified entity type, consolidating values from all sources into the golden record, and returns `{ "ok": true }` when it has finished. See [Merging Data Sources](merging.md).

## Stewardship

These endpoints are the [stewardship](stewardship.md) work of the web interface: values to correct, and the questions of the **Compare** page. Reading them needs any key; answering needs an Editor key. Answers are recorded in the [audit log](audit.md) in the key's name.

> [!IMPORTANT]
> In the web interface, an answer can be undone for a minute. Answers given through the API can't be undone. Combining two records can only be reversed by hand, so have an AI agent propose answers and let a person confirm them, or check each one with `?dryRun=true` first.

### Values to correct

```http
GET /api/v1/{entityTypeName}/corrections
GET /api/v1/{entityTypeName}/corrections?source=erp&page=2
```

Lists the records that need correcting, one source at a time, like the **Correct values** view: records missing part of their unique key (incomplete, so they can't be merged), and records with a value that breaks a field's rule (kept, but left out of the merged record until corrected). Without `source`, it shows the source with the most to correct.

```json
{
  "counts": { "records": 14, "incomplete": 3, "invalid": 11, "sources": [{ "name": "erp", "records": 12 }, { "name": "crm", "records": 2 }] },
  "source": "erp",
  "data": [
    {
      "id": 42,
      "incomplete": false,
      "missing": [],
      "invalid": ["email"],
      "errors": { "email": "Email must be a valid email address" },
      "values": { "company_name": "Acme Corp", "email": "info(at)acme.com" }
    }
  ],
  "page": 1, "pageSize": 50, "total": 12, "totalPages": 1
}
```

Correct a value by writing the record again in that source, for example with an [update by ID](#update-by-id). Values in the `manual` source can't be written through the API: correct them in the web interface.

### Pairs of records to compare

```http
GET /api/v1/{entityTypeName}/review/pairs
POST /api/v1/{entityTypeName}/review/pairs
```

`GET` lists pairs of records that may be the same thing, the most alike first, ten at a time (`page`, and `pageSize` up to 20):

- `incomplete`: a record missing part of its unique key (`a`), and a complete record it may belong to (`b`).
- `duplicate`: two complete records found by the entity type's [duplicate settings](stewardship.md#finding-duplicates).

Each pair comes with what combining it would give: `keep` (the record that would be kept), each record's values, `preview` (the merged values the kept record would get), `reasons` (why each field gets its value) and `collisions`, where the same source gave the two records different values and the choice changes the merged value.

`POST` answers a pair:

```json
{ "kind": "duplicate", "a": 41, "b": 42, "answer": "same", "keep": 42, "choices": { "17:3": 41 } }
```

- `"answer": "same"` combines the records into one, as **Same** does on the Compare page. For a duplicate pair, `keep` chooses the record to keep (the older one otherwise); an incomplete record always joins the complete one. `choices` settles collisions: each collision's `key`, with the ID of the record whose value to keep. Without a choice, the newer value is kept. The answer gives `keptId` and `removedId`.
- `"answer": "different"` says the records are different things: the pair isn't suggested again unless they become more alike.

With `?dryRun=true`, a `same` answer returns the combined record (`pair`) with your `keep` and `choices`, so you can check it before combining. A pair that has already been answered returns `404 Not Found`.

### Reference questions

```http
GET /api/v1/{entityTypeName}/review/references
POST /api/v1/{entityTypeName}/review/references
```

For a text field set to suggest references, `GET` lists texts that may name a record of another entity type, with up to five candidate records each:

```json
{
  "data": [
    {
      "field": "company_name",
      "text": "Fjallvind",
      "score": 0.95,
      "records": 2,
      "entityType": "company",
      "comparedField": "name",
      "candidates": [{ "id": 7, "score": 0.95, "values": { "name": "Fjällvind AB", "city": "Umeå" } }]
    }
  ],
  "page": 1, "pageSize": 10, "total": 1, "totalPages": 1
}
```

`POST` answers one: `{ "field": "company_name", "text": "Fjallvind", "answer": "link", "referenceId": 7 }` links every record whose field says the text to that candidate, and `"answer": "not_linked"` says it names none of them.

## Incremental sync

The `since` parameter on the list and export endpoints enables efficient incremental synchronisation. Pass the timestamp of your last sync, and only records that have been created or changed after it are returned. That includes changes the platform makes on its own: merged values being recalculated, [retention policies](entities-and-fields.md#retention-policies) removing values, and references being cleared because the referenced record was deleted.

A typical sync loop:

1. Fetch records with `?source=merged&since=2026-03-19T00:00:00Z`, following `page` until you reach `totalPages`.
2. Process the returned records, inserting or updating them by `id` in your destination.
3. Store the highest `updatedAt` you received, for the next sync.

Start each sync a few minutes *before* the stored timestamp, for example 5 minutes, and let the update by `id` absorb the overlap. A change that was still being saved during your previous sync can carry a slightly earlier timestamp than records you already received; the overlap makes sure you don't miss it.

> [!NOTE]
> Deleted records no longer appear in the API, so an incremental sync doesn't see deletions. Reload in full periodically to remove them from your destination.

## Error responses

The API uses standard HTTP status codes:

| Status | Meaning |
|---|---|
| `400` | Bad request: a request body that isn't valid JSON, unknown filter field or condition, malformed filter value, invalid `since` value, unknown `source` when reading, no file in an upload, or `dryRun` on a request that can't be checked without carrying it out. |
| `401` | Unauthorised: missing, invalid or disabled API key. |
| `403` | Forbidden: the workspace doesn't have API access, the key's role doesn't allow the request (a Viewer key writing, or a key without the Admin role changing the data model), the key's sensitivity clearance doesn't cover any of the entity type's fields, the entity type is deactivated (read-only), or a plan limit on storage or records has been reached. |
| `404` | Not found: the entity type, field or record doesn't exist, or a stewardship question has already been answered. |
| `409` | Conflict: ambiguous upsert match, or the record has dependents that prevent deletion. |
| `415` | Unsupported media type: write requests must use `Content-Type: application/json` (uploads: `multipart/form-data`). |
| `422` | Unprocessable: field validation errors, a missing, unknown or reserved `source` when writing, or a data model change that can't be saved. |
| `429` | Too many requests: rate limit exceeded. See [Rate limiting](#rate-limiting). |
| `503` | Service unavailable: the workspace is under maintenance. See [Maintenance](#maintenance). |

Error response format:

```json
{ "error": "Entity type \"foo\" not found." }
```

Validation error format, a map of field names to error messages:

```json
{
  "errors": {
    "email": "Email must be a valid email address",
    "name": "Name is required"
  }
}
```

## Rate limiting

API requests can be rate-limited per workspace. The limit is set by the platform administrator as a maximum number of requests per minute, shared by all API keys of the workspace. When a limit is set, every response carries the standard rate-limit headers ([IETF draft-7](https://datatracker.ietf.org/doc/draft-ietf-httpapi-ratelimit-headers/07/)):

| Header | Example | Description |
|---|---|---|
| `RateLimit-Policy` | `100;w=60` | The limit and the length of the window in seconds. |
| `RateLimit` | `limit=100, remaining=42, reset=17` | The limit, the requests remaining in the current window, and the seconds until the window resets. |

When the limit is exceeded, the API returns `429 Too Many Requests` with a `Retry-After` header (in seconds) and a JSON error body:

```json
{ "error": "API rate limit exceeded. Please retry after the window resets." }
```

Use `remaining` and `reset` to implement backoff in your integration. If no rate limit is set for the workspace, requests are not throttled and these headers are omitted.

## Maintenance

The platform administrator can put a workspace under maintenance for a short time, for example to restore its data. While it is under maintenance, every request with one of its API keys returns `503 Service Unavailable` with a `Retry-After` header (in seconds). The error message may end with a note from the administrator, such as when the workspace is expected back:

```json
{ "error": "This workspace is undergoing maintenance. Please try again later. Back by 14:00 CET." }
```

Nothing is written during this time, so an integration can safely retry the same request later. Treat `503` like `429`: wait at least `Retry-After` seconds before you try again.

The [OData feed](odata.md) is not subject to this limit, so a Power BI refresh can't fail halfway through because it fetches many pages. Instead, each workspace can run at most two OData queries at a time; further requests wait their turn.

## Sensitivity

The API key's [sensitivity level](sensitivity.md) controls which entity types and fields are visible. Fields outside the key's clearance are left out of responses and ignored in request bodies; when a record is updated, their existing values are kept unchanged. If no fields of an entity type are visible, the API returns `403 Forbidden` for it.

---

[← Back to overview](../README.md)
