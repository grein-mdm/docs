# Sources

A source is one place your data comes from: the CRM, the ERP system, a supplier's price file, an enrichment, or people typing in the web app. Each source keeps its own values for every record, side by side, so you can always see which system said what. [Merging](merging.md) then picks the golden record's values from them, using each field's [survivorship rule](merging.md#survivorship-rules) and the sources' priority.

Create one source per system that sends data. That keeps each system's values apart, lets you rank the systems against each other, and shows in a record's history where every value came from.

## Built-in sources

Every workspace has two sources that can't be removed:

| Source | Slug | What it holds |
|---|---|---|
| **Merged results** | `merged` | The golden records, computed from all other sources. You change a golden record by changing a source: edits made in the grid while viewing it are saved to Manual entry. It's always first in the list and can't be moved. |
| **Manual entry** | `manual` | Values entered and edited in the data grid (in Manual entry or Merged results) and the record form. |

## Creating a source

Only admins manage sources.

1. Click **Sources** under **Configure** in the sidebar.
2. Click **Add source** and enter a **Display name**, such as "ERP System". Grein suggests a **Slug** as you type (`erp_system`); keep it or write your own.
3. Click **Add source** in the dialog.

The new source goes to the bottom of the priority list. The slug identifies the source in the [REST API](api.md): it starts with a letter and has only lowercase letters, digits and underscores. A slug can be used only once, ever: a removed source's slug can't be given to a new source.

Your plan may limit the number of sources you can add (the two built-in ones don't count).

![The Sources page: the sources in priority order, with drag handles to reorder them, and the Re-merge all records button above them.](../images/sources-sources-page.png)

## Source priority

The order on the Sources page is the sources' priority, highest first. Under the **Source Priority** survivorship rule, the golden record takes each field's value from the highest-priority source that has one. **Most Recent** and **Consensus** use it to break ties.

To change the order, drag a source by its handle, or tab to the handle and press the up or down arrow key. **Merged results** always stays at the top.

Rank the system you trust most for most fields first. If you load enrichment or AI results into their own source, put it below the sources with verified data, so its values only fill gaps.

### Applying a new order to existing records

Reordering doesn't recalculate existing golden records by itself. Once the order has changed, the Sources page and **Home** tell admins so, and the **Re-merge all records** button on the Sources page is enabled. Click it when the sources are in the order you want, and confirm. Grein then merges the records again in the background, in every active entity type, also those with [auto-merge](merging.md#automatically) off. In those, other changes waiting to be merged are merged too.

Until you do, a record gets the new order only when one of its values changes. The **Merge** button in the data grid doesn't apply it: that merges only records with unmerged changes.

## Per-source required and unique fields

Systems rarely deliver the same set of fields. On each field you can override, per source, whether it's required or part of the unique key, and let that source's invalid values through to be fixed later. For example, the ERP can be required to send a customer number that the CRM doesn't have. See [Source key overrides](entities-and-fields.md#source-key-overrides).

## Viewing data by source

The [data grid](viewing-and-editing.md#switching-sources) shows **Merged results** by default. Choose another source in the source menu at the top to see the records as that source has them. You edit in the grid when it shows **Manual entry** or **Merged results** (edits there are saved to Manual entry, too); other sources are changed by the systems that feed them, or corrected in [data stewardship](stewardship.md#correcting-values).

To see all of a record's sources side by side, with the value merging chose for each field, [expand the record](viewing-and-editing.md#comparing-a-records-sources) in the grid. A record's [history](viewing-and-editing.md#record-history) shows how each source's values changed over time.

## Writing data to a source

| Data from | Goes to |
|---|---|
| The data grid and the record form | **Manual entry** |
| An [import](importing-data.md) | The source you choose as **Destination**: any source but Merged results, Manual entry included |
| The [REST API](api.md) | The source named in `source`, in the request body or the query string. It must exist, and can't be `merged` or `manual`. |
| An [enrichment](validation-and-lookups.md#enrichments), [AI extraction](ai-extraction.md) included | The source chosen on the enrichment |
| A [soft reference](entities-and-fields.md#soft-references) match | The field's **Target source for matched references** |

## Removing a source

Click **Remove** next to a source you created on the Sources page. It disappears from the app and takes no new writes. Its values are kept until they're [purged](audit.md#retention), but stop counting at once:

- Golden records no longer use them. Every record the source had values for is merged again from the remaining sources: right away with auto-merge, otherwise the next time you merge.
- A record that no other source has values for is deleted.
- Its values are no longer used to find duplicates or references, and no longer appear in stewardship or [natural language queries](ai-query.md). [Soft reference](entities-and-fields.md#soft-references) fields that write their matches to it stop doing so.

You can't remove a source that an [enrichment](validation-and-lookups.md#enrichments) uses: delete the enrichment first.

> [!WARNING]
> Removing a source can't be undone from the app, and its slug can't be used again. Records that only that source had values for are deleted.

---

[← Back to overview](../README.md)
