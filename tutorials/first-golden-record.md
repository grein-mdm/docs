# Your first golden record

You load company data from two systems, a CRM and an ERP, that overlap and disagree. Grein combines them into one golden record per company: the one row per company you'd want in your dimension table. It takes about 15 minutes, and the other tutorials build on the entity type and sources you create here.

## What you need

- The admin role in a workspace.
- The sample files [companies-crm.csv](data/companies-crm.csv) and [companies-erp.csv](data/companies-erp.csv).

## 1. Create the entity type

An entity type is the table you're mastering, here Company.

1. In the sidebar, under **Configure**, click **Schemas**.
2. Click **New Entity Type**.
3. Enter `Company` as the **Display Name**. The **Slug** fills in as `company`.
4. Leave **Auto-merge** ticked, so Grein recalculates golden records whenever source data changes.
5. Click **Create Entity Type**. The Company schema page opens.

## 2. Add the fields

For each row in this table, click **Add Field**, fill in the form and click **Create Field**. Set the **API name** exactly as shown: the sample files' column headers and the other tutorials use it.

| Display Name | API name | Field Type | Also set |
|---|---|---|---|
| Org number | `org_number` | text | Tick **Unique**. |
| Company name | `company_name` | text | |
| Country | `country` | Country (under Lookup) | |
| City | `city` | text | |
| Phone | `phone` | Phone Number (under Custom) | |
| Employees | `employees` | number | Under **Format**, click **Add** and set **Decimal Places** to `0`, then click **Done**. |
| Annual revenue | `annual_revenue` | amount | |
| Description | `description` | text | |

Org number is the unique key: two rows with the same org number, from any source, describe the same company.

![The Company schema page with the tutorial's eight fields.](../images/tutorial-first-golden-record-schema.png)

## 3. Create two sources

A source is one system that sends you data. Each keeps its own values for every record, side by side.

1. In the sidebar, under **Configure**, click **Sources**.
2. Under **Add source**, enter `CRM` as the **Display name**. The **Slug** fills in as `crm`.
3. Click **Add source**.
4. Do the same for `ERP`.

New sources go to the bottom of the list, so CRM now ranks above ERP. By default, when the two disagree, the higher source wins.

## 4. Import the CRM data

1. In the sidebar, under **Tools**, click **Import data**.
2. Choose **Company** as the **Entity type** and **CRM** as the **Destination**.
3. Drag `companies-crm.csv` onto the text area, or pick it under **Or choose a file**. Every column is mapped to its field, because the headers match the API names.
4. Click **Preview**. The summary reads 6 rows, 6 valid.
5. Click **Confirm import**.

Grein opens the Company records in the CRM source, with the message "Import finished: 6 created."

The file has country names (`Sweden`, `Denmark`). The Country field stores the ISO code, so they're saved as `SE` and `DK`.

![The Import page with companies-crm.csv mapped to the Company fields and a preview of 6 rows, all valid.](../images/tutorial-first-golden-record-import.png)

## 5. Import the ERP data

Repeat step 4 with `companies-erp.csv` and **ERP** as the **Destination**. The message reads "Import finished: 1 created, 5 updated."

This file disagrees with the CRM: it writes Nordlys Analytics' name in capitals and has 45 employees instead of 42. It has revenue figures the CRM lacks, and one company, Ljusdal Trä AB, that the CRM doesn't have at all.

## 6. Look at the golden records

1. In the source menu above the grid, choose **Merged results**.
2. Click the number in the **#** column of Nordlys Analytics AB. The row expands to show what each source holds for it, with the values that won highlighted.

If the grid is empty, or a record's number has an amber edge, merging hasn't caught up yet: reload after a few seconds.

| Company | What you see |
|---|---|
| Nordlys Analytics AB | Name and employees (42) from the CRM, which ranks higher. Annual revenue from the ERP, the only source that has it. |
| Suomi Pixel Oy | Only in the CRM, so no annual revenue. |
| Ljusdal Trä AB | Only in the ERP, so no city or phone. |

![The CRM's and the ERP's rows for org number 556100-0001 merge into one golden record: company name and employees from the CRM, which ranks higher, and annual revenue from the ERP, the only source with a value.](../images/tutorial-first-golden-record-merge.svg)

![Nordlys Analytics AB expanded in Merged results: the CRM and ERP rows, and the merged row built from them.](../images/tutorial-first-golden-record-merged.png)

## 7. Change how a conflict is resolved

Source priority is only the default. Each field has its own survivorship rule, the rule that picks the golden value when sources disagree. Try it on Employees:

1. In the sidebar, under **Configure**, click **Schemas**, then **Schema** next to Company.
2. Click **Edit** next to **Employees**.
3. Under **Data Processing**, click **Add**.
4. Set **Survivorship Rule** to **Average** and click **Done**.
5. Click **Save**.

Because Company has auto-merge on, Grein recalculates the golden records in the background. Open Company in **Merged results** after a few seconds: Nordlys Analytics now shows 44 employees, the average of 42 and 45 (43.5) shown with 0 decimal places. Set the rule back to **Source Priority** if you want the other tutorials' numbers to match.

## Next steps

Company now holds one golden record per company, built from two sources that disagree.

- [Fixing incomplete records](fixing-incomplete-records.md): what happens when a source sends a row without the unique key.
- [Survivorship rules](../guide/merging.md#survivorship-rules): every rule and when to use it.

---

[← Back to tutorials](README.md)
