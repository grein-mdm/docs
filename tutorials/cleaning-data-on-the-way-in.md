# Cleaning data on the way in

Data from other systems arrives with stray spaces, keys in the wrong format and phone numbers without a country code. You add a transformation that tidies company names as they come in and a validation rule that rejects badly formatted org numbers, and you watch both at work in an import preview.

## What you need

- The Company entity type and the CRM source from [Your first golden record](first-golden-record.md).
- The admin role.
- The sample file [companies-messy.csv](data/companies-messy.csv).

## 1. Preview the messy file

1. In the sidebar, under **Tools**, click **Import data**.
2. Choose **Company** as the **Entity type** and **CRM** as the **Destination**.
3. Drop `companies-messy.csv` onto the text area.
4. Click **Preview**. Don't confirm yet.

The summary reads 3 rows, 2 valid, 1 errors. Here's what Grein makes of each row:

| Row | Company | What happens |
|---|---|---|
| 1 | Kustbageriet | Rejected: the phone number `031-555 03 03` has no country code, and the Phone Number type needs international format (`+46 31 555 03 03`). The name `  Kustbageriet   AB ` would also be stored with three spaces in the middle. |
| 2 | Östra Verkstaden | Valid, but the org number `5561000008` has no hyphen, unlike every other org number. |
| 3 | Lilla Kaffet | Valid. The country `Sverige` is Swedish for Sweden, and the Country field accepts it and stores `SE`, as it does `sweden` and `SWE`. |

Keep this tab open, and open a second tab for the next two steps.

![The import preview for companies-messy.csv: 3 rows, 2 valid, and row 1 rejected for its phone number.](../images/tutorial-cleaning-preview-errors.png)

## 2. Tidy the company name

A transformation rewrites a value before it's validated and stored, whether it arrives by import, through the API or in the web interface.

1. In the second tab, in the sidebar under **Configure**, click **Schemas**, then **Schema** next to Company.
2. Click **Edit** next to **Company name**.
3. Under **Data Processing**, click **Add**.
4. Under **Transformations**, choose **Trim** in the **+ add…** list, then **Collapse spaces**.
5. Click **Done**, then **Save**.

Trim removes spaces at the start and end; Collapse spaces turns a run of spaces into one.

![The Data Processing dialog of Company name, with the transformations Trim and Collapse spaces.](../images/tutorial-cleaning-transformations.png)

## 3. Reject badly formatted org numbers

1. Click **Edit** next to **Org number**.
2. Under **Format**, click **Add**.
3. Under **Validation Rules**, set **Regex Pattern** to `^\d{6}-\d{4}$`.
4. Set **Custom Error Message** to `Org number must be written as 123456-7890.`
5. Click **Done**, then **Save**.

## 4. Preview again

Go back to the import tab and click **Preview**. Grein checks the same rows against the new rules:

- Kustbageriet's name would now be stored as `Kustbageriet AB`, but the row is still rejected for its phone number.
- Östra Verkstaden is rejected with your message, instead of slipping in with an inconsistent key.
- Lilla Kaffet is still valid.

Fix the two values in the text area: change `031-555 03 03` to `+46 31 555 03 03`, and `5561000008` to `556100-0008`. Then:

1. Click **Preview**. The summary reads 3 rows, 3 valid.
2. Click **Confirm import**.

The message reads "Import finished: 2 created, 1 updated." Kustbageriet matched the existing company by its org number, so only its CRM phone number changed. Östra Verkstaden and Lilla Kaffet are new companies.

> [!TIP]
> When you can't fix the data before it's loaded, you can let a source's rows in with their errors and correct them afterwards. [Fixing incomplete records](fixing-incomplete-records.md) shows how.

Other rules work the same way: number fields take a minimum, a maximum and decimal places; quantity fields can convert every value to one unit, such as kilograms; enum fields accept only a fixed list of values.

## Next steps

New and changed company names are now tidied as they arrive, and malformed org numbers are kept out.

- [Transformations and validation](../guide/validation-and-lookups.md): every transformation and rule.
- [Enriching records from an external API](enriching-records-from-an-api.md): add data a record doesn't have yet.

---

[← Back to tutorials](README.md)
