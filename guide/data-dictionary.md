# Data dictionary

The data dictionary lists every entity type and field you can see on one page, with their API names, types, descriptions, sensitivity and keys. Send people here when they need to know what a column in the [REST API](api.md) or a Power BI model built on the [OData feed](odata.md) means.

Click **Data Dictionary** under **Tools** in the sidebar. Every member of the workspace can open it, viewers included, and it always shows the current schema. If your plan includes API access, **API documentation** at the top opens the [REST API](api.md)'s interactive reference.

![The Data Dictionary: each entity type with its description and a table of its fields, their types, descriptions and sensitivity.](../images/data-dictionary-overview.png)

## What the dictionary shows

Each entity type has a section headed by its display name and its slug, with its description below if it has one. Click the name to open its [schema page](entities-and-fields.md#the-schema-page). The table lists the entity type's fields:

| Column | Shows |
|---|---|
| **Field** | The field's display name. |
| **API name** | The field's name in the [REST API](api.md) and the [OData feed](odata.md). |
| **Type** | The [field type](entities-and-fields.md#field-types), such as `text`, `number` or `reference`. |
| **Description** | The field's description, if it has one. |
| **Sensitivity** | The level a user needs to see the field. See [Sensitivity in the dictionary](#sensitivity-in-the-dictionary). |
| **Required** | "Yes" if every record must have a value. |
| **Unique** | "Yes" if the field is part of the entity type's unique key. |

**Required** and **Unique** show each field's default. Settings for individual sources ([source key overrides](entities-and-fields.md#source-key-overrides)) are shown on the schema page instead.

[Deactivated](entities-and-fields.md#deactivating-an-entity-type) entity types and [removed](entities-and-fields.md#removing-a-field) fields aren't listed.

> [!TIP]
> The dictionary is only as useful as its descriptions. Admins write them on the entity type's edit page and on each field's [edit page](entities-and-fields.md#editing-a-field).

## Sensitivity in the dictionary

You see only what your access level allows, as everywhere else in Grein (see [how visibility is determined](sensitivity.md#how-visibility-is-determined)). Entity types above your level are left out, and so are fields whose sensitivity is above it. So two people can see different dictionaries.

The **Sensitivity** column shows each field's effective level: the stricter of the field's own label and its entity type's. When the level comes from the entity type, hovering over the badge shows **Set by the entity type**. The schema page, by contrast, shows the field's own label, marked as [overridden](sensitivity.md#the-overridden-indicator) when the entity type's is stricter.

> [!NOTE]
> Nothing on the page says that something is hidden from you. If you expect an entity type or field that isn't listed, ask a workspace admin to check your [access level](users-and-permissions.md#changing-a-users-role-or-access-level).

## Exporting and printing

The dictionary has no download of its own. Print it from your browser, or get the schema in a machine-readable form from the [REST API's data model endpoints](api.md#the-data-model) or the [OData feed's](odata.md) metadata. Either way, you get only the entity types and fields your own access level allows.

---

[← Back to overview](../README.md)
