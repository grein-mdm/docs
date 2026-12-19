# Sensitivity labels

Sensitivity labels decide who sees which data. You label entity types and fields with a level, and give each user and API key an access level; anything labelled above someone's level doesn't exist for them, in the web app, the [REST API](api.md), the [OData feed](odata.md) and [natural language query](ai-query.md) alike. A reporting key can then read your customer register without ever returning bank account numbers.

## The four levels

From least to most restricted:

| Level | Typical use |
|---|---|
| **Public** | Data you could publish, such as company names and websites. |
| **Internal** | General business data that shouldn't leave the organisation. The default. |
| **Sensitive** | Confidential data for a limited group, such as revenue or credit limits. |
| **Secret** | Highly confidential data, such as bank account numbers or personal identity numbers. |

## Where labels are assigned

| What | Where you set it | Default |
|---|---|---|
| Entity type | **Sensitivity** on the entity type's form | Internal |
| Field | **Sensitivity** in the field's **Data Governance** dialog | The entity type's level |
| User | **Access Level** in the Users dialog under [Settings](users-and-permissions.md#changing-a-users-role-or-access-level) | Internal (Secret for whoever creates the workspace) |
| API key | **Sensitivity level** when [creating the key](api-keys.md#creating-an-api-key) | Internal |

Labelling entity types and fields isn't included in every plan. Without it, their **Sensitivity** settings are disabled with the hint "Upgrade your plan to configure sensitivity labels": new entity types get Internal, new fields their entity type's level, and existing labels are kept. User access levels and API key levels can always be set.

![The Data Governance dialog of a field, with its sensitivity label.](../images/sensitivity-field-governance.png)

## How visibility is determined

A user or API key sees a field only if their access level is equal to or higher than the field's **effective sensitivity**: the stricter of the entity type's level and the field's own.

For example, a Company entity type labelled **Internal** has these fields:

| Field | Field's level | Effective level | Public user | Internal user | Sensitive user | Secret user |
|---|---|---|:---:|:---:|:---:|:---:|
| Company name | Public | Internal | | ✓ | ✓ | ✓ |
| Annual revenue | Sensitive | Sensitive | | | ✓ | ✓ |
| Bank account | Secret | Secret | | | | ✓ |

Company name is labelled Public, but the entity type is stricter, so it's effectively Internal. A Public user doesn't see the Company entity type at all.

## What happens when a field is hidden

A hidden field doesn't exist for that user or key. It's left out of:

- the data grid, the new record form and CSV exports
- the record history page
- the schema page and the [Data Dictionary](data-dictionary.md)
- the import column mapping
- the [data stewardship](stewardship.md) views
- [natural language query](ai-query.md)
- API responses (and the API ignores it in request bodies)
- the [OData feed](odata.md), which also leaves out an entity type with no visible fields

Nobody can write to a field they can't see. When they edit a record, its hidden fields keep their values.

## What happens when an entire entity type is hidden

If a user's access level is below the entity type's, the whole entity type is hidden:

- It isn't listed under **Data** in the sidebar, under **Schemas**, in the [Data Dictionary](data-dictionary.md), on the data stewardship overview or in the import page's entity type list.
- [Natural language query](ai-query.md) can't use it, it can't be used for [AI extraction](ai-extraction.md), and its records can't be used to [try out](enrichments.md#try-it-out) an enrichment.
- Opening one of its pages directly, for example from a bookmark, shows **Access denied**. That includes its fields' settings, so an admin needs a high enough access level to manage it.

For an API key, the entity type is left out of the API's schema listing and the OData feed, and requests for it return `403 Forbidden`.

## The overridden indicator

On the schema page, a field whose own level is lower than its entity type's has its sensitivity badge struck through: the entity type's stricter level applies instead. In the example above, Company name's **Public** badge is struck through. The [Data Dictionary](data-dictionary.md#sensitivity-in-the-dictionary) shows the effective level instead, with **Set by the entity type** when you hover over the badge.

## Best practices

- Label each entity type at the level of its least sensitive fields, and raise the fields that need more protection.
- Give people the lowest access level they need. You can raise it later.
- Give each integration its own [API key](api-keys.md) with the level it needs, rather than sharing one high-level key.
- Role and access level are independent. An admin with Internal access can manage entity types and users but doesn't see Sensitive or Secret fields or entity types, and can't manage them. Admins who look after sensitive fields need a matching access level.

---

[← Back to overview](../README.md)
