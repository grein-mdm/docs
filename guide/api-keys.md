# API keys

API keys let other systems use Grein: an ETL job loading the CRM's customers, Power BI reading golden records, an AI agent setting up entity types. A key authenticates requests to the [REST API](api.md) and the read-only [OData feed](odata.md). Like a person, each key has a [role](#api-key-roles), which decides what it can do, and a [sensitivity level](#api-key-sensitivity), which decides what data it can see.

Admins manage keys under **Settings**. API access isn't included in every plan: without it, the **API Access** section says so, its button is disabled, and existing keys are refused with `403 Forbidden`.

On some plans, API access is read-only: every key can read, whatever its role, but writing returns `403 Forbidden`, and new keys can only have the Viewer role. Connected [AI apps](mcp.md) can only read too. Upgrade the plan to write through the API; existing keys then get their own role back.

## Creating an API key

1. Go to **Settings** and click **Add** in the **API Access** section (**Manage** once the workspace has keys).
2. Under **New API Key**, enter a **Label**, such as "Data Pipeline" or "CRM Sync", and choose a **Role** (Editor by default) and a **Sensitivity level** (Internal by default).
3. Click **Create API Key**.
4. The new key appears at the top of the dialog. Click **Copy**, store it somewhere safe, then click **I've copied it — dismiss**.

![The API Access dialog right after creating a key: the new key with its Copy button, the list of keys, and the New API Key form.](../images/api-keys-new-key.png)

> [!WARNING]
> The key is shown only once. Grein can't show it again; if you lose it, [rotate](#rotating-a-key) the key to get a new one.

Keys start with `mdm_` followed by 32 hexadecimal characters, for example `mdm_0123456789abcdef0123456789abcdef`. The key list shows the first 12 characters as the key's prefix, so you can tell keys apart.

## Using an API key

Send the key as a Bearer token in the `Authorization` header:

```http
Authorization: Bearer mdm_0123456789abcdef0123456789abcdef
```

Tools that can't send a Bearer token, such as Power BI and Microsoft Fabric, can connect to the [OData feed](odata.md) with **Basic** authentication instead: enter any user name, and the API key as the password.

See [REST API](api.md) for the endpoints and [OData feed](odata.md) for connecting reporting tools.

## API key roles

A key's role decides what requests made with it may do:

| Role | Can |
|---|---|
| **Viewer** | Read entity types, sources and records, and the OpenAPI description. Every request that writes is refused with `403 Forbidden`. |
| **Editor** | Everything a Viewer can, and create, update, upsert and delete records, upload files, trigger a merge, and answer [stewardship](api.md#stewardship) questions (combining records, linking references). |
| **Admin** | Everything an Editor can, and change [the data model](api.md#the-data-model): create and change entity types and fields, remove fields, create sources, and set up duplicate detection. Also [find and permanently remove a person's data](api.md#remove-personal-data). |

Give a key the Viewer role when it only reads: a reporting tool, a website, or an AI assistant that answers questions about your data. Keep the Admin role for keys that set up or maintain the data model, and give it to as few tools as possible: an Admin key can change what every other key and every person in the workspace works with. The [OData feed](odata.md) is read-only and works with any role.

## API key sensitivity

A key's sensitivity level (Public, Internal, Sensitive or Secret) works like a [user's access level](sensitivity.md). The key reads and writes only the fields at or below its level: others are left out of responses and ignored in request bodies. If none of an entity type's fields are visible to the key, the API returns `403 Forbidden` for that entity type and the OData feed leaves it out. A reporting key with Internal sensitivity, for example, never returns Sensitive revenue figures or Secret bank details.

A key's role and sensitivity level are fixed when it's created. To change either, create a new key and delete the old one.

## Managing API keys

The key list in the API Access dialog shows each key's label, prefix, role, sensitivity, status (**Active** or **Disabled**) and when it was last used. Creating, rotating, disabling, enabling and deleting keys are recorded in the [privileged action log](audit.md#privileged-action-log).

Rotating, disabling or deleting a key can take up to a minute to reach requests that used it very recently. **Last used** is likewise accurate to within about a minute.

### Rotating a key

Click **Rotate** and confirm to replace the key with a new one. The old key stops working, and the new one is shown as when you create a key. The label, role, sensitivity level and history stay the same. Rotating a disabled key also enables it.

### Disabling and enabling

Click **Disable** to suspend a key without deleting it; requests with it are refused with `401 Unauthorized`. Click **Enable** to turn it back on.

### Deleting a key

Click **Delete** and confirm to remove a key permanently. This can't be undone.

## Multiple API keys

Give each integration its own key, with the role and level it needs. For example:

| Label | Role | Sensitivity | Used for |
|---|---|---|---|
| Data Warehouse | Viewer | Secret | Full nightly replication into the warehouse. |
| Public Website | Viewer | Public | Showing non-confidential company data on a website. |
| CRM Sync | Editor | Internal | A two-way integration with the CRM. |
| Modelling assistant | Admin | Internal | An AI agent setting up new entity types, deleted once it's done. |

Separate keys also tell you, in the record history and the audit trail, which integration changed what, and let you rotate or disable one without affecting the others.

## Audit attribution

Each key has its own identity in the audit trail. Records created or changed with the key appear in the [record history](viewing-and-editing.md#record-history) as `API — <label>`, for example `API — CRM Sync`.

---

[← Back to overview](../README.md)
