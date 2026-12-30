# AI extraction

AI extraction turns free text into structured fields. It's an [enrichment](validation-and-lookups.md#enrichments) that has your AI model read a text field and fill the fields you choose: from the CRM description "Nordlys Analytics was founded in 2014 and builds reporting dashboards for retail chains", it fills Industry with "Software" and Founded year with 2014. You describe what to extract in plain language. From then on, whenever a record's text changes, the model reads it in the background, and the values are merged into the golden record like any other source's.

## Before you start

You need:

- **Enrichments and external AI in your plan.** Without enrichments, **Enrichments** has a lock in the sidebar.
- **An AI model connected** under **Settings > External AI Model**. AI extraction uses the same connection as [natural language query](ai-query.md); see [Setup](ai-query.md#setup) for the providers and settings. Without one, **AI extraction** is listed as a kind but can't be chosen, with a note on what's missing.
- **The admin role**, as for every enrichment.
- **The fields to fill**, already created. AI extraction fills existing fields; it can't create them. The model gets each field's name, type and [description](data-dictionary.md), so clear names and descriptions help it put each value in the right place.

> [!WARNING]
> AI extraction sends the values of its input fields to your AI provider: when you try it out, whenever an input field changes, and for every record when you run it for existing records. Make sure your data classification and privacy policies allow that before you set it up.

## Setting up an AI extraction

Click **Enrichments** in the sidebar, then **New enrichment**, and choose **AI extraction** under **Kind**. It's set up in two steps, like any enrichment (see [Creating an enrichment](enrichments.md#creating-an-enrichment)). The first asks for:

| Setting | Description |
|---|---|
| **Entity type** | The entity type whose records it reads and fills. |
| **Target source** | The source the extracted values are written to. Give it a source of its own, such as "AI extraction": see [Where extracted values go](#where-extracted-values-go). |

The second asks for:

| Setting | Description |
|---|---|
| **Text** | The field with the free text. Click **Add field** to have the model read several, such as a name and a description; it then gets each with its field name. |
| **Run on changes in** | Optional: run only when the text changes in one [source](sources.md), for example only for descriptions from the CRM. |
| **Instructions** | Required. What to extract, in plain language, for example *"Extract the company's industry as a short English term (for example "Software" or "Logistics") and the year the company was founded."* |
| **Fields to fill** | Tick the fields the model should fill. |

You can only choose fields your [access level](sensitivity.md) lets you see, since their values are sent to the AI provider.

![The second step of an AI extraction for Company with a new AI extraction source: Description as the text to read, CRM as the trigger, the instructions, and Industry and Founded year ticked.](../images/ai-extraction-setup.png)

## Trying it out

Before you save, check what the model makes of your instructions under **Try it out**:

- **Try on 5 records** sends up to five random records that have text in the input fields to the model, together, as the enrichment would, and shows each record's text next to the values for the fields to fill.
- **Send test** sends the text you type in the **Text** box instead.

Both use the form as it stands, without saving it, and write nothing. They show how many tokens were used: every try is a call to your provider. If the results aren't right, adjust the instructions or the fields and try again.

![Try it out for AI extraction: five company descriptions next to the industry and founding year the model extracted, and the tokens used.](../images/ai-extraction-preview.png)

## When it runs

AI extraction runs like any [enrichment](enrichments.md#how-enrichments-work), except that it never runs while a record is being saved, since a model can take several seconds to answer. The record is queued instead, and the model reads it in the background shortly after.

- **A saved record** (in the web app or through the [REST API](api.md)) is queued only if the save changed the text in an input field. Saving the same text again doesn't call the model.
- **An import** queues the records whose text it added or changed.
- **Existing records** are processed only when you ask: see [Running it for existing records](#running-it-for-existing-records).

The Enrichments page shows how many records are queued for each enrichment. After a large import, they're worked through a batch at a time, so it can take a while before all have their values.

If the provider is busy, can't be reached, or gives an answer that can't be used, Grein tries again later, up to five times in all, waiting longer each time; so does a record the answer leaves out, while the other records' values are saved. If the provider refuses the request (for example because the API key is invalid or the model has been retired), the records in it aren't retried. If external AI is removed from the plan or the model is disconnected, queued records are dropped.

## Running it for existing records

When you create an AI extraction, **Also run for the records that already exist** is ticked. Every record costs tokens, so try it on a few records first, and untick the box to start with new and changed records only.

On a saved AI extraction's edit page, the buttons under **Run for existing records** show how many records each would run for:

- **Run for records not yet enriched** skips records that already have a value from this enrichment in one of the fields it fills. Use it for records saved before the enrichment existed or while it was inactive.
- **Run for all existing records** runs it for every record again, for example after you improve the instructions. Only values that come out differently are written.

See [Running an enrichment for existing records](enrichments.md#running-an-enrichment-for-existing-records) for which records are included and which source their text is read from.

## Where extracted values go

The values are written to the fields to fill, in the enrichment's source, on the record the text came from. They go through those fields' [transformations](validation-and-lookups.md#transformations) and [validation rules](validation-and-lookups.md#validation-rules) first; a value that fails validation is skipped. If the model can't determine a value, it returns nothing. In both cases the field's value in that source stays as it is, unless you chose [**Remove the earlier value**](enrichments.md#values-an-answer-doesnt-have) for the enrichment.

![The AI model reads the CRM's description and writes Industry and Founded year to the AI extraction source, which fills the gaps in the golden record while the ERP and CRM keep priority.](../images/ai-extraction-sources.svg)

Because extracted values are ordinary source data, they reach the golden record through [merging](merging.md), following each field's [survivorship rule](merging.md#survivorship-rules). Use source priority to decide how much weight they get: place the AI extraction source below sources with verified data, so its values only fill gaps. The changes appear in each record's [history](viewing-and-editing.md#record-history).

An extraction's results can trigger other enrichments. For example, AI extraction can pull an address out of a free-text note, and a [postal address](enrichments.md#kinds-of-enrichment) enrichment can then split it into its parts. See [Chaining enrichments](enrichments.md#chaining-enrichments).

## Things to keep in mind

- **Data leaves Grein.** Every try and every run sends the input fields' values to your AI provider. You can only choose fields at or below your own access level, but anything you can see can be sent, so check your policies before extracting from fields with personal or confidential data.
- **Results are AI-generated.** The model can misread, guess or leave out values. Try it out first, and check a sample of records in the target source after a run.
- **One value per field.** For each field to fill, the model returns a single text, number or true/false value, or nothing. Simple field types such as `text`, `number`, `date`, `datetime` and `boolean` work best. For a country, currency or other reference-data field, the model may return a code or a name; names are turned into codes as for any value written to such a field.
- **Tokens cost money.** Every record uses tokens on your provider account, billed by the provider. To keep the cost down, queued records are sent up to 10 at a time (fewer when their text is long), so the instructions and field descriptions are sent once for all of them. The rate limits under **Settings > External AI Model** apply. Use **Run on changes in** to limit it to one source, and deactivate the enrichment while you import large amounts of data you don't want extracted.
- **The original language is kept.** The model is told not to translate, unless your instructions say otherwise, so values stay in the language of the text.

---

[← Back to overview](../README.md)
