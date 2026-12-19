# Restricting sensitive fields

Not everyone who works with company data should see revenue figures. You label Annual revenue as Sensitive and check that it disappears for an API key, a report and a colleague who aren't cleared for it, while the rest of the company record stays visible to them.

## What you need

- The Company entity type from [Your first golden record](first-golden-record.md).
- The admin role, with the access level Sensitive or Secret yourself. Otherwise the field disappears for you too.
- A plan that includes sensitivity labels.

## 1. Label the field

1. Open the Company schema page and click **Edit** next to **Annual revenue**.
2. Under **Data Governance**, click **Add**.
3. Set **Sensitivity** to **Sensitive** and click **Done**.
4. Click **Save**.

Annual revenue now has a Sensitive badge on the schema page. Company itself stays Internal, so everything else about a company is still visible to people and keys with Internal access.

![The Company schema page with Annual revenue labelled Sensitive.](../images/tutorial-restricting-schema.png)

## 2. Check it with an API key

1. In the sidebar, under **Configure**, click **Settings**.
2. Under **API Access**, click **Add** (or **Manage** if the workspace has keys already).
3. Under **New API Key**, enter `Reporting` as the **Label**, choose **Viewer (read only)** as the **Role** and **Internal** as the **Sensitivity level**, and click **Create API Key**.
4. Copy the key from the banner.
5. Ask for one company with it:

   ```bash
   curl -s "$GREIN_URL/api/v1/company?pageSize=1" -H "Authorization: Bearer <the Reporting key>"
   ```

   The record has no `annual_revenue`, and `GET /api/v1/entities` doesn't list the field either. To this key, the field doesn't exist.
6. Send the same request with a key whose level is Sensitive or Secret: `annual_revenue` is there.

Writing is covered too. When a key below Sensitive creates or updates a company and sends `annual_revenue`, Grein ignores that value and keeps the stored one.

![The New API Key form filled in: label Reporting, role Viewer, sensitivity level Internal.](../images/tutorial-restricting-api-key.png)

## 3. Check it in a report

Connect Excel or Power BI to the [OData feed](../guide/odata.md) with the Reporting key, as in [Analysing Grein data in Excel](analysing-in-excel.md). The `company` table has no `annual_revenue` or `annual_revenue_currency` columns. They aren't empty; they aren't in the feed at all for this key.

## 4. Check it for a colleague

1. In **Settings**, under **Users**, click **Manage**.
2. Find a colleague whose **Access Level** is **Internal**, or click **Invite** and invite one with that level.

When they open Company, there is no Annual revenue column: not in the grid, the CSV export, the record history, the data dictionary or the Query page. If they're an editor, they can still edit the other fields, and the revenue values stay as they are.

## Applying this to real data

- Set each entity type to the level of its least sensitive fields, and raise individual fields above it.
- Give people and API keys the lowest level they need. One key per integration lets each have exactly what it needs.
- A key's level can't be changed after it's created. To change it, create a new key and delete the old one.

## Next steps

Revenue is now visible only to people, keys and reports cleared for Sensitive data.

- [Sensitivity labels](../guide/sensitivity.md): the complete rules.
- [Answering an auditor](answering-an-auditor.md): who changed what, and who gave whom access.

---

[← Back to tutorials](README.md)
