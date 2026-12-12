# Viewing and Editing Data

The data grid is the main interface for browsing, editing and managing records.

## Opening the data grid

Click an entity type's name under **Data** in the sidebar to open its data grid. Admins can also click an entity type's name on the **Schemas** page, or **View Records** on its schema page.

The grid shows records as rows and fields as columns. The column order matches the field order defined on the [schema page](entities-and-fields.md). Values of unique fields are shown in bold, and required fields are marked with an asterisk (\*). Records are sorted by their unique field values, unless you [sort by a column](#sorting).

> **Screenshot:** The data grid with the search box, source dropdown, Merge, Export and Schema buttons, and rows with green and amber left borders.
> <!-- screenshot: images/viewing-and-editing-grid.png -->

## Switching sources

The **source dropdown** in the header switches between the data from different [sources](sources.md). The grid opens on **Merged results**: the golden records, as the API, the OData feed and exports serve them. Select **Manual entry** to see, and edit, the values entered through the web UI. Other sources show data contributed by imports and external systems.

Merged results only list records that have been merged. If there are none yet, the page says why: the entity type isn't [merged automatically](merging.md#automatically) and needs a click on **Merge**, merging is still under way, or the records are [incomplete](stewardship.md#what-makes-a-record-incomplete). The lists of incomplete records and of records with validation errors open on a source instead, since those records have no merged values to show.

The grid only lists records that have at least one value in the selected source.

Editing is only available when viewing the **Manual entry** source. In Merged results, editors and admins see a link to switch to it. After you add, change or delete a record, the grid returns to Manual entry, where the change shows at once; the merged results show it after the record has been merged again.

## Comparing a record's sources

Click a record's ID (the `#` column, with an arrow **▸** next to it) to expand it. Rows appear under the record, lined up with the grid's columns:

- One row for each [source](sources.md) that has values for the record, highest priority first. The source you are viewing in the grid is shown in bold.
- A **Merged** row with the golden record's values.

These rows show each source's current values and can't be edited. Click the ID again to collapse them.

Expanding a record shows how its golden record came about:

- **Green value:** the value that [merging](merging.md) chose for the merged result, following the field's [survivorship rule](merging.md#survivorship-rules).
- **Red, struck-through value:** a value with [deferred validation errors](validation-and-lookups.md#deferred-errors). Merging ignores it until it is fixed.
- **Merged values:** hover over one to see which source it came from. Values made by the **Average** rule are in italics, because no single source supplied them; hover over one to see how many sources it was averaged from.
- **Fields merged by the Most Recent rule:** hover over a source's value to see when it was last updated.

If the record has changes that haven't been merged yet, a **Merge pending** notice is shown: the merged row may not reflect the latest values until the record is merged. When you edit an expanded record, its rows are updated after the change is saved.

To see how the record's values changed over time, click **Version history** below the rows. See [Record history](#record-history).

Only fields you have [sensitivity clearance](sensitivity.md) to see are shown.

> **Screenshot:** An expanded record in the data grid: a row per source, the Merged row, a winning value highlighted in green, and the Version history link.
> <!-- screenshot: images/viewing-and-editing-expanded-record.png -->

## Searching

Type a search term into the search box and press **Enter**. The grid filters to records that contain the term in any text value — in any field and from any source, not just the one you are viewing. Clear the search by clicking the **×** button next to the search box.

## Sorting

Click a column header to sort the grid by that column, in ascending order. Click it again to sort in descending order. An arrow next to the column name shows the column and direction. The grid is sorted by one column at a time: clicking another column replaces the sort. Records that have the same value are listed in order of their ID (the `#` column), and records without a value in the column come last, in either direction. You can also sort by the `#` column itself.

Sorting goes back to the top of the grid and loads the records again, in the new order. The sort applies to the values in the selected source, and is kept when you search or filter, switch sources, or reload the page. [Exports](#exporting-data) are in the same order. The sort isn't saved: the next time you open the grid, it is sorted by the unique field values again.

Amount and quantity fields can't be sorted, since each of their values is two parts (a currency or unit, and a number). Neither can reference fields or custom list types, whose stored values aren't what the grid shows. Their column headers can't be clicked.

## Advanced filters

Click the filter icon in the search box to open the advanced filter panel, which opens over the grid. Click **+ Add filter** to add a condition: pick a field, an operator (`=`, `≠`, `>`, `<`, `≥`, `≤`, **contains**, **starts with**, **is empty** or **is not empty**) and a value. **Contains** and **starts with** match the text exactly as typed: `%` and `_` have no special meaning. Add as many conditions as you need — a record must match all of them — and click **Apply** (or press Enter in a value). Filters apply to the values in the selected source. While filters are applied, the filter icon shows how many. Click **Clear all** to remove them. Press Esc or click outside the panel to close it without applying your changes.

## Inline editing

If you have editor or admin access and are viewing the Manual entry source, you can click any cell in the grid to edit it. You can also move between cells with the arrow keys and start editing by pressing Enter or F2, or simply by typing. Press Enter or Tab (or click elsewhere) to finish editing a cell, or Escape to cancel. To clear a cell, select it and press Delete (or Backspace). Changes are saved automatically a moment after you finish editing.

If a value fails validation, the cell turns red — hover over it to see the error message — and the row is not saved until the problem is fixed.

The grid has an editor for each field type: text and number inputs, dates typed as `YYYY-MM-DD`, checkboxes for booleans, dropdowns for enum fields, reference fields and custom list types, text inputs with suggestions for lookup types (such as countries and currencies), amount fields (currency + value) and quantity fields (value + unit).

### Default currency and units

An admin can choose a default currency, and a default unit for each kind of quantity (for example `ft` for distance or `lb` for mass), under **Settings → Defaults**. When you start editing an empty amount or quantity cell, the default currency or unit is already filled in. The same applies to the **New record** form. For an empty amount cell, the cursor starts in the currency with the default selected: type a code to replace it, or press Tab to move to the amount. If you start typing a digit instead, it goes straight into the amount.

The default is only a suggestion. You can choose another currency or unit, and nothing is saved until you enter a number. Existing values, imports and the API are not affected. The defaults apply to the whole workspace, and the currencies and units to choose from are the same ones that amount and quantity fields accept.

> **Screenshot:** The Defaults dialog in Settings, with a currency selected and a default unit chosen for a few quantity types.

Edits through the grid are saved to the Manual entry source. Fields you don't have [sensitivity clearance](sensitivity.md) to see are not shown, and their values are left unchanged.

## Creating a record

There are two ways to create a record:

- **Inline:** when viewing the Manual entry source with edit access, an empty row marked with `*` is always present at the top of the grid. Fill in the fields, and the record is created as soon as the row is saved. The new record stays where it is, and a new empty row appears above it once you leave the row.
- **Form:** add `/new` to the end of the grid's address to open a full-page form. It shows all fields with labels, validation hints and error messages.

If the unique field values you enter match exactly one existing record — for example, one that was created by an import — your values are added to that record under Manual entry instead of creating a new one.

## Deleting a record

With edit access on the Manual entry source, each row has a delete button (**×**) in the last column. Clicking it asks for confirmation.

If other records reference this one (through [reference fields](entities-and-fields.md#field-types)), a dialog lists them and offers three choices:

- **Cancel — do not delete anything.**
- **Clear references, then delete this record** — the referencing records are kept, but their reference field is emptied.
- **Delete all referencing records, then delete this record.**

Deleting from the grid removes the record's Manual entry values. If no other source has values for the record, the record itself is deleted. If other sources still have values for it, the record remains, with their data.

A deleted record's earlier values stay in its change history until they're [purged](audit.md#retention). To remove a record and all of its history at once, for example when a person asks for their data to be erased, [delete it permanently](#permanently-deleting-a-record).

## Record history

[Expand a record](#comparing-a-records-sources) and click **Version history** to view its history. The history page shows:

- The current **merged** values (the golden record).
- The changes made by each source, newest first, showing which fields changed, when and by whom.

If the record has unmerged changes (new source data that has not been merged into the golden record yet), a notice is shown at the top.

In the data grid, records that have been merged are marked with a green left border. Records with unmerged changes have an amber left border. See [Merging Data Sources](merging.md) for how merging works.

> **Screenshot:** A record's history page with the merged values at the top and the change history grouped by source.
> <!-- screenshot: images/viewing-and-editing-history.png -->

## Permanently deleting a record

When a person asks for their personal data to be erased (the "right to be forgotten" under the GDPR), a normal delete isn't enough, because the record's earlier values stay in its history. Instead, open the record's history page and click **Permanently delete…**. Only workspace admins can do this, so only they see the button.

The dialog shows what will be removed. Type the record number to confirm. This removes, for good:

- The record, with its values from every source and its entire change history.
- Any duplicate records that were merged into it, and their history.
- Pending duplicate and reference suggestions involving the record.

Records that reference the deleted record are kept, with the reference field emptied, much like **Clear references** above. Their change history isn't changed.

The [privileged action log](audit.md#privileged-action-log) records that the record was permanently deleted, by whom and when, but none of its values.

> [!WARNING]
> Permanent deletion can't be undone. Copies of the data that are outside Grein, such as exports, or systems that sync from the API or OData feed, aren't affected. Remove the person's data there separately.

> [!NOTE]
> Integrations that load changes incrementally don't see deleted records, permanently deleted or not. Records whose reference was emptied do count as changed, so incremental loads pick them up.

> **Screenshot:** The Permanently delete dialog, with the impact summary and the record number confirmation.
> <!-- screenshot: images/viewing-and-editing-permanent-delete.png -->

## Exporting data

Click the **Export** button in the data grid header to download the data as a CSV file. The export uses the current source selection, search and advanced filters, and is sorted as the grid is, but includes all matching records rather than just those loaded in the grid (up to 100,000 records).

The CSV uses the field display names as column headers. Values are formatted for readability: dates as `YYYY-MM-DD`, booleans as `true`/`false`, amounts as `USD 1234.56`, and quantities as `100 km`. Reference fields contain the ID number of the referenced record.

Only fields you have [sensitivity clearance](sensitivity.md) to see are included in the export. All roles, including viewers, can export.

## Loading more records

The grid first shows 100 records. When you scroll to the end of the grid, the next 100 are loaded and added below, until every matching record is shown. The total number of matching records is shown above the grid.

## Deactivated entity types

If an entity type has been deactivated, its grid shows a notice and all records are read-only.

## Sensitivity filtering

The data grid only shows fields that are within your [sensitivity clearance](sensitivity.md). If your clearance level is lower than the entity type's sensitivity, you cannot open its data grid at all. See [Working with Sensitivity Labels](sensitivity.md) for details.

---

[← Back to overview](../README.md)
