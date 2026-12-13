# Data Stewardship — Fixing Data Errors

When data arrives from external sources, it may be missing the unique key fields that identify a record, it may contain values that fail validation, it may duplicate an existing record, or it may contain text values that need to be matched to records in another entity type. The data stewardship workflow helps you review and resolve these issues.

The stewardship overview surfaces four kinds of problems:

- **Records to compare** — pairs of records that may be the same thing: an incomplete record (one missing part of its unique key) and an existing record it may belong to, or two records that look like the same thing entered twice. You decide for each pair whether they are the same.
- **Incomplete records** — records missing one or more unique key fields. These cannot be merged into the golden record because the platform does not know which record they belong to. If Grein finds a record one may belong to, the pair is among the records to compare; you can also [fill in the missing key](#correcting-values) yourself.
- **References to link** — text in [soft reference](entities-and-fields.md#soft-references) fields that is close to, but not exactly, the name of a record in the target entity type, so the link has not been made yet. You decide on the Compare page too.
- **Deferred validation errors** — records that were saved despite failing validation, because [Defer Errors](validation-and-lookups.md#deferred-errors) was enabled for the failing fields. These records contain values that need [correcting](#correcting-values), together with the incomplete records' missing keys.

## Background processing

Match candidates (the records to compare, and the references to link) are computed in the background rather than when you load the page. Whenever a field value is created, updated or deleted — through the web UI, the API or an import — the affected record is picked up by a background process shortly afterwards, which looks for match candidates.

For fields with vector embeddings enabled, the embeddings are generated first, since matching on those fields depends on them.

## Home: Needs your attention

The workspace's **Home** page (the first item in the sidebar) is where to start. Its **Needs your attention** list shows the open issues in every active entity type you have [sensitivity clearance](sensitivity.md) for, most urgent first:

1. **Plan limits**: the workspace's storage, or the records of an entity type, at 80% or more of what your plan allows. Once a limit is reached, new records can't be saved, from the web, imports or the API. Admins get an **Upgrade** button that opens the plan options in Settings (or **Free up space**, which opens the purge of old history, when there is no larger plan to move to); other members are asked to contact an admin. Storage use is updated every 10 minutes, so it can take that long for a purge to show.
2. **Records to correct**: records with a value that was saved even though it breaks the field's rules, and incomplete records, missing part of their unique key. The line under it says how many of each. A value that breaks a rule is left out of the golden record, and an incomplete record is left out of the golden records altogether, until someone [corrects it](#correcting-values) (or matches the incomplete record to an existing one).
3. **Pairs to compare**: records that may be the same thing (an incomplete record and a record it may belong to, or two possible duplicates).
4. **References to link**: text in [soft reference](entities-and-fields.md#soft-references) fields that may point at existing records. Nothing is wrong yet; the links just haven't been made.

Within each kind, the entity type with the most issues (or the limit closest to being reached) comes first. Each row has a button that opens the issues where they're resolved (**Correct**, **Compare** or **Review**; viewers get **View**). The list shows the eight most urgent issues; the [stewardship overview](#the-stewardship-overview) has all the data issues. While records are still being processed in the background, Home says so, as the numbers may still change.

> **Screenshot:** The Home page with the Needs your attention list
> <!-- screenshot: images/stewardship-home.png -->

## The stewardship overview

Click **Fix data errors** in the sidebar. The link is shown to editors and admins. The overview lists every active entity type you have [sensitivity clearance](sensitivity.md) for (deactivated entity types are left out, as their records can't be changed), with action buttons that show how many issues there are to resolve. Hover over a button, or move to it with the keyboard, for a short explanation of what it opens:

| Button | Opens |
|---|---|
| **Compare (n)** | The [Compare](#comparing-records) page, with the pairs of records that may be the same thing and the [references to link](#linking-references). The count includes both. |
| **Correct values (n)** | The data grid, showing the records with something to [correct](#correcting-values): values that break a field's rule, and incomplete records' missing key values. The count is of records. When records in several sources need correcting, the button opens a list of those sources, each with its count: pick the one to work on. |

While records of an entity type are still being processed in the background, the row shows badges such as **12 embedding…** or **40 queued…**. These badges disappear once processing has finished.

The page refreshes the counts every 10 seconds, so you do not need to reload it.

> **Screenshot:** The stewardship overview, listing entity types with Compare and Correct values buttons, the list of sources open under one of them, and a "queued…" processing badge.
> <!-- screenshot: images/stewardship-overview.png -->

## Match threshold

Each entity type has a **match threshold**, shown as **Min. Match** on the entity type's edit page (admins only). It sets the minimum similarity two records must have to be suggested as a match; the default is 50%. Lower values catch more potential matches but include more false positives.

The threshold is applied when records are processed in the background. Changing it does not recompute existing suggestions straight away: records are evaluated against the new threshold the next time they change.

## What makes a record incomplete?

A record is considered incomplete when it is missing a value for one or more of the entity type's **unique key fields**, counting the values from all of its sources. For example, if your "Company" entity type has "Company Name" as a unique field, and a CRM integration pushes a record with revenue data but no company name, that record is incomplete.

Incomplete records exist in the system but are not merged into the golden record until they are resolved. There are two ways to resolve one: [compare](#comparing-records) it with the existing records Grein suggests and add it to the right one, or [fill in the missing key values](#correcting-values).

An entity type without any unique key fields has no incomplete records: each of its records is merged on its own, as nothing identifies records from different sources as the same thing.

## Comparing records

Click **Compare (n)** on the overview, or **Compare** on Home. The Compare page shows one pair of records at a time, the most likely match first, and asks: **are these the same?** Once the pairs are answered, it goes on to the [references to link](#linking-references). A pair is one of:

- **An incomplete record and an existing record it may belong to.** The incomplete record is missing part of its unique key, so it isn't in the golden records yet.
- **Two possible duplicates**: two complete records that look like the same thing entered twice, for example the same customer created in two systems under slightly different names. Records are suggested even when their unique key values differ, since imports often give the same thing two ids; two whose unique key values are identical always are.

Duplicates are found by comparing the records' merged values: text by spelling (or by meaning, for fields with vector embeddings enabled), numbers and dates by how close they are.

> **Screenshot:** The Compare page with a pair of records side by side, kept values ticked and the others struck through, a choice between two values in one row, and the Same, Different and Skip buttons.
> <!-- screenshot: images/stewardship-compare.png -->

### Reading a pair

The card shows how likely the match is in words (**Very likely the same**, **Possibly the same**, **Perhaps the same**) and a one-line summary, such as "Same Org number. Different City. Name almost the same." Below it, a table puts the two records side by side, with a row for every field either record has a value for: unique key fields first, then the fields duplicate detection compares, then the rest. Under each field's name it says **Same**, **Almost the same** (only case, spacing or punctuation differ), **Different** or **Only in one**.

Where the two values differ:

- **The parts that differ are highlighted**, as in a code review, so you can see at a glance that "Madras 600032" became "Chennai 600 032".
- **The table shows what combining would keep.** The value the combined record gets has a tick (or a selected choice) and a green background. The other is struck through. The result comes from the fields' [survivorship rules](merging.md#survivorship-rules). Next to a value kept that way, the **i** button says why, for example "From Enrichments, the source that comes first for this field." When the result is neither record's value (an average, or another source's value), it shows under the row as **After combining**.

Long values show three lines; **Show all** under the field's name shows the rest.

Each record's column header says where it comes from: which sources have values for it, when it was added, and for an incomplete record which key fields it is missing.

You only see the fields your [sensitivity clearance](sensitivity.md) allows.

### Answering

Editors and admins answer each pair with one of three buttons. Viewers can look at the pairs but not answer them.

- **Same** combines the two records into one (below).
- **Different** keeps them apart. The pair is no longer suggested, unless the records later change and become more alike than they were.
- **Skip** leaves the pair for later and shows the next one. Nothing is saved: the count above the card says how many pairs you have skipped, and skipped pairs come back when you click **Show skipped pairs again**, when the other pairs are done, or when you open the page in a new browser tab.

For an incomplete record, the card also offers **Fill in the missing key instead** (when you know the key, see [Correcting values](#correcting-values)) and **Delete the incomplete record**, for data that shouldn't be kept.

After each answer the next pair is shown, and the number of pairs left is updated.

### Undoing an answer

After any answer but **Skip** (for pairs, and for [references](#linking-references)), you can click **Undo** at the top of the page for about a minute. The rest of the time it is greyed out. Undoing puts everything back as it was and shows the question again, so you can answer it differently. Only the last answer can be undone, and only by you.

Undoing **Same** or **Yes: link them** isn't possible once one of the values it wrote has been changed (by someone else, an import or the API), or after the minute is up. Grein may also lose the chance to undo if it is restarted during that minute.

### What combining does

Combining moves every value of one record, from every source, into the other, and removes the record that is no longer needed:

- **Which record is kept**: what matters is which values the combined record holds, and you choose those (below). The record number that stays is the existing record's, for an incomplete record, or the older one's, for two duplicates, because other systems are likelier to have saved it. The card says which. Systems that saved the other number no longer find it.
- **Values from different sources** are all kept, and the survivorship rules decide the golden record's value, as they always do. Nothing is thrown away.
- **Values from the same source**: when both records hold a different value from the same source for a field, only one can stay. If that changes what the combined record gets, you choose in the row itself, by selecting one of the two values; the newer value, marked **Newer value**, is selected to begin with. When the two values can't be shown in their records' cells (for example, two sources each hold two values for the field), the question is asked under the row instead, such as "CRM has two values for City. Which is right?". You aren't asked when your answer wouldn't change the result, because a source that comes first holds the value anyway: then the newer value stays, and the other is still in the record's history. If you can't see the field, the newer value stays.

Combining then:

1. Records the moved values in the kept record's history.
2. Deletes the other record, keeping a pointer to the record it was combined into.
3. Marks the kept record for re-merging. The kept record's other suggested matches stay, as pairs of their own. Text that Grein suggested may name the removed record is now suggested to name the kept one.

If [auto-merge](merging.md#triggering-a-merge) is enabled for the entity type (the default), the golden record is updated automatically shortly afterwards. Otherwise, [run a merge](merging.md#triggering-a-merge) to update it.

Combining can be [undone](#undoing-an-answer) for about a minute afterwards.

<a id="filling-in-missing-key-values"></a>
<a id="fixing-deferred-validation-errors"></a>

## Correcting values

Two kinds of issue are corrected by typing the right value into the data grid:

- **Values that break a field's rule.** When data is ingested with [deferred validation errors](validation-and-lookups.md#deferred-errors), the value is saved with the error flagged. It is left out when the golden record is calculated, so the merged value is updated once the error is fixed.
- **Missing key values.** An [incomplete record](#what-makes-a-record-incomplete) stays out of the golden records until it has a value in every unique key field.

Click **Correct values (n)** on the overview (choosing a source, if it offers a list), **Correct** on Home, or **Fill in the missing key instead** on the Compare page. The grid shows the records with something to correct in one source at a time. Without a source chosen, it opens on the source with the most of them. The source list says how many records each source has to correct, so you can switch between them.

- Cells holding a value that breaks a rule are highlighted in red.
- An incomplete record's empty key cells are highlighted in yellow.
- Hover over a highlighted cell, or move to it with the keyboard, to see why it is highlighted.

Highlighted cells are editable. When you are viewing a source other than Manual entry, all other cells remain read-only. Click a highlighted cell, enter the value and press Enter or Tab. The value is saved to the source you are viewing (not to Manual entry), and the highlight goes once the value passes validation, or once the key cell has a value. If a required field was missing entirely, the cell appears empty and highlighted: enter the missing value.

Once all of an incomplete record's unique key fields have a value, it becomes complete and is matched and merged like any other record.

<a id="reference-candidates"></a>

## Linking references

When an entity type has [soft reference](entities-and-fields.md#soft-references) fields, the background process matches their text against the target entity type. Exact matches are linked automatically. For text that is only close to a record's name, the Compare page asks you, once the pairs are answered: **Which record in Companies does “Fjallvind” refer to?**, or **Does “Fjallvind” refer to this record in Companies?** when there is one suggestion. One question covers every record whose field says that text: if 15 records contain the same misspelling, you answer once for all of them.

The card says which field holds the text and in how many records. Below, the closest records of the target entity type are side by side, the closest first: their values, how likely each one is a match (**Very likely a match**, **Possibly a match**, **Perhaps a match**), and, for the field the text is compared with, whether it is the same, almost the same or different. When there are several, choose the right one.

- **Yes: link them** links every record that says the text to the chosen record. The link is written to the source configured as the field's target source for matched references (Manual entry if none is set).
- **No** (**None of them** when there are several) writes nothing. The question isn't asked again, unless the text later becomes more like one of the records than it was.
- **Skip** leaves the question for later, as for pairs.

Both **Yes** and **No** can be [undone](#undoing-an-answer) for about a minute. You only see questions about entity types and fields your [sensitivity clearance](sensitivity.md) allows.

> **Screenshot:** The Compare page asking which record in Companies a text refers to, with two suggested records side by side and the Yes: link them, None of them and Skip buttons.
> <!-- screenshot: images/stewardship-reference-candidates.png -->

## Preventing incomplete records

Incomplete records are typically caused by external sources that do not provide all the unique key fields. To reduce them:

- Make sure API integrations always include the unique key fields when pushing data.
- Set up [enrichments](validation-and-lookups.md#enrichments) to fill in missing key data, from built-in enrichments or external services.

---

[← Back to overview](../README.md)
