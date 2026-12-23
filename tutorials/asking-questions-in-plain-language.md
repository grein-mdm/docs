# Asking questions in plain language

The **Query** page turns a question in plain English into a query over your golden records, and shows the SQL it ran. You try a set of questions on the sample company data and learn how to rephrase when an answer isn't what you meant.

## What you need

- The Company data from [Your first golden record](first-golden-record.md).
- A plan that includes external AI, and an AI model connected under **External AI Model** in **Settings** (see [Setup](../guide/ai-query.md#setup)).
- Any role. Viewers can use the Query page too.

Grein sends the model your question and the names and types of the entity types and fields you can see, not the record values. It runs the query itself, in your workspace. An admin can also let the model [read the records found](../guide/ai-query.md#letting-the-ai-read-records), for questions that a query alone can't answer; this tutorial doesn't need it.

## 1. Ask about the data

In the sidebar, under **Tools**, click **Query**. Type each question and click **Query**:

| Question | What you get |
|---|---|
| `Which companies have more than 50 employees?` | Fjällvind Energi, Havn Logistik and Ljusdal Trä. |
| `Show companies in Sweden, sorted by name` | Fjällvind Energi, Kustbageriet, Ljusdal Trä and Nordlys Analytics, plus any Swedish companies you added in other tutorials. |
| `What is the average number of employees per country?` | One row per country. |
| `Which companies have no annual revenue?` | Suomi Pixel, which only the CRM has, plus any companies you added yourself. |

Click **Show SQL**, next to the row count, to see the query Grein ran and the values it used.

![The Query page with "Which companies have more than 50 employees?": three rows returned, and the SQL Grein ran.](../images/tutorial-query-results.png)

## 2. Ask about one source

Queries use the golden records unless you name a source. Try:

`Show the ERP values for Nordlys Analytics`

The name comes back in capitals, as the ERP has it, not in the CRM's spelling that the golden record uses.

## 3. Ask about the data model

Questions about structure get an answer in text, without a query:

- `What fields does Company have?`
- `Which field identifies a company?`

## 4. When the answer is off

The model knows only your field names and types, so a vague question can be read more than one way. `Show the big companies` could mean many employees or high revenue. Name the field and the threshold: `Show companies with an annual revenue above 50 million`.

Country fields store ISO codes, and the answer shows them. You can use the name or the code in your question: `Show companies in Sweden` and `Show companies with country SE` give the same rows.

Amounts are compared by their number alone, without exchange rates. A question about revenue across countries mixes SEK, DKK and NOK.

## Next steps

You can now get answers from your golden records without writing SQL, and check the SQL when it matters.

- [Natural language query](../guide/ai-query.md): the filters, aggregates and joins it supports, and its limits.
- [Restricting sensitive fields](restricting-sensitive-fields.md): questions only reach the fields the person asking is cleared to see.

---

[← Back to tutorials](README.md)
