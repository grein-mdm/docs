# Entity types and fields

An entity type is a kind of master data, such as Customer or Product, and its fields are its columns. Together they're the schema that the data grid, imports, the [REST API](api.md) and the [OData feed](odata.md) all follow. Only admins can change them. Everyone in the workspace can read the current schema, with descriptions, types and keys, in the [data dictionary](data-dictionary.md).

## Creating an entity type

Click **Schemas** under **Configure** in the sidebar, then **New Entity Type**. You can also create an entity type and its fields from a file when you [import data](importing-data.md).

- **Display Name**: the name shown throughout the app, such as "Customer".
- **Slug**: the name in API URLs and the OData feed, such as `customer`. Grein suggests one from the display name. It starts with a letter, has only lowercase letters, digits and underscores, and is at most 100 characters. `id`, `created_at`, `updated_at`, `entities`, `sources`, `lookups`, `datatypes` and `privacy` are reserved. To change it later, click **Change** next to it. When you save, Grein first lists what the new slug breaks: API clients and scripts that use the old one, and reports on the OData feed. Click **Save** again to change it.
- **Description**: optional; what the entity type holds. It's shown on the schema page and in the data dictionary.
- **Auto-merge**: on by default. Grein updates the golden records shortly after source data changes. Turn it off to [merge](merging.md#triggering-a-merge) only when you choose to.
- **Display name field**: which field names a record where other records refer to it. You can choose it once the entity type has fields, on its **Edit** form. See [What records are called](#what-records-are-called).
- **Sensitivity**: the [sensitivity label](sensitivity.md) for all of the entity type's records. Defaults to Internal.
- **Retention period (days)**: optional. Values not edited for this many days are deleted automatically. See [Retention policies](#retention-policies).

Sensitivity labels and retention periods depend on your plan: without them, the settings are shown but can't be changed. Your plan may also limit how many entity types you can create.

How Grein finds records that may be duplicates is set on the entity type's own **Find duplicates** page, which the schema page and the edit form link to. See [Finding duplicates](stewardship.md#finding-duplicates).

## The schema page

Each entity type has a schema page, which opens when you create it, from **Schema** in the **Schemas** list, and from **Schema** in its data grid. It lists the fields with their API name, type, sensitivity, whether they're required or unique, how they're used to find duplicates (**Same value** or **Similar value**) and their survivorship rule. Fields with vector embeddings have a sparkle icon next to their type.

From here, admins add, edit, remove and reorder fields, and open **Find duplicates** and **Edit** for the entity type. **View Records** opens the [data grid](viewing-and-editing.md). To reorder fields, drag a field by its handle, or tab to the handle and press the up or down arrow key. The order is the column order in the grid and in API responses.

If any field has [source key overrides](#source-key-overrides), a **Key Constraints by Source** table below the fields shows each source's unique key and required fields.

![The schema page of the Customer entity type: its fields with their types, unique keys and duplicate settings.](../images/entities-and-fields-schema-page.png)

## Adding a field

Click **Add Field** on the schema page. The **Identity** settings are on the form itself. The other settings are grouped in sections that open in a dialog. Each section's button reads **Add** while the section holds only the defaults, and **Change** once something in it is set, so you can see at a glance which sections a field uses.

> [!TIP]
> Give every entity type a unique key early. Without one, imports and API upserts can't find existing records, and values from different sources can't be matched to the same record.

![The New Field form: the field's name, API name and type, followed by its optional sections, each with an Add button.](../images/entities-and-fields-new-field.png)

### Identity

- **Display Name**: the column header in the grid and the label in forms.
- **Description**: optional; what the field means and how to use it. It's shown on the schema page and in the data dictionary.
- **API name**: the field's key in the API and its column name in the OData feed. Grein suggests one from the display name. The rules are the same as for a slug (lowercase letters, digits and underscores, starting with a letter, at most 100 characters), it must be unique within the entity type, and `id`, `created_at`, `updated_at`, `source` and `source_id` are reserved. Amount and quantity fields also get a currency or unit column in the OData feed (`price` gets `price_currency`, `weight` gets `weight_unit`), so those names can't be used for other fields of the entity type. To change it later, click **Change** next to it. When you save, Grein first lists what the new name breaks, such as API clients, OData reports and import files that use the old one. Click **Save** again to change it.
- **Field Type**: what kind of data the field holds. See [Field types](#field-types). To change it later, see [Changing a field's type](#changing-a-fields-type).
- **Referenced Entity Type** and **Lookup field** (reference fields only): what the field points to. See [Reference fields](#reference-fields).
- **Required**: a value must be given when a record is created or updated. This is the default for all sources, and can be [overridden per source](#source-key-overrides).
- **Unique**: makes the field part of the entity type's unique key. A row from an [import](importing-data.md) or the [API](api.md), or a value from another source, with the same key value updates the same record instead of creating a new one. Several unique fields together form a composite key. A unique field is always required. Amount, quantity and JSON fields can't be unique.

The unique key decides which record a row updates, not which records are duplicates. Two records with different keys can still be the same customer; Grein finds those on the fields you choose under [Finding duplicates](stewardship.md#finding-duplicates).

### Source key overrides

When you have sources besides Manual entry, you can give a field different settings per source, because systems rarely deliver the same set of fields. For example, the ERP may be required to send a customer number that the CRM doesn't have. Choose a source in the list, then set its **Required** and **Unique** checkboxes.

A source that doesn't have your unique key at all can have a key of its own, such as the system's own customer ID: tick **Unique** for that source on the ID field, and untick it on the shared key. Its imports and API loads are then matched on the ID. See [Sources without the shared key](api.md#sources-without-the-shared-key) for the steps.

Ticking **Defer Errors** lets that source's invalid values in instead of refusing the row. They're kept out of the golden record and flagged for someone to fix. See [Deferred validation errors](validation-and-lookups.md#deferred-validation-errors).

Amount and quantity fields have no source key overrides.

### Format

- **Default Value**: filled in when someone creates a record in the web app. Amount and quantity fields have none; an admin can set a workspace-wide [default currency and units](viewing-and-editing.md#default-currency-and-units) instead.
- **Validation Rules**: limits that depend on the field type, such as a minimum and maximum length or a pattern for text, a range and decimal places for numbers, the earliest and latest date, or the allowed values of an enum. See [Validation rules](validation-and-lookups.md#validation-rules).
- **Convert incoming values to** (quantity fields only): converts every incoming value to the unit you choose.

Lookup and custom field types have no Format section, as their validation is built in.

### Data processing

- **Survivorship Rule**: picks the golden record's value when sources disagree. Defaults to **Source Priority**; **Average** is only offered for number, percent, date and datetime fields. See [Survivorship rules](merging.md#survivorship-rules).
- **Transformations**: steps that tidy incoming values before validation, such as trimming whitespace. Not available for amount and quantity fields; JSON fields can only be trimmed. See [Transformations](validation-and-lookups.md#transformations).

### Matching

Only text fields have this section.

- **Enable vector embeddings for matching**: Grein computes an embedding of each value in the background, so that values can be matched on what they mean rather than only how they're spelled. Embeddings are used for [soft reference](#soft-references) matching, and to find duplicates by meaning when the field is compared as a **Similar value** (the **Also compare by meaning** option on the [Find duplicates](stewardship.md#finding-duplicates) page sets the same thing). Turn it on for names and addresses; leave it off for codes and identifiers. When you turn it on for an existing field, its existing values get embeddings in the background.
- **Soft reference**: links the field to a text field of another entity type, so Grein can work out which record a value refers to. When you choose one, also choose the **Target source for matched references**. See [Soft references](#soft-references).

### Data governance

- **Sensitivity**: the field's [sensitivity label](sensitivity.md). The stricter of the field's and the entity type's label applies. Defaults to the entity type's.
- **Retention period (days)**: the field's values are deleted when they haven't been edited for this many days. Leave it blank to use the entity type's period. See [Retention policies](#retention-policies).
- **Personal data**: tick it for fields that say something about a person, such as a name or an email address. They're then suggested when you [remove someone's personal data](personal-data.md), and [natural language query](ai-query.md#letting-the-ai-read-records) never sends their values to the AI model. It doesn't change who can see the field.

Like the entity type's, the sensitivity and retention settings depend on your plan.

## Field types

The **Field Type** list groups the types as below.

### Built-in types

| Type | Holds |
| --- | --- |
| `text` | Free text. Supports a minimum and maximum length and a pattern. |
| `number` | A number. Supports a minimum, a maximum and decimal places. |
| `percent` | A percentage, entered as `12.5` or `12.5%` and shown with a % sign. Supports the same rules as number. |
| `date` | A calendar date, `YYYY-MM-DD`. Supports an earliest and a latest date. |
| `datetime` | A date and a time, `YYYY-MM-DD HH:MM:SS`. A date without a time means midnight. See [Dates and times](#dates-and-times). |
| `time` | A time of day from `00:00` to `23:59:59`. For a length of time, such as a duration, use the **Time** [quantity type](#quantity-types) instead. |
| `boolean` | True or false, shown as a checkbox. |
| `enum` | One of a fixed list of values, set in the field's Format section. |
| `reference` | A link to a record of another entity type, or of the same one, stored as that record's ID. See [Reference fields](#reference-fields). |
| `amount` | A sum of money: a three-letter currency code and an amount, such as `USD 1,234.56`. Supports a minimum, a maximum and decimal places. Can't be unique. |
| `json` | A JSON object or array, such as `{"city": "Malmö"}`. A value that isn't valid JSON is refused. It's stored without extra spaces or line breaks, so the same data written differently doesn't count as a change. Can't be unique or used to find duplicates. Use an [Extract JSON](enrichments.md#extract-json) enrichment to copy values from it into other fields. |

### Dates and times

`datetime` and `time` fields hold the time as it was written, without a time zone: 14:30 in is 14:30 out, wherever you are. A value with a time zone, such as `2026-03-31T14:30:00Z` or `14:30+02:00`, is refused. If your systems are in different time zones, decide which one a field uses, say so in its description, and convert the times before you send them.

Seconds are optional and can have up to three decimals. A value with more decimals is refused rather than rounded.

### Quantity types

A quantity field holds a number with a unit of measurement, such as `100 km` or `3.5 kg`. Each quantity type covers one kind of measurement (distance, mass, area, volume, temperature, time, energy, power and more), and the list shows its SI unit. To store every value in the same unit, choose it under **Convert incoming values to** in the Format section. Quantity fields can't be unique.

### Lookup types

A lookup field accepts only values from a list that Grein maintains, such as country or currency codes. Common names and alternative codes are translated to the stored code, so "United States", "US" and "USA" all become the same country. Country fields also accept country names in many languages, such as "Tyskland" and "Allemagne" for Germany.

A **Legal form** field holds a company's legal form as its ISO 20275 code (ELF code), such as `XJHM` for a Swedish *aktiebolag*. Grein keeps the list up to date from GLEIF: about 3,600 legal forms in 130 countries, including ones no longer in use. Each form is named in its country's language, using the first name GLEIF lists when there are several. Many forms share a name (there are dozens of "Limited partnership"s), so a shared name gets its state, province or country added, as in "Limited partnership (US-DE)", and the code too if that isn't enough.

### Custom types

Custom types enforce a specific format, such as a phone number in international format or an industry code. They're listed under **Custom** in the **Field Type** list; hover over one to see its description. A custom type can tidy a value before checking it, for example by removing spaces or converting to capitals, and the tidied value is what's stored. Some also verify check digits, so a mistyped digit is caught even when the value has the right shape, and some display the stored value in groups that are easier to read.

| Type | Stored as | Notes |
|---|---|---|
| **Phone Number** | `+46701234567` | International (E.164) format: a `+`, the country code and the number, without spaces. |
| **NACE code** | `62.01` | A section letter, a division, a group or a class. |
| **NAICS code** | `541511` | A sector down to a national industry, 2 to 6 digits. |
| **IBAN** | `SE4550000000058398257466` | Accepted with or without spaces, dashes or dots, in any case, with or without a leading "IBAN". Stored without spaces, in capitals, and shown in groups of four (`SE45 5000 0000 0583 9825 7466`). The check digits and the country's length are verified, so a mistyped or swapped digit is refused. The REST API and the OData feed return the stored value, without spaces, as payment files and other systems expect. |

## Reference fields

A `reference` field links each record to a record of another entity type: an Invoice can reference the Supplier that issued it. It can also point to its own entity type: a **Parent company** field on Customer links each customer to the customer that owns it. An entity type can have only one field that refers to itself. See [Hierarchies](hierarchies.md).

Under **Field Type**, choose the **Referenced Entity Type**, then a **Lookup field**: one of that entity type's unique fields, such as the supplier number. People and integrations then enter the supplier number rather than an internal record ID, and Grein finds the record. A lookup field is required, so the referenced entity type needs at least one unique field; the form tells you if it has none.

The referenced record must exist before you refer to it. The exception is a file with both parents and children of the same entity type, which can be [loaded in one go](hierarchies.md#loading-a-hierarchy).

### What records are called

A lookup field is often a number, which is right for integrations but says little to people. In the web interface, a reference therefore shows the referenced record's name, and you pick a record by typing part of its name or its lookup value.

The name comes from the referenced entity type's **Display name field**, on its **Edit** form. **Automatic** uses the first text field that isn't part of the unique key, such as Company name. Text, number, date, time, list and lookup fields can be chosen. If you don't have [clearance](sensitivity.md) for the field, you see the lookup value instead. A record without a name is shown by its record number, such as `#42`, with a note that says so.

## Soft references

A soft reference works out which record of another entity type a text value refers to, when your data has a name rather than a key. Say your invoices come with a supplier name, sometimes misspelled ("Fjallvind" for "Fjällvind AB"), and you want a proper link to the Supplier record.

You need three fields:

1. A text field holding the value to match, such as Supplier name on Invoice.
2. A text field on the other entity type to match it against, such as Name on Supplier.
3. A [reference field](#reference-fields) on your entity type pointing to the other entity type, such as Supplier on Invoice. Matches are written here.

On the first field's edit page, open **Matching**, choose the second field under **Soft reference**, and choose a **Target source for matched references**: the source the matches are written to.

Grein then compares the values with the other entity type's golden records in the background, the values already there as well as new ones. An exact match is written straight to the reference field. A near match, at least as alike as the entity type's [minimum match](stewardship.md#how-alike-records-must-be), becomes a suggestion that the [Compare](stewardship.md#linking-references) page asks someone to confirm. Records whose reference is already set aren't matched again.

With vector embeddings on both text fields, values are compared on what they mean, which catches more than spelling. Otherwise Grein compares the text itself, which handles small differences such as "Jonh Smith" and "John Smith".

![The Matching dialog of an invoice's Supplier name field, set up as a soft reference to the suppliers' names.](../images/entities-and-fields-soft-reference.png)

## Editing a field

Click **Edit** next to a field on the schema page. To change the field type, see [Changing a field's type](#changing-a-fields-type). Changing the [API name](#identity) breaks whatever uses the old one, so Grein lists what that is before it saves.

## Changing a field's type

Say an import made every field `text`, and you want real dates and numbers. Click **Change…** next to **Field Type** on the field's edit page, choose the new type and click **Check**. Nothing is changed yet: Grein goes through the field's values in every source and shows how they would be converted, which ones can't be, and what else changes.

| From | To | How values are converted |
|---|---|---|
| Any type | `text` | As they're shown, such as `2026-03-31` or `12.5 kg`. A reference becomes the referenced record's lookup value. |
| `text` | `date` | You choose how the dates are written, such as `DD/MM/YYYY`. A value with a time of day can only become a `datetime`. |
| `text` | `datetime` | You choose how the dates are written. The time comes after the date, such as `14:30` or `2:30 PM`; without one, it's midnight. |
| `text` | `time` | Values such as `14:30`, `14:30:15` or `2:30 PM`. |
| `date` | `datetime` | The time is midnight. |
| `datetime` | `date` | Only when every value is at midnight, so that no time is lost. |
| `text` | `number`, `percent` | Values must follow the workspace's number format, under **Settings** › **Defaults and locale**. |
| `text`, `number` | `boolean` | `true`, `yes` and `1` become true; `false`, `no` and `0` become false. |
| `text` | `enum` | Grein suggests the allowed values from the values there are, and you can edit the list. |
| `text` | A lookup type | Codes and names are recognised, such as `SE` or `Sweden` for a country. |
| `number` | `amount`, a quantity type | You choose the currency or unit that the numbers are in. |

The type can only be changed when every value can be converted. Click a source next to a value in the list to find its records in the data grid, correct them, and check again. A value from another system has to be corrected there and sent again, or it comes back with the next import.

When the check passes, click **Change type**. All values are converted, or none if anything goes wrong. The field keeps its API name, its place and its other settings, except those that the new type can't have. Older values in a record's [history](viewing-and-editing.md#record-history) are shown as they were, marked with their old type.

> [!IMPORTANT]
> Imports and integrations must send the new type's format from now on. Dates, for example, are always sent as `YYYY-MM-DD`, whichever format you chose for the conversion. The field's type also changes in the API and the OData feed, so check the reports that use it.

You need [clearance](sensitivity.md) for the field, as the check shows its values. A field with more than 300,000 values, counting each source's, can't be converted this way. Nobody can save records while the values are converted, which can take up to a minute for a large field.

## Removing a field

Click **Remove** next to a field on the schema page. Its data is kept, but the field disappears from the app, the API, the [OData feed](odata.md) and [natural language queries](ai-query.md). A field that an [enrichment](validation-and-lookups.md#enrichments) uses can't be removed until the enrichment is deleted.

A removed field gives up its API name, so you can add a new field with the same name straight away. The new field starts empty: it doesn't take over the removed field's data. In the [change history export](audit.md), the removed field's API name gets a tilde and a number (`street~42`), so the two can be told apart.

## Retention policies

Retention policies delete data you no longer need, which helps you meet privacy rules such as the GDPR. Retention counts from each value's last edit, so data that's kept up to date is never deleted early.

| Set on | What it deletes |
|---|---|
| The entity type | Every value, in any source, not edited within the period. A record with no values left is deleted. |
| A field | That field's values, in all sources, not edited within the period. The rest of the record stays. Use it for personal data that must go sooner, such as a date of birth. |

If both the field and its entity type have a period, the shorter one applies. If neither has one, data is kept.

Deleted values take their change history with them, and can't be recovered. References to a deleted record are cleared. A record that's [blocked from coming back](viewing-and-editing.md#blocking-deleted-records) keeps its unique key past the period, until you restore it or delete it permanently. The golden record is merged again from the values that are left: right away with auto-merge, otherwise the next time you merge. Retention runs once a day (UTC). See [Retention](audit.md#retention) for how it affects audit data.

## Deactivating an entity type

On the entity type's edit page, click **Deactivate**. A deactivated entity type is read-only: its records can be viewed, but not created, changed, imported or deleted, and its schema can't be changed. It's marked Inactive in the **Schemas** list and leaves the Data section of the sidebar. Click **Re-activate** on the same page to bring it back.

To delete an entity type for good, deactivate it first, then click **Delete** on its edit page.

> [!WARNING]
> Deleting an entity type can't be undone.

---

[← Back to overview](../README.md)
