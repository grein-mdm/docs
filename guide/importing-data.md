# Importing data

Paste rows from Excel, or drop a CSV or Parquet file, map its columns to fields, check the preview, and import. Rows update existing records by their unique key and create the rest, and every value is attributed to the [source](sources.md) you choose. It's the quickest way to load a batch of records, or to try Grein with your own data. For loads that run on a schedule, use the [REST API](api.md).

## Starting an import

Click **Import data** in the sidebar (editors and admins). Choose:

- **Entity type**: the active entity types you have [sensitivity clearance](sensitivity.md) for. Admins can also choose **+ New entity type…** to create one from the data; see [Importing into a new entity type](#importing-into-a-new-entity-type).
- **Destination**: the source the values are attributed to, normally the system the data comes from. Any source except Merged results.

![The Import page with Company and CRM chosen, a CSV file pasted into the text area, and the detected delimiter below it.](../images/importing-data-start.png)

## Pasting data or loading a file

Paste your data into the text area, drag a file onto it, or pick one under **Or choose a file**. Text files (`.csv`, `.tsv`, `.txt`) and Apache Parquet files (`.parquet`) of up to 50 MB are accepted.

The first row must be a header row. Values may be enclosed in double quotes, so that they can contain the delimiter or line breaks. Grein detects the delimiter, trying tab, pipe (`|`), semicolon (`;`), comma (`,`) and space, in that order, and shows the one it found below the text area. Data with a single column works too.

> [!TIP]
> Copy a range of cells in Excel or Google Sheets and paste it straight in: spreadsheets copy to the clipboard as tab-delimited text, header row included if you selected it.

### Parquet files

A Parquet file is read on the server instead of being shown in the text area. The page shows the file name and the number of rows, and the file's column names are used as headers. Columns with nested values (lists, structs or maps) are left out. Timestamps keep their time of day, so map them to a `datetime` field: a `date` field only takes those at midnight. A Parquet file can have at most 100,000 rows; split a larger one, or upload it through the [REST API](api.md) in parts. Typing or pasting into the text area afterwards replaces the loaded file.

## Mapping columns

Once there's data and an entity type, the **Column mapping** table appears, with a row per column and a dropdown to choose the field it maps to. Columns whose header matches a field's display name or API name (ignoring case) are mapped for you; map the rest by hand. Leave a column on **— skip —** to leave it out. Each field can be mapped to one column, and unique fields are marked ★.

Some field types need a word of explanation:

- **Amount fields** expect a currency code and a number, such as `GBP 123.45` or `123.45 GBP`.
- **Quantity fields** get a second dropdown for the column's unit. Plain numbers are read in that unit; values with their own unit, such as `100 km`, keep it.
- **Reference fields** expect the value of the lookup field, shown in the list as in **Parent company (by Customer no)**. For a field that refers to its own entity type, the parent can be [in the same file](hierarchies.md#loading-a-hierarchy).

Only fields you have clearance for are listed. Reference fields whose lookup field you can't see are left out too.

![The column mapping for companies-crm.csv: each column mapped to a Company field, with the unique Org number marked with a star.](../images/importing-data-mapping.png)

## Importing into a new entity type

Admins can design the entity type and load its data in one step: a quick way to get started. Choose **+ New entity type…** under **Entity type** and type the **Name of the new entity type** (a loaded file's name is suggested).

The mapping table then asks for a field per column instead of an existing one:

- **Field name**: the field's display name, filled in from the column header. Clear it to skip the column. The API name is derived from it, as when [adding a field](entities-and-fields.md#adding-a-field); names that are reserved or already taken get a number appended (`id` becomes `id_2`).
- **Unique**: tick it for the column that identifies a record, such as a customer number. Unique fields are also required. Without one, every later import adds new records instead of updating the existing ones (see [Upsert behaviour](#upsert-behaviour)).

Grein chooses each field's [type](entities-and-fields.md#field-types) from the column's values, ignoring empty cells:

| Values in the column | Field type |
|---|---|
| Only `true` and `false` (any case) | `boolean` |
| Only numbers, such as `42`, `-3.5` or `1e3` | `number` |
| Only dates written as `YYYY-MM-DD` | `date` |
| Only dates and times, such as `2026-03-31 14:30` | `datetime` |
| Only times of day, such as `14:30` or `08:00:15` | `time` |
| Anything else | `text` |

Numbers with a leading zero or a leading `+` (postcodes, phone numbers, zero-padded codes) stay `text`, so nothing is lost. So do times with a time zone, which [datetime and time fields](entities-and-fields.md#dates-and-times) don't have. The preview's sample rows show the chosen type next to each column name.

Nothing is created until you confirm the import. Then the entity type is created with the same defaults as the new entity type form (auto-merge on, sensitivity Internal, or Public if that is your own access level, and a 50% minimum match), with the fields you named, and the rows are imported into it. Your plan's limit on entity types applies. Afterwards, you change the entity type and its fields like any other on its [schema page](entities-and-fields.md#the-schema-page), for example to make a column a [lookup type](entities-and-fields.md#lookup-types) or add validation rules.

## Previewing

Click **Preview** to check the data without writing anything. Each row goes through exactly what an import does: [transformations](validation-and-lookups.md#transformations) are applied, and values are checked against the fields' [validation rules](validation-and-lookups.md#validation-rules), with the destination source's required and unique settings. References are looked up as well. The preview shows:

- How many rows were read, how many are valid, and how many have errors.
- The rows with errors, with row numbers and messages (the first 20).
- **Possible duplicates**, when rows look like the same thing as another row or an existing record (below).
- Up to 5 valid rows as a sample, as they will be imported.

Rows whose only errors are in fields with [Defer Errors](validation-and-lookups.md#deferred-errors) on count as valid. They're imported with the error flagged, for someone to fix later in [data stewardship](stewardship.md#correcting-values).

If you change the mappings, click **Preview** again.

**Possible duplicates** appears when rows share an identifier, such as a VAT number or a phone number, with another row in the file or with an existing record, but have a different unique key. Those rows become separate records, even though they may be the same thing; a second system's export with its own customer numbers is the typical case. The note says, per field, how many rows share a value, and what happens next: if [finding duplicates](stewardship.md#finding-duplicates) is set up for the entity type, Grein suggests them on the Compare page after the import; if not, the note says so, and admins get a link to set it up. Rows with the same unique key are one record, so they don't count. Grein checks the fields set up as **Same value** for finding duplicates or, until there are any, the fields whose values look like identifiers.

![The import preview for companies-messy.csv: 3 rows, 2 valid, 1 error with its message, the sample rows, and the import button.](../images/importing-data-preview.png)

## Confirming the import

Click **Confirm import** to write the data. If some rows have errors, the button reads **Import *n* valid rows (skip *m* errors)**: the valid rows are imported and the others skipped.

To import all or nothing, tick **Load rows transactionally** first. If any row has an error, nothing is imported, and the button reads **Fix *m* errors to import transactionally** until the data is corrected and previewed again.

Afterwards, you're taken to the entity type's data grid, showing the destination source, with a message saying how many records were created, updated, unchanged and skipped. Rows for records that an admin deleted and [blocked from coming back](viewing-and-editing.md#blocking-deleted-records) are counted as blocked, and nothing is written for them.

An import is refused if it could exceed your plan's record or storage limit. The data is kept for 30 minutes after the first preview; if you wait longer, preview it again before you import.

## Upsert behaviour

The entity type's unique fields decide whether a row is a new record or an update. A row updates an existing record when all its unique field values match that record's; otherwise it creates a new record. Rows without any unique field values always create new records. If the destination source has [Source Key Overrides](entities-and-fields.md#source-key-overrides), its own unique and required settings are used instead.

When a row updates a record:

- Only the destination source's values change; other sources' values are left alone.
- Empty cells and unmapped columns leave the existing value as it is: an import never clears values.
- If nothing actually changed, the record isn't touched.

So importing the ERP's export of Nordlys Analytics with destination ERP adds or updates the ERP's values on the record with org number 556100-0001, and leaves the CRM's values on it unchanged.

The imported values are then merged into the golden records: shortly afterwards if [auto-merge](merging.md#triggering-a-merge) is on for the entity type, otherwise at the next merge. New and changed records are also checked for [possible duplicates and other data issues](stewardship.md) in the background.

---

[← Back to overview](../README.md)
