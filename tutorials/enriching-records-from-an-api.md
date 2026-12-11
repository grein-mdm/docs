# Enriching Records from an External API

An enrichment can call a web service when a record is saved and copy values from the response into the record. In this tutorial you use the free [REST Countries](https://restcountries.com) service to fill in the region of each company's country.

**You need:** the Company entity type from [Your First Golden Record](first-golden-record.md), the **admin** role, and a plan that includes enrichments.

> [!NOTE]
> REST Countries is a free third-party service, used here because it needs no account. Grein has no control over it; if it's unavailable, try the same steps with any JSON API you have access to.

## 1. Add the target fields

On the **Company** schema page, add two **text** fields: **Region** (`region`) and **Subregion** (`subregion`).

## 2. Create the enrichment

1. Click **Enrichments** in the sidebar, then **+ New enrichment**.
2. **Display name:** *Region from country*.
3. **Kind:** Custom API.
4. Under **Input**, **Entity type:** Company. **Value:** Country.
5. **Method:** GET. **URL template:**

   ```text
   https://restcountries.com/v3.1/alpha/{value}?fields=region,subregion
   ```

   `{value}` is replaced by the record's country code, for example `SE`.

## 3. Test the call

Under **Test your API call**, enter `SE` as the **Value** and click **Send test**. The response looks something like this:

```json
{ "region": "Europe", "subregion": "Northern Europe" }
```

> **Screenshot:** The Test your API call panel with SE as the sample value and the JSON response.
> <!-- screenshot: images/tutorial-enriching-test.png -->

## 4. Choose the target

Under **Target**, choose **Create a new source** with the name *REST Countries* and slug `restcountries`.

Then, under **Fields**, click **+ Add mapping** twice:

| JSON path | Target field |
|---|---|
| `region` | Region |
| `subregion` | Subregion |

If your test response was a list (it starts with `[`), use `0.region` and `0.subregion` instead.

Leave **Also run for the records that already exist** checked, and save the enrichment.

## 5. Run it

Because **Also run for the records that already exist** was checked, the companies you imported earlier are enriched in the background, a batch at a time. After a minute or so, open **Company** under **Data** and switch to the **REST Countries** source: each company has its region and subregion.

From now on the enrichment runs whenever a company is saved in the web interface, written through the [REST API](../guide/api.md) or imported. Add a new company in the empty row at the bottom of the Manual entry source: org number `556100-0010`, name *Test Company AB*, country `FI`. When the row is saved, the enrichment runs, and the **REST Countries** source shows region *Europe* and subregion *Northern Europe*. Shortly afterwards, the values are merged into the golden record too.

If you add mappings later, use **Run for all existing records** on the enrichment's edit page to fill them in for the records already enriched (**Run for records not yet enriched** would skip them). See [Running an enrichment for existing records](../guide/validation-and-lookups.md#running-an-enrichment-for-existing-records).

## Next steps

- [Enrichments](../guide/validation-and-lookups.md#enrichments) in the guide covers the built-in enrichments, POST requests, headers for authenticated APIs and timeouts.
- [Extracting Attributes with AI](extracting-attributes-with-ai.md)

---

[← Back to tutorials](README.md)
