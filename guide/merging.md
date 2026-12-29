# Merging and survivorship

Merging turns each record's source values into its golden record. For every field, the field's survivorship rule picks one value from the record's [sources](sources.md), and the result is stored in the source **Merged results**. That's what the [REST API](api.md), the [OData feed](odata.md) and exports serve by default, so the rules decide what your reports show.

![A CRM and an ERP row for customer 556677-8899 are matched on the org number, each field's survivorship rule picks a value, and the resulting golden record feeds the REST API, the OData feed and exports.](../images/merging-golden-record.svg)

## Matching rows to records

Before anything can be merged, the values from different sources have to land on the same record. Grein matches them on the entity type's unique key. When a row arrives through an [import](importing-data.md), the [API](api.md) or the web app, Grein looks for a record with the same key values: if there is one, the row's values are added to it under the row's source; if not, a new record is created. So when the CRM and the ERP both send org number `556677-8899`, their values end up side by side in one record.

Records with different keys stay apart, even when they're the same customer. Grein finds those as [possible duplicates](stewardship.md#comparing-records) for someone to combine, or [combines them automatically](stewardship.md#combining-automatically) when they share an identifier you have chosen for that.

Once records have been combined, each source keeps its own key. An import looks for a row's key among its own source's keys first, then among the golden records' keys, so the next ERP file still finds the record that the CRM knows under another number.

## Survivorship rules

Each field has a survivorship rule that picks its merged value when sources disagree. Choose it with **Survivorship Rule** under **Data Processing** when you add or edit a field. The default is **Source Priority**.

| Rule | Which value wins | Ties | Field types |
|---|---|---|---|
| **Source Priority** | The value from the highest-priority source that has one, by the order on the [Sources page](sources.md#source-priority). | Can't happen. | All |
| **Most Recent** | The value changed most recently, whichever source it's in. | Source priority decides. | All |
| **Consensus** | The value the most sources agree on. Values that differ only in letter case count as the same. | Source priority decides. | All |
| **Average** | The mean of the sources' values. | Can't happen. | Number, percent, date and datetime |
| **Median** | The middle value once the sources' values are sorted; with an even number of values, the higher of the two middle ones. Less affected by an outlier than Average. | Can't happen. | All (text sorts alphabetically) |

For example, take a Credit limit field that three sources fill in for the same customer:

| Source (priority) | Value | Last changed |
|---|---|---|
| CRM (1) | 50,000 | 3 March |
| ERP (2) | 80,000 | 14 November |
| Credit agency (3) | 80,000 | 1 June |

| Rule | Merged value | Why |
|---|---|---|
| Source Priority | 50,000 | The CRM ranks first. |
| Most Recent | 80,000 | The ERP's value is the newest. |
| Consensus | 80,000 | Two sources agree on it. |
| Average | 70,000 | (50,000 + 80,000 + 80,000) / 3 |
| Median | 80,000 | The middle of 50,000, 80,000 and 80,000. |

As a rule of thumb, use Source Priority where one system is authoritative (the legal name from your ERP), Most Recent for details that change and are updated in several places (a phone number), Consensus when several sources report the same fact independently, and Average or Median for estimates (a headcount).

A source that has no value for the field takes no part, so the golden record is filled from whichever sources have one. A field none of them has a value for stays empty.

### Changing a rule

When you change a field's survivorship rule and the entity type has [auto-merge](#automatically) on, Grein merges the records that have a value for the field again, in the background. Records whose merged value changes count as changed for [incremental sync](api.md#incremental-sync) and the [OData feed](odata.md#loading-only-changed-records).

With auto-merge off, the new rule applies the next time a record with unmerged changes is merged. Changing the order on the Sources page doesn't merge anything again by itself either: an admin does that with **Re-merge all records** on that page. See [Applying a new order to existing records](sources.md#applying-a-new-order-to-existing-records).

## What is merged

- Only complete records: those with a value, in any source, for every field of the unique key. An incomplete record has no golden record until it's resolved through [data stewardship](stewardship.md#what-makes-a-record-incomplete). In an entity type without a unique key, every record is merged.
- Values with [deferred validation errors](validation-and-lookups.md#deferred-validation-errors) are left out until they're fixed. If every source's value for a field has an error, the golden record has no value for it.
- Values in a [removed source](sources.md#removing-a-source) don't count.
- When a record is deleted, its golden record goes too.

A merge that changes a record's merged values counts as a change to the record for [incremental sync](api.md#incremental-sync) and the OData feed. A merge that changes nothing doesn't, so merging often is harmless. A record whose merged values change is also checked again for [possible duplicates](stewardship.md#comparing-records), as duplicates are found by comparing merged values.

## Triggering a merge

### Automatically

Each entity type has an **Auto-merge** setting, on by default, on its create and edit pages. With it on, Grein brings the golden records up to date shortly after source data changes, whether the change came from the web app, the API, an import, an enrichment or a stewardship answer.

### Manually

With auto-merge off, golden records change only when you merge. Merge after an integration has pushed a batch, after an import, and after you've answered questions in [data stewardship](stewardship.md). You can also merge to bring golden records up to date at once rather than wait for the background.

- **In the web app:** open the entity type's [data grid](viewing-and-editing.md) and click **Merge** in the header (admins only), then confirm.
- **Through the API:** send `POST /api/v1/{entityTypeName}/merge`, which returns when the merge has finished. See [Trigger a merge](api.md#trigger-a-merge).

A merge processes every record of the entity type that has unmerged changes. Records that are already up to date are left as they are.

## Seeing what was merged

In the data grid, the left edge of each row's ID shows its state: green when the record is merged, amber when it has changes that haven't been merged yet.

![The Customer grid in Merged results, with the Merge button in the toolbar.](../images/merging-grid-merge-button.png)

To see which source's value won for each field of a record, and why, [expand the record](viewing-and-editing.md#comparing-a-records-sources) in the grid.

---

[← Back to overview](../README.md)
