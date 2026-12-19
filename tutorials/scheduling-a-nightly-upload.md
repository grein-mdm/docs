# Scheduling a nightly file upload

Many systems can export a CSV file but can't call an API. You write a PowerShell script that uploads such a file to Grein, and schedule it to run every night with Windows Task Scheduler.

## What you need

- Windows with PowerShell 7 or later (`pwsh`).
- An [API key](../guide/api-keys.md) with the Editor role.
- The Company entity type and the ERP source from [Your first golden record](first-golden-record.md).
- A file to upload. To try it out, save [companies-erp.csv](data/companies-erp.csv) as `C:\Exports\companies.csv`.

## 1. Write the upload script

Save this as `C:\Scripts\Upload-Companies.ps1`:

```powershell
$ErrorActionPreference = 'Stop'
$file   = 'C:\Exports\companies.csv'
$url    = 'https://app.grein.se/api/v1/company/upload'
$key    = [Environment]::GetEnvironmentVariable('GREIN_API_KEY', 'User')
$log    = 'C:\Scripts\upload-companies.log'

$result = Invoke-RestMethod -Method Post -Uri $url `
    -Authentication Bearer -Token (ConvertTo-SecureString $key -AsPlainText -Force) `
    -Form @{ file = Get-Item $file; source = 'erp' } `
    -MaximumRetryCount 3 -RetryIntervalSec 60

$line = '{0:u}  created {1}, updated {2}, skipped {3}' -f (Get-Date), $result.created, $result.updated, $result.skipped
Add-Content $log $line
foreach ($e in $result.errors) { Add-Content $log "  row $($e.row): $($e.messages -join '; ')" }
```

The upload endpoint matches each row to an existing record by the unique key, so every run updates the companies that are already there and creates the new ones. Column headers must be the fields' API names (`org_number`, `company_name`, …); other columns are ignored. Rows that fail validation are skipped and listed in the log, and the rest are loaded.

Files can be up to 50 MB, and Parquet files work too. See [Upload a file](../guide/api.md#upload-a-file).

## 2. Store the key

Run this once, as the Windows user that will run the task:

```powershell
[Environment]::SetEnvironmentVariable('GREIN_API_KEY', 'mdm_...', 'User')
```

The key stays out of the script, so you can share the script or keep it in version control. Give the integration a key of its own with a recognisable label, such as `ERP nightly upload`: its changes then appear as `API — ERP nightly upload` in each record's history.

## 3. Try it

```powershell
pwsh -File C:\Scripts\Upload-Companies.ps1
Get-Content C:\Scripts\upload-companies.log
```

If you imported the same file in the first tutorial, the log reads `created 0, updated 0, skipped 0`: rows whose values haven't changed aren't counted. Change an employee count in the file and run it again to see `updated 1`.

## 4. Schedule it

```powershell
$action  = New-ScheduledTaskAction -Execute 'pwsh.exe' -Argument '-NoProfile -File C:\Scripts\Upload-Companies.ps1'
$trigger = New-ScheduledTaskTrigger -Daily -At 2am
Register-ScheduledTask -TaskName 'Grein company upload' -Action $action -Trigger $trigger
```

The task runs as your user, so it can read the key you stored in step 2. Pick a time after the source system's export has finished.

> [!NOTE]
> An upload only creates and updates. A company that disappears from the file keeps its ERP values in Grein. To remove them, [delete](../guide/api.md#delete-a-record) the company's ERP values through the API.

## Next steps

The ERP file now reaches Grein every night without anyone touching it.

- [API quickstart: PowerShell](api-quickstart-powershell.md): the JSON endpoints, for when you need more control than a file upload.
- [Fixing incomplete records](fixing-incomplete-records.md): handle rows that arrive without their unique key.

---

[← Back to tutorials](README.md)
