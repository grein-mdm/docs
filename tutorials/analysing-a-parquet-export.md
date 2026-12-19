# Analysing a Parquet export

The REST API exports an entity type as one [Apache Parquet](https://parquet.apache.org) file: compact, typed, and read directly by DuckDB, pandas, Polars, Spark and most BI tools. In this tutorial you download the golden company records, query them with DuckDB, pandas and Polars, and send a change back the same way.

## What you need

- An [API key](../guide/api-keys.md). The **Viewer (read only)** role is enough for steps 1 and 2; step 3 writes, so it needs an **Editor** key.
- The Company data from [Your first golden record](first-golden-record.md).
- At least one of the tools below.

## 1. Download the file

```bash
curl -s -G "$GREIN_URL/api/v1/company/export" \
  -H "Authorization: Bearer $GREIN_API_KEY" \
  --data-urlencode "source=merged" \
  -o company.parquet
```

`source=merged` gives you the golden records: one merged row per company, the version you'd load into a dimension table. The export takes the same parameters as listing records: `source=crm` for one source's values only, `since=` for the records changed after a point in time, and any field as a filter, for example `country=SE`. When nothing matches, the export returns `404` instead of an empty file. See [Export records as Parquet](../guide/api.md#export-records-as-parquet).

The file has the columns `_record_id`, `_created_at` and `_updated_at`, then one column per field, named after the field's API name (`org_number`, `company_name`, `employees` and so on). Amount and unit fields are text, with the currency first and the unit last (`SEK 38500000`, `12.5 kg`). Reference fields hold the referenced record's ID.

## 2a. Query it with DuckDB

[DuckDB](https://duckdb.org) queries a Parquet file in place, with SQL:

```sql
SELECT country, count(*) AS companies, sum(employees) AS employees
FROM 'company.parquet'
GROUP BY country
ORDER BY employees DESC;
```

Split an amount into currency and number:

```sql
SELECT company_name,
       split_part(annual_revenue, ' ', 1)                  AS currency,
       CAST(split_part(annual_revenue, ' ', 2) AS DOUBLE) AS revenue
FROM 'company.parquet'
WHERE annual_revenue IS NOT NULL;
```

## 2b. Load it into pandas

```python
import pandas as pd  # pip install pandas pyarrow

df = pd.read_parquet("company.parquet")
df[["currency", "revenue"]] = df["annual_revenue"].str.split(" ", expand=True)
df["revenue"] = pd.to_numeric(df["revenue"])
print(df.groupby("currency")["revenue"].sum())
```

## 2c. Load it into Polars

```python
import polars as pl  # pip install polars

df = pl.read_parquet("company.parquet")
print(df.filter(pl.col("employees") > 50).select("company_name", "city", "employees"))
```

## 3. Send a Parquet file back

Upload works with Parquet too. Change a value in pandas (continuing from step 2b), save the changed row with its key, and upload the file to a source:

```python
suomi = df["company_name"] == "Suomi Pixel Oy"
df.loc[suomi, "employees"] = 11
df.loc[suomi, ["org_number", "employees"]].to_parquet("changes.parquet", index=False)
```

```bash
curl -s "$GREIN_URL/api/v1/company/upload" \
  -H "Authorization: Bearer $GREIN_API_KEY" \
  -F "source=crm" -F "file=@changes.parquet"
```

Grein matches rows on the unique key, `org_number`, and writes only the columns in the file, so this changes Suomi Pixel Oy's employee count in the CRM and leaves its other fields alone. Columns that aren't fields, such as `_record_id`, are ignored. Upload only the rows you changed: every row in the file is written to the source, so uploading the whole export would copy golden values into the CRM. A Parquet upload takes up to 100,000 rows. You can also drop a Parquet file on the [Import data](../guide/importing-data.md#parquet-files) page.

## Next steps

- [Loading Grein data into a Fabric lakehouse](loading-into-a-fabric-lakehouse.md) uses the same export to load only what changed.

---

[← Back to tutorials](README.md)
