# Hierarchies

A hierarchy shows which records belong under which: a group and its subsidiaries, a product category and its subcategories, a department and its teams. In Grein, a hierarchy is a [reference field](entities-and-fields.md#reference-fields) that points to its own entity type. A **Parent company** field on Customer links each customer to the one above it, and Grein builds the tree from there.

There's nothing to switch on: adding such a field is enough. An entity type can have only one field that refers to itself, so each record has one parent and one place in the hierarchy.

## Setting up a hierarchy

1. On the entity type's [schema page](entities-and-fields.md#the-schema-page), click **Add Field** and name the field after what it points to, such as "Parent company".
2. Choose **Field Type** `reference`, the same entity type as **Referenced Entity Type**, and a **Lookup field** such as the customer number.
3. Check what the records are called in the tree: their [display name](entities-and-fields.md#what-records-are-called).

A record at the top of the hierarchy has an empty parent.

## Browsing the hierarchy

In the [data grid](viewing-and-editing.md), a hierarchy field has a tree icon to the left of its value. Click it to see where that record belongs: every record above it, up to the top, and those directly below it. Records without a parent have the icon too, since they may have others below them.

![The data grid with a Parent company column, where every cell has a tree icon in front of the parent's name](../images/hierarchies-grid.png)

![The hierarchy of Fjällhamn Bygg Stockholm AB, with its two parents above, two companies below, and the group's other branches](../images/hierarchies-tree.png)

- The number after a name says how many records are directly below it. Click the arrow in front of a name to show them.
- **Show all** next to a record above lists everything below it, not only the branch you came from.
- Click a name to move the view to that record. **Back to** takes you back to the one you started from.
- **Go to a record** finds any record by its name or lookup value.

The tree shows the golden records. If a record's parent has changed but hasn't been merged yet, a note says so, and the new place shows after the next merge.

## Changing a record's parent

Type in the cell to search for the new parent, as in any reference field. Or open the tree, find the record there and click **Make parent**. That fills in the cell and saves it to Manual entry, so the same rules apply as when you [edit it in the grid](viewing-and-editing.md#inline-editing). The buttons are there for editors and admins, where the cell can be edited.

To move many records at once, select them and use [bulk editing](viewing-and-editing.md#editing-fields-in-bulk).

## Filling gaps from the parent

An [Inherit from parent](enrichments.md#inherit-from-parent) enrichment gives records the values they lack from the records above them: a subsidiary without a mailing address gets its parent company's. When you move a record to another parent, it inherits from the new one.

## Loops

A record can't be above and below another at the same time. Grein refuses a parent that is the record itself or any record below it:

- **When you edit in the web interface**, a change is refused if it would make a loop in Manual entry or in the golden records.
- **Imports, the API and enrichments** write to one source, so they're refused only for a loop within that source.

If the field has [Defer Errors](validation-and-lookups.md#deferred-errors) on for the source, the value is kept and flagged instead.

> [!NOTE]
> For other links between records of the same entity type, such as companies that are partners or a joint venture with several owners, use a separate entity type with a reference field for each side.

A loop can still arise when sources disagree (the CRM puts A under B, the ERP puts B under A) or when two records are combined. **Fix data issues** then shows a **Loop in** button with the number of records in one. It opens one of them in the tree: give it the right parent, or correct the source that has the wrong one.

## Loading a hierarchy

A file can hold parents and children together, in any order. In the parent column, put the parent's value of the lookup field:

```csv
org_number,company_name,parent_company
559100-1005,Fjällhamn Bygg Stockholm AB,559100-1002
559100-1002,Fjällhamn Bygg AB,559100-1001
559100-1001,Fjällhamn Group AB,
```

A row is refused, with the reason, when:

- no record and no row in the file has the parent's number, or several rows do;
- the parent's own row has an error;
- the file would make a loop, together with the parents the source already has.

If the parent field is part of the unique key, the parents have to be loaded first, in a file of their own.

This works for the [import page](importing-data.md) and for [file uploads](api.md#upload-a-file) through the API. Records sent as JSON are handled one by one, so [upsert](api.md#upsert-create-or-update) the parents before their children.

---

[← Back to overview](../README.md)
