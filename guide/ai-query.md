# Natural language query

Ask a question about your data in plain words, such as "Which companies in Sweden have more than 100 employees?", and get a table of golden records back, with the SQL that produced it. An AI model that your workspace connects turns the question into a query; Grein checks the query against your data model and runs it. The model sees the names and types of your entity types and fields, not your records.

Some questions need more than a query, such as "Which addresses look wrong?" or "Which customers seem to be private people?". If an admin [allows it](#letting-the-ai-read-records), the model can also read the records the query found, and answer with the ones that fit and a comment on each, or in text.

Natural language query needs a plan that includes external AI. On other plans, **Query** has a lock in the sidebar and the AI model settings are disabled.

## Setup

An admin connects an AI model under **Settings > External AI Model**, with **Add** (**Change** once a model is connected). The same connection is used by [AI extraction](ai-extraction.md). Supported providers: OpenAI, Anthropic, Azure OpenAI, Mistral, Groq, Together, Cohere, and **Custom (OpenAI-compatible)** for any OpenAI-compatible endpoint.

| Setting | Description |
|---|---|
| **Provider** | One of the providers above. |
| **API Key** | Your API key with that provider. It's stored encrypted and never shown again. To keep the current key while changing other settings, leave the box blank. |
| **Base URL** | Optional. Overrides the provider's default endpoint. Required for Azure OpenAI and custom providers. |
| **Model** | Required. Click **Load models** to list the models your API key can use, or type a model ID. For Azure OpenAI, enter your deployment name. |
| **Requests/min**, **Input tokens/min**, **Output tokens/min** | Optional limits on calls to the provider. When one is reached, further queries wait until there's room again. Leave blank for no limit. |
| **Let AI query read record values** | Off by default. See [Letting the AI read records](#letting-the-ai-read-records). |

Click **Save AI settings**. **Remove** disconnects the model and deletes the stored API key. Both are recorded in the [privileged action log](audit.md#privileged-action-log).

![The External AI Model dialog in Settings: the provider, API key, model, rate limits and whether AI query may read record values.](../images/ai-query-settings.png)

### Letting the AI read records

With **Let AI query read record values** ticked, the model decides for each question whether a query is enough or whether it must read the records found. If it must, their values are sent to your AI provider, except:

- fields marked as [personal data](personal-data.md#mark-the-fields-that-hold-personal-data)
- fields above the [access level](sensitivity.md) of the person asking.

> [!IMPORTANT]
> Mark the fields that hold personal data before you turn this on. Grein goes by the marking, so a name in an unmarked field, or in a free-text field such as Notes, is sent like any other value.

With the box cleared, a question that needs the records read gets the records found, unchecked, and a note that says so.

## Asking a question

Click **Query** in the sidebar, type a question and click **Query** (or press Enter). Every member can use it, viewers included. Once a model is connected, the workspace's **Home** page also has an **Ask about your data** box: type a question and click **Ask** to open the Query page with the answer.

The model works out by itself what your question needs:

- **Questions about your data** return a table, with the number of rows. Click **Show SQL** to see the generated query and its parameter values. For example: "Show all products with a price above 100", "List vendors with more than 5 products, sorted by name", "Which Swedish customers don't have a valid VAT number?", "What is the average price per country?"
- **Questions about your data model** get a plain-text answer based on the entity types and fields, and no query runs. For example: "What fields does Company have?", "Which entity types reference Company?", "How do countries and currencies fit together?"
- **Questions that need the records read**, if an admin allows it, get one of two answers:
  - **A table of the records that fit**, with an **AI comment** on each. For example: "Which addresses look incomplete or misspelled?", "Which products have a name that looks like a placeholder?"
  - **A text** about all the records together. For example: "What kinds of businesses are our Norwegian customers?"

While the records are being read, you see how many have been checked, and rows appear as they're found. Click **Stop** to end early and keep what's there.

An answer based on reading records always says how far it reaches: how many of the records found were checked, and which fields weren't sent because they hold personal data. The rows are your stored values; only the comments and texts are the model's.

![The Query page: a question, the answer's rows, and the SQL Grein ran with its parameters.](../images/ai-query-results.png)

## What a query can do

**Golden records by default.** Queries read merged values. To see one source's values, say so: "show the CRM values for Nordlys Analytics".

**Joins through reference fields.** A query can combine entity types that a reference field links. If Product has a reference field Vendor pointing to the Vendor entity type, "list products with their vendor name" joins the two. A query can have up to 3 joins, so it combines up to four entity types.

**Comparisons with another record.** "Countries with an area larger than Sweden" looks up Sweden's area and filters on it.

**Filters and aggregates.** Conditions can use `=`, `!=`, `>`, `<`, `>=`, `<=`, `in`, `not in`, `like`, `not like`, `is null` and `is not null`, and can be combined with "and" and "or". Aggregates are `count`, `sum`, `avg`, `min` and `max`; `sum` and `avg` work only on numeric fields.

## How it works

![Your question and data model go to the AI model, which returns a JSON query specification that Grein checks and runs as parameterised SQL on the golden records. Only if an admin allows it are the records found sent to the AI model, without personal data.](../images/ai-query-flow.svg)

1. Grein describes your data model to the AI model: the machine names and types of the entity types and fields your [access level](sensitivity.md) lets you see, and the references between them. No record data is sent in this step.
2. The model answers with a query specification in JSON (not SQL), or a plain-text explanation for a question about the data model.
3. Grein checks every entity type, field, operator and join in the specification against your data model, and rejects unknown names, fields you can't see and malformed specifications.
4. Grein builds the SQL itself, with every value passed as a parameter, never pasted into the query text.
5. The query runs with a 30-second timeout and returns at most 1,000 rows (50 unless the question asks for a number).
6. If the question needs the records read, and an admin allows it, Grein sends them to the model in batches, without the fields it must not see. The model answers with the numbers of the rows that fit and a comment on each, or with a text.

The model's output is treated as untrusted throughout: it can't run SQL of its own, it can't reach a field your access level hides, and it can't change any data. Your question itself is sent to the provider, so don't put confidential values in it. The provider's API key is stored encrypted and can't be read back from the settings page.

## Limitations

- At most 1,000 rows, 30 seconds and 3 joins per query.
- When the model reads records: at most 1,000 per question, or 200 for an answer in text. If the query finds more, the answer says so; narrow the question to cover the rest.
- Records are read in batches, and your **Requests/min** and token limits apply. With low limits a question about many records takes several minutes; the page says when it's waiting.
- When the model reads records it can miss some and include others by mistake, more so with a small model. It's best at wording and plausibility, and poor at counting and arithmetic. A question about a VAT number checks how it's written, not its check digit or whether it's registered. For checks that must be right every time, use a [validation rule](validation-and-lookups.md).
- The model may misread an ambiguous question. If the results look wrong, rephrase it more precisely, for example by naming the field.
- How good the answers are depends on the model your admin has connected. The same question can also be answered differently from one time to the next, so check the SQL, or a few of the rows, before you act on the answer.

---

[← Back to overview](../README.md)
