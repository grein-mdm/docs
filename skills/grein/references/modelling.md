# Designing and changing the data model

Needs an Admin key. Every change here affects everyone who uses the workspace: people in Grein, integrations, and reports.

## 1. Understand what's there

```bash
python3 scripts/grein.py GET /api/v1/context.md
python3 scripts/grein.py GET "/api/v1/entities?detail=full"
python3 scripts/grein.py GET /api/v1/datatypes
```

Reuse what exists. Before creating an entity type, check that none already covers the same thing under another name. Before adding a field, check the entity type's fields.

## 2. Propose the model

From a sample file, a system's documentation or the user's description, propose a model and show it to the user as a table per entity type: field name, slug, datatype, unique, required, rules, and notes. Wait for their agreement before creating anything.

Guidelines:

- **One entity type per kind of thing**, named in the singular: `supplier`, `product`, `contact`. Slugs are lowercase with underscores. They can change, but that breaks every client, report and file that uses the old one, so choose them carefully. Display names can change freely.
- **The unique key** is what identifies a record across systems: an organisation number, a VAT number, a GTIN, an email address. Prefer an identifier the sources share over a system's own id, because the key is how values from different sources end up in one record. A system's own id is better kept as a field per source. If one system lacks the shared identifier, make its own id the key for that source only ([loading.md](loading.md#a-source-without-the-shared-key)). If there is no shared identifier at all, discuss it with the user: without a key, records can't be upserted or merged across sources.
- **Datatypes:** use the most specific one. Lookup types for countries, currencies, languages and other listed codes. `amount` for money with a currency. `unit:<type>` for measures, `unit:time` for a length of time. `date` for dates, `datetime` for a date and time, `time` for a time of day. The last two have no time zone: agree on one with the user, and write it in the field's description. `enum` for a short fixed list (`validation.allowedValues`). A custom type (`custom:<name>`) for formats Grein checks, such as phone numbers or IBANs. `GET /api/v1/datatypes` lists what this workspace has.
- **Relationships:** a `reference` field points at a record of another entity type, or of the same one (a customer's parent company), through one of its unique fields (`{ "entity_type": "supplier", "lookup_field": "org_number" }`). Create the referenced entity type, and its unique field, first. An entity type can have only one field that refers to itself (a second is refused with `422`): for other links between its records, such as partners or several owners, make an entity type for the link, with a reference to each side. When the data only has free text (a company name typed into a contact), use a text field with a `soft_reference` instead, so Grein suggests links for stewards to confirm.
- **Rules:** add `transformations` (trim, uppercase…) to clean incoming values, and `validation` to refuse bad ones. Don't over-constrain: a rule that the existing data breaks makes the loads fail. Check a sample against the rules first.
- **Survivorship:** `source-priority` (the default) suits most fields. `most-recent` suits values that change, such as an address. `average` (number, percent, date and datetime fields only) or `median` suit measurements reported by several sources.
- **Sensitivity:** fields with personal or confidential data get a higher sensitivity (`sensitive`, `secret`). A key can't set one above its own level.

## 3. Create it, with dry runs

Each request takes `?dryRun=true`; dry-run each one, then make it.

```bash
python3 scripts/grein.py POST "/api/v1/entities?dryRun=true" --data '{"name":"Supplier","description":"Companies we buy from"}'
python3 scripts/grein.py POST /api/v1/entities --data '{"name":"Supplier","description":"Companies we buy from"}'
python3 scripts/grein.py POST /api/v1/entities/supplier/fields --data '{"name":"Organisation number","slug":"org_number","datatype":"text","is_unique":true,"transformations":["trim","remove_whitespace"]}'
python3 scripts/grein.py POST /api/v1/entities/supplier/fields --data '{"name":"Name","datatype":"text","is_required":true}'
python3 scripts/grein.py POST /api/v1/entities/supplier/fields --data '{"name":"Country","datatype":"country"}'
python3 scripts/grein.py PUT /api/v1/entities/supplier/field-order --data '{"fields":["name","org_number","country"]}'
```

Without a `slug`, one is made from the name. A `422` lists every problem at once, keyed by property; fix them all and try again.

Create a source for each system that will load data, if there isn't one: `POST /api/v1/sources` with `{ "name": "ERP" }`. Its priority (`PUT /api/v1/source-order`) decides which system wins under `source-priority`; ask the user which system they trust most.

## Duplicate detection

Once the entity type has data, set up how duplicates are found:

```bash
python3 scripts/grein.py GET /api/v1/entities/supplier/duplicates
python3 scripts/grein.py PUT "/api/v1/entities/supplier/duplicates?dryRun=true" --data '{"min_match":0.6,"fields":{"org_number":{"match":"same"},"vat_number":{"match":"same","rules_out":true},"name":{"match":"similar"},"address":{"match":"similar"}}}'
```

- `same`: for identifiers (organisation number, VAT number, email). A shared value says a lot; a different one counts against the pair, but other fields can outweigh it.
- `rules_out: true` (with `same`): for values each thing has only one of, such as a VAT number. Records whose values differ are then never suggested. Never set it on a unique key field: duplicates usually have different keys, so almost none would be suggested. If it is set there, tell the user.
- `combine: true` (with `same`): records with the same value are combined automatically, existing ones included, without a person. Leave it off unless the user asks for it, and only use it for values that identify one thing, never for phone numbers or email addresses. Dry-run it first and show the user `combine_preview`: how many records would be `combined` now, and how many are `left` for a person and why. It is `null` until every record has been checked with the same settings, so save them without `combine` and with `"check": true` first. A combination can be taken apart only in the web app.
- `similar`: for names and addresses, compared by the words they share, misspelt ones included; rare words count for more than common ones such as "Ltd". `by_meaning: true` also lets a close meaning raise the score, where the workspace has an embedding service; it is never enough by itself.
- `min_match`, from 0.4 to 1 (default 0.5): how alike records must be to be suggested. Raise it if too many suggestions turn out to be different.
- The `GET` lists what each field `can` do. Records are compared on their merged values.
- An answer of *different* is kept when duplicates are checked again, unless a record changes and the pair becomes more alike.

Save it without `dryRun`, adding `"check": true` to check every record now. Possible duplicates then appear in `GET /api/v1/supplier/review/pairs`.

## Changing what exists

- `PATCH /api/v1/entities/{entityType}/fields/{field}` changes a field. Dry-run it and read the `warnings` to the user. A new `slug` renames the field's key in records and its column in the OData feed: Power BI reports, scripts and import files using the old one must be updated, and writes that use the old key are refused. Only change a slug when the user asks, after showing them the dry run's warnings. The same goes for an entity type's slug (`PATCH /api/v1/entities/{entityType}`), which changes its URLs.
- A field's datatype can't be changed through the API. Ask an admin to change it in the web app (**Change…** next to **Field Type** on the field's edit page): it converts the field's values, and first lists those that can't be converted. Afterwards, send the new datatype's format, and read the entity type again before writing.
- `DELETE /api/v1/entities/{entityType}/fields/{field}` removes a field: its values are kept but hidden, and its slug becomes free. A field used by an enrichment can't be removed until the enrichment stops using it.
- Tightening a rule doesn't touch stored values; the next write of a record that breaks it fails.
- Entity types are deactivated or deleted in Grein's web interface, not through the API.

## Report

List what was created and changed (entity types, fields, sources, duplicate settings), with the `warnings` of each change, and what the user should do next, such as loading data or updating reports.
