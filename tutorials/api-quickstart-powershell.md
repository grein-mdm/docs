# API quickstart: PowerShell

A PowerShell script that lists your entity types through the [REST API](../guide/api.md), writes two companies and reads back the golden records that changed. It's the shortest path from an API key to working integration code. The same steps are available in [Python](api-quickstart-python.md), [Node.js](api-quickstart-nodejs.md), [C#](api-quickstart-csharp.md) and [curl](api-quickstart-curl.md).

## What you need

- PowerShell 7 or later (`pwsh`). Windows PowerShell 5.1 lacks the bearer token and retry options the script uses.
- An [API key](../guide/api-keys.md) with the **Editor** role. Admins create keys under **Settings** → **API Access**. If your plan lets API keys only read, step 3 is refused with `403`.
- The Company entity type and the CRM source from [Your first golden record](first-golden-record.md). To use your own entity type, change the names in the code.

## 1. Set the address and key

Keep the key out of your code by putting it in environment variables:

```powershell
$env:GREIN_URL = "https://app.grein.se"
$env:GREIN_API_KEY = "mdm_..."
```

Create `grein-quickstart.ps1` and start it with the settings every request shares: the key as a bearer token, and retries. `MaximumRetryCount` makes `Invoke-RestMethod` wait and try again when a request fails, for example with `429` because the [rate limit](../guide/api.md#rate-limiting) was hit. It also retries errors that won't go away on their own, such as `400 Bad Request`, so a mistake in a request takes a little longer to surface.

```powershell
$ErrorActionPreference = 'Stop'
$base = $env:GREIN_URL.TrimEnd('/') + '/api/v1'
$common = @{
    Authentication     = 'Bearer'
    Token              = ConvertTo-SecureString $env:GREIN_API_KEY -AsPlainText -Force
    MaximumRetryCount  = 5    # retry failed requests, such as 429 Too Many Requests
    RetryIntervalSec   = 10
}
```

Add the code from steps 2 to 4 to the end of the same file.

## 2. List entity types and fields

```powershell
# Which entity types and fields can this key see?
$entities = Invoke-RestMethod @common -Uri "$base/entities"
foreach ($et in $entities.data) {
    "{0}: {1}" -f $et.slug, ($et.fields.slug -join ', ')
}
```

`GET /entities` returns the entity types and fields the key is cleared to see. Their `slug` values are the names you use in URLs, request bodies and filters: here the entity type `company` and fields such as `org_number` and `employees`.

## 3. Create or update two companies

```powershell
# Create or update two companies in the CRM source, matched on org_number.
$started = [DateTime]::UtcNow
$rows = @(
    @{ org_number = '556100-0001'; company_name = 'Nordlys Analytics AB'; employees = 44 }
    @{ org_number = '556100-0011'; company_name = 'Granskog Data AB'; country = 'SE' }
)
$results = Invoke-RestMethod @common -Method Put -Uri "$base/company?source=crm" `
    -ContentType 'application/json' -Body (ConvertTo-Json -InputObject $rows -Depth 5)
$results | Format-List
```

A `PUT` with an array is a batch upsert into one source, here `crm`, matched on the unique field `org_number`. Nordlys Analytics AB already exists, so its CRM employee count changes from 42 to 44. Granskog Data AB is new, so it's created. Each row gets its own result: if a row fails, the response status is `207 Multi-Status`, that row's result has `error` or `errors`, and the other rows are still written.

## 4. Read the changed golden records

```powershell
# Merge now, so that the golden records include what step 3 wrote.
Invoke-RestMethod @common -Method Post -Uri "$base/company/merge" | Out-Null

# Read the golden records that changed since just before the write.
$since = $started.AddMinutes(-5).ToString('o')
$page = 1
do {
    $res = Invoke-RestMethod @common -Uri "$base/company" -Body @{
        source = 'merged'; since = $since; page = $page; pageSize = 200
    }
    $res.data | Select-Object id, company_name, employees
    $page++
} while ($page -le $res.totalPages)
```

Grein merges in the background, usually within half a minute of a write. `POST /company/merge` merges at once and returns when it has finished, so the script can read the result straight away.

A golden record is what Grein merges from all the sources that know a company: the one row per company you'd want in a dimension table. `source=merged` reads golden records, and `since` returns only the records changed after the given time. The script starts five minutes before the write, to allow for a difference between your clock and the server's. Results come in pages of up to 200 records; the loop follows `page` up to `totalPages`. For a `GET`, `Invoke-RestMethod` sends `-Body` as query parameters.

Run the script:

```powershell
pwsh ./grein-quickstart.ps1
```

Nordlys Analytics AB now has 44 employees in its golden record, because the CRM has priority over the ERP, and Granskog Data AB is listed as a new company.

![The history of Nordlys Analytics AB: 44 employees in the merged values, and the CRM change to 44 made by API — Quickstart.](../images/tutorial-api-quickstart-history.png)

## Next steps

- [Keeping another system in sync](keeping-another-system-in-sync.md) turns step 4 into a reliable incremental sync.
- [Analysing a Parquet export](analysing-a-parquet-export.md) downloads all golden records as one file instead of pages of JSON.
- [Scheduling a nightly file upload](scheduling-a-nightly-upload.md) uses PowerShell to load a file every night.
- [REST API](../guide/api.md) documents every endpoint, filter and error code. The interactive reference is at <https://app.grein.se/api/docs>.

---

[← Back to tutorials](README.md)
