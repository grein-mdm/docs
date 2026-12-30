# Data stewardship

When several systems feed the same master data, things go wrong in predictable ways: the same customer is created twice under slightly different names, rows arrive without their key, values break your rules, and free text such as "Fjallvind" should point at a company record but doesn't. Grein finds these problems for you, in the background, and puts each one in front of a person as a single question. You decide; Grein combines, links and re-merges the records, so your golden records stay clean. The certain duplicates it can also [combine by itself](#combining-automatically), if you let it.

In MDM this is called data stewardship: people taking responsibility for the quality of shared data. In Grein it starts from two screens: the **Needs your attention** list on **Home**, and the overview under **Fix data issues** in the sidebar.

## How it works

![Records from the CRM, the ERP and manual entry are checked in the background; you answer pairs and references on the Compare page, fix records to correct in the data grid, and the results update the golden records.](../images/stewardship-flow.svg)

Whenever a record changes, through the web, an import or the API, Grein checks it shortly afterwards. Is it missing part of its key? Does it look like another record? Does text in one of its reference fields name a record? What it finds waits for someone to decide. Fields compared by meaning get their vector embeddings first, as the comparison depends on them.

Records that haven't changed aren't checked again on their own. When you change how duplicates are found, Grein offers to [check all records again](#checking-all-records-again).

## What Grein finds

| Issue | What it is | Where you resolve it |
|---|---|---|
| **Pairs to compare** | Two records that may be the same thing: an [incomplete record](#what-makes-a-record-incomplete) and an existing record it may belong to, or two possible duplicates (once an admin has [set up finding duplicates](#finding-duplicates)). | The [Compare page](#comparing-records): combine them, or keep them apart. |
| **References to link** | Text in a [soft reference](entities-and-fields.md#soft-references) field that is close to, but not exactly, the name of a record in the target entity type. | The [Compare page](#linking-references), after the pairs. |
| **Results to choose** | Records that an [enrichment](enrichments.md#services-that-return-several-results) looked up in a web service and found several results for, such as companies with similar names. | The [Choose result page](#choosing-between-results). |
| **Records to correct** | Incomplete records, and values saved despite failing validation because [Defer Errors](validation-and-lookups.md#deferred-errors) was on for the field. Both are kept out of the golden records. | The [data grid](#correcting-values), in correction mode. |

### What makes a record incomplete?

A record is incomplete when none of its sources has a value for one or more of the entity type's unique key fields. Say the Company entity type has Org number as its unique key, and the CRM sends a company with a name and revenue but no org number. Grein can't tell which company that is, so it keeps the record out of the golden records until someone resolves it, in one of two ways:

- [Compare](#comparing-records) it with the existing records Grein suggests, and add it to the right one.
- [Fill in the missing key](#correcting-values).

An entity type without unique key fields has no incomplete records: each record is merged on its own, as nothing identifies records from different sources as the same thing.

## Home: needs your attention

The **Needs your attention** list on **Home** (the first item in the sidebar) is the place to start. It lists the open issues in every active entity type you have [sensitivity clearance](sensitivity.md) for, most urgent first:

1. **Plan limits**: storage, or an entity type's records, at 80% or more of what your plan allows. Once a limit is reached, new records can't be saved from the web, imports or the API. Admins get an **Upgrade** button, or **Free up space** (which opens the purge of old history) when there is no larger plan; other members are asked to contact an admin. Storage use is measured every 10 minutes, so a purge can take that long to show.
2. **Source order changed** (admins only): the sources were reordered, and the golden records don't follow the new order until an admin [re-merges them](sources.md#applying-a-new-order-to-existing-records).
3. **Records to correct**, with how many break a field rule and how many are missing their key.
4. **Pairs to compare**.
5. **Results to choose**.
6. **References to link**. Nothing is wrong yet; the links just haven't been made.

Within each kind, the entity type with the most issues (or closest to its limit) comes first. Each row has a button that opens the issues where you resolve them: **Correct**, **Compare**, **Choose** or **Review** (viewers get **View**). Home shows the eight most urgent; the [stewardship overview](#the-stewardship-overview) has all of them. While records are still being processed in the background, Home says so, as the numbers may still change.

![The Needs your attention card on Home: records to correct, pairs to compare, results to choose and references to link, each with its button.](../images/stewardship-home.png)

## The stewardship overview

Click **Fix data issues** in the sidebar (editors and admins) to open the overview. It has a row for every active entity type you have clearance for:

- **Finding duplicates** says which fields Grein compares to find duplicate records, or **Not looked for yet.** Beside it, admins get **Set up** or **Change**, which opens [Find duplicates](#finding-duplicates). While all records are being checked, the column shows the progress, for example **Checking 640 of 1,000 records…**. If records have been [combined automatically](#combining-automatically), a link says how many and lists them.
- **Actions** has a button for each kind of issue, with its count. **Compare (n)** opens the [Compare page](#comparing-records); its count includes pairs and references. **Choose result (n)** opens the [Choose result page](#choosing-between-results). **Correct values (n)** opens the [grid in correction mode](#correcting-values) and counts records. When records in several sources need correcting, **Correct values** opens a list of those sources with their counts: pick one to work on. **Loop in *field* (n)** appears when records are above and below each other in a [hierarchy](hierarchies.md#loops), and opens one of them in the tree.
- While records are being processed, badges such as **12 embedding…** or **40 queued…** appear next to the entity type's name.

Hover over a button, or move to it with the keyboard, to see what it opens. The counts refresh every 10 seconds, except for loops, which are counted when you open the page.

## Comparing records

The Compare page is where you settle which records are the same thing. It shows one pair at a time, the most likely match first, and asks **Are these the same?** Open it with **Compare (n)** on the overview, or **Compare** on Home. When the pairs are done, it goes on to the [references to link](#linking-references).

A pair is one of:

- **An incomplete record and an existing record it may belong to.** The incomplete record is missing part of its unique key, so it isn't in the golden records yet.
- **Two possible duplicates**: two complete records that look like the same thing entered twice, such as "Polartrans UK PLC" from the CRM and "POLARTRAN UK PLC" from the ERP, each under its own customer number. Grein finds them by comparing the records' merged values on the fields [set up for finding duplicates](#finding-duplicates): text by the words they share (and by meaning, where that is ticked), numbers and dates by how close they are. Different unique key values don't stop a pair from being suggested, since two systems often give the same thing two ids. Two records with identical unique key values (possible when a uniqueness error was deferred) are always suggested.

Incomplete records are compared with existing records in the same way, on the fields set up for finding duplicates and on the unique key fields. For an entity type where finding duplicates isn't set up yet, they're compared on every field, and fields with few different values, such as a country, count for less.

![The Compare page with two customers that are very likely the same: their values side by side, the values to keep selected, and the Same, Different and Skip buttons.](../images/stewardship-compare.png)

### Reading a pair

The card says how likely the match is (**Very likely the same**, **Possibly the same** or **Perhaps the same**) and gives a one-line reason, such as "Same Org number. Different City. Name almost the same." Below it, the two records sit side by side, with a row for every field either has a value for: unique key fields first, then the fields used to find duplicates, then the rest. Under each field's name it says **Same**, **Almost the same** (only case, spacing or punctuation differ), **Different** or **Only in one**.

Where the values differ:

- **The parts that differ are highlighted**, as in a code review diff, so you see at a glance that "Madras 600032" became "Chennai 600 032".
- **The table shows what combining would keep.** The value the combined record gets has a tick (or a selected choice) on a green background, and the other is struck through. The [survivorship rules](merging.md#survivorship-rules) decide, as they do in every merge. The help icon next to a kept value says why, for example "From ERP, the source that comes first for this field." When the result is neither record's value (an average, or a third source's value), it shows under the row as **After combining**.

Each record's column header says which sources have values for it, when it was added and, for an incomplete record, which key fields it is missing. Long values show three lines; **Show all** under the field's name shows the rest. You only see the fields your [sensitivity clearance](sensitivity.md) allows.

### Answering

Editors and admins answer each pair. Viewers can look at the pairs but not answer them.

| Button | What happens |
|---|---|
| **Same: combine them** | Combines the two records into one (see [what combining does](#what-combining-does)). |
| **Different** | Keeps them apart. The pair isn't suggested again, unless the records later change and become more alike than they were. |
| **Skip** | Shows the next pair and saves nothing. Skipped pairs come back when you click **Show skipped pairs again**, when the other pairs are done, or when you open the page in a new browser tab. |

For an incomplete record, the card also offers **Fill in the missing key instead**, which opens [correction mode](#correcting-values), and **Delete the incomplete record**, for data that shouldn't be kept.

After each answer, the next pair is shown and the count of what's left is updated.

### Undoing an answer

Every answer except **Skip** can be undone for about a minute, for pairs and for [references](#linking-references) alike: click **Undo** at the top of the page. Grein puts everything back as it was and asks the question again, so you can answer it differently. Only your last answer can be undone, and only by you.

Undoing **Same: combine them** or **Yes: link them** stops being possible once one of the values it wrote, references in other records included, has been changed (by someone else, an import or the API). A restart of Grein within that minute can also end the chance to undo.

Answers given through the [REST API](api.md) or an [AI app](mcp.md) can't be undone.

### What combining does

Combining moves every value of one record, from every source, into the other, and removes the record that's no longer needed.

- **The record number that stays** is the existing record's (for an incomplete record) or the older record's (for two duplicates), because other systems are likelier to have stored it. The card says which. Systems that stored the other number won't find it any more.
- **References to the removed record** in [reference fields](entities-and-fields.md#reference-fields), of any entity type, are changed to the kept record: if the removed customer was another customer's parent company, the kept one now is. If one of the two refers to the other, that reference is cleared, so the combined record doesn't refer to itself.
- **Values from different sources** are all kept, and survivorship decides the golden record's value as usual. Nothing is thrown away.
- **Values from the same source**: when both records hold a different value from the same source for a field, only one can stay. If that changes the golden record, you choose in the row itself by selecting one of the two values; the newer one, marked **Newer value**, is selected to begin with. When the two values can't be shown in their records' cells (for example, the source holds two values for the field in each record), the question appears under the row instead, such as "CRM has two values for City. Which is right?". You aren't asked when the answer wouldn't change the result because a higher-priority source holds the value anyway: the newer value stays, and the other remains in the record's history. For fields you can't see, the newer value stays.

Combining then records the moved values in the kept record's history, deletes the other record (keeping a pointer to the record it was combined into), and marks the kept record for re-merging. The kept record's other suggested matches stay, as pairs of their own, and reference text that Grein suggested may name the removed record is now suggested to name the kept one.

With [auto-merge](merging.md#triggering-a-merge) on for the entity type (the default), the golden record is updated shortly afterwards. Otherwise, it's updated when you next [run a merge](merging.md#triggering-a-merge).

<a id="reference-candidates"></a>

## Linking references

A [soft reference](entities-and-fields.md#soft-references) field holds text that should point at a record in another entity type, such as the supplier name on an invoice. Grein links exact matches by itself. For text that is only close to a record's name, the Compare page asks you, once the pairs are answered: **Which record in Company does “Fjallvind” refer to?**, or **Does “Fjallvind” refer to this record in Company?** when there's one suggestion. One question covers every record whose field holds that text: if 15 records say "Fjallvind", you answer once for all of them.

The card says which field holds the text and in how many records. Below, the closest records of the target entity type are side by side, closest first, each with its values and how likely it is to be the match (**Very likely a match**, **Possibly a match** or **Perhaps a match**). For the field the text is compared with, each value is marked as the same, almost the same or different. When there are several records, choose the right one.

| Button | What happens |
|---|---|
| **Yes: link them** | Links every record that holds the text to the chosen record. The link is written to the field's **Target source for matched references**, or to Manual entry if none is set. |
| **No** (**None of them** when there are several) | Writes nothing. The question isn't asked again, unless the text later becomes more like one of the records than it was. |
| **Skip** | Leaves the question for later, as for pairs. |

**Yes** and **No** can both be [undone](#undoing-an-answer) for about a minute. You only see questions about entity types and fields your [sensitivity clearance](sensitivity.md) allows.

![The Compare page asking whether the supplier name on some invoices refers to an existing supplier, with the Yes, No and Skip buttons.](../images/stewardship-reference-candidates.png)

## Choosing between results

An [enrichment](enrichments.md#services-that-return-several-results) can look a record up in a web service that finds several results, such as every company with a similar name. When Grein can't tell which one is the record, it asks you. Click **Choose result (n)** on the overview, or **Choose** on Home.

![The Choose result page: three companies found for “Nordljus Energi”, each with its name, status, org number and address, and the Use this, None of these and Skip buttons.](../images/stewardship-results.png)

The page shows one record at a time: what was searched for, the values the record has now, and the results in the service's order, up to 20. If one of them was chosen before, or is the one whose values the record has, it comes first. Values the same as the record's are marked.

| Button | What happens |
|---|---|
| **Use this** | Writes the selected result's values to the enrichment's source. Grein remembers the choice: when the enrichment runs again, it follows that result and updates its details without asking. |
| **None of these** | Removes the values that the enrichment wrote. The question isn't asked again unless the service finds other results. |
| **Skip** | Leaves the question for later, as for pairs. |

**Use this** and **None of these** can be [undone](#undoing-an-answer) for about a minute.

You're asked again when the record is looked up by another text, for example after its name was corrected, or when the chosen result is gone from the service's answer. If none of the results is right, the search text is often the problem: correct it in the record, and the enrichment runs again. If you know the identifier, such as the org number, you can also enter it in **Manual entry**: the next time the enrichment runs, it uses the result with that identifier.

Editors and admins can choose; viewers can only look. You only see questions about enrichments whose input and target fields your [sensitivity clearance](sensitivity.md) all allows.

<a id="filling-in-missing-key-values"></a>
<a id="fixing-deferred-validation-errors"></a>

## Correcting values

Some issues need a value only a person can supply. They are corrected by typing the right value into the data grid:

- **Values that break a field's rule.** A value saved with a [deferred validation error](validation-and-lookups.md#deferred-errors) is left out of the golden record until it's fixed. Once it is, the merged value is updated.
- **Missing key values.** An [incomplete record](#what-makes-a-record-incomplete) stays out of the golden records until it has a value in every unique key field.

Click **Correct values (n)** on the overview (choosing a source, if it offers a list), **Correct** on Home, or **Fill in the missing key instead** on the Compare page. The grid opens in correction mode: it lists the records with something to correct in one source at a time, starting with the source that has the most. The source dropdown says how many records each source has to correct, so you can switch between them.

- Cells holding a value that breaks a rule are highlighted in red.
- An incomplete record's empty key cells are highlighted in yellow.
- Hover over a highlighted cell, or move to it with the keyboard, to see why it's highlighted.

Click a highlighted cell, enter the value and press Enter or Tab. The value is saved to the source you're viewing (not to Manual entry), and the highlight goes once the value passes validation or the key cell has a value. In sources other than Manual entry, only the highlighted cells can be edited. If a required value was missing altogether, the cell is empty and highlighted: enter the missing value.

Once all of an incomplete record's unique key fields have a value, the record is complete, and Grein matches and merges it like any other.

![The grid in correction mode for the CRM source: an explanation above it and the cells to correct highlighted.](../images/stewardship-correct-values.png)

## Finding duplicates

Grein looks for duplicate records (the same customer entered twice, or created in two systems under slightly different names) once an admin has told it which fields show that two records are the same thing. Until then, the overview says **Not looked for yet.**, and the Compare page only asks about [incomplete records](#what-makes-a-record-incomplete) and [references](#linking-references).

To set it up, click **Set up** (or **Change**) in the entity type's row on the overview. The **Find duplicates** button on the entity type's [schema page](entities-and-fields.md#the-schema-page) opens the same page, and so does the **Choose how duplicates are found** step in Home's Getting started panel, once there are records. Only admins can change these settings.

The import preview also points out [possible duplicates](importing-data.md#previewing) in a file before you import it.

> [!NOTE]
> The [unique key](entities-and-fields.md#identity) decides which record an imported row, or a value from another source, updates. It doesn't hide duplicates: two records with different key values can still be suggested, since imports often give the same thing two ids (unless [a different key rules out a match](#choosing-the-fields)). The page marks the unique key fields, and you can use them to find duplicates too.

![The Find duplicates page: how each field is compared, the minimum match and how many pairs it would suggest.](../images/stewardship-find-duplicates.png)

### Choosing the fields

The page lists the entity type's fields with a few of their most common values, so you can see what each one holds. For each field, choose how it's used:

| Choice | Use it for | How it counts |
|---|---|---|
| **Same value** | Identifiers: VAT number, organisation number, email address, phone number. | Two records with the same value are likely the same. Case, spaces and punctuation don't count, and numbers written with or without a prefix ("+46", "SE") count as the same. A different value counts against the pair, but other fields can outweigh it. |
| **Similar value** | Names and addresses. | Text counts by the words the two values share, misspelt ones included, such as "Polartrans UK PLC" and "POLARTRAN UK PLC". Rare words count for more than common ones: "Polartrans" says which company it is, "PLC" says very little. Words with digits, such as house numbers, must be the same. Numbers, dates and times count by how close they are. |
| **Not used** | Everything else. | The field plays no part. |

Three options refine these:

- **A different value rules out a match** (for **Same value**): tick it for values each thing has only one of, such as a VAT number. Two records whose values differ are then never suggested, however alike the rest is. Leave it off for values a thing can have several of, such as phone numbers or email addresses. If either record has no value, it has no effect. Leave it off for the [unique key](entities-and-fields.md#identity) too, as the warning below explains.
- **Combine automatically** (for **Same value**): Grein combines records with the same value itself, instead of asking. See [Combining automatically](#combining-automatically).
- **Also compare by meaning** (for **Similar value** on text fields): also counts words that mean the same but are written differently, such as "Volvo Cars" and "Volvo Personvagnar". A close meaning raises the score, but isn't enough by itself: "Andersson Building" and "Andersson Painting" are close in meaning too, and are different companies. This turns on [vector embeddings](entities-and-fields.md#matching) for the field, and is only offered when your workspace has an embedding service.

The first time you open the page, Grein suggests settings from your data: fields whose values look like identifiers are set to **Same value**, names and addresses to **Similar value**. Check the suggestions before you save.

> [!WARNING]
> Don't tick **A different value rules out a match** for a unique key field. Two records for the same customer usually have different keys, or they would have been one record already. With the option ticked, Grein never suggests those pairs, so most duplicates go unnoticed. Incomplete records are still suggested, as they have no key to compare. The page warns you when the option is ticked for such a field.

### How two records score

A pair's score is the average over the fields that are set up and that both records have a value for. A field only one of the records has a value for counts neither way. A shared **Same value** counts double, since sharing an identifier says a lot, while a different one counts once, since it is often a typo or an old value. A pair is only suggested when the records agree closely on at least one field.

### How alike records must be

The **Minimum match** slider sets how alike two records must be to be suggested, from 40% to 100% (50% by default). Lower values give more suggestions, and more pairs that turn out to be different; higher values give fewer. Once the records have been checked, the line below the slider says how many pairs each setting would suggest.

The minimum match also sets how alike an incomplete record and an existing record must be, and reference text and a record. A new minimum applies to all of them at once, without checking the records again.

### Checking all records again

When you change which fields are compared, or how, the records need checking again with the new settings:

- **Save and check all records** saves and checks every record of the entity type in the background. The overview shows the progress, and pairs show up on the Compare page as they are found.
- **Save only** saves without checking. New and changed records are checked with the new settings as they come in; the page and the overview say the other records haven't been checked yet, with a **Check all records** button for later.

Your earlier answers are kept: a pair you said was **Different** isn't suggested again by a new check, unless one of the records has changed since and the pair is more alike than before.

Changing **Also compare by meaning** in a field's own [Matching](entities-and-fields.md#matching) settings also changes how duplicates are found, so the records are marked as not checked with the current settings.

### Combining automatically

Some duplicates are certain enough that nobody needs to look at them, such as a customer who has the same organisation number in the CRM and the ERP. Tick **Combine automatically** for a **Same value** field, and Grein combines records that share its value in the background, both existing records and new ones. An [incomplete record](#what-makes-a-record-incomplete) joins the complete record that has the same value.

It works as [combining by hand](#what-combining-does) does: the oldest record is kept, with the values from all sources, and references follow. If three or more records share a value, all of them are combined, or none.

Grein leaves records on the Compare page for a person to decide when:

- they are less alike than the minimum match, or another field rules them out
- only the end of the value is the same, as with a phone number written with and without "+46"
- the same source has different values for them. If the ERP has two customers with the same organisation number, it sees them as two. Values from [enrichments](validation-and-lookups.md#enrichments) don't count here, except in unique key fields
- one of them refers to the other, such as a parent company
- more than 10 records share the value
- someone has answered that they are **Different**

Choose only fields that identify one thing, such as an organisation number. A phone number or email address can be shared by several.

Click **Preview** before you save. It shows how many records would be combined now, how many are left for a person and why, and examples of what would be combined, the least alike first. If the examples look wrong, raise the minimum match or tick **A different value rules out a match** for another field.

Nothing is combined until all records have been checked with the current settings, or while [auto-merge](merging.md#automatically) is off for the entity type.

#### Taking records apart

The overview links to what has been combined: **3 combined automatically**, for example. The list shows the kept record, the removed one, the value they shared and when it happened. If two of them are different after all, click **Take apart** (editors and admins):

- The removed record comes back with its old record number and the values its sources have now.
- References that were changed to the kept record name the old one again, unless someone has changed them since.
- The pair counts as **Different**, so Grein doesn't combine it again.

You can do this until the removed record is [purged](audit.md#retention), or the kept record has itself been combined into another one or deleted. Records you combined by hand can't be taken apart this way, only [undone](#undoing-an-answer) for about a minute.

### When nothing shows up

If the Compare page has no pairs, it says why: finding duplicates isn't set up yet, the records are still being checked, or they haven't been checked with the current settings. Admins get a button to fix each. If the records have been checked and nothing was found, try a lower minimum match, or more fields.

Records are compared on their merged values. With [auto-merge](merging.md#triggering-a-merge) off, merged values only change when you run a merge, so new and changed records aren't checked until then; the overview and the Find duplicates page say so.

## Preventing incomplete records

Incomplete records usually come from sources that don't send every unique key field. To get fewer of them:

- Make sure integrations always include the unique key fields when they write through the API.
- Set up [enrichments](validation-and-lookups.md#enrichments) that fill in missing key data, from built-in enrichments or your own services.

---

[← Back to overview](../README.md)
