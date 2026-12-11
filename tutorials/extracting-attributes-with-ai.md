# Extracting Attributes with AI

The CRM sample data has a free-text description for each company. In this tutorial you set up an AI extraction: an enrichment that has an AI model read those descriptions and fill in two structured fields, the industry and the year the company was founded. Once it is set up, it also does this for every new or changed description.

**You need:**

- The Company entity type and the CRM data from [Your First Golden Record](first-golden-record.md).
- A plan that includes enrichments and the external AI features, and an AI model connected under **Settings > External AI Model** (see [Setup](../guide/ai-query.md#setup)).
- The **admin** role.

> [!WARNING]
> The descriptions are sent to the AI provider your workspace has connected. That's fine for this sample data. Check your data policies before you do the same with real data.

## 1. Prepare the fields

On the **Company** schema page, add a **text** field **Industry** (`industry`) and a **number** field **Founded year** (`founded_year`) with 0 decimal places. Give **Industry** the description *A short English term, such as Software or Logistics*: the AI model reads field descriptions too.

## 2. Describe what to extract

Click **Enrichments** in the sidebar, then **+ New enrichment**, and fill in:

| Setting | Value |
|---|---|
| Display name | Industry and founding year |
| Kind | AI extraction |
| Instructions | *Extract the company's industry as a short English term (for example "Software" or "Logistics") and the year the company was founded.* |
| Entity type | Company |
| Text | Description |
| Run on changes in | CRM |
| Source | Create a new source: **AI extraction** (`ai_extraction`) |
| Fields to fill | Industry, Founded year |

Keeping AI output in a source of its own means you can always tell it apart from imported data. New sources come last in priority, so its values only fill gaps and never override a value from the CRM or the ERP.

## 3. Try it out

Under **Try it out**, click **Try on 5 records**. Up to five descriptions are sent to the model, and the table shows what it extracted, for example:

| Description | → Industry | → Founded year |
|---|---|---|
| Nordlys Analytics was founded in 2014 and builds reporting dashboards… | Software | 2014 |
| Family-run bakery started in 1987… | Bakery | 1987 |

If the results aren't what you want, for example industries that are too specific, adjust the instructions and try again. Nothing is saved until you click **Create enrichment**, and each try uses tokens on your AI provider account.

> **Screenshot:** The Try it out table with descriptions, industries and founding years.
> <!-- screenshot: images/tutorial-extracting-preview.png -->

## 4. Save it

Leave **Also run for the records that already exist** ticked, and click **Create enrichment**. The six companies are queued, and the AI model reads their descriptions in the background; with six records, that takes a few seconds. The **Queued** column on the Enrichments page counts down to 0. Switch the Company data grid to the **AI extraction** source to see the results, and to **Merged results** to see them in the golden records.

From now on, when a company's description changes in the CRM, by an import, an edit or the REST API, the enrichment runs for it again. Saving a company without changing its description doesn't call the model. To redo every company with better instructions, change the instructions, save, and click **Run for all existing records** on the enrichment's edit page.

## Next steps

- [AI Extraction](../guide/ai-extraction.md) in the guide covers when it runs, failures and limitations.
- [Enriching Records from an API](enriching-records-from-an-api.md) shows the other kinds of enrichment, which can run on the AI extraction's results.
- [Asking Questions in Plain Language](asking-questions-in-plain-language.md)

---

[← Back to tutorials](README.md)
