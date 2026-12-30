---
name: grein
description: Work in a Grein master data management (MDM) workspace through its REST API. Use when the user asks to look up, analyse, load, correct or de-duplicate master data in Grein (companies, products, customers or other entity types), to set up or change a Grein data model (entity types, fields, sources, duplicate detection), or to explain where a golden record's value came from. Also use when writing code that calls the Grein API.
---

# Grein

Grein is a master data management (MDM) system. A workspace has **entity types** (such as `company` or `product`) with typed **fields**. Each **record** gets values from several **sources** (systems such as a CRM or an ERP, each writing its own values), and Grein merges them into one golden record per record: the source `merged`. Data stewards correct values, combine duplicates and link references.

You work in Grein through its REST API, with an API key. Read [references/concepts.md](references/concepts.md) before your first change in a workspace: merging, unique keys and sources behave in ways that are easy to get wrong.

## Setup

Grein runs at `https://app.grein.se`. The API needs an API key in an environment variable, which the user sets:

- `GREIN_API_KEY`: an API key, created in Grein under **Settings → API Access**.
- `GREIN_URL` (optional): another Grein address, such as a test server. Without it, `https://app.grein.se` is used.

Never ask the user to paste the key into the conversation, never print it, and never write it into a file or code. If it is missing, ask the user to set the variable. If a key has been exposed, tell the user to rotate it in Grein.

Call the API with the bundled script, which reads both variables, retries on `429` and `503`, and can follow pages:

```bash
python3 scripts/grein.py GET /api/v1/context.md
python3 scripts/grein.py GET "/api/v1/company?country=SE&employees.gte=50" --all
python3 scripts/grein.py PUT "/api/v1/company?dryRun=true" --data @rows.json
python3 scripts/grein.py UPLOAD /api/v1/company/upload data.csv --source erp
```

If Grein's MCP tools are available to you (`describe_workspace`, `search_records`, `write_records` and the like), you may use them instead of the script: they call the same API with the same key, and the rules below apply to them too.

Run `python3 scripts/grein.py --help` for everything it does. Paths are relative to this skill's folder. `curl` works too: send `Authorization: Bearer $GREIN_API_KEY`, and expand the variable in the shell rather than writing the key out.

## Start every task by reading the workspace

```bash
python3 scripts/grein.py GET /api/v1/context.md
```

It describes the workspace in Markdown: what the key may do (its **role**), its sensitivity level, the sources in priority order, and every entity type with its fields, datatypes, unique key and rules. Use the slugs it lists; never guess field names. For more detail use `GET /api/v1/entities?detail=full`, and `GET /api/v1/datatypes` for the datatypes a field can have.

What the key may do depends on its role:

| Role | May |
|---|---|
| Viewer | Read everything within its sensitivity level. |
| Editor | Also write records and answer stewardship questions. |
| Admin | Also change the data model, create sources and erase a person's data. |

If the task needs more than the key's role allows, say so and stop. Don't look for a way around it. Fields above the key's sensitivity level don't exist for it: never assume a field is empty because it isn't shown.

## Rules for changing anything

1. **Dry run first.** Every write takes `?dryRun=true`: it is checked in full and answered with what would be saved, and nothing is written. Run each change as a dry run, show the user what it would do (values, `warnings`), and make it only when they agree. A user may say they don't need to confirm every step; even then, dry-run first and stop at the first unexpected result.
2. **Write to your own source.** Records are written to one source, named in each row's `source` field. Use the source agreed for this job (create one with an Admin key if needed, such as `ai_assistant` or one per system you load from). Never write `merged` or `manual`; the API refuses them anyway.
3. **Stewardship answers can't be undone through the API.** Combining two records can only be reversed by hand. Propose answers with your reasons and let a person confirm them, unless they explicitly ask you to answer on your own.
4. **Data model changes affect others.** Changing a slug renames URLs, record keys and report columns (OData, Power BI), a datatype can only be changed by an admin in the web app, and removing a field hides its values from everyone. Read the `warnings` of the dry run to the user.
5. **Don't delete unless asked.** Deleting a record's values for a source can't be undone through the API.
6. **Say what you did.** End with the record ids, counts and sources you changed, so the user can check them in Grein.

## Tasks

Read the reference for the task before you start:

| Task | Read |
|---|---|
| Find records, count them, answer questions, explain a value | [references/analysing.md](references/analysing.md) |
| Load or update records from a file or another system | [references/loading.md](references/loading.md) |
| Correct values, compare possible duplicates, link references, choose between enrichment results | [references/stewardship.md](references/stewardship.md) |
| Design or change entity types, fields, sources, duplicate detection | [references/modelling.md](references/modelling.md) |
| Erase a person's data (GDPR) | [references/api.md](references/api.md#removing-a-persons-data-a) |
| Endpoints, parameters, value formats and errors | [references/api.md](references/api.md) |
| How sources, merging, keys and validation work | [references/concepts.md](references/concepts.md) |

The full user documentation is at <https://raw.githubusercontent.com/grein-mdm/docs/main/llms.txt>.

## Common mistakes

- **Reading `merged` straight after writing.** Merging runs shortly after a write, not during it. Read your own source (`?source=<yours>`) to check what you wrote, or `POST /api/v1/{entityType}/merge` before reading `merged`.
- **Records without their unique key.** A record missing a unique field's value is *incomplete*: it is stored but isn't merged. Upserts need every unique field.
- **Treating a missing field as an error.** A field without a value is left out of the record. Treat it as `null`.
- **Percentages.** Written and read as the percentage: `12.5` means 12.5 %.
- **Lookup fields** (country, currency and the like) take a code (`SE`). Names and alternative codes are translated when written, so `Sweden` works too; check with `GET /api/v1/lookups/country?q=Sweden`.
- **Ignoring 207.** A batch upsert answers `207` when some rows failed; each failed row carries `error` or `errors`.
