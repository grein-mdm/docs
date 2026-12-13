# Importing Data

The import feature lets you paste delimited data (CSV, TSV or similar) into the browser, or load it from a file, and map it to your entity type's fields. This is the fastest way to load a batch of records without using the [API](api.md).

## Starting an import

Click **Import data** in the sidebar. You need editor or admin access.

Choose an **Entity type** and a **Destination**. The entity type dropdown only shows active entity types that you have [sensitivity clearance](sensitivity.md) to access. The destination determines which [source](sources.md) the imported values are attributed to; you can choose any source except Merged results.

Admins can also choose **+ New entity type…** to create the entity type from the data as part of the import. See [Importing into a new entity type](#importing-into-a-new-entity-type).

> **Screenshot:** The import page with the Entity type and Destination dropdowns and the paste area.
> <!-- screenshot: images/importing-data-start.png -->

## Pasting data or loading a file

Paste your data into the text area, drag and drop a file onto it, or pick one under **Or choose a file**. Text files (`.csv`, `.tsv`, `.txt`) and Apache Parquet files (`.parquet`) of up to 50 MB are supported.

The first row must be a header row with column names. Values may be enclosed in double quotes, so that they can contain the delimiter or line breaks. The importer automatically detects the delimiter, trying the following in order:

1. Tab
2. Pipe (`|`)
3. Semicolon (`;`)
4. Comma (`,`)
5. Space

The detected delimiter is shown below the text area. Data with only one column is also accepted.

> [!TIP]
> Copying a range of cells from Excel or Google Sheets and pasting it into the text area works well — spreadsheets use the tab-delimited format when copying to the clipboard.

### Parquet files

A Parquet file is read on the server rather than shown in the text area. The page shows the file name and the number of rows, and the file's column names are used as the headers. Columns with nested values (lists, structs or maps) are left out. A Parquet file can have at most 100,000 rows; for a larger file, split it or use the [REST API](api.md) in several uploads. Typing or pasting into the text area afterwards replaces the loaded file.

## Mapping columns

Once data is pasted and an entity type is selected, a **Column mapping** table appears. Each row shows a column header from your data and a dropdown to select the field it maps to. Unique fields are marked with ★.

The importer auto-matches columns by comparing the header text (ignoring case) with the fields' display names and API names. Review the mappings and correct any that were not matched automatically. Leave a column set to **— skip —** to exclude it from the import. Each field can only be mapped to one column.

Some field types have extra options:

- **Amount fields** expect a currency code and a number, for example `GBP 123.45` or `123.45 GBP`.
- **Quantity fields** show a second dropdown where you choose the unit for the column. Values that are just a number are read in that unit; values that include a unit, like `100 km`, keep their own.

Reference fields are not available for mapping, and only fields you have [sensitivity clearance](sensitivity.md) to see are listed.

> **Screenshot:** The column mapping table with auto-matched fields, a skipped column and a unit dropdown for a quantity field, followed by the preview summary.
> <!-- screenshot: images/importing-data-mapping-preview.png -->

## Importing into a new entity type

If you are an admin, you can design the entity type and load its data in one step, which is a quick way to get started or to try Grein out with your own data. Choose **+ New entity type…** in the **Entity type** dropdown and type a **Name of the new entity type**. If you loaded a file, its name is suggested.

The column mapping table then lets you name a field for each column instead of choosing an existing one:

- **Field name** — the field's display name, filled in from the column header. Clear it to skip the column. The field's API name is derived from it, as when [adding a field](entities-and-fields.md#adding-a-field); names that are reserved or already taken get a number appended (`id` becomes `id_2`).
- **Unique** — tick it for the column that identifies a record, such as a customer number. Unique fields are also required. Without one, every later import adds new records instead of updating the existing ones (see [Upsert behaviour](#upsert-behaviour)).

Each field's [type](entities-and-fields.md#field-types) is chosen from the column's values:

| Values in the column | Field type |
|---|---|
| Only `true` and `false` (any case) | `boolean` |
| Only numbers, such as `42`, `-3.5` or `1e3` | `number` |
| Only dates written as `YYYY-MM-DD` | `date` |
| Anything else | `text` |

Empty cells are ignored when choosing. Numbers with a leading zero or a leading `+` (postcodes, phone numbers, zero-padded codes) are kept as `text`, so that nothing is lost. The chosen types are shown next to the column names in the preview's sample rows.

Nothing is created until you click **Confirm import**. Then the entity type is created with the same defaults as on the New Entity Type form (auto-merge on, sensitivity "Internal", 50% minimum match), with the fields you named, and the rows are imported into it. Your plan's limit on the number of entity types applies. Afterwards you can change the entity type and its fields like any other, for example to make a column a [lookup type](entities-and-fields.md#lookup-types) or add validation rules, on its [schema page](entities-and-fields.md#the-schema-page).

## Previewing

Click **Preview** to validate the data without writing anything. Each row is processed the same way an import would process it: [transformations](validation-and-lookups.md#transformations) are applied, and the values are checked against the field's [validation rules](validation-and-lookups.md#validation-rules), using the required and unique settings for the destination source. The preview shows:

- **Rows** — how many data rows were parsed.
- **Valid** — how many rows passed validation.
- **Errors** — rows that failed validation, with row numbers and error messages (the first 20 are listed).
- **Possible duplicates** — shown when rows share an identifier, such as a VAT number or a phone number, with another row in the file or with an existing record, but have a different unique key. Such rows become separate records, even though they may be the same thing: a second system's export with its own ids, for example. The note says how many rows share a value, per field, and what happens next: if [finding duplicates](stewardship.md#finding-duplicates) is set up for the entity type, they are suggested on the Compare page after the import; if not, the note says so, and admins get a link to set it up. Rows with the same unique key are one record, so they don't count. The fields checked are the ones set up as **Same value** for finding duplicates; until any are, the fields whose values look like identifiers.
- **Sample rows** — up to 5 valid rows in a table, for visual confirmation.

If you change the mappings, click **Preview** again.

Rows whose only errors are in fields with [Defer Errors](validation-and-lookups.md#deferred-errors) enabled count as valid. They are imported with the error flagged, so that it can be fixed later in [data stewardship](stewardship.md#correcting-values).

## Committing the import

Click **Confirm import** to write the data. If some rows have errors, the button reads **Import *n* valid rows (skip *m* errors)**: the valid rows are imported and the rows with errors are skipped.

To import all or nothing, tick **Load rows transactionally** before you confirm. If any row has an error, nothing is imported, and the button reads **Fix *m* errors to import transactionally** until the data is corrected and previewed again.

- Rows that match an existing record (by unique key) **update** that record.
- Rows with no match **create** new records.

After the import, you are taken to the entity type's data grid, showing the destination source, with a summary of how many records were created, updated, unchanged and skipped.

An import is refused if it could exceed your plan's record limit or storage limit. The pasted data is kept for 30 minutes after the first preview; if you wait longer than that, preview it again before importing.

## Upsert behaviour

The import uses the entity type's **unique fields** to decide whether a row is a new record or an update to an existing one. A row updates an existing record when the row's unique field values all match the record's unique field values. Otherwise, a new record is created. Rows without any unique field values always create new records.

If [Source Key Overrides](entities-and-fields.md#source-key-overrides) are configured for the destination source, its unique and required settings are used instead of the defaults.

When a row updates a record:

- Only the destination source's values are changed; values from other sources are left alone.
- Empty cells and unmapped columns leave the existing value unchanged — an import does not clear values.
- If nothing actually changed, the record is not touched.

The imported values are then merged into the golden record — automatically if [auto-merge](merging.md#triggering-a-merge) is enabled for the entity type, otherwise the next time a merge is run. New and changed records are also checked for [possible duplicates and other data issues](stewardship.md) in the background.

---

[← Back to overview](../README.md)
