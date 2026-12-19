# Analysing Grein data in Excel

Excel reads the [OData feed](../guide/odata.md) directly, so you get a table of golden records that updates when you refresh: no exports, no copying. A golden record is the one merged row per company, built from everything your sources know about it. Setting this up takes about five minutes.

## What you need

- Excel for Microsoft 365 on Windows. Excel for Mac has the same feature under different menu names.
- An [API key](../guide/api-keys.md) with the **Viewer (read only)** role and the lowest sensitivity level that covers the data you need. If you aren't an admin, ask one to create it.
- The Company data from [Your first golden record](first-golden-record.md), or any entity type of your own.

## 1. Connect

1. On the **Data** tab, choose **Get Data → From Other Sources → From OData Feed**.
2. Enter `https://app.grein.se/odata/v1` and click **OK**.
3. Excel asks how to sign in. Choose **Basic** in the list on the left, enter `api` as the user name and paste the API key as the password. Grein reads only the password, so any user name works. Click **Connect**.

## 2. Load a table

The Navigator lists one table per entity type the key can see. Select **company** and click **Load**. The companies appear as an Excel table: one row per company, with the columns `_record_id`, `_created_at`, `_updated_at` and `_version` first, then one column per field. An amount field gets a second column for its currency, so `annual_revenue` comes with `annual_revenue_currency`.

To leave out columns or rows before loading, click **Transform Data** instead of **Load**, remove what you don't need in Power Query, and click **Close & Load**.

## 3. Use it

The data is an ordinary Excel table, so PivotTables, charts and `XLOOKUP` formulas work on it as usual. For example, insert a PivotTable (**Insert → PivotTable**) with `country` in **Rows** and `employees` in **Values** to see the headcount per country.

## 4. Refresh

Click **Data → Refresh All** whenever you want the latest golden records. To refresh every time the workbook opens, open **Data → Queries & Connections**, right-click the query, choose **Properties** and tick **Refresh data when opening the file**.

## Things to know

- The key stays on your computer. Excel saves it in your own data source settings, not in the workbook, so a colleague who opens the workbook is asked for their own key.
- The key decides what you see. Entity types and fields above its [sensitivity level](../guide/sensitivity.md) are left out.
- The feed is read-only. Changes you make in the Excel table don't go back to Grein, and the next refresh overwrites them. To load changes, use [Import data](../guide/importing-data.md): you can copy cells in Excel and paste them on the import page.
- Reference fields hold record IDs. To show the referenced record's name, load both tables and use `XLOOKUP` on `_record_id`, or merge the queries in Power Query.

## Next steps

- [Power BI with incremental refresh](power-bi-incremental-refresh.md) uses the same feed for large tables.

---

[← Back to tutorials](README.md)
