# API quickstart: curl

The quickest way to try the [REST API](../guide/api.md) from a terminal: list your entity types, write two companies and read back the golden records that changed. The same steps are available as a script in [Python](api-quickstart-python.md), [Node.js](api-quickstart-nodejs.md), [PowerShell](api-quickstart-powershell.md) and [C#](api-quickstart-csharp.md).

## What you need

- `curl`, which comes with macOS, Linux and Windows 10 or later. The examples use bash syntax; on Windows, run them in Git Bash or WSL.
- An [API key](../guide/api-keys.md) with the **Editor** role. Admins create keys under **Settings** → **API Access**. If your plan lets API keys only read, step 3 is refused with `403`.
- The Company entity type and the CRM source from [Your first golden record](first-golden-record.md). To use your own entity type, change the names in the commands.

## 1. Set the address and key

Put the address and key in environment variables, so the commands below can use them:

```bash
export GREIN_URL="https://app.grein.se"
export GREIN_API_KEY="mdm_..."
```

Every request sends the key as a bearer token. Pipe the output through [`jq`](https://jqlang.org) to make it readable.

## 2. List entity types and fields

```bash
curl -s "$GREIN_URL/api/v1/entities" \
  -H "Authorization: Bearer $GREIN_API_KEY"
```

`GET /entities` returns the entity types and fields the key is cleared to see. Their `slug` values are the names you use in URLs, request bodies and filters: here the entity type `company` and fields such as `org_number` and `employees`.

## 3. Create or update two companies

Note the time (`date -u`), then run:

```bash
curl -s -X PUT "$GREIN_URL/api/v1/company?source=crm" \
  -H "Authorization: Bearer $GREIN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '[
        {"org_number": "556100-0001", "company_name": "Nordlys Analytics AB", "employees": 44},
        {"org_number": "556100-0011", "company_name": "Granskog Data AB", "country": "SE"}
      ]'
```

A `PUT` with an array is a batch upsert into one source, here `crm`, matched on the unique field `org_number`. Nordlys Analytics AB already exists, so its CRM employee count changes from 42 to 44. Granskog Data AB is new, so it's created. Each row gets its own result: if a row fails, the response status is `207 Multi-Status`, that row's result has `error` or `errors`, and the other rows are still written.

## 4. Read the changed golden records

```bash
curl -s -G "$GREIN_URL/api/v1/company" \
  -H "Authorization: Bearer $GREIN_API_KEY" \
  --data-urlencode "source=merged" \
  --data-urlencode "since=2026-11-08T09:00:00Z" \
  --data-urlencode "pageSize=200"
```

Set `since` to a UTC time a few minutes before step 3, to allow for a difference between your clock and the server's.

A golden record is what Grein merges from all the sources that know a company: the one row per company you'd want in a dimension table. `source=merged` reads golden records, and `since` returns only the records changed after the given time. Results come in pages of up to 200 records; the response has `page`, `total` and `totalPages`, and you get the next page by adding `--data-urlencode "page=2"`.

Nordlys Analytics AB now has 44 employees in its golden record, because the CRM has priority over the ERP, and Granskog Data AB is listed as a new company.

> [!NOTE]
> Grein merges in the background, usually within half a minute of a write. If step 4 still shows the old values, try again a little later, or merge straight away: `curl -s -X POST "$GREIN_URL/api/v1/company/merge" -H "Authorization: Bearer $GREIN_API_KEY"` returns once the merge has finished.

![The history of Nordlys Analytics AB: 44 employees in the merged values, and the CRM change to 44 made by API — Quickstart.](../images/tutorial-api-quickstart-history.png)

## Next steps

- [Keeping another system in sync](keeping-another-system-in-sync.md) turns step 4 into a reliable incremental sync.
- [Analysing a Parquet export](analysing-a-parquet-export.md) downloads all golden records as one file instead of pages of JSON.
- [REST API](../guide/api.md) documents every endpoint, filter and error code. The interactive reference is at <https://app.grein.se/api/docs>.

---

[← Back to tutorials](README.md)
