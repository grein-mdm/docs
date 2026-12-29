# Extracting attributes with AI

The CRM sample data has a free-text description of each company. You set up an AI extraction, an enrichment that has your AI model read each description and fill two structured fields: the industry and the year the company was founded. Once it's set up, it does the same for every new or changed description.

## What you need

- The Company entity type and the CRM data from [Your first golden record](first-golden-record.md).
- The admin role.
- A plan that includes enrichments and external AI, and an AI model connected under **External AI Model** in **Settings** (see [Setup](../guide/ai-query.md#setup)).

> [!WARNING]
> The descriptions are sent to the AI provider your workspace is connected to. That's fine for the sample data; check your data policies before you do the same with real data.

## 1. Add the fields to fill

On the Company schema page, add two fields:

| Display Name | API name | Field Type | Also set |
|---|---|---|---|
| Industry | `industry` | text | **Description**: `A short English term, such as Software or Logistics` |
| Founded year | `founded_year` | number | Under **Format**, **Decimal Places** `0` |

The model reads each field's name, type and description, so a good description steers what it writes.

## 2. Set up the extraction

1. In the sidebar, under **Configure**, click **Enrichments**, then **New enrichment**.
2. Under **Basic**, enter `Industry and founding year` as the **Display name**.
3. Under **Kind**, choose **AI extraction**.
4. Under **Entity type**, choose **Company**.
5. Under **Target source**, choose **Create a new source** and enter `AI extraction` as the **Source display name**.
6. Click **Next**.
7. Under **Input**, choose **Description** as the **Text**, and **CRM** under **Run on changes in**.
8. Under **Settings**, enter these **Instructions**:

   ```text
   Extract the company's industry as a short English term (for example "Software" or "Logistics") and the year the company was founded.
   ```
9. Under **Fields to fill**, tick **Industry** and **Founded year**.

The AI output goes to a source of its own, so you can always tell it apart from imported data. New sources rank last, so its values fill gaps and never override a value from the CRM or the ERP.

## 3. Try it out

Under **Try it out**, click **Try on 5 records**. Grein sends five random descriptions to the model, without saving anything, and shows what it extracted:

| Description | → Industry | → Founded year |
|---|---|---|
| Nordlys Analytics was founded in 2014 and builds reporting dashboards… | Software | 2014 |
| Family-run bakery started in 1987… | Bakery | 1987 |

If the results aren't what you want, for example industries that are too specific, change the instructions and try again. Each try uses tokens on your AI provider's account; the count is shown above the table.

![Try it out after Try on 5 records: five descriptions next to the extracted industry and founding year, and the tokens used.](../images/tutorial-extracting-preview.png)

## 4. Run it

Leave **Also run for the records that already exist** ticked and click **Create enrichment**.

Grein queues the six companies, and the model reads their descriptions in the background; with six records, that takes a few seconds. The **Queued** column on the Enrichments page counts down to 0. Open Company and choose **AI extraction** in the source menu to see what the model wrote, or **Merged results** to see it in the golden records.

![The Company grid in Merged results with Industry and Founded year filled in for every company with a description.](../images/tutorial-extracting-results.png)

From now on, when a company's description changes in the CRM, by an import, an edit or the REST API, the model reads it again. Saving a company without changing its description doesn't call the model. To redo every company with better instructions, change the instructions, click **Save changes**, then **Run for all existing records**.

## Next steps

Industry and founding year now fill themselves in from free text, and stay current as descriptions change.

- [AI extraction](../guide/ai-extraction.md): when it runs, what happens on failures, and its limits.
- [Asking questions in plain language](asking-questions-in-plain-language.md): ask about industries and founding years.

---

[← Back to tutorials](README.md)
