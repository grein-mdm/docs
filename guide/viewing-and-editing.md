# Viewing and editing data

The data grid is where you work with an entity type's records. You browse, search and filter them, edit values as you would in a spreadsheet, see how each golden record was built from its sources, and change or delete thousands of records in one go. Every change is kept in the record's history.

## Opening the data grid

Click an entity type's name under **Data** in the sidebar. Admins can also click **View Records** on the entity type's [schema page](entities-and-fields.md#the-schema-page).

Records are rows and fields are columns, in the order set on the schema page. Unique key values are in bold, and required fields have an asterisk (\*) in their header. A green bar at the left of a record's ID means the record is merged; an amber bar means it has changes that haven't been merged yet. Records are sorted by their unique key values, unless you [sort by a column](#sorting).

The grid loads 100 records at a time; scroll to the end to load the next 100. The number of matching records is shown above the grid.

![The Customer grid in Merged results, filtered on country SE, with the search box, source menu, toolbar buttons and record count.](../images/viewing-and-editing-grid.png)

## Switching sources

The source dropdown in the header chooses which [source](sources.md)'s values the grid shows:

- **Merged results**, where the grid opens: the golden records, as the API, the OData feed and exports serve them. Editors and admins can [correct them here](#editing-in-merged-results); what they change is saved to Manual entry.
- **Manual entry**: the values entered in the web UI. This is where you create and delete records in the grid.
- Every other source shows what its imports and integrations wrote.

The grid lists only the records that have at least one value in the selected source. After you add, change or delete a record, the change shows in Manual entry at once; Merged results shows it once the record has been merged again.

If Merged results is empty while the sources have records, the page says why: the entity type isn't [merged automatically](merging.md#automatically) and needs a click on **Merge**, merging is still under way, or the records are [incomplete](stewardship.md#what-makes-a-record-incomplete), with a link to them.

## Comparing a record's sources

Click a record's ID (the `#` column, with **▸** in front of it) to see how its golden record came about. Read-only rows appear under the record, lined up with the grid's columns: one for each source that has values for it, highest priority first (the source you're viewing is in bold), then a **Merged** row with the golden record's values. In Merged results there is no Merged row, since the record's own row already shows those values. Click the ID again to collapse them.

- **Green background**: the value [merging](merging.md) chose, following the field's [survivorship rule](merging.md#survivorship-rules).
- **Red, struck through**: a value with a [deferred validation error](validation-and-lookups.md#deferred-validation-errors). Merging ignores it until it's fixed.
- In the **Merged** row, hover over a value to see which source it came from. Values made by the **Average** rule are in italics, since no single source supplied them; hover over one to see how many sources it was averaged from.
- For fields merged by the **Most Recent** rule, hover over a source's value to see when it was last updated.

For example, if the CRM says "Nordlys Analytics AB", the ERP says "NORDLYS ANALYTICS AB" and the CRM comes first for Company name, the CRM's value is green and is the one in the golden record.

**Merge pending** below the rows means the record has changes that haven't been merged yet, so the merged values may not be the latest. Click **Version history** for the record's [history](#record-history). Only fields you have [sensitivity clearance](sensitivity.md) for are shown.

![A customer expanded in Merged results: a row for each source below the golden record, with the winning value of each field highlighted.](../images/viewing-and-editing-expanded-record.png)

## Finding records

### Searching

Type in the search box and press Enter. The grid shows the records that contain the text in any field you can see, in any source, not only the one you're viewing. Click **×** next to the box to clear the search.

### Sorting

Click a column header to sort by that column, ascending; click it again for descending. An arrow next to the name shows the column and direction. The grid sorts by one column at a time. Records with the same value are listed in ID order, and records without a value come last in either direction. You can sort by the `#` column too.

The sort uses the selected source's values. It stays when you search, filter, switch sources or reload the page, and [exports](#exporting-data) follow it. It isn't saved: the next time you open the grid, it's sorted by unique key values again.

Amount and quantity fields can't be sorted, since each value has two parts (a currency or unit, and a number). Nor can reference fields or custom list types, whose stored values aren't what the grid shows. Their headers can't be clicked.

### Advanced filters

Click the filter icon in the search box to open the filter panel. Click **Add filter**, then pick a field, an operator and a value. The operators are `=`, `≠`, `>`, `<`, `≥`, `≤`, **contains**, **starts with**, **is empty** and **is not empty**. **contains** and **starts with** match the text exactly as typed: `%` and `_` are not wildcards, as they would be in SQL `LIKE`.

On a datetime field, a date alone means midnight. To find everything on 31 March 2026, use two conditions: `≥` `2026-03-31` and `<` `2026-04-01`.

A record must match every condition, so "Country `=` SE" and "Employees `≥` 50" together give Swedish companies with at least 50 employees. For `=` and `≠` on a reference field, search for the record by name. Click **Apply**, or press Enter in a value. Filters use the selected source's values. While filters are applied, the filter icon shows how many; **Clear all** removes them. Press Esc or click outside the panel to close it without applying your changes.

## Inline editing

With editor or admin access, in Manual entry or [Merged results](#editing-in-merged-results), click a cell to edit it. The grid handles like a spreadsheet:

- Move between cells with the arrow keys.
- Start editing with Enter, F2 or by typing.
- Finish with Enter or Tab (or click elsewhere), or press Esc to cancel.
- Clear a selected cell with Delete or Backspace (in Manual entry).

Changes are saved a moment after you finish editing. If a value fails validation, the cell turns red (hover over it for the message) and the row isn't saved until you fix it.

Each field type has its own editor: text and number inputs, dates typed as `YYYY-MM-DD`, times as `HH:MM` or `HH:MM:SS` (after the date in a datetime field), checkboxes for booleans, dropdowns for enum fields and custom list types, a search box for reference fields (type part of the record's [name](entities-and-fields.md#what-records-are-called) or its lookup value, and pick it from the list), text inputs with suggestions for lookup types (such as countries and currencies), amount fields (currency and value) and quantity fields (value and unit).

Edits are saved to Manual entry. Whether they change the golden record depends on the field's [survivorship rule](merging.md#survivorship-rules) and where Manual entry sits in the [source priority](sources.md#source-priority). Fields you don't have clearance for aren't shown, and their values are left unchanged.

A field that refers to its own entity type, such as Parent company, has a tree icon next to its value. Click it to [browse the hierarchy](hierarchies.md#browsing-the-hierarchy).

### Editing in Merged results

To correct a golden record, edit it where you see it, in Merged results. Only the values you change are saved, to Manual entry; the record's other values keep coming from their sources, so later imports still show up.

- A changed cell is light green until it's saved.
- Until the record has been merged again, reloading the page shows the previous merged value.
- If your value won't become the merged value, because another source comes first for the field or the field's rule combines several sources' values, the cell turns yellow and a message above the grid says what the merged value will be.
- Unique key fields can't be edited here.
- Values can't be emptied here. To remove a value you entered, use [bulk editing](#editing-fields-in-bulk) and choose **Clear the Manual entry value**. A value that comes only from another source can't be removed in Grein: correct it in that source, or enter another value here.
- To create or delete records, switch to Manual entry.

### Default currency and units

An admin can choose a default currency, and a default unit for each kind of quantity (for example `ft` for distance or `lb` for mass), under **Defaults and locale** in **Settings**. When you start editing an empty amount or quantity cell, the default is already filled in; the same goes for the new record form. In an empty amount cell, the cursor starts in the currency with the default selected: type a code to replace it, or press Tab to move to the amount. If you type a digit instead, it goes straight into the amount.

The default is only a suggestion: you can pick another currency or unit, and nothing is saved until you enter a number. Existing values, imports and the API aren't affected. The defaults apply to the whole workspace.

### Number format

Under **Defaults and locale** in **Settings**, an admin can also choose how numbers are shown: the thousands separator and the decimal sign, for example `1 234 567.89`, `1,234,567.89` or `1.234.567,89`. The choice applies to everyone in the workspace.

- Amounts and quantities are shown with thousands separators. Number and percent fields only use the decimal sign, as a number field can hold a year or a code.
- When you edit a cell, the number has no thousands separators.
- Exports, the API and OData aren't affected. Dates are always shown as `YYYY-MM-DD` and times as `HH:MM:SS`.

## Creating a record

There are two ways to create a record in Manual entry:

- **In the grid:** fill in the empty row marked `*` at the top of the grid. The record is created as soon as the row is saved. It stays where it is, and a new empty row appears above it once you leave the row.
- **With the form:** add `/new` to the end of the grid's address for a full-page form with every field, labels, validation hints and error messages. Click **Create Record** to save.

If the unique key values you enter match exactly one existing record (one created by an import, say), your values are added to that record under Manual entry instead of creating a new one.

## Deleting a record

In Manual entry, click the delete button (**×**) at the end of the row and confirm. Admins also have the button in Merged results, and choose what to delete, as [in bulk](#deleting-in-bulk): the record's values in one source, or the whole record.

If the record itself will be deleted (see below) and other records refer to it through [reference fields](entities-and-fields.md#reference-fields), a dialog shows how many there are and through which fields. Click **Clear references and delete** to go ahead: the other records are kept, with their reference to this record emptied. Each record's [history](#record-history) shows the change.

If the reference is required, or part of the other record's unique key, it can't be emptied, so the record can't be deleted yet. The dialog links to the records concerned: point them to another record first, or delete them.

Deleting a record in Manual entry removes its Manual entry values. If no other source has values for the record, the record itself is deleted. If other sources still have values, the record stays, with their data.

The deleted values stay in the record's history until they're [purged](audit.md#retention). To remove a record together with its history, for example when a person asks for their data to be erased, [delete it permanently](#permanently-deleting-a-record). To delete many records at once, use [bulk actions](#bulk-actions).

## Bulk actions

To change or delete many records at once, click **Bulk actions** in the grid's header. A checkbox appears next to each record's ID, and a bar above the grid shows how many records are selected. Click **Bulk actions** again to hide the checkboxes and clear the selection. Editors and admins see the button in every source, unless the entity type is [deactivated](#who-can-see-and-change-what).

### Selecting records

- Tick the records you want, or tick the checkbox in the `#` column's header to select every record loaded in the grid.
- When every loaded record is ticked and more records match, the bar offers **Select all *N* records**. This selects every record the grid lists with the current source, search and filters, including those not loaded yet.
- **Clear selection** unticks them all.

Narrow the list down first with the source dropdown, the [search](#searching) and the [advanced filters](#advanced-filters). A bulk action can change at most 10,000 records at a time.

![The grid with Bulk actions on: three records ticked and the bar with the selection count and the Edit fields and Delete buttons.](../images/viewing-and-editing-bulk-actions.png)

### Editing fields in bulk

1. Click **Edit fields…**.
2. Choose a field under **Add a field to change**, then either enter the value under **Set to** or choose **Clear the Manual entry value**. Add as many fields as you need; **Don't change** takes a field out again.
3. Click **Review the change**. The values are checked as they would be in a cell (a required field can't be cleared, for example), and the dialog shows how many records will change, and how.
4. Click **Change *N* records**.

Every selected record gets the same values, which is why unique key fields can't be edited in bulk. If a value fails validation, nothing is saved.

The values are saved to Manual entry, whichever source you're viewing. Records that already have those values in Manual entry are left unchanged. Clearing removes only the Manual entry value: if another source has a value for the field, the merged value comes from it. Whether a record's merged value changes depends on the field's [survivorship rule](merging.md#survivorship-rules): if a source with higher priority than Manual entry has a value for the field, the merged value stays as it is. The review says how many records that applies to, and which sources.

[Enrichments](validation-and-lookups.md#enrichments) whose inputs changed run afterwards, as they do after an import.

### Deleting in bulk

1. Click **Delete…** and choose what to delete:
   - **Their values in Manual entry.** This does for each record what [deleting a record](#deleting-a-record) does: values from other sources stay, and a record with no values left in any source is deleted.
   - **Their values in another source** (admins only). This removes what that source contributed. The source's next import can bring the values back.
   - **The whole records, in every source** (admins only). If a source still has them, its next import adds them again, as new records, unless you tick [**Block them from coming back**](#blocking-deleted-records).
2. Click **Review**. The dialog shows how many records have values to delete, and how many records will be deleted.
3. If records outside the selection refer to records that will be deleted, the dialog lists them. Their references are cleared, as when [deleting a single record](#deleting-a-record). If one of them can't do without its reference, nothing is deleted until you have pointed it to another record or deleted it.
4. Click the delete button.

### Blocking deleted records

When a source keeps sending a record you don't want, such as a test customer, delete the whole record and tick **Block them from coming back**. Imports, the API and other integrations then skip it, whichever source it comes from.

- Grein recognises the record by its [unique key](entities-and-fields.md#identity), as each source gave it. A record without a complete unique key in any source can't be blocked; the review says how many that is.
- If a live record has the same unique key, imports update that one as usual.
- The record keeps its values until deleted data is [purged](audit.md#retention). After that, only its unique key is left.
- If you change which fields make up the unique key, purged records may no longer be recognised.

Admins see how many records are blocked next to the grid's record count. Click it for the list. Tick the ones you want back and click **Restore the ticked records**: each returns with its own ID and the values that are left, and the next import fills in the rest. References to it that were cleared stay empty.

### Confirming large changes

For more than 100 records, you confirm by typing the number of records. If the set of records changes between the review and the confirmation (an import added records that match the filters, say), nothing is changed and you're asked to review again.

Each bulk action is recorded in the [privileged action log](audit.md#privileged-action-log): who made the change, when, how many records it affected and which fields, but not the values. Each record's [history](#record-history) shows the change as usual.

## Record history

[Expand a record](#comparing-a-records-sources) and click **Version history**. The history page shows the record's current merged values at the top, then each source's changes, newest first: which fields changed, when and by whom. Changes made with an [API key](api-keys.md) are listed as `API — <label>`. If the record has changes that haven't been merged yet, a notice at the top says so. If a field's [type was changed](entities-and-fields.md#changing-a-fields-type), the page says when and by whom, and older values are marked with the type they had.

![The history page of a customer: the merged values at the top, then each source's changes with their date, time and user.](../images/viewing-and-editing-history.png)

## Permanently deleting a record

When a person asks for their personal data to be erased (the "right to be forgotten" under the GDPR), an ordinary delete isn't enough, because the record's earlier values stay in its history. To find everything about the person, or to clear some fields and keep the record, use [Data removal](personal-data.md). To remove a single record you already know, open its history page and click **Permanently delete…**. Only workspace admins see the button.

The dialog shows what will be removed; type the record number to confirm. This removes, for good:

- The record, with its values from every source and its entire change history.
- Any duplicate records that were combined into it, and their history.
- Open duplicate and reference suggestions involving the record.
- Copies of its values that other records [inherited](enrichments.md#inherit-from-parent) from it.

Records that refer to the deleted record are kept, with the reference emptied, even where it's required. Their change history isn't changed. The [privileged action log](audit.md#privileged-action-log) records who permanently deleted the record and when, but none of its values.

If a source still has the record, tick **Block it from coming back** to have imports skip it. Grein then keeps its unique key, and nothing else, to recognise it by. The dialog names those fields, and warns you if one is marked as personal data. In that case, remove the person at the source rather than block the record. Permanently deleting a [blocked record](#blocking-deleted-records) without ticking the box ends the block.

> [!WARNING]
> Permanent deletion can't be undone. Copies outside Grein, such as exports, or systems that sync from the API or the OData feed, aren't affected: remove the person's data there separately.

Integrations find deleted records, permanently deleted or not, with the API's [list of deleted records](api.md#list-deleted-records). Records whose reference was emptied do count as changed, so incremental loads pick them up.

## Exporting data

Click **Export** in the grid's header to download a CSV file. It uses the current source, search and advanced filters, and is sorted as the grid is, but holds every matching record rather than just the ones loaded in the grid (up to 100,000).

The columns are the fields' display names. Values are formatted for reading: dates as `YYYY-MM-DD`, dates with times as `YYYY-MM-DD HH:MM:SS`, booleans as `true`/`false`, amounts as `USD 1234.56` and quantities as `100 km`. Reference fields hold the ID of the referenced record. Only fields you have clearance for are included. Every role, viewers included, can export.

## Who can see and change what

- **Viewers** can browse, search, sort, filter, expand records, open their history and export.
- **Editors** can also edit Manual entry and Merged results (saving to Manual entry), create and delete records in Manual entry, and use bulk actions on Manual entry values.
- **Admins** can also run **Merge**, delete other sources' values or whole records, block and restore deleted records, and delete records permanently.

The grid only shows the fields within your [sensitivity clearance](sensitivity.md). If your clearance is lower than the entity type's, you can't open its grid at all. A [deactivated](entities-and-fields.md#deactivating-an-entity-type) entity type's grid shows a notice, and all its records are read-only.

---

[← Back to overview](../README.md)
