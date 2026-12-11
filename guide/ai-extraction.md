# AI Extraction

AI extraction is an [enrichment](validation-and-lookups.md#enrichments) that uses an external AI model to pull structured values out of free text. For example, it can read a company description and fill in the industry and the year the company was founded, or split a free-text note into a contact name and phone number. You describe what to extract in plain language and choose the fields to fill. From then on, whenever a record's text changes, the model reads it and fills the fields in the background. The values are written to the enrichment's result source and merged into the golden record like any other source's data.

> [!NOTE]
> AI extraction used to be a page of its own, **Attribute extraction** under **Tools**, where you ran an extraction by hand. It is now a kind of enrichment, so it runs by itself when records change, and is set up under **Enrichments**. Extractions you had saved were turned into AI extraction enrichments. They are inactive, so that nothing is sent to your AI provider until you have checked them and turned them on: see [Your old extractions](#your-old-extractions).

## Before you start

Four things need to be in place before you can set up an AI extraction:

- **Enrichments must be included in your plan.** If they aren't, **Enrichments** appears in the sidebar with a lock icon.
- **External AI must be included in your plan.** AI extraction is one of the external AI features, together with [natural language query](ai-query.md).
- **An AI model must be connected.** A workspace admin connects an external AI model under **Settings > External AI Model**, with a provider, an API key and a model. See [Natural Language Query: Setup](ai-query.md#setup) for the supported providers and settings. AI extraction uses the same connection as natural language query. Without these, **AI extraction** is shown in the list of kinds but can't be chosen, with a note on what is missing.
- **You need the admin role.** Enrichments are set up by admins. See [Roles](users-and-permissions.md#roles).

Create the fields you want filled before you set up the enrichment: AI extraction fills existing fields, and can't create them for you. Clear field names help the model, and so does a [description](data-dictionary.md) on each field: the model gets each field's name, type and description.

> [!WARNING]
> AI extraction sends the values of its input fields to the external AI provider your admin has configured: when you try it out, whenever an input field's value changes, and for every record when you run it for existing records. Before you set one up, make sure your data classification and privacy policies allow this data to be sent to that provider.

## Setting up an AI extraction

Click **Enrichments** in the sidebar, then **+ New enrichment**, and choose **AI extraction** as the **Kind**. The rest of the form works as for any enrichment (see [Creating an enrichment](validation-and-lookups.md#creating-an-enrichment)):

| Setting | Description |
|---|---|
| **Instructions** | A plain-language description of what to extract, for example *"Extract the company's industry as a short English term (for example "Software" or "Logistics") and the year the company was founded."* Required. |
| **Entity type** | The entity type whose records it reads and fills. |
| **Text** | The field with the free text. Click **+ Add field** to have the model read several fields, such as a name and a description: it then gets each with its field name. |
| **Run on changes in** | Optional: run it only when the text changes in one [source](sources.md), for example only for descriptions that come from the CRM. |
| **Source** | The source that the extracted values are written to. Use a source of its own, such as "AI extraction": see [Where extracted values go](#where-extracted-values-go). |
| **Fields to fill** | Tick the fields the model should fill. |

You can only choose fields that your [access level](sensitivity.md) lets you see, as their values are sent to the AI provider.

> **Screenshot:** An AI extraction enrichment's form, with a description field as the text, the instructions, and Industry and Founded year ticked as the fields to fill.
> <!-- screenshot: images/ai-extraction-setup.png -->

## Trying it out

Before you save, check what the model makes of your instructions under **Try it out**:

- **Try on 5 records** picks up to five records at random that have text in the input fields, sends them to the model together, as the enrichment would, and shows a table with each record's text and the values for the fields to fill.
- **Send test** sends the text you type in the **Text** box instead.

Both use the form as it is, without saving it, and write nothing. They show the number of tokens used. If the results aren't what you expect, adjust the instructions or the fields and try again. Every try is a call to your AI provider and uses tokens.

> **Screenshot:** The Try it out table showing five company descriptions next to the industry and founding year the AI model extracted from them.
> <!-- screenshot: images/ai-extraction-preview.png -->

## When it runs

An AI extraction runs like any [enrichment](validation-and-lookups.md#how-enrichments-work), with one difference: it never runs while a record is being saved, since an AI model can take several seconds to answer. Instead the record is queued, and the model reads it in the background shortly after.

- **When a record is saved** in the web UI or through the [REST API](api.md), it is queued only if the save changed the text in one of the input fields. Saving a record with the same text again doesn't call the model.
- **When data is imported**, it is queued for the records whose text the import added or changed.
- **For records that already exist**, it runs only when you ask it to: see [Running it for existing records](#running-it-for-existing-records).

The Enrichments page shows how many records are queued for each enrichment. When many records are queued, for example after a large import, they are worked through a batch at a time, so it can take a while before all have their values.

If the AI provider is busy, can't be reached, or answers with something that isn't a usable result, Grein tries again later, up to five times in all, waiting longer each time. The same goes for a record that the answer leaves out, while the other records' values are saved. If the provider refuses the request (for example because the API key isn't valid, or the model has been retired), the records in it aren't tried again. If External AI is removed from the plan or the AI model is disconnected, records waiting in the queue are dropped.

## Running it for existing records

When you create an AI extraction, **Also run for the records that already exist** is ticked by default. Every record uses tokens on your AI provider account, so try it on a few records first, and untick the box if you would rather start with new and changed records only.

On the edit page of an AI extraction you've saved, the two buttons under **Run for existing records** show how many records each would run for:

- **Run for records not yet enriched** skips records that already have a value from this enrichment in one of the fields it fills. Use it for records saved before the enrichment existed, or after you turned it on.
- **Run for all existing records** runs it for every record again, for example after improving the instructions. Only values that come out differently are written.

See [Running an enrichment for existing records](validation-and-lookups.md#running-an-enrichment-for-existing-records) for which records are included, and which source their text is read from.

## Where extracted values go

Extracted values are written to the fields to fill in the enrichment's result source, on the same record the text came from. They go through those fields' [transformations](validation-and-lookups.md#transformations) and [validation rules](validation-and-lookups.md#validation-rules) first. A value that fails validation is skipped, and the field's existing value is kept. If the model can't determine a value for a field, it returns nothing for it, and the field's existing value in the result source is left as it is.

Because extracted values are ordinary source data, they become part of the golden record through [merging](merging.md), following each field's [survivorship rule](merging.md#survivorship-rules). Use source priority to decide how much weight AI-generated values get. For example, place your AI extraction source below sources that hold verified data, so that extracted values only fill gaps. The changes appear in each record's [history](viewing-and-editing.md#record-history).

An extraction's results can trigger other enrichments. For example, an AI extraction can pull an address out of a free-text note, and a [Postal address](validation-and-lookups.md#built-in-enrichments) enrichment can then split it into its parts. See [Chaining enrichments](validation-and-lookups.md#chaining-enrichments).

## Your old extractions

Each extraction you had saved on the former **Attribute extraction** page was turned into an inactive AI extraction enrichment named **AI extraction:** followed by its input field's name, with the same input field, output source, output fields and instructions. One whose input source was a specific source runs only on changes in that source. Saved extractions whose input field, or all of whose output fields, had been removed were left out.

To start using one, open it from the Enrichments page, check its settings, try it out, tick **Active** and save. Then use **Run for records not yet enriched** if you want it to fill in the records it hasn't processed yet.

## Limitations and things to keep in mind

- **Data leaves the platform.** Every try and every run sends the input fields' values to the external AI provider configured by your admin. You can only choose fields at or below your own [access level](sensitivity.md), but anything you can see can be sent, so check your policies before extracting from fields that hold personal or confidential information.
- **Results are AI-generated.** The model can misread, guess or leave out values. Try it out first, and check a sample of records in the result source after a run.
- **Each extracted attribute is a single value.** For every field to fill, the AI model returns a single text, number or true/false value, or nothing. Simple field types such as `text`, `number`, `date` and `boolean` work best. For a country, currency or other reference-data field, the model may give a code or a name; names are turned into codes like any value written to such a field.
- **Token usage costs money.** Every record the enrichment runs for uses tokens on your AI provider account, and any charges are billed by the provider. To keep the cost down, records waiting for the same enrichment are sent to the model up to 10 at a time, with fewer when their text is long, so the instructions and field descriptions are sent once for all of them. Rate limits set under **Settings > External AI Model** apply. Use **Run on changes in** to limit it to one source, and deactivate the enrichment while you import large amounts of data you don't want extracted.
- **The original language is kept.** The AI model is instructed not to translate the input, unless your instructions say otherwise, so extracted values stay in the language of the source text.

---

[← Back to overview](../README.md)
