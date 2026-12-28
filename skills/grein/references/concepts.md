# How Grein works

What you need to know to change data in Grein without surprises. The user documentation has more: <https://raw.githubusercontent.com/grein-mdm/docs/main/guide/terminology.md>.

## Entity types, fields and records

- An **entity type** (`company`, `product`) is a kind of thing. Its **slug** is the name used in URLs.
- A **field** has a slug, a display name, a **datatype** and rules. Slugs are lowercase with underscores (`org_number`). An admin can change them, so read the current ones rather than relying on slugs you saved earlier.
- A **record** is one thing (one company), with a numeric `id`. Its values are kept per source.

## Sources and the golden record

- Every value belongs to a **source**: the system it came from (`crm`, `erp`) or `manual` (typed in Grein by people).
- `merged` is the **golden record**: for each field, Grein picks one value from the sources by the field's **survivorship rule**:
  - `source-priority`: the value from the source highest in the priority order (the order `GET /api/v1/sources` lists them in).
  - `most-recent`: the newest value.
  - `consensus`: the value most sources agree on.
  - `average` and `median`: for numbers, percentages and dates.
- Reads default to `merged`. Add `?source=<slug>` to read one source's values.
- Writes go to exactly one source. `merged` and `manual` can't be written through the API.
- **Merging runs in the background** shortly after a change, for entity types set to merge automatically (`auto_merge`). `POST /api/v1/{entityType}/merge` merges at once and returns when it has finished.
- `GET /api/v1/{entityType}/{id}/sources` shows a record's values in every source, and which source each merged value came from: the way to explain a golden record.

## Unique keys, upserts and incomplete records

- An entity type's **unique fields** together form its unique key (such as `org_number`, or `country` + `vat_number`). A unique field is always required.
- **Upsert** (`PUT /api/v1/{entityType}`) finds the record with the same key and updates its values in your source, or creates a record. All unique fields must be in each row.
- The same key in two sources means the same record: that is how values from a CRM and an ERP end up in one golden record.
- A record missing part of its key is **incomplete**. It is stored but not merged, until someone fills in the key or combines it with the record it belongs to (see stewardship).
- A field can be required or unique **for one source only** (`source_keys`), for example when one system has no organisation number. An upsert matches on the key of the source it writes to, so such a system can be matched on its own id: see [loading.md](loading.md#a-source-without-the-shared-key).
- An entity type without unique fields can't be upserted; every record is its own.

## Values: transformations, validation, lookups

- **Transformations** (trim, uppercase, remove whitespace…) are applied to incoming text before it is checked.
- **Validation rules** (`minLength`, `pattern`, `min`, `allowedValues`…) refuse values with `422` and a message per field.
- A field can **defer validation errors** for a source: a value that breaks a rule is then stored, flagged and left out of the golden record until it is corrected. A dry run reports these as `warnings`; `GET /api/v1/{entityType}/corrections` lists them.
- **Lookup fields** (country, currency, language…) hold a code from a list Grein maintains. Names and alternative codes are translated on write.
- **Reference fields** point at a record of another entity type, or of their own (a parent company): write the referenced record's value in the field's lookup field (`reference.lookup_field`), even when that value is a number. Only a field without a lookup field takes the record's `id`. Reads return the `id`, as a string. A reference to its own type makes a hierarchy; an entity type can have only one such field. A write that would make a loop (A under B, B under A) in the source's values is refused with `422`.
- **Soft references** are text fields (a company name on a contact) that Grein compares with another entity type, to suggest links for a person to confirm.
- **Enrichments** can be set up to fill fields automatically when a record changes (from a phone number, an address, an outside service or AI). They write to their own source, a little after your write, so their results can appear in `merged` later than yours. One kind, **Inherit from parent**, fills a record's empty fields from the records above it in a hierarchy: to correct such a value, change it on the record it came from, not on the ones that inherited it, unless they should differ.

## Duplicates and stewardship

- **Duplicate detection** is set per entity type: which fields must be the `same` and which `similar`, and how alike records must be (`min_match`). Until it is set up, Grein finds no duplicates.
- Possible duplicates, and incomplete records with a record they may belong to, become **pairs** for a person to answer: *same* (combine into one record) or *different*.
- An admin can let Grein combine records that share an identifier by itself (`combine`). A record you know may then be gone: its values are on the record it was combined into, under that record's id.
- Combining moves every value of one record to the other and deletes the first. The kept record keeps its id.
- **Corrections** are records with values to fix: incomplete records and values that break a rule.

## Who sees what

- A key's **role** (viewer, editor, admin) decides what it may do.
- Its **sensitivity level** (public, internal, sensitive, secret) decides what it may see. Entity types and fields above it are left out of everything, including search and counts.
- Changes are recorded with the key's name ("API — *label*") in record histories and the audit log.

## Limits

- Requests may be rate-limited per workspace: `429` with `Retry-After` (seconds).
- During maintenance every request returns `503` with `Retry-After`; nothing is written, so retrying is safe.
- The workspace's plan may limit the number of records, entity types, sources or storage (`403` with a message), and may make API access read-only: then every key works as a viewer key.
