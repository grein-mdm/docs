# Removing personal data

When someone asks for their personal data to be erased (the "right to be forgotten" under the GDPR), an ordinary delete isn't enough: earlier values stay in the record's history, and the person may be mentioned in other records too. **Data removal**, under **Tools** in the sidebar, finds every record that mentions them and removes the data for good.

Only workspace admins can use it. The [REST API](api.md#remove-personal-data) does the same with an **Admin** key.

## Mark the fields that hold personal data

Tick **Personal data** in a field's **Data governance** section for fields such as name, email and phone number. When you remove someone's data, those fields are already ticked. It's only a suggestion: you can clear any field, and marking a field doesn't change who can see it. [Natural language query](ai-query.md#letting-the-ai-read-records) never sends the values of marked fields to an AI model. The [data dictionary](data-dictionary.md) shows which fields are marked.

## Find the person

Enter what you know about them, one per line and at most five: an email address, a name, a phone number, a customer number. Grein finds values that contain the text, in upper or lower case. It doesn't guess at spellings, so add `Berg, Anna` as well as `Anna Berg`.

The search covers more than the data grid does:

- values from every source, not just the golden record
- earlier values in the change history
- deleted records, and deactivated or deleted entity types
- records that were combined into another record, which are shown as that record.

It returns at most 200 records, those matching most of your terms first.

> [!IMPORTANT]
> You only see what your [sensitivity level](sensitivity.md) allows. To be sure of finding everything, the search must be done by an admin with **Secret** access.

### Records that refer to a record

The person's invoices may not mention them by name, only refer to their customer record. Click a record's number in the results to open it in a new tab, with its current values and every record that refers to it in a [reference field](entities-and-fields.md#reference-fields). Records that refer to those are included too, such as the lines of an invoice, up to 200 records in all. You can choose what to do with them there in the same way.

## Choose what to do

For each record, choose one of:

- **Keep**: nothing changes. This is the default, so another person with the same name is left alone.
- **Clear fields**: the record and its fields stay, but the fields you tick lose their values in every source, with their history. Use it when you need the rest of the record, such as an invoice.
- **Delete permanently**: the whole record goes, with its values from every source and its history. References to it in other records are cleared. This is what [Permanently delete…](viewing-and-editing.md#permanently-deleting-a-record) on the record's history page does.

Both also cover records that were combined into the record, and copies of its values that other records [inherited](enrichments.md#inherit-from-parent) from it. **Clear fields** also removes any values still stored for fields that have been [removed](entities-and-fields.md#removing-a-field) from the entity type.

### Fields that can't be empty

A required field, or one that is part of the unique key, gets a random value such as `erased-4f1c09ab27de` instead, so that the record stays valid and isn't mistaken for another. Where the field only accepts email addresses, the value looks like one.

That works for text. Other types, such as numbers and dates, are left empty, and the review tells you what that means for the record: without its unique key it's incomplete, and without a required value the next person to edit it has to enter one.

## Review and remove

The review lists what will happen to each record. You can enter a reference, such as a case number, and then type the number of records to confirm.

> [!WARNING]
> This can't be undone.

For a record you delete, you can tick **Block it from coming back**, so that imports and integrations skip it. Grein then keeps the record's unique key, to recognise it by, and nothing else. It's off unless you choose it, as the key may itself be personal data, such as an email address or a personal number. The review names the fields that are kept.

The [privileged action log](audit.md#privileged-action-log) records who removed what and when: the record's number, the names of the fields and your reference, but never the values or what you searched for. That entry is your evidence that the request was handled. Nobody can edit it, so don't use the person's name as the reference.

## Afterwards

Grein removes the data it holds. The last page lists what's left for you to do:

- **Remove the person at the source.** If they're still in the CRM, the next import or sync from it brings the data back, except for records you blocked. The page names the sources that held it.
- **Remove copies outside Grein**, such as exported files. Systems and reports that read from the API or the OData feed and only load changes pick up cleared fields, but don't notice deleted records: remove them there, or reload in full. The API [lists deleted records](api.md#list-deleted-records).
- **Backups** still hold the data until they expire.

To check the result, click **Search again to check**.

---

[← Back to overview](../README.md)
