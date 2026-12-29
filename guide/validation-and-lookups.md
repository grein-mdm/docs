# Transformations and validation

Every value written to a field goes through the same steps, whether it comes from a form, an import, the [REST API](api.md) or an [enrichment](enrichments.md): the field's transformations clean it up, a quantity is converted to the field's unit, and the field's validation rules check it. A record with a value that fails is rejected, unless you've chosen to accept that source's errors and have a steward fix them later.

You set all of this per field, on the field's edit page (see [Entity types and fields](entities-and-fields.md)).

![An incoming value goes through transformations, unit conversion and validation, and is then saved, saved and flagged for Correct values, or rejected.](../images/validation-and-lookups-value-path.svg)

## Transformations

Transformations rewrite incoming values before they are checked, so the same value sent in different ways by different systems is stored the same way. To set them up, click **Add** in the field's **Data Processing** section (**Change** if it already has settings), and build the chain under **Transformations**: add a step with **+ add…**, drag steps to put them in order, and remove one with its **×** button. The steps run in order, each on the result of the one before.

| Transformation | Effect | Example |
| --- | --- | --- |
| Trim | Removes leading and trailing whitespace. | `"  hello  "` → `"hello"` |
| UPPERCASE | Converts to upper case. | `"hello"` → `"HELLO"` |
| lowercase | Converts to lower case. | `"HELLO"` → `"hello"` |
| Title Case | Capitalises the first letter of each word, accented letters included. Other letters are left as they are. | `"hello world"` → `"Hello World"` |
| Whitespace → space | Replaces every whitespace character (tabs, line breaks) with a space. | `"hello\tworld"` → `"hello world"` |
| Collapse spaces | Replaces runs of spaces with one space. | `"hello   world"` → `"hello world"` |
| Remove whitespace | Removes all whitespace. | `"hello world"` → `"helloworld"` |
| Keep numeric | Removes everything except digits and decimal points. A minus sign directly in front of the number is kept; a hyphen inside a code isn't. | `"$1,234.56"` → `"1234.56"`, `"SEK -12"` → `"-12"`, `"INV-2024"` → `"2024"` |
| Remove numeric | Removes all digits. | `"abc123"` → `"abc"` |
| First word | Keeps only the first word. | `"John Smith"` → `"John"` |
| Last word | Keeps only the last word. | `"John Smith"` → `"Smith"` |
| Unquote | Removes one pair of enclosing quotes or brackets: `"…"`, `'…'`, `[…]`, `(…)` or `<…>`. | `"\"hello\""` → `"hello"` |

Transformations apply to every write: records created or edited in the web UI, imports, the REST API, and the results of [enrichments](enrichments.md), [AI extraction](ai-extraction.md) and [If–then rules](enrichments.md#ifthen-rules) included. Empty values are skipped, and so are amount and quantity values, which have two parts.

Some chains that are often useful:

| Goal | Chain | Example |
| --- | --- | --- |
| Tidy a name | Trim → Collapse spaces → Title Case | `" nordic   timber "` → `"Nordic Timber"` |
| Normalise an identifier | Trim → UPPERCASE → Remove whitespace | `" se 5560 1234 "` → `"SE55601234"` |
| Get the number out of messy input | Trim → Keep numeric | `" 1,250 kg "` → `"1250"` |

To turn `NORDIC TIMBER` into `Nordic Timber`, put **lowercase** before **Title Case**. That also lowers names that should stay in capitals, such as `IBM`.

![The Data Processing dialog of a field: the survivorship rule and a chain of transformations.](../images/validation-and-lookups-transformation-chain.png)

## Unit conversion

A quantity field (distance, weight and so on) can store every value in one unit, whatever unit each source sends. Click **Add** or **Change** in the field's **Format** section and choose the unit under **Convert incoming values to**. For example, with a distance field set to `km`, a value of `100 mi` is stored as `160.9344 km`. With **— no conversion (keep original unit) —**, values are stored in the unit they arrive in.

## Validation rules

Validation rules are the checks a value must pass to be saved. A value that fails rejects the record with an error message that names the field, unless the error is [deferred](#deferred-validation-errors). Set them under **Validation Rules** in the field's **Format** section, and leave an input empty to skip that rule.

The rules on offer depend on the [field type](entities-and-fields.md#field-types):

| Field type | Rules | How they apply |
| --- | --- | --- |
| Text | **Min Length**, **Max Length**, **Regex Pattern**, **Custom Error Message** | The pattern is case-sensitive: `^[A-Z]{2}$` accepts `SE` but not `se`. The custom message replaces the default one when the value doesn't match the pattern, or when a required value is missing. |
| Number | **Min Value**, **Max Value**, **Decimal Places** | Incoming values are rounded to the decimal places, and shown with that many. |
| Percent | **Min %**, **Max %**, **Decimal Places** | The value is the percentage itself: `12.5`, `12,5` and `12.5%` all mean 12.5 %. |
| Date | **Earliest Date**, **Latest Date** | Dates must be real calendar dates, written `YYYY-MM-DD`. |
| Datetime | **Earliest Date and Time**, **Latest Date and Time** | Values have [no time zone](entities-and-fields.md#dates-and-times), and at most three decimals on the seconds. |
| Time | **Earliest Time**, **Latest Time** | Times of day from `00:00` to `23:59:59`. |
| Enum | **Allowed Values (comma-separated)** | For example `active, inactive, pending`. A value must match one of them exactly, case included. |
| Amount | **Min Value**, **Max Value**, **Decimal Places** | An amount needs a number and a three-letter currency code (`USD`, `EUR`, `SEK`). Min and max compare the number alone, whatever the currency: no exchange rates are applied. Decimal places set how many decimals are shown. |
| Quantity | **Min Value**, **Max Value**, **Decimal Places** | A quantity needs a number and a unit of the field's quantity type. Min and max are in the field's [conversion unit](#unit-conversion) if it has one, otherwise in the quantity type's SI unit (metres for a distance); values in other units are converted before they are compared. |

### Types with their own rules

Some field types check values without rules of yours, so their fields have no **Validation Rules** to set:

- **Boolean** fields accept true and false, and `1` and `0`.
- **Reference** fields have their own settings for the entity type they point to, and the unique field a value may name a record by. See [Reference fields](entities-and-fields.md#reference-fields).
- **[Lookup](entities-and-fields.md#lookup-types)** fields, such as country or currency, accept only values from their list. Known aliases are translated to the standard value: `United States`, `US` and `USA` are all stored as `US`. Country fields also accept country names in many languages, so `Tyskland`, `Allemagne` and `Deutschland` are all Germany.
- **[Custom](entities-and-fields.md#custom-types)** field types bring their own format. Some also tidy the value first: an IBAN field accepts `SE45 5000 0000 0583 9825 7466`, stores it without spaces, checks its check digits, and shows it in groups of four.

### Required and unique values

Whether a field is **Required** or **Unique** is set in its **Identity** section, and can be set differently for each source with [Source Key Overrides](entities-and-fields.md#source-key-overrides). See [Identity](entities-and-fields.md#identity) for how they work.

<a id="deferred-errors"></a>

## Deferred validation errors

By default, a record that fails validation isn't saved: the REST API answers `422` and an import skips the row. That keeps bad data out, but it can also stop a feed you'd rather have with a few gaps than not at all. Deferring a source's errors lets its records in anyway, flagged for a data steward to fix.

For example, your ERP system sends customers without an org number, which is required. With **Defer Errors** on for the ERP source, those customers are saved without it, and appear under **Correct values** on the stewardship page until someone fills it in.

### How deferral works

1. Data arrives through the [REST API](api.md) (create, update, upsert or file upload) or an [import](importing-data.md).
2. Validation runs as usual, required and unique checks included.
3. If every field that fails has **Defer Errors** on for the source being written to, the record is saved. A value that failed is saved anyway and flagged; a missing required value is flagged.
4. If any failing field doesn't have deferral on for that source, the record is rejected as usual.

### Turning deferral on

Deferral is set per field and per source:

1. On the field's edit page, click **Add** in the **Source Key Overrides** section (**Change** if it already has overrides).
2. Choose the source in **— add source override —**.
3. Tick **Defer Errors** for it.

It can only be turned on for named sources, not as the field's default, and not for the built-in **Manual** and **Merged** [sources](sources.md). Amount and quantity fields have no **Source Key Overrides**, so their errors can't be deferred.

> [!NOTE]
> A new source override starts with the field's own **Required** and **Unique** settings ticked. Leave them as they are if you only want to defer errors: unticking **Required** makes the field optional for that source.

![The Source Key Overrides dialog of Org number, with deferred errors for one source.](../images/validation-and-lookups-defer-errors.png)

### Fixing deferred errors

Records with deferred errors are counted on the [data stewardship](stewardship.md) page (**Fix data issues** in the sidebar), together with incomplete records, on each entity type's **Correct values** button. It opens the data grid with only those records, and the cells to correct highlighted and editable. See [Correcting values](stewardship.md#correcting-values).

## Enrichments

Transformations and validation work on the values a record is sent. To add data a record doesn't have yet, such as a phone number's country or the parts of an address, set up [enrichments](enrichments.md).

---

[← Back to overview](../README.md)
