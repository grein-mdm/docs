# Terminology

Grein uses a handful of master data management (MDM) terms throughout the app and these docs. If you build dimension tables or ETL pipelines, most of them map onto something you already know.

## How it fits together

Say you keep customers in both a CRM and an ERP system. Each has a row for Fjällvind AB with the same org number, but the CRM spells the name "Fjällvind AB" and the ERP "FJALLVIND AKTIEBOLAG", and their phone numbers differ.

In Grein, Customer is an entity type, Fjällvind AB is one record, and the CRM and the ERP are two sources. The record keeps each source's values side by side, matched on the org number, the entity type's unique key. For every field, a survivorship rule picks one of those values. The result is the golden record: the one row per customer you'd want in your dimension table. Grein shows golden records as the source **Merged results**, and that's what the [REST API](api.md), the [OData feed](odata.md) and exports serve by default.

![A CRM and an ERP row for customer 556677-8899 are matched on the org number, each field's survivorship rule picks a value, and the resulting golden record feeds the REST API, the OData feed and exports.](../images/merging-golden-record.svg)

The terms below are in roughly the order you meet them when you set up a workspace.

## Entity type

A kind of master data, such as Customer, Product or Supplier: roughly a table. Each entity type has its own fields, records and settings. Its display name is what the app shows; its slug (`customer`) names it in API URLs and the OData feed. See [Entity types and fields](entities-and-fields.md).

## Field

An attribute of an entity type, such as Name, Founded or Credit limit: roughly a column. Each field has a [field type](entities-and-fields.md#field-types) (text, number, date, amount, a country code and so on), can be required or part of the unique key, and carries a [sensitivity label](sensitivity.md) and a [survivorship rule](merging.md#survivorship-rules).

## Record

One instance of an entity type: one customer, one product. A record has an ID of its own, and holds a set of values from each source that has sent data for it. Those per-source values are merged into the record's golden record.

## Source

Where data comes from: a CRM, an ERP export, a supplier's file, an enrichment, or people typing in the web app. Think of each source as its own staging table, keyed by the record. Two sources are built in: **Manual entry**, for values entered in the web app, and **Merged results**, which holds the golden records. You create the others, typically one per system that sends data. See [Sources](sources.md).

## Golden record

The merged version of a record: one value per field, chosen from all its sources by the fields' survivorship rules. It's what you see when you view **Merged results**, and what your reports and downstream systems should read. See [Merging and survivorship](merging.md).

## Survivorship rule

The rule that decides which value wins when sources disagree on a field: the highest-priority source's value, the most recent one, the one most sources agree on, the average or the median. Each field has its own. See [Survivorship rules](merging.md#survivorship-rules).

## Unique key

The field, or combination of fields, that identifies a record within an entity type, such as an org number or a product SKU. When a row arrives from an import or the API, Grein looks for a record with the same key: if there is one, the row's values are added to it under that row's source; if not, a new record is created. That's how the CRM's and the ERP's rows for the same customer end up in one record, and how imports and the API can upsert.

The unique key doesn't catch everything: two records with different keys can still be the same customer. Finding those is the job of duplicate detection, under data stewardship.

## Data stewardship

Reviewing and fixing what Grein can't settle on its own: pairs of records that may be the same thing (two possible duplicates, or an incomplete record and the record it may belong to), records missing part of their unique key, values that break a field's rules, and text in soft reference fields that may point at a record. In the app, it starts from **Fix data issues** in the sidebar. See [Data stewardship](stewardship.md).

## Sensitivity label

How restricted a piece of data is, on four levels: public, internal, sensitive and secret. Entity types and fields carry a label; users and API keys carry an access level, and see only what's at or below it. See [Sensitivity labels](sensitivity.md).

## Soft reference

A text field whose values Grein tries to match to records of another entity type. An invoice's "Supplier name" of "Fjallvind" can be matched to the supplier Fjällvind AB, and the match written to a reference field. Exact matches are linked automatically; close ones are suggested for someone to confirm. Unlike a [reference field](entities-and-fields.md#reference-fields), which stores a record's ID, a soft reference works from text. See [Soft references](entities-and-fields.md#soft-references).

## Vector embedding

A numeric representation of what a text value means. With embeddings turned on for a text field, Grein can match values that mean the same but are spelled differently, such as "Volvo Cars" and "Volvo Personvagnar", when it finds duplicates and soft references. Embeddings are computed in the background.

## Transformation

A step that tidies incoming values before they're validated, such as trimming whitespace, converting to upper case or keeping only digits. See [Transformations](validation-and-lookups.md#transformations).

## Enrichment

A step that adds data to a record when its input fields are saved, and writes the result to a source of its own. Grein has built-in enrichments (a phone number's standard formats, an address's parts, a country's details, values from a parent record, if–then rules you define, and extraction with AI), and you can also call a web service of your own and map its response to fields: for example, looking up a company's timezone from its country code. See [Enrichments](validation-and-lookups.md#enrichments).

## Background processing

Some work happens shortly after you save rather than while you wait: merging golden records (for entity types with auto-merge), finding possible duplicates and soft reference matches, computing vector embeddings, running queued enrichments and applying retention policies. Results usually appear within moments; a large import takes longer to work through.

## Workspace

Your organisation's own environment in Grein, with its own entity types, records, sources, users and API keys, kept fully separate from other workspaces. A person can belong to several workspaces, with a different role in each. Workspaces are sometimes called tenants.

---

[← Back to overview](../README.md)
