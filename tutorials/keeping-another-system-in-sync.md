# Keeping another system in sync

Most integrations with Grein have the same shape: copy the golden records into another system, such as a data warehouse, a web shop or a reporting database, and keep that copy current. You build that pattern as a short Python script that syncs companies into a local SQLite database. The same steps work in any language and for any destination.

## What you need

- The [Python quickstart](api-quickstart-python.md) working, with `GREIN_URL` and `GREIN_API_KEY` set.
- The Company entity type and its data from [Your first golden record](first-golden-record.md).

## The pattern

It's the incremental load you'd build for any source table, with Grein's `updatedAt` as the change column.

1. Remember where you got to. After each run, store the highest `updatedAt` you received: your watermark.
2. Ask only for what changed. On the next run, request `?source=merged&since=<watermark minus 5 minutes>`. The overlap catches changes that were still being saved during the previous run.
3. Write by ID. Insert or update each record in the destination by its `id`, so a record that arrives twice is written twice and does no harm.
4. Remove what's gone. Deleted records aren't among the changes; ask for them with `/company/deleted?since=…` and delete them by `id`.

The first run has no watermark, so it fetches everything: that's the full load.

![Each run reads the watermark, asks the REST API for merged companies changed since then, writes them by id and saves the highest updatedAt as the new watermark; a full load also deletes the rows that weren't returned.](../images/tutorial-sync-loop.svg)

## The script

Save this as `sync_companies.py`:

```python
import json
import os
import sqlite3
from datetime import datetime, timedelta

import requests

BASE = os.environ["GREIN_URL"].rstrip("/") + "/api/v1"
HEADERS = {"Authorization": f"Bearer {os.environ['GREIN_API_KEY']}"}
FULL_RELOAD = os.environ.get("FULL_RELOAD") == "1"

db = sqlite3.connect("companies.db")
db.execute("CREATE TABLE IF NOT EXISTS company (id INTEGER PRIMARY KEY, updated_at TEXT, data TEXT)")
db.execute("CREATE TABLE IF NOT EXISTS sync_state (name TEXT PRIMARY KEY, watermark TEXT)")

row = db.execute("SELECT watermark FROM sync_state WHERE name = 'company'").fetchone()
params = {"source": "merged", "pageSize": 200}
if row and not FULL_RELOAD:
    watermark = datetime.fromisoformat(row[0].replace("Z", "+00:00"))
    params["since"] = (watermark - timedelta(minutes=5)).isoformat()

seen, highest, page = set(), row[0] if row else None, 1
while True:
    r = requests.get(f"{BASE}/company", headers=HEADERS, params={**params, "page": page})
    r.raise_for_status()
    body = r.json()
    for rec in body["data"]:
        db.execute("INSERT OR REPLACE INTO company (id, updated_at, data) VALUES (?, ?, ?)",
                   (rec["id"], rec["updatedAt"], json.dumps(rec)))
        seen.add(rec["id"])
        highest = max(highest or rec["updatedAt"], rec["updatedAt"])
    if page >= body["totalPages"]:
        break
    page += 1

if "since" in params:  # what was deleted since the last run
    page = 1
    while True:
        r = requests.get(f"{BASE}/company/deleted", headers=HEADERS,
                         params={"since": params["since"], "pageSize": 200, "page": page})
        r.raise_for_status()
        body = r.json()
        db.executemany("DELETE FROM company WHERE id = ?", [(rec["id"],) for rec in body["data"]])
        if page >= body["totalPages"]:
            break
        page += 1
else:  # a full load: anything we didn't see has been deleted
    db.execute("DELETE FROM company WHERE id NOT IN (SELECT value FROM json_each(?))",
               (json.dumps(list(seen)),))

if highest:
    db.execute("INSERT OR REPLACE INTO sync_state (name, watermark) VALUES ('company', ?)", (highest,))
db.commit()
print(f"Synced {len(seen)} companies, watermark {highest}")
```

Run it a few times. The first run copies every company; later runs copy only what changed, often nothing, and remove the companies that were deleted. Run it with `FULL_RELOAD=1` to load everything again, for example after you have added a field.

Before you schedule it, add the `429` handling from the [quickstart](api-quickstart-python.md), so a busy period doesn't fail the run.

## Choosing between the API, Parquet and OData

| You want to… | Use |
|---|---|
| Sync into your own code or database | The REST API, as above. |
| Load large tables in one request, for example into a lakehouse | The [Parquet export](../guide/api.md#export-records-as-parquet), which takes the same `since` parameter. See [Loading Grein data into a Fabric lakehouse](loading-into-a-fabric-lakehouse.md). |
| Report on the data in Power BI, Excel or Fabric | The [OData feed](../guide/odata.md). See [Power BI with incremental refresh](power-bi-incremental-refresh.md). |

## Next steps

You have an incremental sync that copies only changed golden records and removes deleted ones.

- [Incremental sync](../guide/api.md#incremental-sync): every change that counts as an update, including the ones Grein makes by itself.
- [Scheduling a nightly file upload](scheduling-a-nightly-upload.md): the other direction, from a system into Grein.

---

[← Back to tutorials](README.md)
