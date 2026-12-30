# Auditing

Grein keeps two audit trails. The **data change history** records every value a source sets, changes or clears, so you can answer "who changed this customer's VAT number, and when?". The **privileged action log** records who changed permissions, API keys, the data model and workspace settings. Admins can export both as CSV under **Settings**, in the **Audit** section.

Audit exports need a plan that includes auditing; on other plans the **Export** button is disabled. Each record's history page is available on every plan.

## Data change history

Every time a source's value for a field is set, changed or cleared, in the web app, through the [REST API](api.md), by an [import](importing-data.md) or by an [enrichment](validation-and-lookups.md#enrichments), the change history gets an entry with:

- **Timestamp** (UTC).
- **User**: who made the change. Changes made with an API key are attributed to the key, as `API — <label>` (see [API keys](api-keys.md#audit-attribution)).
- **Entity type** and **record ID**.
- **Field**.
- **Source**: the source the value belongs to.
- **Value**: the new value. An entry without one means the value was cleared.

Merged values aren't recorded separately: they're recalculated from the source values, which are all in the history.

To see one record's history, expand it in the data grid and click **Version history** (see [Record history](viewing-and-editing.md#record-history)).

## Privileged action log

Administrative and security-relevant actions, in the web app or through the API, are logged separately. Entries are only ever added; nobody can edit or remove them. The one exception is personal data: a former user's email address is replaced by a pseudonym when their account is [anonymised](users-and-permissions.md#what-happens-to-a-removed-users-personal-data), and so is the address of someone whose [invitation](users-and-permissions.md#inviting-a-user) ended unused.

| Category | Events |
|---|---|
| `authorization` | User invited, user joined automatically (`user_auto_joined`), invitation revoked, user removed, role or access level changed, owner changed, agreements accepted, passkey reset sent. An AI app [connected](mcp.md#connecting-as-yourself) to the workspace (`app_connected`, with what it may do) or disconnected (`app_disconnected`). |
| `api_key` | API key created, rotated, enabled, disabled or deleted. |
| `schema` | Entity type created, updated, deactivated, activated or deleted. Field created, updated, removed or reordered, or its type changed (`field_type_changed`, with the old and new type and the number of values). Source created or deleted; source order changed through the API. How duplicates are found, or the minimum match, changed. |
| `config` | AI settings updated or removed, defaults and locale changed, organisation details changed, sign-in methods changed, joining automatically turned on, changed or off, subscription cancelled or kept, workspace deleted. The statement for a [currency conversion](enrichments.md#currency-conversion) accepted (`enrichment_terms_accepted`, with its version). |
| `data` | History purged. Records merged by hand, permanently deleted (`record_erased`), changed or deleted with bulk actions, or restored (`records_restored`), and whether deleted records were [blocked from coming back](viewing-and-editing.md#blocking-deleted-records); a record's fields cleared of [personal data](personal-data.md) (`record_fields_erased`, with the fields' names); references to a deleted record cleared. Stewardship answers: records combined, a pair marked different, references linked or rejected, an incomplete record deleted, an [enrichment's result chosen](stewardship.md#choosing-between-results) (`result_chosen`), all its results rejected (`results_rejected`), or either undone. How many records Grein [combined automatically](stewardship.md#combining-automatically), and records taken apart again. All records of an entity type checked again for duplicates. An enrichment run for existing records, by an admin or on its [schedule](enrichments.md#running-an-enrichment-on-a-schedule) (without a user), or its paused records resumed. |
| `privacy` | A former user's account anonymised, or the email address of someone who never accepted their invitation replaced. Logged by Grein itself, without a user. |

Each entry records:

- **Timestamp** (UTC).
- **User**: the email address of whoever performed the action, or `API — <label>` for an API key.
- **Category** and **Action**: what kind of operation it was, for example `authorization` and `role_changed`.
- **Target**: the type and ID of the affected object (a user, entity type, field, API key…), where there is one.
- **Detail**: a JSON object with more context, such as the new role, the access level, or the AI provider and model.
- **IP address**: where the request came from.

## Exporting audit data

1. Go to **Settings** and click **Export** in the **Audit** section.
2. In the **Audit Exports** dialog, optionally enter **From** and **To** dates for the export you want. Both dates are included; leave them blank to export everything.
3. Click **Download CSV** under **Data change history** or **Privileged action log**.

![The Audit Exports dialog: date ranges and Download CSV buttons for the data change history and the privileged action log.](../images/audit-exports.png)

Rows are sorted newest first, with timestamps in ISO 8601, UTC (for example `2026-04-05T14:23:01Z`).

| Export | Columns |
|---|---|
| Data change history | `Timestamp (UTC)`, `User ID`, `Entity Type`, `Record ID`, `Field`, `Field Name` (the machine name), `Source`, `Text Value`, `Number Value`, `Date Value`, `Bool Value` |
| Privileged action log | `Timestamp (UTC)`, `User`, `Category`, `Action`, `Target Type`, `Target ID`, `Detail`, `IP Address` |

In the change history, `User ID` is the user's numeric ID, and only the value columns that fit the field type are filled in; amount and unit fields use the text column for the currency or unit and the number column for the amount. The export holds only the fields your [access level](sensitivity.md) lets you see.

Only admins can export, as only admins see the settings page.

## Retention

Two things remove change history:

- **Purging by hand.** Under **Settings**, click **Purge...** in the **Data storage** section and enter how many days of history to keep. Change history older than that is permanently deleted, together with deleted records, removed fields and other deleted data older than the same period. [Enrichments](validation-and-lookups.md#enrichments) that use a purged entity type, field or source are deleted with it. Records that are [blocked from coming back](viewing-and-editing.md#blocking-deleted-records) keep their unique key. Enter 0 to delete all history and deleted data. Each purge is recorded in the privileged action log.
- **Retention periods.** When an entity type or field has a [retention period](entities-and-fields.md#retention-policies), Grein applies it once a day: values that haven't changed within the period are removed, with their change history. If both the field and its entity type have one, the shorter applies. A record is removed only once it has no values left. These runs aren't recorded in the privileged action log.

> [!WARNING]
> Purged history can't be recovered. Export the change history first if you need to keep it.

Neither removes privileged action log entries; they're kept indefinitely. Personal data in them is removed, though:

- **IP addresses** are removed from entries older than 12 months. The rest of each entry stays.
- When a user's account is **anonymised**, their email address is replaced by a pseudonym and the IP addresses of their actions are removed. See [what happens to a removed user's personal data](users-and-permissions.md#what-happens-to-a-removed-users-personal-data).
- When an **invitation ends unused** (revoked or expired) and the person hasn't signed in or been invited again within 30 days, their address in the invitation's entries is replaced by a pseudonym. See [Inviting a user](users-and-permissions.md#inviting-a-user).

To keep IP addresses longer, for your own security records for example, export the privileged action log regularly.

---

[← Back to overview](../README.md)
