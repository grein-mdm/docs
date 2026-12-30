# API reference (short)

All endpoints are under `/api/v1`, with `Authorization: Bearer <key>`. Bodies are JSON (`Content-Type: application/json`). Every `POST`, `PUT` and `PATCH` needs one (`415` otherwise), except a merge. The full guide: <https://raw.githubusercontent.com/grein-mdm/docs/main/guide/api.md>. The workspace's own OpenAPI description, with typed schemas of its fields: `GET /api/v1/openapi.json`.

The minimum role is in brackets: V = viewer, E = editor, A = admin.

## The workspace

| Request | Role | Returns |
|---|---|---|
| `GET /context.md` | V | The workspace in Markdown: role, sources, entity types, fields. |
| `GET /entities?detail=full` | V | Every entity type and field in full (rules, references, lookups, survivorship, source keys, duplicates). |
| `GET /entities/{entityType}` | V | One entity type, in full. |
| `GET /sources` | V | Sources in priority order: `slug`, `name`, `priority`. |
| `GET /datatypes` | V | The datatypes a field can have, with how values are written. |
| `GET /lookups` | V | Lookup types (country, currency…). |
| `GET /lookups/{type}?q=Sweden` | V | The code a name or alternative code stands for (`SE`); without `q`, every value. |

## Reading records

| Request | Role | Returns |
|---|---|---|
| `GET /{entityType}` | V | A page of records: `{ data, page, pageSize, total, totalPages }`. |
| `GET /{entityType}/count` | V | `{ count }` for the same parameters. |
| `GET /{entityType}/{id}` | V | One record. |
| `GET /{entityType}/{id}/sources` | V | Merged values, where each came from (`merged.from`), and every source's values, `invalid` fields and `updatedAt`. |
| `GET /{entityType}/{id}/history` | V | Changes, newest first: `field`, `source`, `value`, `changedAt`, `changedBy`. |
| `GET /{entityType}/export` | V | A Parquet file of every matching record (same parameters as the list). |

Parameters of the list, count and export:

- `source`: the source to read (default `merged`). With another source, only records with values from it.
- `page` (from 1) and `pageSize` (1–200, default 50).
- `q`: text search in every field the key may see.
- `{field}={value}`: exact match. Dates `YYYY-MM-DD`, datetimes `YYYY-MM-DDTHH:MM:SS` (a date alone is midnight; for a whole day use `.gte` and `.lt`), times `HH:MM:SS`, booleans `true`/`false`, percentages as the percentage. On an amount field it matches the currency; on a unit field, the unit.
- `{field}.{op}={value}`: a condition. `eq`, `ne`, `gt`, `gte`, `lt`, `lte`, `like` (contains, text only), `starts` (text only), and `null` / `notnull` (no value given).
- `since`: ISO 8601 time; records created or changed after it.

Deleted records aren't in these answers. `GET /{entityType}/deleted` lists them, with only `since`, `page` and `pageSize`: `{ "data": [{ "id", "deletedAt", "replacedBy" }], … }`, the first deleted first. `replacedBy` is the record it was combined into, or null.

All conditions are combined with AND. For OR, make several requests. An unknown field or operator is a `400`, never ignored.

A record looks like `{ "id": 42, "createdAt": "…", "updatedAt": "…", "<field slug>": value, … }`. A field without a value is left out.

## Writing records [E]

| Request | Does |
|---|---|
| `PUT /{entityType}` | Upsert one object, or an array of objects, matched on the unique fields (the source's own, if `source_keys` gives it a key). `200` updated, `201` created; an array answers `200`, or `207` when some rows failed (each failed row has `error` or `errors`). `{ "blocked": true, "id" }`: nothing was written, as an admin deleted that record and blocked it from coming back. That's intended, not an error: don't retry it or work around it. |
| `POST /{entityType}` | Create a record. It matches nothing, so a repeated load creates duplicates: use the upsert. Answers `blocked` as the upsert does. |
| `PUT /{entityType}/{id}` | Update a record's values in a source. Fields left out keep their values; `null` clears one. |
| `DELETE /{entityType}/{id}?source=<slug>` | Delete the record's values in that source (the record, when no source has values left). `409` if that would delete the record and other records reference it. |
| `POST /{entityType}/upload` | Multipart: `file` (CSV, TSV or Parquet, up to 50 MB) and `source`. Answers `{ created, updated, unchanged, skipped, blocked, errors: [{ row, messages }] }`. A parent (a reference to the same entity type) may be another row of the file, in any order. No dry run. |
| `POST /{entityType}/merge` | Merge the entity type now; returns when done. Needs no body. |

Every row needs `source` (or `?source=`). A key that isn't a field the key may see is a `422` for that row (`id`, `createdAt` and `updatedAt` sent back from a read are ignored). Value formats:

| Datatype | Write | Read |
|---|---|---|
| `text`, `enum`, `custom:*` | A string. | The same. |
| `number` | A number. | The same. |
| `percent` | The percentage: `12.5`. | The same. |
| `date` | `"2026-03-19"`. | Midnight UTC: `"2026-03-19T00:00:00.000Z"`. |
| `datetime` | `"2026-03-19T14:30:00"`, up to three decimals. No time zone: an offset or `Z` is a 422, so convert to the field's time zone first (ask the user which it is, if the field's description doesn't say). A date alone is midnight. | `"2026-03-19T14:30:00"`, without `Z`. Don't treat it as UTC. |
| `time` | A time of day, `"14:30:00"`, up to three decimals, no time zone. | The same. |
| `boolean` | `true` / `false`. | The same. |
| `amount` | `{ "amount": 1500, "currency": "SEK" }` | The same. |
| `json` | A JSON object or array, or a string holding one; anything else is a 422. | The object or array. |
| `unit:*` | `{ "value": 12.5, "unit": "kg" }`, converted to the field's unit. | In the field's unit. |
| lookup (`country`…) | The code, or a name that translates to one. | The code. |
| `reference` | The referenced record's value in the field's lookup field (`reference.lookup_field` in `GET /entities?detail=full`), even when that value is a number. Only a field without a lookup field takes the record's `id`. | The referenced record's `id`, as a string: `"7"`. |

**Dry run:** add `?dryRun=true` to `POST`, `PUT` and `DELETE`. The answer is `{ "dryRun": true, "action": "create" | "update" | "blocked", "id", "values", "warnings" }` (an array of them for an array upsert): `values` as they would be stored, `warnings` the values that would be stored but flagged. Errors are the same as without `dryRun`. Rows of one array are checked against stored records, not against each other.

## Stewardship

| Request | Role | Does |
|---|---|---|
| `GET /{entityType}/corrections?source=` | V | Counts, and records to correct in a source: `incomplete`, `missing` key fields, `invalid` fields with `errors`, `values`. |
| `GET /{entityType}/review/pairs` | V | Pairs to compare, most alike first: `kind`, `a`, `b`, `score`, `keep`, `records`, `preview`, `reasons`, `collisions`. `pageSize` up to 20. |
| `POST /{entityType}/review/pairs` | E | `{ kind, a, b, answer: "same" \| "different", keep, choices }`. `same` answers `{ keptId, removedId }`. |
| `GET /{entityType}/review/references` | V | Texts that may name a record of another type: `field`, `text`, `records`, `entityType`, `candidates`. |
| `POST /{entityType}/review/references` | E | `{ field, text, answer: "link" \| "not_linked", referenceId }`. Answers with `records`, the number of records linked. |
| `GET /{entityType}/review/results` | V | Records an enrichment found several results for: `recordId`, `enrichment`, `version`, `search`, `total`, `results` (each `result`, `values`, `details`, `chosenBefore`). `pageSize` up to 20. |
| `POST /{entityType}/review/results` | E | `{ recordId, enrichment, version, answer: "use_result" \| "none", result }`. `version` as listed. |

`?dryRun=true` works on all the `POST`s; for `same` it answers with the combined record (`pair`). An answered pair or reference question is `404`; a result question that has changed or been answered is `409`. There is no undo.

## Removing a person's data [A]

Only when the user asks to erase a person's data. It can't be undone, so always do these steps in order:

1. `POST /privacy/search` with `{ "terms": [1 to 5 texts, at least 3 characters each] }`. Answers `{ records: [{ id, entityType, deleted, label, matches, fields }], more }`: records with a value, now or earlier, that contains a term. At most 200; `more` says if there are others.
2. Show the user the records. A match may be someone else with the same name. Let the user decide per record: `delete` (the whole record and its history) or `clear_fields` (only some fields' values and their history).
3. `POST /privacy/remove?dryRun=true` with `{ "reference"?, "records": [{ "id", "action": "delete" | "clear_fields", "fields"?: [slugs], "block"?: true }] }`. Show the user the answer, with its `warnings`. `block` (only with `delete`) keeps the record's unique key, so that imports skip it: send it only if the user asks for that, after showing them the `keyFields` that would be kept, and which are `personalData`.
4. When the user has confirmed, send the same body without `dryRun`. `207` means some records failed: see each one's `ok` and `error`.
5. Tell the user which `sources` the answer lists: the person must be removed there too, or the next import brings the data back.

`reference` is kept in a log that can't be edited: use a case number, never the person's name or email address. The search covers only what the key's sensitivity level allows; say so if it is below `secret`. Searching is one at a time per workspace (`429`: wait and retry).

## The data model [A]

| Request | Does |
|---|---|
| `POST /entities` | `{ name, slug?, description?, sensitivity?, auto_merge?, retention_days? }`. |
| `PATCH /entities/{entityType}` | Change those properties (not the slug), or `display_field`: the slug of the field that names its records where others refer to them (`null`: automatic, the first text field outside the unique key). Text, number, date, list or lookup fields only. |
| `POST /entities/{entityType}/fields` | `{ name, datatype, slug?, description?, is_unique?, is_required?, validation?, transformations?, survivorship?, default_value?, sensitivity?, personal_data?, reference?, soft_reference?, source_keys?, embeddings?, retention_days? }`. |
| `PATCH /entities/{entityType}/fields/{field}` | Change a field (not its slug or datatype). |
| `DELETE /entities/{entityType}/fields/{field}` | Remove a field (deactivated; its values are kept but hidden). |
| `PUT /entities/{entityType}/field-order` | `{ "fields": [every slug once] }`. |
| `GET` / `PUT /entities/{entityType}/duplicates` | `{ min_match, fields: { slug: { match: "same" \| "similar" \| null, rules_out, combine, by_meaning } }, check }`. A dry run with `combine` answers with `combine_preview`. |
| `POST /sources` | `{ name, slug? }`. |
| `PUT /source-order` | `{ "sources": [every slug but merged once] }`. Existing merged values stay as they are until an admin clicks **Re-merge all records** on the Sources page in Grein; `POST /{entityType}/merge` doesn't apply the new order. Tell the user. |

All take `?dryRun=true`. They answer `{ data, warnings }` (`201` when something was created; a dry run answers `200` with `"dryRun": true` added), or `422 { errors }` with every problem keyed by property. Unknown properties are refused. A key can't set a sensitivity above its own.

Field properties:

- `validation`, by datatype:
  - text: `minLength`, `maxLength`, `pattern`, `customMessage`.
  - number, percent, amount: `min`, `max`, `precision`, `customMessage`.
  - unit: the same, plus `convertToUnit`.
  - date: `min`, `max` (YYYY-MM-DD), `customMessage`.
  - datetime, time: `min`, `max` (YYYY-MM-DDTHH:MM:SS, HH:MM:SS), `customMessage`.
  - enum: `allowedValues`.
- `transformations`: `trim`, `uppercase`, `lowercase`, `title_case`, `remove_whitespace`, `replace_whitespace_with_space`, `collapse_spaces`, `keep_numeric`, `remove_numeric`, `first_word`, `last_word`, `unquote`.
- `survivorship`: `source-priority`, `most-recent`, `consensus`, `average`, `median`.
- `reference`: `{ "entity_type": slug, "lookup_field": a unique field's slug }`.
- `soft_reference`: `{ "entity_type", "field", "source" }`.
- `source_keys`: `[{ "source", "is_required", "is_unique", "deferred_errors" }]`. Replaces the field's whole list.

## Errors

| Status | Meaning |
|---|---|
| `400` | Bad request: a body that isn't valid JSON, an unknown filter field or operator, a bad value or `since`, an unknown source when reading, an upsert's unique field value that doesn't fit the field, an invalid stewardship answer, no file in an upload, `dryRun` where it isn't supported. |
| `401` | Missing or invalid key. |
| `403` | The key's role or sensitivity doesn't allow it (on a plan with read-only API access, no key may write), the entity type is deactivated, or a plan limit was reached. |
| `404` | No such entity type, field, record, or open question. |
| `409` | Upsert matched several records, or the record to delete is referenced by others and has no values in another source. |
| `413` | The JSON body is over 2 MB: send fewer records per request, or use the upload. |
| `415` | Wrong `Content-Type`, no body, or a compressed body: send it uncompressed. |
| `422` | Validation errors `{ "errors": { field: message } }`, a missing, unknown or reserved source when writing, an upsert without every unique field, a file that can't be imported, or a data model change that can't be saved. |
| `429`, `503` | Rate limit or maintenance: wait `Retry-After` seconds and retry. |
