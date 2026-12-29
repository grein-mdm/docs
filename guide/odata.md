# OData feed

The OData feed puts your golden records straight into Power BI, Microsoft Fabric, Excel or any other tool that reads OData v4, with no exports and no code. Every entity type is a table with one row per record and one column per field, ready to use as a dimension table.

The feed is at `https://app.grein.se/odata/v1`. It's read-only, available to every workspace with API access, and uses the same [API keys](api-keys.md) as the [REST API](api.md).

## Connecting from Power BI

1. In Power BI Desktop, choose **Get data → OData feed**.
2. Enter `https://app.grein.se/odata/v1` and click **OK**.
3. In the credentials dialog, choose **Basic**. Enter anything as the user name, for example `api`, and paste your API key as the password.
4. Select the tables you want and click **Load** or **Transform Data**.

Scheduled refresh in the Power BI service works the same way: set the data source's credentials to **Basic**, with the API key as the password.

For large tables, set up [incremental refresh](#power-bi-incremental-refresh) so that a refresh only reloads what has changed.

## Connecting from Microsoft Fabric

In a Dataflow Gen2, choose **Get data → OData** and connect as in Power BI. In a data pipeline, create an **OData** connection with **Basic** authentication and the API key as the password.

Excel connects the same way, from **Data → Get Data → From Other Sources → From OData Feed**: see [Analysing Grein data in Excel](../tutorials/analysing-in-excel.md).

## What the feed contains

- **Golden records only.** Each table holds the merged version of every record, as described in [Merging](merging.md). Values from individual sources aren't included; read those with the [REST API](api.md).
- **Only what your key may see.** Entity types and fields above the API key's [sensitivity level](sensitivity.md) are left out entirely, from the data and from the table definitions.
- **Only active fields.** Fields removed from an entity type aren't included.

### Columns

Tables are named after the entity type's machine name.

| Column | Type | Description |
|---|---|---|
| `_record_id` | Whole number | The record's ID, and the table's key. |
| `_created_at` | Date/time (UTC) | When the record was created. |
| `_updated_at` | Date/time (UTC) | When the record last changed. See [Loading only changed records](#loading-only-changed-records). |
| `_version` | Whole number (64-bit) | A number that increases every time the record changes. Compare it with the value you stored last time to tell whether a record has changed. |
| *one per field* | See below | Named after the field's machine name. |

| Field type | Column type |
|---|---|
| Text, enum, lookup and custom types | Text |
| Number, amount, unit | Decimal number |
| Percent | Decimal number, as a fraction (25% is 0.25) |
| Date | Date/time with time zone (UTC). Date-only values appear as midnight. |
| Datetime | Date/time with time zone. The field has no time zone, but OData requires one, so its times are marked as UTC: 14:30 appears as `14:30:00Z`. Don't convert it to local time in your report. |
| Time | Time of day |
| Boolean | True/false |
| Reference | Whole number: the `_record_id` of the referenced record |

Amount and unit fields get an extra text column for the currency or unit: an amount field `price` becomes `price` and `price_currency`, and a unit field `weight` becomes `weight` and `weight_unit`. If the entity type already has a field with that name, the extra column gets a double underscore instead, for example `price__currency`.

Reference fields are plain ID columns. To link two tables in Power BI, create a relationship from the reference column to the other table's `_record_id`.

<a id="changes"></a>

## Loading only changed records

`_updated_at` and `_version` change whenever anything in a record's row changes: edits, imports and API writes, and also changes Grein makes on its own:

- Merged values being recalculated after a source changes.
- A [retention policy](entities-and-fields.md#retention-policies) removing expired values.
- A reference being cleared because the record it pointed to was deleted.

### Power BI incremental refresh

Partition the table on `_created_at` (set up the `RangeStart`/`RangeEnd` filter on that column) and turn on **Detect data changes** with `_updated_at`. Don't partition on `_updated_at`: a record that changes would then end up in two partitions. Power BI only checks partitions inside the refresh period, so changes to records created before it are picked up at the next full refresh. [Power BI with incremental refresh](../tutorials/power-bi-incremental-refresh.md) walks through the setup.

### Fabric pipelines and scripts

Store the highest `_updated_at` you have loaded, and next time request only the records changed since then, for example with `$filter=_updated_at ge 2026-11-01T08:00:00Z`. Then insert or update the rows by `_record_id` in your destination.

Start each load a few minutes before the stored value, for example 5 minutes, and let the update by `_record_id` absorb the overlap. A change that was still being saved during your previous load can carry a slightly earlier timestamp than records you already received; the overlap makes sure you don't miss it.

### When you need a full reload

- **Deleted records** aren't in the feed, so incremental loads don't see deletions. Reload the table in full now and then, for example nightly or weekly, to remove them, or remove those that the REST API [lists as deleted](api.md#list-deleted-records).
- **Schema changes.** When a field is added or removed, or a sensitivity change hides or reveals one, the table's columns change. Reload the table in full.

## Other tools and scripts

Any HTTP client can read the feed. Send the API key as the Basic authentication password, or as a Bearer token:

```http
Authorization: Bearer mdm_your_api_key_here
```

| Address | Returns |
|---|---|
| `/odata/v1` | The list of tables. |
| `/odata/v1/$metadata` | The table definitions (XML). |
| `/odata/v1/{entityType}` | The records of one entity type. |
| `/odata/v1/{entityType}({id})` | One record. |
| `/odata/v1/{entityType}/$count` | The number of records, as plain text. Takes `$filter`. |

Responses are JSON (`$format=json` is accepted; other formats aren't). Only `GET` requests are allowed.

### Query options

| Option | Example |
|---|---|
| `$select` | `$select=sku,price,price_currency` |
| `$filter` | `$filter=country eq 'SE' and price gt 100` |
| `$orderby` | `$orderby=product_name desc` (several columns, comma-separated) |
| `$top`, `$skip` | `$top=100&$skip=200` |
| `$count` | `$count=true` adds the number of matching records (`@odata.count`). |

`$filter` supports `eq`, `ne`, `gt`, `ge`, `lt`, `le`, `and`, `or`, `not`, parentheses and `null`. Each comparison compares a column with a literal value. Text values go in single quotes (write `''` for a quote inside a value), dates as `2026-01-31T00:00:00Z` or `2026-01-31`, and times of day as `14:30:00`. For a datetime field, write the time as it's stored, followed by `Z`: another offset, such as `+02:00`, returns `400`. A true/false column works on its own as a condition: `$filter=is_active` or `$filter=not is_active`.

These return `501 Not Implemented` rather than unfiltered data:

- Functions such as `contains()` or `startswith()`.
- Comparing two columns with each other.
- The query options `$expand`, `$search`, `$apply`, `$compute`, `$levels` and `$deltatoken`.

> [!TIP]
> Power BI sends some Power Query filters to the server. If a refresh fails with "not supported", a step uses something the feed can't filter on, such as **Text contains**. Put that step after one that Power BI doesn't send to the server, such as `Table.Buffer`, or filter in the report instead.

### Paging

Results come in pages of up to 5,000 records, ordered by `_record_id` unless you use `$orderby`. When there are more, the response has an `@odata.nextLink` address for the next page; Power BI and Fabric follow it automatically. To get smaller pages, send the header `Prefer: odata.maxpagesize=1000`.

### Concurrency

The feed has no [rate limit](api.md#rate-limiting), so a refresh that fetches many pages can't fail halfway. Instead, each workspace runs at most two OData queries at a time, and further requests wait their turn rather than fail.

### Errors

Errors are JSON in the OData format:

```json
{ "error": { "code": "NotImplemented", "message": "The function \"contains\" is not supported in $filter." } }
```

| Status | Meaning |
|---|---|
| `400` | Invalid query: an unknown column, a malformed `$filter`, a literal of the wrong type, an unknown query option or one given twice, or `$count` on a single record. |
| `401` | Missing, invalid or disabled API key. |
| `403` | The workspace doesn't have API access. |
| `404` | The table or record doesn't exist, or isn't visible to the key. |
| `405` | The request wasn't a `GET`: the feed is read-only. |
| `406` | A response format other than JSON was requested. |
| `501` | The query uses something the feed doesn't support (see [Query options](#query-options)). |
| `503` | The workspace is under maintenance (code `ServiceUnavailable`). Try again after the number of seconds in the `Retry-After` header. A scheduled refresh that runs during maintenance fails, and succeeds again on its next run. |

---

[← Back to overview](../README.md)
