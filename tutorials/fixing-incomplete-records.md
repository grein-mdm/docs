# Fixing incomplete records

Source systems don't always send the unique key. Here the CRM sends a new city and phone number for Fjällvind Energi but leaves out its org number. You let Grein accept the row anyway, then attach it to the right company on the Compare page.

## What you need

- The Company entity type, the CRM source and the data from [Your first golden record](first-golden-record.md).
- The admin role for step 1; the editor role is enough after that.
- The sample file [companies-crm-update.csv](data/companies-crm-update.csv).

## 1. Let the CRM send rows without an org number

By default, a row without a value for a unique field is rejected. You can relax that for one source, so its rows are loaded and flagged for review instead.

1. Open the Company schema page and click **Edit** next to **Org number**.
2. Under **Source Key Overrides**, click **Add**.
3. In the **— add source override —** list, choose **CRM**. A CRM row appears with **Required** and **Unique** ticked.
4. Tick **Defer Errors** in the CRM row and click **Done**.
5. Click **Save**.

![The Source Key Overrides dialog of Org number: CRM with Required, Unique and Defer Errors ticked.](../images/tutorial-fixing-incomplete-records-defer.png)

## 2. Import the update

Import `companies-crm-update.csv` into **Company** with **CRM** as the **Destination**, as in [Your first golden record](first-golden-record.md#4-import-the-crm-data). The file has one row: Fjällvind Energi, with no org number, the city Luleå and a new phone number.

The preview counts the row as valid, because its only error is on a field whose errors are deferred. Click **Confirm import**.

Without an org number, Grein can't tell which company the row belongs to, so it becomes a new, incomplete record. Incomplete records aren't merged, so it doesn't appear in **Merged results**.

## 3. Find it under Fix data issues

In the sidebar, under **Tools**, click **Fix data issues**. Within a few seconds the Company row shows **Compare (1)**, as the incomplete record may belong to one of the companies, and **Correct values (1)**, which counts the same record as one missing part of its key.

![The Fix data issues page: the Company row with the Compare and Correct values (1) buttons.](../images/tutorial-fixing-incomplete-records-overview.png)

## 4. Attach it to the right company

1. Click **Compare**. The page asks **Are these the same?** and shows the incomplete record and the existing Fjällvind Energi AB (556100-0002) side by side. The incomplete one is missing its org number, and its company name, city and phone differ.
2. In the rows where the CRM has two values, you choose which one to keep by clicking it in the table. Grein preselects the newer value, from your import, and marks it **Newer value**. The value you keep is highlighted, the other struck through.
3. Keep the new city and phone. For company name, click **Fjällvind Energi AB**, the full legal name.
4. Click **Same: combine them**.

Grein moves the incomplete record's values into company 556100-0002 under the CRM source and removes the incomplete record. If you clicked by mistake, **Undo** is there for a minute. Open Company in **Merged results**: Fjällvind Energi AB is now in Luleå.

![The incomplete Fjällvind Energi record next to Fjällvind Energi AB, with the full name and the new city and phone selected.](../images/tutorial-fixing-incomplete-records-compare.png)

> [!TIP]
> If you know the missing key, typing it in is quicker: click **Correct values** on the Fix data issues page, or **Fill in the missing key instead** on the Compare page, and enter the org number in the highlighted cell. The record is then complete and matched like any other.

## Next steps

The CRM can now send rows without an org number, and you know how to attach them to the right company.

- [Sources without the shared key](../guide/api.md#sources-without-the-shared-key): if a system sends rows without the org number every night, match them on its own ID instead, so that they don't come in as new records each time.
- [Data stewardship](../guide/stewardship.md): possible duplicates and references to link, which the Compare page asks about too.
- [Deferred validation errors](../guide/validation-and-lookups.md#deferred-validation-errors): which errors can be deferred.

---

[← Back to tutorials](README.md)
