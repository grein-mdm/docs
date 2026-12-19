# Tutorials

Short, step-by-step walkthroughs of common tasks in Grein. Each one gets you to a working result and then points to the [guide](../README.md#guide) for the details.

## Sample data

Most tutorials use the same small dataset: six companies from a CRM and six from an ERP, which overlap and disagree with each other. Start with [Your first golden record](first-golden-record.md), which sets it up; the other tutorials can then be followed in any order.

| File | Used in |
|---|---|
| [companies-crm.csv](data/companies-crm.csv) | Your first golden record |
| [companies-erp.csv](data/companies-erp.csv) | Your first golden record, Scheduling a nightly file upload |
| [companies-crm-update.csv](data/companies-crm-update.csv) | Fixing incomplete records |
| [companies-messy.csv](data/companies-messy.csv) | Cleaning data on the way in |

## Getting started

- [Your first golden record](first-golden-record.md): an entity type, two sources, two imports and the merged result.
- [Fixing incomplete records](fixing-incomplete-records.md): accept rows without a unique key and attach them to the right record.

## Data quality and enrichment

- [Cleaning data on the way in](cleaning-data-on-the-way-in.md): transformations and validation rules.
- [Enriching records from an external API](enriching-records-from-an-api.md): fill in fields from a web service.
- [Extracting attributes with AI](extracting-attributes-with-ai.md): turn free text into structured fields.
- [Asking questions in plain language](asking-questions-in-plain-language.md): natural language query.

## REST API

- API quickstart in [Python](api-quickstart-python.md), [Node.js](api-quickstart-nodejs.md), [PowerShell](api-quickstart-powershell.md), [C#](api-quickstart-csharp.md) or [curl](api-quickstart-curl.md): list entity types, write records, read changes.
- [Keeping another system in sync](keeping-another-system-in-sync.md): incremental sync with a watermark.
- [Scheduling a nightly file upload](scheduling-a-nightly-upload.md): upload a CSV file every night with PowerShell and Task Scheduler.

## Parquet

- [Analysing a Parquet export](analysing-a-parquet-export.md): download records and query them with DuckDB, pandas or Polars.
- [Loading Grein data into a Fabric lakehouse](loading-into-a-fabric-lakehouse.md): incremental loads into a Delta table.

## Reporting (OData)

- [Power BI with incremental refresh](power-bi-incremental-refresh.md): refresh only the records that changed.
- [Analysing Grein data in Excel](analysing-in-excel.md): load golden records into a workbook and refresh them.

## Governance

- [Restricting sensitive fields](restricting-sensitive-fields.md): sensitivity labels in the UI, the API and reports.
- [Answering an auditor](answering-an-auditor.md): record history, change exports and the privileged action log.

---

[← Back to overview](../README.md)
