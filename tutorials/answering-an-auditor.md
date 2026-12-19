# Answering an auditor

Two questions come up in every audit: who changed this value, and when? And who has access, and who granted it? Grein keeps the evidence for both. You find each answer on screen, then export it for the audit period.

## What you need

- The Company data from [Your first golden record](first-golden-record.md).
- For step 1, any role on any plan.
- For steps 2 and 3, the admin role and a plan that includes auditing.

## 1. Who changed this value?

Say the auditor asks why Nordlys Analytics' employee count changed.

1. Open Company under **Data** in the sidebar.
2. Click Nordlys Analytics AB's number in the **#** column to expand it.
3. Click **Version history**.

The history page shows the current merged values at the top, then each source's changes: which fields changed, to what, when and by whom. Changes made through the API show the key as the user, for example `API — CRM sync`. That's a reason to give each integration its own [API key](../guide/api-keys.md) with a clear label.

![The history of Nordlys Analytics AB: each change to Employees in the CRM, with the API key that made it.](../images/tutorial-auditor-record-history.png)

## 2. Export the change history for a period

1. In the sidebar, under **Configure**, click **Settings**.
2. Under **Audit**, click **Export**.
3. Under **Data change history**, set **From** and **To** to the audit period. Both dates are included.
4. Click **Download CSV**.

Each row is one change to one value: `Timestamp (UTC)`, `User ID`, `Entity Type`, `Record ID`, `Field`, `Field Name`, `Source` and the new value in the column for its type. An empty value means the value was cleared. To follow one value through the period, filter on `Record ID` and `Field Name`. The export holds only the fields your access level lets you see.

![The Audit Exports dialog with From and To dates filled in for both exports.](../images/tutorial-auditor-exports.png)

## 3. Who has access, and who granted it?

For the current state, open **Settings**: under **Users**, click **Manage** to see every person's role and access level; under **API Access**, click **Manage** to see every key's role and sensitivity level.

For how it got that way, download the privileged action log from the same Audit Exports dialog: set the dates under **Privileged action log** and click **Download CSV**. It lists invitations, role and access-level changes, removed users, API key changes, schema changes and data purges, each with who did it, when and from which IP address.

Nobody can edit or delete entries in the privileged action log, and they're kept indefinitely. Two things are removed to protect personal data: IP addresses after 12 months, and the email address of a person whose account is anonymised, which is replaced by a pseudonym. Export the log regularly if you need to keep IP addresses longer.

## 4. Before you purge or set retention

Purging history (**Purge...** under **Data storage** in **Settings**) and [retention policies](../guide/entities-and-fields.md#retention-policies) permanently delete change history along with the data. If you must keep audit evidence for a number of years, export the change history before it's purged, and set retention periods no shorter than your obligation.

## Next steps

You can now show an auditor who changed a value, and who has access and why.

- [Auditing](../guide/audit.md): every event and CSV column.
- [Restricting sensitive fields](restricting-sensitive-fields.md): limit who sees what in the first place.

---

[← Back to tutorials](README.md)
