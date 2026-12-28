# Loading Grein data into a Fabric lakehouse

A Microsoft Fabric notebook that copies the golden company records into a Delta table in a lakehouse, and on later runs loads only the companies that changed. It uses the REST API's Parquet export, and the table itself serves as the watermark, so there's no state to keep anywhere else.

## What you need

- A Fabric workspace with a lakehouse, and permission to create notebooks.
- An [API key](../guide/api-keys.md) (the **Viewer (read only)** role is enough), ideally stored as a secret in Azure Key Vault.
- The Company data from [Your first golden record](first-golden-record.md).

> [!TIP]
> To get the data into a table without writing code, use a Dataflow Gen2 with the [OData feed](../guide/odata.md#connecting-from-microsoft-fabric) instead. A notebook gives you more control over incremental loads.

## 1. Create the notebook

Create a notebook, attach it to your lakehouse and paste this into the first cell. Fill in your Key Vault's address and the secret's name.

```python
import os
from datetime import timedelta

import requests
from delta.tables import DeltaTable
from pyspark.sql import functions as F

GREIN_URL = "https://app.grein.se"
API_KEY = notebookutils.credentials.getSecret("https://<your-vault>.vault.azure.net/", "grein-api-key")
ENTITY = "company"
TABLE = f"grein_{ENTITY}"

# Only fetch records changed since the last load (minus 5 minutes of overlap).
params = {"source": "merged"}
if spark.catalog.tableExists(TABLE):
    last = spark.table(TABLE).agg(F.max("_updated_at")).first()[0]
    if last is not None:
        params["since"] = (last - timedelta(minutes=5)).isoformat() + "Z"

r = requests.get(f"{GREIN_URL}/api/v1/{ENTITY}/export", params=params,
                 headers={"Authorization": f"Bearer {API_KEY}"}, timeout=300)
if r.status_code == 404:
    print("No changes")
else:
    r.raise_for_status()
    # Save the file in the lakehouse, then let Spark read it with its own column types.
    os.makedirs("/lakehouse/default/Files/grein", exist_ok=True)
    with open(f"/lakehouse/default/Files/grein/{ENTITY}.parquet", "wb") as f:
        f.write(r.content)
    df = spark.read.parquet(f"Files/grein/{ENTITY}.parquet")

    if not spark.catalog.tableExists(TABLE):
        df.write.format("delta").saveAsTable(TABLE)
    else:
        (DeltaTable.forName(spark, TABLE).alias("t")
            .merge(df.alias("s"), "t._record_id = s._record_id")
            .whenMatchedUpdateAll()
            .whenNotMatchedInsertAll()
            .execute())
    print(f"Loaded {df.count()} records")
```

Each run follows the same loop:

![Each run reads max(_updated_at) from grein_company, fetches the records changed since then as a Parquet file, and merges it into the table on _record_id; a 404 means there are no changes.](../images/tutorial-fabric-watermark-loop.svg)

## 2. Run it

The first run creates the table `grein_company` with every company. Later runs ask only for the companies changed after the newest `_updated_at` in the table, minus five minutes.

To see it work, change a company in Grein, for example Kustbageriet AB's employee count, wait for the merge (usually within half a minute), and run the notebook again. It loads Kustbageriet AB and updates its row in the table. Because of the five-minute overlap, it also reloads the companies changed shortly before the previous load's newest one (at least that one), which the merge on `_record_id` makes harmless. When no record matches at all, the export returns `404` and the notebook prints `No changes`.

## 3. Schedule it

Add the notebook to a data pipeline, or use the notebook's **Schedule** setting, to run it as often as you need.

## Things to know

- The five-minute overlap catches changes that were still being saved during the previous load, which can carry a slightly earlier timestamp than records that load already received.
- Spark returns the highest `_updated_at` without a time zone, in the session time zone (UTC unless you've changed it), which is why the script adds `Z`.
- The last file stays under `Files/grein` in the lakehouse, which helps when you need to check what a run loaded.
- Incremental exports don't include deleted companies. Drop the table now and then (for example weekly) to force a full reload that removes them, or delete the ones that the REST API [lists as deleted](../guide/api.md#list-deleted-records).
- A new field adds a column to the export. Drop the table, or turn on schema evolution for the merge, so the table gets the new column.
- The export is a single file. For entity types with millions of records the first full load takes a while; later incremental loads are small.

## Next steps

- [Analysing a Parquet export](analysing-a-parquet-export.md) describes the columns in the file.
- [Keeping another system in sync](keeping-another-system-in-sync.md) explains the watermark pattern.

---

[← Back to tutorials](README.md)
