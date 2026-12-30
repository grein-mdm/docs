# REST API

The REST API gives scripts and integrations full access to your master data: load records from an ERP or CRM, read golden records back incrementally, export Parquet files, set up entity types and fields, and work through stewardship questions. All endpoints are under `/api/v1`, take an [API key](api-keys.md), and are available if your plan includes API access.

Interactive documentation with request and response examples is at `/api/docs` (Swagger UI). Open it with **API documentation** on the **Data Dictionary** and **Schemas** pages, or **Documentation** under **API Access** in **Settings**. For code generators and AI coding tools, the API is also described in OpenAPI format: see [OpenAPI descriptions](#openapi-descriptions).

## Which interface to use

Grein has three ways in. They use the same API keys and the same rules about what a key may see.

| | [OData feed](odata.md) | REST API | [MCP](mcp.md) |
|---|---|---|---|
| **For** | Power BI, Fabric, Excel | Scripts, ETL jobs, integrations | AI apps and agents |
| **Reads** | Golden records | Golden records, any source's values, history, stewardship work, the data model | Everything the REST API reads |
| **Writes** | No | Records, stewardship answers, the data model | The same, through the REST API |
| **Signs in with** | API key (Basic or Bearer) | API key (Bearer) | API key, or your own Grein account |
| **Limits** | Two queries at a time per workspace | Your plan's requests per minute | Same as the REST API |

![Power BI, Fabric and Excel read through the OData feed, scripts read and write through the REST API, and AI apps connect through MCP, which goes through the REST API.](../images/api-ways-in.svg)

## Quick start

Set your key in an environment variable, then list the entity types the key can see:

```bash
export GREIN_API_KEY="mdm_..."

curl -s "https://app.grein.se/api/v1/entities" \
  -H "Authorization: Bearer $GREIN_API_KEY"
```

Create or update two companies in the CRM source, matched on their unique field `org_number`:

```bash
curl -s -X PUT "https://app.grein.se/api/v1/company?source=crm" \
  -H "Authorization: Bearer $GREIN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '[
        {"org_number": "556100-0001", "company_name": "Nordlys Analytics AB", "employees": 44},
        {"org_number": "556100-0011", "company_name": "Granskog Data AB", "country": "SE"}
      ]'
```

Read the golden records changed since a point in time:

```bash
curl -s "https://app.grein.se/api/v1/company?source=merged&since=2026-03-19T09:00:00Z" \
  -H "Authorization: Bearer $GREIN_API_KEY"
```

The tutorials walk through the same steps as a complete script in [curl](../tutorials/api-quickstart-curl.md), [Python](../tutorials/api-quickstart-python.md), [Node.js](../tutorials/api-quickstart-nodejs.md), [PowerShell](../tutorials/api-quickstart-powershell.md) and [C#](../tutorials/api-quickstart-csharp.md).

## Common tasks

| You want to | Use |
|---|---|
| Load or update records from another system | A batch [upsert](#upsert-create-or-update), or [upload a file](#upload-a-file) for large loads. |
| Load a system that doesn't have your unique key | An upsert on [a key of its own](#sources-without-the-shared-key). |
| Keep a warehouse or another system in step with Grein | [List records](#list-records) and [deleted records](#list-deleted-records) with `since`, as in [Incremental sync](#incremental-sync). |
| Load a whole table into a lakehouse | The [Parquet export](#export-records-as-parquet). |
| Find out why a golden record has a value | [A record's values in every source](#a-records-values-in-every-source). |
| Fix data quality from a script or an AI agent | The [stewardship](#stewardship) endpoints. |
| Set up entity types and fields from code | [The data model](#the-data-model) endpoints. |
| Erase a person's data (GDPR) | [Remove personal data](#remove-personal-data). |
| Report in Power BI or Fabric | The [OData feed](odata.md), not this API. |

## Authentication

Send your API key as a Bearer token in the `Authorization` header:

```http
Authorization: Bearer mdm_your_api_key_here
```

`POST`, `PUT` and `PATCH` requests must send `Content-Type: application/json` and a JSON body. There are two exceptions: [file upload](#upload-a-file) uses `multipart/form-data`, and [triggering a merge](#trigger-a-merge) needs no body.

A missing, unknown or disabled key returns `401 Unauthorized`. A valid key for a workspace that doesn't have API access returns `403 Forbidden`.

### Roles

What a key may do depends on its [role](api-keys.md#api-key-roles):

| Role | May |
|---|---|
| **Viewer** | Read. Every `POST`, `PUT`, `PATCH` and `DELETE` returns `403 Forbidden`. |
| **Editor** | Also create, change and delete records, upload files, run a merge and answer [stewardship](#stewardship) questions. |
| **Admin** | Also change [the data model](#the-data-model) and [remove personal data](#remove-personal-data). |

On a plan with read-only API access, every key works as a Viewer key, whatever its role.

### Sensitivity

The key's [sensitivity level](sensitivity.md) decides which entity types and fields exist for it. Fields above its level are left out of responses, and a write that includes one is refused as if the field didn't exist; when a record is updated, their stored values stay as they are. An entity type with no fields the key may see returns `403 Forbidden`.

## Checking before you write: dry runs

Every request that changes something takes `?dryRun=true`. Grein checks the request in full, as it would when saving, and answers with what would be saved, but writes nothing: no record changes, no enrichments run, and nothing in the audit log. Errors come back exactly as they would without `dryRun`.

Use it to try a change first: to see how values would be stored after [transformations](validation-and-lookups.md), or what a change to a field would affect. AI agents should dry-run every change and show it to a person before writing.

Two requests, running a merge and uploading a file, can't be checked without carrying them out. They refuse `dryRun` with `400 Bad Request` rather than ignore it.

## Reading records

### List records

```http
GET /api/v1/{entityTypeName}
```

Returns a page of records.

| Parameter | Default | Description |
|---|---|---|
| `page` | 1 | Page number, from 1. |
| `pageSize` | 50 | Records per page (1–200). |
| `source` | `merged` | Which source's values to return. With a source other than `merged`, only records that have values from that source are listed. An unknown source returns `400`. |
| `since` | *none* | ISO 8601 timestamp: only records created or changed after it. See [Incremental sync](#incremental-sync). |
| `q` | *none* | Text search: records with a text value that contains this, in any field the key may see. |

**Filters.** Any other parameter filters on the field with that machine name: `?country=SE&status=active` returns records whose `country` is `SE` and `status` is `active`. Filters are exact matches. Write dates as `YYYY-MM-DD`, dates with times as `YYYY-MM-DDTHH:MM:SS`, times as `HH:MM:SS`, and booleans as `true`/`false` (or `1`/`0`). A percent field is filtered on the percentage as the API returns it (`?rate=12.5` for 12.5%), an amount field on its currency code, a unit field on its unit, a lookup field on its code and a reference field on the referenced record's ID. An unknown field, a field outside the key's clearance, or a value that doesn't fit the field type returns `400 Bad Request`.

**Conditions.** For more than exact matches, add a dot and an operator to the field's machine name. These are the conditions of the record grid's advanced filters, and they mean the same:

| Operator | Matches | Example |
|---|---|---|
| `eq`, `ne` | Equal, not equal | `?status.ne=closed` |
| `gt`, `gte`, `lt`, `lte` | Greater, greater or equal, less, less or equal | `?employees.gte=50` |
| `like` | Contains the text (text fields only) | `?name.like=logistics` |
| `starts` | Begins with the text (text fields only) | `?postcode.starts=11` |
| `null`, `notnull` | Has no value, has a value (give no value) | `?vat_number.null` |

Filters and conditions are combined with AND: `?country=SE&employees.gte=50&vat_number.null` finds Swedish companies with 50 or more employees and no VAT number. For OR, make several requests. With a source other than `merged`, they apply to that source's values. An unknown operator, or `like` on a field that isn't text, returns `400 Bad Request`.

The response:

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

Values are under the field's machine name, in the formats listed in [Field values](#field-values). A field without a value may be missing from the record object, so treat a missing field as `null`.

### Get a single record

```http
GET /api/v1/{entityTypeName}/{recordId}
```

Returns one record, in the same format as the items in the list. Takes the `source` parameter.

### Count records

```http
GET /api/v1/{entityTypeName}/count
```

Returns how many records match, as `{ "count": 128 }`, without reading them. Takes the same `source`, `since`, `q`, filter and condition parameters as the list.

### List deleted records

```http
GET /api/v1/{entityTypeName}/deleted
```

Returns the IDs of records that no longer exist, the first deleted first, so that you can remove them from systems that hold a copy. Takes `since` (only records deleted after that time), `page` and `pageSize`. Other parameters return `400`.

```json
{
  "data": [
    { "id": 42, "deletedAt": "2026-03-19T09:12:44.120Z", "replacedBy": null },
    { "id": 57, "deletedAt": "2026-03-19T10:03:10.483Z", "replacedBy": 31 }
  ],
  "page": 1,
  "pageSize": 50,
  "total": 2,
  "totalPages": 1
}
```

The list has every record that's gone, however it was deleted: by a user or an integration, with its source, by a retention period, or permanently. `replacedBy` is the record it was [combined](stewardship.md) into, if any. A record that comes back, because it was restored or taken apart again, leaves the list and counts as changed for `since` on the other endpoints.

### A record's values in every source

```http
GET /api/v1/{entityTypeName}/{recordId}/sources
```

Returns the record's merged values with the source each one came from, and its values in every source that has any, in priority order. Use it to explain why a merged value is what it is.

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

Returns every change to the record's values, newest first: the field, the source, the value it got (`null` when it was cleared), when, and who made it. Changes made with an API key show as made by "API — " followed by the key's label. If a field's datatype [has been changed](entities-and-fields.md#changing-a-fields-type), values from before then have the old datatype's format.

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

Downloads every matching record as an Apache Parquet file. Takes the same `source`, `since`, `q`, filter and condition parameters as the list. If no records match, it returns `404 Not Found`.

The file has the columns `_record_id`, `_created_at` and `_updated_at`, then one column per field, named after the field's machine name. Amount and unit values are written as text, currency first and unit last (`SEK 1500`, `12.5 kg`), and reference fields hold the referenced record's ID.

## Incremental sync

The `since` parameter on the list, count and export endpoints returns only records created or changed after a point in time. That includes changes Grein makes on its own: merged values being recalculated, [retention policies](entities-and-fields.md#retention-policies) removing values, and references being cleared because the referenced record was deleted.

A typical sync loop:

1. Fetch records with `?source=merged&since=2026-03-19T00:00:00Z`, following `page` until you reach `totalPages`.
2. Insert or update the records by `id` in your destination.
3. Fetch the [deleted records](#list-deleted-records) with the same `since`, and delete them by `id` in your destination.
4. Store the highest `updatedAt` you received in step 1, for the next sync.

Start each sync a few minutes before the stored timestamp, for example 5 minutes, and let the update by `id` absorb the overlap. A change that was still being saved during your previous sync can carry a slightly earlier timestamp than records you already received; the overlap makes sure you don't miss it.

## Field values

Most field types are plain JSON values. These are the formats, as the API returns them and as you write them:

| Field type | Returned as | Written as |
|---|---|---|
| Text, enum, custom types | A string | A string |
| Number | A number | A number |
| Percent | The percentage: 25% is `25` | The same |
| Date | A date-time at midnight UTC: `"2026-03-19T00:00:00.000Z"` | `"2026-03-19"` |
| Datetime | `"2026-03-19T14:30:00"`, with three decimals if it has any: `"2026-03-19T14:30:00.250"` | The same. A space instead of the `T` works too, and the seconds are optional. A date alone is midnight. |
| Time | `"14:30:00"`, with three decimals if it has any | The same; the seconds are optional |
| Boolean | `true` or `false` | The same |
| Amount | `{ "currency": "SEK", "amount": 1500 }` | The same |
| JSON | The object or array itself | The object or array, or a string holding it |
| Unit | `{ "unit": "kg", "value": 12.5 }` | The same, in any unit of the type; converted to the field's unit if it has one |
| Lookup (country, currency…) | The code: `"SE"` | The code, a name or an alternative code: `"Sweden"` and `"SWE"` are stored as `SE` |
| Reference | The referenced record's ID, as a string: `"7"` | The referenced record's value in the reference field's lookup field, for example a product's SKU |

Datetime and time fields have no time zone. A value with one (`Z` or `+02:00`), or with more than three decimals, returns `422`: convert it before you send it, for example from UTC to the time zone the field is kept in.

Your workspace's [OpenAPI description](#openapi-descriptions) names each reference field's lookup field. Older reference fields without a lookup field take the referenced record's ID instead.

A field that refers to its own entity type makes a [hierarchy](hierarchies.md). An entity type can have only one, and creating a second returns `422`. A write that would put a record below itself, among the source's own values, returns `422` with an error for that field.

## Writing records

Every write names the [source](sources.md) the values belong to, in a `source` field or the `?source=` parameter. It can't be `merged` or `manual`. Grein applies the same [transformations and validation rules](validation-and-lookups.md) as the web interface. A value that fails validation returns `422` with a map of field errors, unless the field is set to [defer validation errors](validation-and-lookups.md#deferred-validation-errors). The unique key is always checked, also when another field's error is deferred.

A key that isn't a field of the entity type (a typo, a field's old name, or a field above the key's sensitivity level) returns `422` with an error for that key, and nothing is written. A record's `id`, `createdAt` and `updatedAt`, sent back as they were read, are ignored. File uploads are different: columns that match no field are skipped.

### Upsert (create or update)

```http
PUT /api/v1/{entityTypeName}
```

Creates a record or updates an existing one, matched on the entity type's [unique fields](entities-and-fields.md). This is the endpoint for data integrations: it handles new and existing records in one call, so a sync can safely run again.

- Every unique field must be in the body (`422` otherwise), and an entity type without a unique field can't be upserted (`422`).
- The unique fields are those that apply to the source you write to. If the source has [overrides](entities-and-fields.md#source-key-overrides), it is matched on its own key: see [Sources without the shared key](#sources-without-the-shared-key).
- One match: the record is updated. Fields left out of the body keep their current values.
- No match: a new record is created.
- Several matches: `409 Conflict`.
- No match, but the unique key is that of a record an admin deleted and [blocked from coming back](viewing-and-editing.md#blocking-deleted-records): nothing is written, and the answer is `200 OK` with `{ "blocked": true, "id": 42 }`. This isn't an error, so a sync needs no special handling, and in an array it doesn't count as a failure.

A single object returns `200 OK` (updated) or `201 Created` (created) with the record.

Send an **array** to upsert many records in one call. Each row is processed on its own, and the response is an array with one result per row, in the same order: the record, or an object with `error` or `errors` for a row that failed. The status is `200 OK` when every row succeeded and `207 Multi-Status` when at least one failed. Each row is written to the source in its own `source` field; a row without one uses `?source=`, or else the first row's source.

### Sources without the shared key

Some systems don't have the value your unique key is built on. Say companies are matched on `org_number`, which the ERP sends, but your time tracking system only has its own client ID. Give that source a key of its own. Its rows are then matched on the client ID, and every other source still on `org_number`.

An admin sets this up once:

1. Add a field for the system's own ID, such as `time_tracking_id`, with **Required** and **Unique** unticked.
2. In that field's [Source Key Overrides](entities-and-fields.md#source-key-overrides), add the time tracking source with **Required** and **Unique** ticked.
3. In the overrides of **Org number**, add the same source with both unticked. Without this step, its rows need both values.

Through the API, steps 2 and 3 are two requests with an **Admin** key. `source_keys` replaces all of a field's overrides, so include those it already has:

```http
PATCH /api/v1/entities/company/fields/time_tracking_id

{ "source_keys": [{ "source": "time_tracking", "is_required": true, "is_unique": true }] }
```

```http
PATCH /api/v1/entities/company/fields/org_number

{ "source_keys": [{ "source": "time_tracking", "is_required": false, "is_unique": false }] }
```

Then upsert as usual, on every run:

```http
PUT /api/v1/company?source=time_tracking

[
  { "time_tracking_id": "64a1f0", "company_name": "Nordlys Analytics" },
  { "time_tracking_id": "64a1f7", "company_name": "Granskog Data" }
]
```

- **The first run** creates a record per row. They have no `org_number`, so they are [incomplete](stewardship.md#what-makes-a-record-incomplete): stored, but not in the golden records.
- **Someone matches them.** Grein suggests which company each one belongs to, on the [Compare page](stewardship.md#comparing-records) and in [`review/pairs`](#pairs-of-records-to-compare). Answering **Same** moves the values, `time_tracking_id` included, to that company's record.
- **Later runs** find each record by its `time_tracking_id`, whether it has been matched yet or not, and update it. Nobody has to match it again.

A company that only the time tracking system knows stays incomplete until it gets an `org_number`, for example with an [update by ID](#update-by-id). If another record already has that number, combine the two on the Compare page instead.

If some of the source's rows do have an `org_number`, send it. They still aren't matched on it, so a company the ERP also has gets a second record with the same number. To have Grein join the two, set **Org number** to **Same value** with **Combine automatically** under [Find duplicates](stewardship.md#combining-automatically).

> [!WARNING]
> Making `org_number` optional for the source isn't enough if you load it more than once. Without a key of its own, nothing tells Grein that a row has been loaded before: a `POST`, an upsert with `"org_number": null` or a file upload creates the same records again on every run.

### Create a record

```http
POST /api/v1/{entityTypeName}
```

Creates a new record, without matching it to existing ones. For a load that runs more than once, use the [upsert](#upsert-create-or-update) instead: sending the same row again returns `422` if the source already has its unique key, and creates another record if the row has no complete key.

```json
{
  "source": "crm_salesforce",
  "company_name": "Acme Corp",
  "country": "US",
  "revenue": 1500000
}
```

Returns `201 Created` with the new record, including its `id`, or `200 OK` with `"blocked": true` if the record is [blocked from coming back](#upsert-create-or-update). The values in the response are the ones stored for that source.

### Update by ID

```http
PUT /api/v1/{entityTypeName}/{recordId}
```

Updates a record's values in the source given in `source`. This is a partial update: fields left out of the body keep their current values, and `null` clears a value.

### Checking records before writing them

Add `?dryRun=true` to a create, upsert or update to check the records without writing them. Each record is transformed and validated, and the answer says what would happen instead of returning the record:

```json
{
  "dryRun": true,
  "action": "update",
  "id": 42,
  "values": { "company_name": "ACME CORP", "country": "SE" },
  "warnings": {}
}
```

`action` is `create`, `update` or `blocked` (the record is [blocked from coming back](#upsert-create-or-update) and would be skipped), and `id` the record that would be updated, or that is blocked. `values` are the values as they would be stored for the source, after transformations and lookups (here "Sweden" became `SE`). `warnings` lists values that break a rule of a field set to [defer validation errors](validation-and-lookups.md#deferred-validation-errors): they would be saved, but left out of the merged record until corrected. Values that would be refused return `422` as usual.

An array upsert gets one such result per row. Rows are checked against the records already stored, not against each other, so two rows with the same unique key both show as `create`.

### Upload a file

```http
POST /api/v1/{entityTypeName}/upload
```

Imports a CSV, TSV or other delimited text file, or an Apache Parquet file, in one request. Send it as `multipart/form-data`, with the file in a `file` part and the source name in a `source` part (or the `?source=` parameter).

- The delimiter is detected automatically.
- Column headers are matched to field machine names, ignoring case. Columns that match no field, or a field outside the key's clearance, are ignored.
- Rows are matched to existing records by unique key (the source's [own key](#sources-without-the-shared-key), if it has one): existing records are updated and new ones created.
- A reference is written as its lookup value. For a field that refers to its own entity type, that can be another row of the same file, [in any order](hierarchies.md#loading-a-hierarchy).
- Files can be up to 50 MB. Parquet files can have up to 100,000 rows, and nested column types (arrays, maps, structs) are skipped. A file that can't be read, or that has no column matching a field, returns `422` with the reason.

Valid rows are imported and invalid rows skipped. The response says what happened: `unchanged` counts rows that matched a record whose values in the source were already the same, and `blocked` those skipped because the record is [blocked from coming back](viewing-and-editing.md#blocking-deleted-records).

```json
{
  "created": 120,
  "updated": 8,
  "unchanged": 950,
  "skipped": 1,
  "blocked": 0,
  "errors": [
    { "row": 42, "messages": ["Email must be a valid email address"] }
  ]
}
```

### Delete a record

```http
DELETE /api/v1/{entityTypeName}/{recordId}
```

Deletes the record's values in one source, given as a `source` parameter or a `source` field in a JSON body. When no other source has values for the record, the record itself is deleted. Returns `{ "ok": true }`. With `?dryRun=true`, it only checks that the record could be deleted.

If the record itself would be deleted and other records refer to it, the request fails with `409 Conflict`, nothing is deleted, and the answer lists the referring fields:

```json
{
  "error": "Record has references and cannot be deleted.",
  "dependents": [
    { "fieldId": 17, "fieldDisplayName": "Product", "entityTypeName": "Order", "count": 3 }
  ]
}
```

### Trigger a merge

```http
POST /api/v1/{entityTypeName}/merge
```

Merges the entity type's records now, combining every source's values into the golden records, and returns `{ "ok": true }` when it has finished. Use it when the entity type isn't merged automatically, or to read merged values straight after writing. See [Merging](merging.md).

The request needs no body and no `Content-Type`:

```bash
curl -s -X POST "https://app.grein.se/api/v1/company/merge" \
  -H "Authorization: Bearer $GREIN_API_KEY"
```

## Stewardship

These endpoints are the [stewardship](stewardship.md) work of the web interface: values to correct, and the questions on the **Compare** page. Any key can read them; answering needs an Editor key. Answers are recorded in the [audit log](audit.md) in the key's name.

> [!IMPORTANT]
> In the web interface, an answer can be undone for a minute. Answers given through the API can't. Combining two records can only be reversed by hand, so have an AI agent propose answers for a person to confirm, or check each one with `?dryRun=true` first.

### Values to correct

```http
GET /api/v1/{entityTypeName}/corrections
GET /api/v1/{entityTypeName}/corrections?source=erp&page=2
```

Lists the records that need correcting, one source at a time, like **Correct values** in the web interface: records missing part of their unique key (incomplete, so they can't be merged), and records with a value that breaks a field's rule (kept, but left out of the merged record until corrected). Without `source`, you get the source with the most to correct.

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

`GET` lists pairs of records that may be the same thing, most alike first, ten at a time (`page`, and `pageSize` up to 20). Each pair has a `kind`:

- `incomplete`: a record missing part of its unique key (`a`), and a complete record it may belong to (`b`).
- `duplicate`: two complete records found by the entity type's [duplicate settings](stewardship.md#finding-duplicates).

Each pair comes with what combining it would give: `keep` (the record that would be kept), each record's values, `preview` (the merged values the kept record would get), `reasons` (why each field gets its value) and `collisions`, where the same source gave the two records different values and the choice changes the merged value.

`POST` answers a pair:

```json
{ "kind": "duplicate", "a": 41, "b": 42, "answer": "same", "keep": 42, "choices": { "17:3": 41 } }
```

- `"answer": "same"` combines the records into one, as **Same** does on the Compare page, and returns `keptId` and `removedId`. For a duplicate pair, `keep` chooses the record to keep (otherwise the older one); an incomplete record always joins the complete one. `choices` settles collisions: each collision's `key`, with the ID of the record whose value to keep. Without a choice, the newer value is kept.
- `"answer": "different"` says the records are different things. The pair isn't suggested again unless they become more alike.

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

`POST` answers one. `{ "field": "company_name", "text": "Fjallvind", "answer": "link", "referenceId": 7 }` links every record whose field says that text to the candidate, and `"answer": "not_linked"` says it names none of them. The answer gives the number of records linked, as `records`.

### Enrichment results to choose between

```http
GET /api/v1/{entityTypeName}/review/results
POST /api/v1/{entityTypeName}/review/results
```

`GET` lists records for which an [enrichment](enrichments.md#services-that-return-several-results) found several results and Grein couldn't tell which one is the record, ten at a time (`page`, and `pageSize` up to 20):

```json
{
  "data": [
    {
      "recordId": 1997,
      "enrichment": "company_register",
      "version": 1,
      "search": "Nordljus Energi",
      "total": 3,
      "results": [
        {
          "result": 0,
          "values": { "org_number": "556000-1112", "city": "Malmö" },
          "details": { "*.name": "Nordljus Energiteknik AB", "*.status": "Active" },
          "chosenBefore": false
        }
      ]
    }
  ],
  "page": 1, "pageSize": 10, "total": 1, "totalPages": 1
}
```

`values` are what would be written, by field, and `details` only help to tell the results apart. A question's `total` is how many results there were; at most 20 are listed.

`POST` answers one, with the `version` from the list:

```json
{ "recordId": 1997, "enrichment": "company_register", "version": 1, "answer": "use_result", "result": 0 }
```

- `"answer": "use_result"` writes the values of the result numbered `result` to the enrichment's source. Later runs follow that result.
- `"answer": "none"` says that none of them is the record, and removes the values the enrichment wrote.

With `?dryRun=true`, the answer is only checked. If the question has changed or been answered since you read it, you get `409 Conflict`: read the list again.

## Remove personal data

Finds a person's records and removes their data for good, as [Data removal](personal-data.md) does in the web interface. Both endpoints need an **Admin** key and cover what the key's [sensitivity level](sensitivity.md) allows: use a key with **Secret** clearance to be sure of finding everything. They aren't available as [MCP](mcp.md) tools.

### Find a person's records

```http
POST /api/v1/privacy/search
```

```json
{ "terms": ["anna.berg@example.com", "Anna Berg"] }
```

One to five terms, each at least three characters. The search finds values that contain a term, in every entity type: current and earlier values, deleted records included.

```json
{
  "records": [
    {
      "id": 42,
      "entityType": { "id": 3, "slug": "customer", "name": "Customer", "state": "active" },
      "deleted": false,
      "label": "C-1001",
      "matchedTerms": 2,
      "matches": [
        { "field": "email", "fieldName": "Email", "source": "crm", "sourceName": "CRM", "value": "anna.berg@example.com", "current": true, "combined": false },
        { "field": "name", "fieldName": "Name", "source": "crm", "sourceName": "CRM", "value": "Anna Berg", "current": false, "combined": false }
      ],
      "moreMatches": 0,
      "fields": [
        { "slug": "email", "name": "Email", "personalData": true, "suggested": true },
        { "slug": "name", "name": "Name", "personalData": false, "suggested": true },
        { "slug": "city", "name": "City", "personalData": false, "suggested": false }
      ]
    }
  ],
  "more": false
}
```

- `current` is `false` for an earlier value. `combined` is `true` when the value belongs to a record that was combined into this one.
- `fields` lists the fields that hold a value now or in their history. `suggested` ones are marked as personal data, or matched.
- An entity type's `state` is `active`, `deactivated` or `deleted`. Records of deleted entity types can only be deleted, not have fields cleared.
- At most 200 records are returned, those matching most terms first. `more` is `true` if there are others.

The search reads all data and history, so it can take a while in a large workspace. A workspace runs one at a time: another gets `429` until it has finished.

### Remove the data

```http
POST /api/v1/privacy/remove
```

```json
{
  "reference": "GDPR-2026-17",
  "records": [
    { "id": 42, "action": "delete" },
    { "id": 57, "action": "clear_fields", "fields": ["name", "email"] }
  ]
}
```

- `delete` removes the record permanently, with its values from every source and its history, and clears references to it. Add `"block": true` to also [block it from coming back](personal-data.md#review-and-remove): imports and integrations then skip it, and its unique key is kept to recognise it by. The dry run says which fields that is (`keyFields`, each with `personalData`), and whether the record can be blocked at all (`canBlock`).
- `clear_fields` keeps the record and its fields, but removes the listed fields' values and history. [Fields that can't be empty](personal-data.md#fields-that-cant-be-empty) get a random value where possible (`"placeholder": true` in the answer).
- `reference` is optional and kept in the [privileged action log](audit.md#privileged-action-log), at most 100 characters. One that contains `@` is refused, as it must not name the person.
- At most 200 records per request.

> [!WARNING]
> This can't be undone. Send the request with `?dryRun=true` first: it answers with what would happen to each record, including `warnings`, and changes nothing.

```json
{
  "records": [
    { "id": 42, "action": "delete", "ok": true, "entityType": { "id": 3, "slug": "customer", "name": "Customer", "state": "active" }, "sources": [{ "slug": "crm", "name": "CRM", "kind": "source" }], "warnings": [], "blocked": false, "combinedRecords": 0, "clearedReferences": 2, "referencingRecords": 1, "inheritedCopies": 0 },
    { "id": 57, "action": "clear_fields", "ok": true, "entityType": { "id": 3, "slug": "customer", "name": "Customer", "state": "active" }, "fields": [{ "slug": "name", "name": "Name", "placeholder": true }, { "slug": "email", "name": "Email", "placeholder": false }], "sources": [{ "slug": "erp", "name": "ERP", "kind": "source" }], "warnings": [], "combinedRecords": 0, "removedValues": 2, "inheritedCopies": 3 }
  ],
  "sources": [{ "slug": "crm", "name": "CRM" }, { "slug": "erp", "name": "ERP" }]
}
```

`inheritedCopies` is the number of other records that had [inherited](enrichments.md#inherit-from-parent) the values, which are removed there too.

`sources` at the end lists the sources that held the data. Remove the person there too, or their next import brings the data back. Sources that only held records you blocked aren't listed.

Each record is handled on its own. If some fail, the answer is `207` and those have `"ok": false` and an `error`; the rest are done, and you can send the failed ones again. A malformed request, or one that names an unknown field, is refused with `422` before anything is removed.

## The data model

These endpoints describe the workspace's entity types, fields, sources and lookup values, and with an Admin key change them. They make the same changes as the **Schemas** and **Sources** pages, with the same rules, and every change is recorded in the [audit log](audit.md) in the key's name.

### List entity types and fields

```http
GET /api/v1/entities
GET /api/v1/entities?detail=full
GET /api/v1/entities/{entityType}
```

Returns the active entity types with their fields, within the key's [sensitivity clearance](sensitivity.md); an entity type with no visible fields is left out. `GET /api/v1/entities/{entityType}` returns one entity type, in full.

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

`slug` is the machine name you use in URLs and request bodies, as shown in the [data dictionary](data-dictionary.md).

With `detail=full`, each entity type and field is described completely, in the form the endpoints below accept:

| Part | Properties |
|---|---|
| Entity type | `sensitivity`, `auto_merge`, `retention_days`, `display_field` (the field that [names its records](entities-and-fields.md#what-records-are-called) where others refer to them; `null` is automatic), the number of `records`, and `duplicate_detection` (its status and minimum match). |
| Field | `sensitivity`, `personal_data` (whether it's marked as [personal data](personal-data.md)), `default_value`, `validation` (rules such as `maxLength` or `allowedValues`), `transformations`, `survivorship` (how the merged value is chosen), `retention_days` and `embeddings`. |
| Field, by type | `reference` (the entity type it refers to and the unique field a value names it by), `soft_reference` (text fields that suggest links), `lookup` (the lookup type, its number of values and where to list them), `unit` (the unit type, its units and the unit values are stored in) and `format` (for [custom field types](entities-and-fields.md)). |
| Field, per source | `source_keys`: required and unique settings that differ for one source. |
| Field, duplicates | `duplicates`: how the field is used to [find duplicates](stewardship.md#finding-duplicates). |

### Change the data model

These endpoints need an **Admin** key. Changes to entity types and fields update what the [OData feed](odata.md) and [AI query](ai-query.md) read, as changes in the web interface do.

| Request | What it does |
|---|---|
| `POST /api/v1/entities` | Creates an entity type: `{ "name": "Supplier" }`, optionally with `slug`, `description`, `sensitivity`, `auto_merge` and `retention_days`. Without a `slug`, one is made from the name. |
| `PATCH /api/v1/entities/{entityType}` | Changes an entity type. Only the properties you send change. `display_field` can be set here, once the entity type has fields. A new `slug` changes the entity type's URLs and its OData entity set: try it with `?dryRun=true` first and read the `warnings`. |
| `POST /api/v1/entities/{entityType}/fields` | Adds a field: at least `name` and `datatype`, plus any of the properties listed above. |
| `PATCH /api/v1/entities/{entityType}/fields/{field}` | Changes a field. Only the properties you send change. A new `slug` changes the field's key in records and its OData column; writes that use the old key are then refused. Try it with `?dryRun=true` first and read the `warnings`. The datatype can't be changed through the API: an admin [changes it in the web app](entities-and-fields.md#changing-a-fields-type), which also converts the values. |
| `DELETE /api/v1/entities/{entityType}/fields/{field}` | Removes a field, as **Remove** does in the web interface. Its values are kept but no longer shown, and its slug is free to use again. |
| `PUT /api/v1/entities/{entityType}/field-order` | Puts the fields in order: `{ "fields": ["name", "org_number", "country"] }`, every field once. |
| `GET` and `PUT /api/v1/entities/{entityType}/duplicates` | Reads and changes how [duplicates are found](stewardship.md#finding-duplicates): `{ "min_match": 0.8, "fields": { "name": { "match": "similar" }, "org_number": { "match": "same" } } }`. A field's setting can also have `rules_out` (with `same`: different values mean different records; [not for the unique key](stewardship.md#choosing-the-fields)), `combine` (with `same`: [combine records with the same value automatically](stewardship.md#combining-automatically)) and `by_meaning` (with `similar`: compare text by meaning). `min_match` is from 0.4 to 1. Add `"check": true` to check every record again at once. With `combine`, try it with `?dryRun=true` first: `combine_preview` in the answer says how many records would be combined now and how many are left for a person, or is `null` if the records haven't all been checked with those settings. |
| `POST /api/v1/sources` | Creates a [source](sources.md): `{ "name": "Warehouse system" }`, optionally with a `slug`. |
| `PUT /api/v1/source-order` | Puts the sources in priority order: `{ "sources": ["manual", "erp", "crm"] }`, every source except merged once. Existing golden records keep their values until an admin [re-merges them in the web app](sources.md#applying-a-new-order-to-existing-records). |

A field definition:

```json
{
  "name": "Organisation number",
  "datatype": "text",
  "is_unique": true,
  "transformations": ["trim", "remove_whitespace"],
  "validation": { "pattern": "^\\d{6}-?\\d{4}$", "customMessage": "Use the form 556677-8899." }
}
```

`datatype` is one of `text`, `number`, `percent`, `date`, `datetime`, `time`, `boolean`, `enum`, `reference`, `amount`, `json`, `unit:<unit type>` (for example `unit:mass`), a lookup type such as `country` or `currency` (see [Lookup values](#lookup-values)), or `custom:<name>`. [`GET /api/v1/datatypes`](#datatypes) lists them. A unique field is always required.

A successful change returns `{ "data": …, "warnings": [] }` with what was saved, as `GET` describes it (`201 Created` when something was created). `warnings` says what the change does for others, for example that renaming a field renames its column in the OData feed, so reports that use it must be updated. A dry run answers `200` with the same body plus `"dryRun": true`: try changes with [`?dryRun=true`](#checking-before-you-write-dry-runs) first to see the warnings.

A definition that can't be saved returns `422` with every problem at once, keyed by property:

```json
{
  "errors": {
    "validation": "Unknown validation rule(s) for a number field: maxLength. It can have: min, max, precision, customMessage.",
    "colour": "Unknown property."
  }
}
```

Unknown properties are refused rather than ignored. Read-only properties sent back unchanged from `GET` (such as `records` or `lookup`) are ignored. A key can't give anything a sensitivity above its own level, and settings your plan doesn't include (sensitivity labels, retention periods) can't be changed.

Nothing here deletes data: entity types are deactivated in the web interface, and removing a field keeps its values.

### List sources

```http
GET /api/v1/sources
```

Returns every source in priority order, each with `slug`, `name` and `priority`.

### Datatypes

```http
GET /api/v1/datatypes
```

Lists every `datatype` a field can have in this workspace, with how its values are written: the built-in types, the lookup types, the unit types (`unit:mass`, with their units and the unit values are stored in) and the custom types (`custom:<name>`, with the format they check).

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

Fields such as country, currency or language take a code from a list that Grein maintains. `GET /api/v1/lookups` lists the lookup types, and `GET /api/v1/lookups/{lookupType}` a type's values with their codes, names and properties. With `q`, it finds the value a name or alternative code stands for, as a write would translate it: `?q=Sweden` and `?q=SWE` both find `SE`.

### A description for AI tools

```http
GET /api/v1/context.md
```

Returns a short Markdown description of the workspace, written for AI assistants and agents: what Grein does, what the key may do, the sources in priority order, and every entity type with its fields, types, unique key and rules. It's much shorter than the OpenAPI description, so it fits easily in an AI tool's context. It only includes what the key may see.

## OpenAPI descriptions

The API is described in [OpenAPI 3.0](https://spec.openapis.org/oas/v3.0.3) format, which code generators (OpenAPI Generator, NSwag), API tools (Postman) and AI coding assistants can read. There are two descriptions:

| Address | Key | What it describes |
|---|---|---|
| `/api/openapi.json` | Not needed | The API in general. Records are free-form objects, since their fields depend on the workspace. This is what `/api/docs` shows. |
| `/api/v1/openapi.json` | Required | Your workspace's API. Every entity type has its own endpoints (`/api/v1/company`, `/api/v1/company/{recordId}`, …) and typed schemas of its fields. |

Use the workspace description when you generate code or ask an AI tool to build an integration. In it:

- Each entity type has a record schema (for example `CompanyRecord`) with one property per field, typed after the field: amounts and units as objects, JSON fields as an object or array, enum fields with their allowed values, dates, numbers and booleans as such. Lookup fields such as country refer to a list of the valid codes (for example `CountryCode`).
- The request schemas for creating, updating and upserting (`CompanyCreate`, `CompanyUpdate`, `CompanyUpsert`) mark the fields that must be present: the required fields when creating, the unique fields when upserting. These are the fields' default settings: a [source with its own key](#sources-without-the-shared-key) needs that key instead. Entity types without a unique field have no upsert endpoint.
- The list and export endpoints have one filter parameter per field.
- `source` lists your workspace's sources; for writes, only the ones the API can write to.
- Field descriptions explain how values are written, for example which field a reference field looks records up by, and which unit a unit field's values are converted to.

The workspace description only includes the entity types and fields within the key's [sensitivity clearance](sensitivity.md), and only the endpoints its [role](api-keys.md#api-key-roles) may call: a Viewer key's description has no endpoints that write. It reflects the data model when you fetch it, so fetch it again after adding or changing entity types, fields or sources.

```bash
curl -s "https://app.grein.se/api/v1/openapi.json" \
  -H "Authorization: Bearer $GREIN_API_KEY" -o grein-openapi.json
```

See [AI tools](ai-integrations.md) for using it with an AI coding assistant.

## Error responses

| Status | Meaning |
|---|---|
| `400` | Bad request: a body that isn't valid JSON, an unknown filter field or condition, a malformed filter value, an invalid `since`, an unknown `source` when reading, an upsert's unique field value that doesn't fit the field, an invalid stewardship answer, no file in an upload, or `dryRun` on a request that can't be checked without carrying it out. |
| `401` | Unauthorised: missing, invalid or disabled API key. |
| `403` | Forbidden: the workspace doesn't have API access, the key's role doesn't allow the request (a Viewer key writing, any key writing on a plan with read-only API access, or a key without the Admin role changing the data model), the key's sensitivity clearance covers none of the entity type's fields, the entity type is deactivated (read-only), or a plan limit (storage, records, entity types or sources) has been reached. |
| `404` | Not found: the entity type, field or record doesn't exist, or a stewardship question has already been answered. |
| `409` | Conflict: an upsert matched several records, or the record has dependents that prevent deletion. |
| `413` | Too large: a JSON body can be up to 2 MB. Send fewer records per request, or [upload a file](#upload-a-file). |
| `415` | Unsupported media type: write requests must have a body with `Content-Type: application/json` (uploads: `multipart/form-data`; a merge needs none), and the body can't be compressed. |
| `422` | Unprocessable: field validation errors, a missing, unknown or reserved `source` when writing, an upsert without every unique field, a file that can't be imported, a stored value above the key's clearance that breaks a rule, or a data model change that can't be saved. |
| `429` | Too many requests: see [Rate limiting](#rate-limiting). |
| `503` | Service unavailable: the workspace is under maintenance. See [Maintenance](#maintenance). |

Errors have this format:

```json
{ "error": "Entity type \"foo\" not found." }
```

Validation errors are a map of field names to messages:

```json
{
  "errors": {
    "email": "Email must be a valid email address",
    "name": "Name is required"
  }
}
```

## Rate limiting

Your plan can limit the API to a number of requests per minute, shared by all API keys and connected apps of the workspace. When there is a limit, every response carries the standard rate-limit headers ([IETF draft-7](https://datatracker.ietf.org/doc/draft-ietf-httpapi-ratelimit-headers/07/)):

| Header | Example | Description |
|---|---|---|
| `RateLimit-Policy` | `100;w=60` | The limit and the length of the window in seconds. |
| `RateLimit` | `limit=100, remaining=42, reset=17` | The limit, the requests remaining in the current window, and the seconds until the window resets. |

Over the limit, the API returns `429 Too Many Requests` with a `Retry-After` header (in seconds) and this body:

```json
{ "error": "API rate limit exceeded. Please retry after the window resets." }
```

Use `remaining` and `reset` to back off in your integration. Without a limit, requests aren't throttled and the headers are left out.

The [OData feed](odata.md) has no rate limit, so a Power BI refresh can't fail halfway because it fetches many pages. Instead, each workspace runs at most two OData queries at a time; further requests wait their turn.

## Maintenance

The platform administrator can put a workspace under maintenance for a short time, for example to restore its data. Meanwhile, every request with one of its API keys returns `503 Service Unavailable` with a `Retry-After` header (in seconds). The message may end with a note from the administrator, such as when the workspace is expected back:

```json
{ "error": "This workspace is undergoing maintenance. Please try again later. Back by 14:00 CET." }
```

Nothing is written during maintenance, so an integration can safely retry the same request. Treat `503` like `429`: wait at least `Retry-After` seconds before trying again.

---

[← Back to overview](../README.md)
