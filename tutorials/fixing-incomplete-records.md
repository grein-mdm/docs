# Fixing Incomplete Records

Source systems don't always send the unique key. In this tutorial a CRM sends an updated address for a company but leaves out its org number. You let Grein accept the row anyway, then attach it to the right company in the data stewardship view.

**You need:** the Company entity type and the CRM source from [Your First Golden Record](first-golden-record.md), the **admin** role (step 1) and the sample file [companies-crm-update.csv](data/companies-crm-update.csv).

## 1. Let the CRM send rows without an org number

By default, a row without a value for a unique field is rejected. Allow it for the CRM, flagged for review:

1. Open the **Company** schema page and click **Edit** next to **Org number**.
2. Click **Add** in the **Source Key Overrides** section.
3. Pick **CRM** in the **— add source override —** dropdown.
4. Leave **Required** and **Unique** as they are and check **Defer Errors**. Save the field.

> **Screenshot:** The Source Key Overrides dialog for Org number, with a CRM row where Defer Errors is checked.
> <!-- screenshot: images/tutorial-fixing-incomplete-records-defer.png -->

## 2. Import the update

Import `companies-crm-update.csv` into **Company** with **CRM** as the destination. It has one row: Fjällvind Energi, without an org number, with a new city and phone number.

The preview counts the row as valid, because its only error is on a field with deferred errors. Click **Confirm import**.

The row couldn't be matched to an existing company, so it became a new, **incomplete** record. Incomplete records aren't merged, so it doesn't show up in Merged results.

## 3. Find it in data stewardship

Click **Fix data errors** in the sidebar. After a few seconds, the Company row shows **Compare (1)**. Grein has compared the record with the existing companies in the background and found one it may belong to.

> **Screenshot:** The stewardship overview with Compare (1) and Correct values (1) on the Company row.
> <!-- screenshot: images/tutorial-fixing-incomplete-records-overview.png -->

## 4. Add it to the right company

1. Click **Compare (1)**. The page asks **Are these the same?** about the incomplete Fjällvind Energi record and **Fjällvind Energi AB** (556100-0002). The table shows the two records side by side: the incomplete one is missing its org number, and its city and phone differ.
2. In the rows where the CRM has two values (city, phone and company name), you choose between the two values in the table itself. The newer values, from your import, are selected and marked **Newer value**.
3. Keep the new city and phone, and select the existing company name, which is the full legal name. The value you select gets a green background, and the other is struck through.
4. Click **Same: combine them**.

The values are moved to company 556100-0002 under the CRM source, and the incomplete record is deleted. Open Company in **Merged results**: Fjällvind Energi AB is now in Luleå.

> [!TIP]
> If you already know the missing key, there's a quicker way: click **Correct values** on the stewardship overview (or **Fill in the missing key instead** on the Compare page) and type the org number into the highlighted cell. The record then becomes complete and is matched like any other.

## Next steps

- [Data Stewardship](../guide/stewardship.md) covers possible duplicates, which you compare the same way, and references to link, which the Compare page asks about too.
- [Deferred validation errors](../guide/validation-and-lookups.md#deferred-errors) explains which errors can be deferred.

---

[← Back to tutorials](README.md)
