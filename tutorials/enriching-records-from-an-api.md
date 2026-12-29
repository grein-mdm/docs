# Enriching records from an external API

An enrichment fills in fields a record doesn't have yet, from data it does have. You connect the free [World Bank API](https://datahelpdesk.worldbank.org/knowledgebase/articles/898590-country-api-queries) so that every company gets its country's region and income level, for existing companies and for every new or changed one.

## What you need

- The Company entity type and its data from [Your first golden record](first-golden-record.md).
- The admin role, and a plan that includes enrichments from your own APIs.

> [!NOTE]
> The World Bank API is a third-party service, used here because it needs no account or key. If it's down, follow the same steps with any JSON API you can reach. For a country's region alone you don't need a web service at all: Grein's built-in **Country details** enrichment has it.

## 1. Add the target fields

On the Company schema page, add two text fields: **Region** (`region`) and **Income level** (`income_level`).

## 2. Describe the call

An enrichment writes to a source of its own, so you can always tell its values from your systems' values. You choose that source first, then the call.

1. In the sidebar, under **Configure**, click **Enrichments**, then **New enrichment**.
2. Under **Basic**, enter `Region from country` as the **Display name**.
3. Under **Kind**, choose **Custom API**.
4. Under **Entity type**, choose **Company**.
5. Under **Target source**, choose **Create a new source** and enter `World Bank` as the **Source display name**. The **Source slug** fills in.
6. Click **Next**.
7. Under **Input**, choose **Country** as the **Value**. Leave **Run on changes in** at **Any source**.
8. Under **Request**, leave **Method** at **GET** and enter this **URL template**:

   ```text
   https://api.worldbank.org/v2/country/{value}?format=json
   ```

   Grein replaces `{value}` with the company's country code, for example `SE`.

## 3. Test the call

Under **Try it out**, enter `SE` as the **Value** and click **Send test**. The response is a list of two parts, paging details and then the country, and looks like this (shortened):

```json
[
  { "page": 1, "pages": 1, "per_page": "50", "total": 1 },
  [
    {
      "iso2Code": "SE",
      "name": "Sweden",
      "region": { "id": "ECS", "value": "Europe & Central Asia" },
      "incomeLevel": { "id": "HIC", "value": "High income" },
      "capitalCity": "Stockholm"
    }
  ]
]
```

![Try it out with SE as the value, and the World Bank API's response.](../images/tutorial-enriching-test.png)

## 4. Choose the fields to fill

1. Under **Target fields**, click **Add mapping** twice and fill in the two rows:

   | JSON path | Field |
   |---|---|
   | `1.0.region.value` | Region |
   | `1.0.incomeLevel.value` | Income level |

   A path counts from 0 and steps into the response one part at a time: `1` is the second part of the list, `0` the first country in it, then the `region` object and its `value`.
2. Leave **Also run for the records that already exist** ticked.
3. Click **Create enrichment**.

## 5. See the results

Grein enriches the existing companies in the background, a batch at a time. The **Queued** column on the Enrichments page counts down to 0. Then open Company: in **Merged results** each company has its region and income level. Choose **World Bank** in the source menu to see only what the enrichment wrote. The new source ranks last, so these values fill the empty fields in the golden records without overriding anything.

![The Company grid in Merged results with each company's region and income level.](../images/tutorial-enriching-results.png)

From now on the enrichment runs whenever a company's country is saved: in the web interface, through the [REST API](../guide/api.md) or by an import. Try it:

1. Choose **Manual entry** in the source menu.
2. In the blank row at the top of the grid (marked `*`), enter org number `556100-0010`, then name `Test Company AB` and country `FI`. Each value is saved as you leave its cell.
3. Choose **World Bank** in the source menu. Test Company AB has the region Europe & Central Asia and the income level High income, and a few seconds later the golden record has them too.

![Saving a company with country FI runs the Region from country enrichment, which asks the World Bank API for the region and income level and writes them to the World Bank source, and both sources are merged into the golden record.](../images/tutorial-enriching-flow.svg)

If you add mappings later, open the enrichment and click **Run for all existing records** to fill them in. **Run for records not yet enriched** skips the companies it has already done.

## Next steps

Every company now gets its region and income level automatically, from a service outside Grein.

- [Enrichments](../guide/enrichments.md): the built-in enrichments, POST requests, headers for APIs that need a key, and timeouts.
- [Extracting attributes with AI](extracting-attributes-with-ai.md): fill fields from free text.

---

[← Back to tutorials](README.md)
