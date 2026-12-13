# Validation, Transformations, and Enrichment

Grein provides three layers of data quality control: **transformations** normalise incoming values, **validation rules** reject bad data, and **enrichments** add data to records, from Grein's built-in enrichments or from external services.

## Transformations

Transformations are processing steps applied to incoming field values *before* validation. They are configured per field on the [field edit page](entities-and-fields.md): click **Add** in the **Data Processing** section (**Change** if it already has settings) and build the chain under **Transformations**. Add a step with the **+ add…** dropdown, drag steps to reorder them, and remove a step with its remove button.

Transformations run in order as a chain — the output of one step becomes the input to the next. The following transformations are available:

| Transformation | Effect | Example |
| --- | --- | --- |
| Trim | Remove leading and trailing whitespace. | `"  hello  "` → `"hello"` |
| UPPERCASE | Convert to uppercase. | `"hello"` → `"HELLO"` |
| lowercase | Convert to lowercase. | `"HELLO"` → `"hello"` |
| Title Case | Capitalise the first letter of each word (works with accented letters too). | `"hello world"` → `"Hello World"` |
| Whitespace → space | Replace every whitespace character (tabs, line breaks) with a space. | `"hello\tworld"` → `"hello world"` |
| Collapse spaces | Replace runs of spaces with a single space. | `"hello   world"` → `"hello world"` |
| Remove whitespace | Remove all whitespace characters. | `"hello world"` → `"helloworld"` |
| Keep numeric | Remove everything except digits and decimal points. A minus sign directly in front of the number is kept. | `"$1,234.56"` → `"1234.56"`, `"SEK -12"` → `"-12"` |
| Remove numeric | Remove all digits. | `"abc123"` → `"abc"` |
| First word | Keep only the first word. | `"John Smith"` → `"John"` |
| Last word | Keep only the last word. | `"John Smith"` → `"Smith"` |
| Unquote | Remove one pair of enclosing quotes or brackets: `"…"`, `'…'`, `[…]`, `(…)` or `<…>`. | `"\"hello\""` → `"hello"` |

Transformations are applied whenever values come in: when records are created or edited in the web UI, when data is imported, when data is written through the [REST API](api.md), and to values from [enrichments](#enrichments), [AI extraction](ai-extraction.md) included. Empty values are skipped, and so are amount and quantity values (which consist of two parts).

> [!TIP]
> A hyphen that is part of a code is not treated as a minus sign by **Keep numeric**: `"INV-2024"` becomes `"2024"`, not `"-2024"`.

> **Screenshot:** The Data Processing dialog of a field, showing a transformation chain such as Trim → Collapse spaces → Title Case.
> <!-- screenshot: images/validation-and-lookups-transformation-chain.png -->

### Common transformation chains

- Clean and normalise a name: Trim → Collapse spaces → Title Case
- Normalise an identifier: Trim → UPPERCASE → Remove whitespace
- Extract a number from messy input: Trim → Keep numeric

## Validation rules

Validation rules are constraints that incoming values must satisfy. If a value fails validation, the record is rejected with a descriptive error message (unless the error is [deferred](#deferred-validation-errors)). Rules are configured per field on the [field edit page](entities-and-fields.md): click **Add** in the **Format** section (**Change** if it already has settings) and fill in the inputs under **Validation Rules**. Leave an input empty to not apply that rule.

The available rules depend on the [field type](entities-and-fields.md#field-types):

### Text fields

| Rule | Description |
| --- | --- |
| Min Length | Minimum number of characters. |
| Max Length | Maximum number of characters. |
| Regex Pattern | A regular expression that the value must match, e.g. `^[A-Z]{2}$` for a two-letter country code. The match is case-sensitive. |
| Custom Error Message | The error message shown instead of the default one when the value doesn't match the pattern (or when a required value is missing). |

### Number and percent fields

| Rule | Description |
| --- | --- |
| Min Value / Min % | Minimum allowed value. |
| Max Value / Max % | Maximum allowed value. |
| Decimal Places | Number of decimals. Incoming values are rounded to this many decimals, and values are displayed with this precision. |

Percent fields accept values such as `12.5`, `12,5` and `12.5%`; the value is the percentage itself, so `12.5` means 12.5 %.

### Date fields

| Rule | Description |
| --- | --- |
| Earliest Date | The earliest date allowed. |
| Latest Date | The latest date allowed. |

Dates must be valid calendar dates in `YYYY-MM-DD` format.

### Enum fields

| Rule | Description |
| --- | --- |
| Allowed Values | A comma-separated list of valid values, e.g. `active, inactive, pending`. Incoming values must match one of them exactly, including upper and lower case. |

### Amount and quantity fields

For amount and quantity fields you can set **Decimal Places**, which controls how many decimals are displayed, and **Min Value** / **Max Value**. For an amount, Min and Max compare the number regardless of currency (no exchange rates are applied). For a quantity, they are in the field's conversion unit if one is set (see [Unit conversion](#unit-conversion)), and otherwise in the quantity type's SI unit (for example metres for distance); values in other units are converted before they are compared. An amount needs a valid three-letter currency code (such as `USD`, `EUR` or `GBP`) and a numeric amount; a quantity needs a numeric value and a unit that belongs to the field's quantity type.

### Other field types

- **Boolean** fields accept true/false values (also `1`/`0`).
- **Reference** fields have their own settings for which entity type (and which unique field) they point to; see [Reference fields](entities-and-fields.md#reference-fields).
- **[Lookup](entities-and-fields.md#lookup-types)** fields (for example country or currency codes) accept only values from their predefined list. Known aliases are translated to the canonical value automatically, so "United States", "US" and "USA" can all resolve to the same code. Country fields also accept country names in many languages, such as "Tyskland", "Allemagne" and "Deutschland" for Germany.
- **Custom** field types bring their own rule — a format (pattern) or a list of allowed values — so they have no **Format** section of their own.

### Required and unique values

Whether a field is **Required** or **Unique** is set in the field's **Identity** section, and can be overridden per source with [Source Key Overrides](entities-and-fields.md#source-key-overrides). See [Configuring Entity Types and Fields](entities-and-fields.md#identity) for how these constraints work.

<a id="deferred-errors"></a>

## Deferred validation errors

By default, a record that fails validation is rejected outright — the API returns a `422` error and nothing is saved, and an import skips the row. This protects data quality but can block the ingest pipeline when a source sends data that is incomplete or does not meet all validation rules.

**Deferred validation errors** let you accept invalid data without breaking the ingest process. When enabled for a field and source, errors on that field are deferred: the value is saved anyway (or the record is saved without it, if a required value is missing), and the record is flagged so a data steward can review and fix it later.

### How it works

1. Data arrives through the [REST API](api.md) (create, update, upsert or file upload) or through an [import](importing-data.md).
2. Validation runs as normal, including required and unique checks. If any fields fail, Grein checks whether **Defer Errors** is enabled for each failing field for the source the data is written to.
3. If all failing fields have deferral enabled, the record is saved. Each value that failed validation is flagged, and so is each required value that is missing.
4. If any failing field does *not* have deferral enabled, the record is rejected as usual (a `422` error from the API, or an invalid row in an import).

### Configuring deferred errors

Deferred errors are configured per field, per source. On the [field edit page](entities-and-fields.md), click **Add** in the **Source Key Overrides** section (**Change** if it already has overrides), pick a source in the **— add source override —** dropdown, and check **Defer Errors** for that source.

Deferred errors can only be enabled for individual named sources — not as the field's default, and not for the built-in **Manual** and **Merged** [sources](sources.md). Source Key Overrides are not available for amount and quantity fields.

> [!NOTE]
> When you add a source override, its **Required** and **Unique** checkboxes are pre-filled with the field's default values. If you only want to enable deferred errors, leave them as they are — otherwise you may accidentally make the field not required for that source.

> **Screenshot:** The Source Key Overrides dialog, with one source row where Defer Errors is checked.
> <!-- screenshot: images/validation-and-lookups-defer-errors.png -->

### Reviewing and fixing deferred errors

Records with deferred validation errors appear on the [data stewardship](stewardship.md) page (**Fix data errors** in the sidebar). The stewardship overview counts them, together with incomplete records, on each entity type's **Correct values** button, which opens the data grid filtered to the records with something to correct, with the cells that need correcting highlighted and editable. See [Correcting values](stewardship.md#correcting-values) for details.

## Unit conversion

Quantity fields (e.g. distance, weight) can be configured to automatically **convert incoming values to a target unit**. On the field edit page, click **Add** or **Change** in the **Format** section and choose a unit under **Convert incoming values to**. Choose **— no conversion (keep original unit) —** to store values in whatever unit they arrive in.

When set, all incoming values — regardless of their original unit — are converted to the target unit before they are stored. This ensures consistency across sources that use different units. For example, if a distance field is set to convert to `km`, a value of `100 mi` is stored as `160.9344 km`.

## Enrichments

Enrichments add data to records automatically when a record is saved: with one of Grein's [built-in enrichments](#built-in-enrichments), with your AI model ([AI extraction](ai-extraction.md)), or by calling a web service of your own. They are not available on all plans; if your plan doesn't include them, **Enrichments** is shown with a lock icon in the sidebar.

### How enrichments work

1. A record is created or updated: in the web UI, through the [REST API](api.md), or by an import (the **Import data** page or a REST API file upload).
2. Grein checks whether the entity type has any active enrichments.
3. For each enrichment whose [input fields](#input) were given a value, it reads the inputs: for example the phone number and the record's country, or the address lines and the postal code. An input that wasn't saved this time is read from the record's other sources, as described under [Input](#input). If the main input (the phone number, the address, the value sent to a web service) has no value, that enrichment is skipped; the other inputs are optional.
4. It runs the built-in enrichment with those values, or calls the configured URL with the value inserted into the URL template.
5. It copies the mapped outputs (for a web service, values from its JSON response) into entity fields.
6. The values go through the target fields' [transformations](#transformations) and [validation rules](#validation-rules). A value that fails validation is skipped; the other values are still saved.
7. The enriched values are stored under the enrichment's [result source](sources.md), and feed into the [merge](merging.md) like any other source.

When a single record is saved, its enrichments run right after the save, before the response is returned, so a slow external service can delay the save by up to the enrichment's timeout. [AI extraction](ai-extraction.md#when-it-runs) is the exception: it always runs in the background, and only when the save changed one of its input fields. Imports don't wait for enrichments: they run in the background shortly after the import finishes, and only for records where the import added or changed a value in one of the enrichment's input fields. Re-importing the same values doesn't call the service again. When an enrichment returns the same values it stored before, nothing is written, so the record doesn't count as changed (for example for the [OData feed](odata.md) or the REST API's `since` parameter).

A new enrichment only runs for records saved or imported after it was created, unless you [run it for the existing records](#running-an-enrichment-for-existing-records).

A failed enrichment never undoes the save. If the service couldn't be reached, timed out, or answered that it was busy or had a server error (HTTP 429 or 5xx), Grein tries again in the background, waiting longer each time: after about 1, 2, 4 and 8 minutes. After five failed attempts it gives up. Other errors, such as a 404 or a response that isn't JSON, aren't retried. A retry uses the values the record has at that moment, and is dropped if the record or all of the values have been deleted in the meantime.

An enrichment's own results never trigger it, and neither does saving or importing into its result source. Other enrichments' results can trigger it, even when they are stored in the same result source: see [Chaining enrichments](#chaining-enrichments).

An enrichment set to [run on changes in](#input) one source runs only when its input fields change in that source. Changes in other sources, including other enrichments' results, are ignored.

Merged values never trigger an enrichment: merging only combines what the sources already hold, and the merged values can't be written directly.

#### Chaining enrichments

An enrichment's results can trigger other enrichments. If one enrichment fills a field that another enrichment uses as an input field, the second one runs on the first one's results. For example, an address enrichment fills **Postcode**, and a second enrichment looks up the sales region for that postcode.

- The second enrichment runs in the background shortly after the first one has saved its results, even when the first one ran during a save.
- It reads its input fields from the first enrichment's result source, the same way it would read them from any other source that was saved. Inputs that source has no value for are read from the record's other sources, as described under [Input](#input).
- It only runs when the first enrichment's results changed. If the first one returns the same values again, the chain stops there.
- This works also when both enrichments write to the same result source. For example, an address enrichment and a phone enrichment can share one result source: when the address enrichment fills **Country**, the phone enrichment runs again and reads the phone numbers in that country.
- An enrichment that runs on changes in one source is triggered by another enrichment's results only if that enrichment writes to that source.

An enrichment can't be saved if its results would lead back to itself, for example when the second enrichment fills a field that the first one uses as an input. That would make the enrichments run in an endless loop. Grein checks for loops when you create or save an enrichment, and shows which enrichments and fields make up the loop. Inactive enrichments don't run, so they are left out of the check; activating one again checks it.

#### Paused records

Some loops can't be seen when an enrichment is saved: for example when the web service an enrichment calls, or an integration that reads Grein's data, writes a change back into a source that triggers the enrichment again. With AI extraction, the model can also give a slightly different answer each time. So Grein also watches enrichments as they run, and pauses an enrichment for a record instead of running it when:

- it has changed the record 10 times within the last 60 minutes, or
- it was triggered by a chain of 10 or more enrichments, each running on the one before's results. No chain set up on purpose is that long, so it means the enrichments are triggering each other in a loop.

A paused record isn't enriched again until an admin resumes it, even when it is saved or imported. The Enrichments page shows how many records are **paused** for each enrichment, and the enrichment's edit page says why. Find and fix the cause first, for example by changing the enrichment's input fields or **Run on changes in**, or the system outside Grein that writes back. Then click **Resume paused records**: they are enriched in the background, and the count starts over for all records of that enrichment. If the cause is still there, they are paused again.

### Built-in enrichments

For some common cases Grein provides the enrichment itself, so you don't need a web service of your own:

- **Country details** and **Currency details** look up a country or currency in Grein's own reference data and add what Grein knows about it. Their one input is the field with the country or currency. A country can be written as its two-letter code (`SE`), another standard code (`SWE` or `752`) or its name in English or many other languages (`Sweden`, `Sverige`, `Schweden`); a currency as its code (`SEK`) or a common symbol. The outputs are the code, the name, and further details such as a country's alpha-3 and numeric codes, region, EU membership and currency, or a currency's symbol and number of decimal places. The form lists the details available. A value Grein doesn't recognise writes nothing. Pointed at a plain text field, the **Code** output also turns country or currency names written in different ways into one standard code.
- **Legal form details** looks up a legal form by its ISO 20275 code (`XJHM`), its name (`Aktiebolag`) or an abbreviation (`AB`, `GmbH`, `Oy`), and adds its name, country, state or province (for forms that only exist in one, such as US states), the language of the name, the name in Latin script (for names written in other scripts), and whether the form is still in use. Many names and abbreviations are used in more than one country: `GmbH` is a German, an Austrian and a Liechtenstein legal form. Choose the field with the record's country for the optional **Country** input (a country code, another standard code or a country's name), and Grein looks only at that country's legal forms: `GmbH` with `DE` is the German one. A code always matches, whatever the country. If a value still fits more than one legal form, one that is no longer in use is left out; if that doesn't settle it (`Ltd` in the United Kingdom, `LLC` in the United States, whose forms differ by state), nothing is written. Without a country, a name or abbreviation only matches if one legal form in the world has it.
- **Phone number** checks a phone number and writes it out in standard forms. Its outputs are the number in E.164 format (`+46701234567`), the international format (`+46 70 123 45 67`), the national format (`070-123 45 67`), the country (a two-letter code), the line type (`mobile`, `fixed_line`, `toll_free` and so on) and the extension. An extension written after the number (`ext. 167`, `x167` or `#167`) is kept: the international and national formats include it (`+1 215 555 0151 ext. 167`), and the **Extension** output gives it on its own (`167`). The E.164 format has no room for one, so it leaves the extension out (`+12155550151`); map the extension to a field of its own to keep both. Numbers written without a country code are read as numbers of the record's country, if you choose a field for the optional **Country** input (a country code, another standard code, or a country's name). Otherwise, or when that field is empty, they are read as numbers of the **Default country, when no better match is available**: with Sweden, `070-123 45 67` is read as `+46701234567`. Without either, such numbers write nothing. A number written with a country code (`+1 415 555 2671`) is always read in that country. A value that isn't a valid phone number writes nothing.
- **AI extraction** has your workspace's AI model read free text, such as a description, and fill in the fields you choose, following your instructions. It is offered when your plan includes External AI and an AI model is connected under **Settings > External AI Model**. See [AI Extraction](ai-extraction.md).
- **If–then rules** set fields to fixed values when a record meets conditions you define, for example *if the org number starts with `556` and the country is `SE`, set the legal form to `AB`*. No outside service or AI is involved. See [If–then rules](#ifthen-rules).
- **Postal address** splits an address into its parts. Its input is one field with the whole address, or one field per address line (**+ Add address line**), whose values are read in order as the address's lines. If the record keeps the postal code, city or country in fields of their own, choose them for the optional **Postal code**, **City** and **Country** inputs: the postal code and city are read with the address lines (unless the lines already include them), and the country is the address's country unless the address names one itself. The parts are: building or venue name, street, house number, unit, floor, staircase, entrance, PO box, postal code, suburb, city district, city, island, county or district, state or region, part of the country, and country. The parts keep the spelling and capitalisation of the original. Commas and line breaks separate the address's lines best; a slash or dash with spaces around it (`Rautatienkatu 73 / 33510 Tampere / Finland`, `Coolsingel 24 - 3029 NK Rotterdam`), a semicolon or a vertical bar is read as one too. A slash or dash without spaces stays part of the address, as in house numbers like `10/12` or `3/12 Smith Street`, in `c/o` and in `Saint-Denis`, and so does one with spaces between two numbers at the end of a line (`Hauptstraße 10 - 12` becomes `10-12`). A first line that starts with `c/o` is the **Care of (c/o)** output, and lines such as `Att: Purchasing`, `Attn`, `FAO`, `z. Hd.` or `t.a.v.` are the **Attention (Att:)** output; neither is read as part of the street. Postal codes are read however they are written: with or without their space (`1072 RG`, `WC1V 8BP`), after a country prefix (`SE 431 51`, `AT 1010`), or with a hyphen in place of the space (`170-56`). The **Full address, on one line** and **Full address, on several lines** outputs write the whole address out again, laid out as its country writes addresses (see below). The **Normalised address** output is the whole address in a standard form for matching (lower case, abbreviations written out: "Main St." becomes "main street"); it isn't meant for display. Postal address enrichments are offered only where your Grein server has address parsing set up; otherwise the option is shown as not set up. See [Postal addresses in standard form](#postal-addresses-in-standard-form) for its settings.

#### Postal addresses in standard form

With **Standardize the results** set to **Yes** (the default for new postal address enrichments), the same address written in different ways gets the same parts, which helps [duplicate detection](stewardship.md) find it:

- **Country** is the two-letter code. When the address doesn't name its country, Grein uses the record's country from the **Country** input, if the enrichment has one and the field has a value. Otherwise it uses a country prefix on the postal code (`SE-123 45`, `D-10115`). Otherwise it looks for the city in its city list. If the city is in the country chosen as **Default country, when no better match is available**, that settles it, even when a larger city of that name exists elsewhere: `Hamilton` in a New Zealand workspace stays in New Zealand. Otherwise one city of that name has to be at least ten times as large as any other country's: `Paris` is in France, not Texas, and `Gothenburg` is in Sweden, not Nebraska. Either way, the postal code must be one that could be from that country, so `London SW1A 2AA` is in the United Kingdom, not Canada. If the city doesn't settle it, Grein uses the default country, if you chose one and the postal code could be from that country. If none of these applies, the country is left empty. A country name with a typo is recognised too (`Swedne`, `Gremany`, `Storbritannnien`), when the name is at least six letters long and the typo could only mean one country. The **How the country was found** output says which one was used: `address`, `field` (the **Country** input), `postcode`, `city` or `default`.
- **City** is found in the city list however it is written, in any language, whatever the capitals and accents: `Gothenburg`, `Goteborg` and `GÖTEBORG` are all Göteborg. The **Language of city names** setting decides which name is stored:
  - **The local name of the city** (the default for new enrichments): the name the city uses itself, in Latin letters (`Göteborg`, `Turku`, `München`, `Moscow`). Use this name for post.
  - **A language**: the city's name in that language (in French: `Londres`, `Bruxelles`, `Göteborg`; in Swedish: `Åbo` for Turku). A city that has no name in that language gets its local name.
  - **As written**: the city keeps the name it was written with. It is still looked up, so it can still settle the country.

  **Language of city names in the default country** can make a different choice for addresses in the default country. For example, a company in Belgium can store French names for Belgian cities and English names for everything else: set **Language of city names** to English, the default country to Belgium and **Language of city names in the default country** to French. The **City, local name** output always gives the city's local name, so you can store both. **City found in the city list** says whether the city was found: a city that isn't in the list (small places may be missing) is left as written. The city list is offered only where your Grein server has one. Both language settings are shown only when **Standardize the results** is on, since the city list isn't used otherwise.
- **Postal code** is written in the country's format. For example, `12345` becomes `123 45` in Sweden, `1050` becomes `LV-1050` in Latvia, and `sw1a2aa` becomes `SW1A 2AA` in the United Kingdom. A country prefix that the country's format doesn't use is removed. **Postal code is valid** says whether the code has the country's form; it doesn't check that the code exists. A code that doesn't have the country's form is left as written.
- **Names** typed all in lower case get capitals: `storgatan` becomes `Storgatan`, `rue de la paix` becomes `Rue de la Paix`, and `rue de l'industrie` becomes `Rue de l'Industrie`. In an address written all in capitals, names get the same treatment (`HORNSGATAN 52, 112 59 STOCKHOLM` becomes `Hornsgatan 52, 112 59 Stockholm`), and so do the words of units and floors (`UNIT 3` becomes `Unit 3`). A street or city written all in capitals is changed in any address. Other names written with a capital letter are left as written, and so are units and floors (`lgh 1102`, `apt 4b`). A state or province written as a short code is put in capitals (`ny` becomes `NY`, `mi` becomes `MI`), and `C/O` becomes `c/o`.
- **Street** gets its street type in the form the country's post prefers. Most posts want it written out, and abbreviate only when a line is too long: `Downing St` becomes `Downing Street` in the United Kingdom, Ireland, New Zealand and South Africa, `Hauptstr.` becomes `Hauptstraße` in Germany and Austria (`Hauptstrasse` in Switzerland, which doesn't use `ß`), `Bd Saint-Germain` becomes `Boulevard Saint-Germain` in France, `Kalverstr.` becomes `Kalverstraat` in the Netherlands, `Kungsg.` becomes `Kungsgatan` in Sweden, `P.zza Navona` becomes `Piazza Navona` in Italy, and `C/ Mayor` becomes `Calle Mayor` in Spain. Abbreviations are written out the same way in Belgium, Luxembourg, Finland, Norway and Portugal. Where the post asks for abbreviations, it gets the post's own: `Main Street North` becomes `Main St N` in the United States, `Elm Court` becomes `Elm Crt` and `boulevard René-Lévesque` becomes `boul René-Lévesque` in Canada, `Smith Terrace` becomes `Smith Tce` in Australia, and `ulica Legnicka` becomes `ul. Legnicka` in Poland. Only the word in the street type's place changes, so the `St` in `St Kilda Road` stays. Street types Grein doesn't know, and streets in other countries, are left as written.
- **House number** loses a word for "number" in front of it: `nr 29` and `No. 25` become `29` and `25`.
- **PO box** gets the word the country's post uses: `Box` in Sweden, `Postboks` in Norway and Denmark, `Postbus` in the Netherlands, `Postfach` in Germany and Austria, `BP` in France and Luxembourg, `Apartado de Correos` in Spain, `Casella postale` in Italy, `Apartado` in Portugal, `Caixa Postal` in Brazil, `Skrytka pocztowa` in Poland, and `PO Box` in English-speaking countries (`P.O. Box 5565` becomes `Box 5565` in Sweden). In countries with several languages it follows the language of the word that was written: in Switzerland `Postfach`, `Case postale` or `Casella postale`, in Belgium `Postbus` or `BP`, in Finland `PL` or `PB`, and in Canada `PO Box` or `CP`. An English word there gets the country's first language (`PO Box 12` becomes `Postfach 12` in Switzerland). In Germany the number is written in pairs from the right, as Deutsche Post asks (`Postfach 34141` becomes `Postfach 3 41 41`). Elsewhere, English ways of writing it become `PO Box`, and other words are left as written.
- **Unit and floor** in the United States get the word the US Postal Service uses before the number: `Suite 100` becomes `Ste 100`, `Apartment 4B` becomes `Apt 4B`, and `Floor 3` becomes `Fl 3`.
- **State or region** written out is put as its postal code in the United States, Canada and Australia: `North Carolina` becomes `NC`, `Québec` becomes `QC`, and `New South Wales` becomes `NSW`.

The default country only helps when it could be right. A postal code that fits the default country's format is read as one of its codes, even if the address is in a neighbouring country, so Grein can't tell a Finnish address without a country from a Swedish one. Keep the original address in its own field.

**The full address** outputs put the parts back together in the order and layout the country uses: street before house number in Sweden or Germany (`Storgatan 1`, `123 45 Stockholm`), house number first in France, the United Kingdom, the United States, Singapore and South Africa (`350 Fifth Ave`, `New York, NY 10118`), with a comma in Spain and Portugal (`Calle Mayor, 3`), and with the province after the city in Italy (`Via Veneto 19`, `00192 Roma RM`). Countries without a layout of their own get the street and house number, then the postal code and city. A care-of line comes first. A unit or floor that had a line of its own in the address gets one here too (`Industrivej 177, 2. tv.`); otherwise it follows the house number (`Storgatan 1 lgh 1102`). Attention lines are left out. The last line is the country's name, except for the default country, which is left off as on domestic mail. **On one line** separates the lines with commas (`Storgatan 1, 123 45 Stockholm`); **on several lines** puts each on its own line. Built from the standard-form parts, the full address is a clean, consistent version of a typed address: to keep it next to the original, map it to a field in the enrichment's own result source.

With **No: As written**, the parts stay as they appear in the address. A **Country** input or a default country then adds the country, and changes nothing else. Postal address enrichments created before the **Standardize the results** setting existed keep working as written until you change it. Likewise, enrichments created before the **Language of city names** setting existed keep city names as written; they still use the city to find the country.

> [!NOTE]
> Postal code formats and the city list come from [GeoNames](https://www.geonames.org) ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)), and country names in other languages from the [Unicode CLDR](https://cldr.unicode.org). Legal forms come from the [GLEIF](https://www.gleif.org/en/about-lei/code-lists/iso-20275-entity-legal-forms-code-list) Entity Legal Forms code list.

#### If–then rules

An If–then rules enrichment holds a list of rules. Each rule has conditions (**If**) and the fields it sets, each to a fixed value (**Then set**):

| If | Then set |
|---|---|
| **Org number** starts with `556` and **Country** = `SE` | **Legal form** to `AB` |
| **Org number** starts with `969` and **Country** = `SE` | **Legal form** to `HB` |
| **Country** = `SE` | **Legal form** to `Other`, **Notes** to `Swedish company` |

- **Conditions** work like the grid's [advanced filters](viewing-and-editing.md#advanced-filters): pick a field, an operator (`=`, `≠`, `>`, `<`, `≥`, `≤`, **contains**, **starts with**, **is empty** or **is not empty**) and a value. A rule applies when all its conditions hold. For "either … or", add a rule for each. Text is compared without regard to capitals, and **contains** and **starts with** match the text exactly as typed (`%` and `_` have no special meaning). Numbers, dates (written `YYYY-MM-DD`) and true/false fields are compared as such. For a country, currency or other reference-data field, `=` and `≠` also accept a name or other code: `Sweden` is saved as `SE`.
- **Order matters.** Rules are read from the top, and for each field the first rule that applies sets it. In the example, a Swedish org number starting with `556` gets `AB`, not `Other`, and its **Notes** still comes from the third rule, since the first two don't set it. Put the most specific rules first, and move a rule with its up and down buttons.
- **A rule without conditions** applies to every record, so at the end of the list it works as an "otherwise": it sets the fields no rule above it has set.
- **Values to set** are checked against the field's type and [validation rules](#validation-rules) when you save the enrichment, so a rule can't set a value the field would refuse. Rules can't set amount or quantity fields.
- **Rules only set values.** If a record changes so that no rule applies any more, the value set earlier stays in the enrichment's result source until a rule sets another one.

The fields its conditions use are the enrichment's input fields, and the fields its rules set are its target fields: there is nothing else to choose. It runs when a record is saved or imported with a change in any of the condition fields, and, like every enrichment, reads them from the [source](sources.md) that was saved, and the ones that source has no value for from the record's other sources, as described under [Input](#input). So a rule can use the org number from your CRM and the country from your ERP system. Its results go to the enrichment's own result source, and the [merge](merging.md) decides between them and other sources' values by [source priority](sources.md#source-priority): to let real data win over a rule's value, give the rules' source a lower priority.

Address parsing works out which part of the text is which; it doesn't check that the address exists. Addresses in unusual forms, or written without anything between their lines (`Ringvägen 152 Plan 6 355 68 Växjö`), may be split wrongly, so keep the original address and treat the parts as a help rather than as checked data.

Built-in enrichments work like any other enrichment: they run when a record is saved or imported, write their outputs to their result source, and feed into the merge. Because the parts are ordinary fields, you can filter on them and they appear in exports, the [REST API](api.md) and the [OData feed](odata.md) like any other field.

### Creating an enrichment

Click **Enrichments** in the sidebar (admins only), then **+ New enrichment**. The form has these sections:

#### Basic

- **Display name** — a descriptive label (e.g. "Timezone from Country Code").
- **Machine name** — a lowercase identifier (letters, digits and underscores), generated from the display name. It cannot be changed later.

#### Kind

Choose what the enrichment uses: one of the [built-in enrichments](#built-in-enrichments) (**AI extraction**, **Country details**, **Currency details**, **If–then rules**, **Legal form details**, **Phone number**, **Postal address**), or, last in the list, **Custom API**: a web service of your own, any URL that answers with JSON. The kind decides the enrichment's [inputs](#input). For a built-in enrichment, the **Request** section is not needed and is hidden. Its settings, if it has any, are in the [Settings](#settings) section. A kind that isn't available says why, for example that it isn't set up on your Grein server.

Once you choose a kind, the list folds away to show just your choice, so the rest of the form is easier to follow. When you edit an enrichment, it starts folded. Click the kind's name to open the list again and choose another kind.

#### Input

The fields of a record that the enrichment reads. It runs when a record is saved or imported with a change in any of them.

When you edit an enrichment, this section starts folded to a one-line summary: the entity type, the input fields and the source whose changes it runs on. Click the summary to open it. It opens by itself when you choose a kind, and when something in it needs fixing.

- **Entity type** — which entity type this enrichment applies to.
- The kind's inputs, each with the field that holds it. The first one is required: the enrichment only runs for records with a value in it. The others are marked optional, and help read it.

  | Kind | Inputs |
  |---|---|
  | **Phone number** | **Phone number**; **Country** (optional) |
  | **Postal address** | **Address line** (one or more); **Postal code**, **City** and **Country** (optional) |
  | **Country details**, **Currency details** | **Country** or **Currency** |
  | **Legal form details** | **Legal form**; **Country** (optional) |
  | **AI extraction** | **Text** (one or more fields) |
  | **If–then rules** | None to choose: the fields its rules' conditions use, set up in the **Rules** section |
  | **Custom API** | **Value** (one or more fields) |

  An input that takes more than one field has a button to add one, such as **+ Add address line**. Their values are joined in the order listed, separated by commas: with **Address line 1**, **Address line 2** and **City** as a custom API's **Value**, `Storgatan 1`, `lgh 1102` and `Stockholm` are sent as `Storgatan 1, lgh 1102, Stockholm`. Empty fields are left out. (AI extraction doesn't join them: the model gets each field's value with the field's name.) Each field can fill only one input. When you switch to another kind, the fields you chose carry over where they can: the main input's to the main input, and the **Country** to the **Country**.
- **Run on changes in** (optional) — run the enrichment only when the input fields change in this [source](sources.md), for example only for addresses that come from the CRM. With **Any source** (the default), a change in any source but the enrichment's own result source triggers it. It can't be the enrichment's result source, and a source can't be deleted while an active enrichment runs on changes in it. The Enrichments page shows the source next to the input fields.

Each input is read from the source that was saved or imported (for [existing records](#running-an-enrichment-for-existing-records), the one the main input's value was taken from). If that source has no value for it, it's read from the record's highest-priority [source](sources.md) that has one. For example, if a record's phone number comes from your CRM and its country from an address enrichment, the phone number is read as a number of that country. Saving or importing the country alone runs the enrichment again, with the phone number from the CRM. An input that takes several fields is read from one source, never pieced together from several. The enrichment's own results are never used: in its result source, the fields it fills are skipped, though other values there are read (such as another enrichment's results, when two enrichments share a result source). The merged values are never used either, since they can include the enrichment's own earlier results. With **Run on changes in**, the main input is read from that source only.

#### Settings

Shown for the kinds that have settings:

- **Phone number**: **Default country, when no better match is available**.
- **Postal address**: **Default country, when no better match is available**, **Standardize the results**, **Language of city names** and **Language of city names in the default country**, described in [Postal addresses in standard form](#postal-addresses-in-standard-form).
- **AI extraction**: the **Instructions** described in [Setting up an AI extraction](ai-extraction.md#setting-up-an-ai-extraction).

The settings start at values that suit most cases, so the section is folded to a one-line summary of them, such as *Standardize: Yes · City names: The local name of the city*. Click the summary to see and change them. It is open when a setting must be filled in, such as AI extraction's **Instructions**, or needs fixing.

#### Request

- **Method** — GET or POST.
- **URL template** — the URL to call, with `{value}` where the **Value** input's value should go, for example `https://api.example.com/lookup?code={value}`. The value is URL-encoded.
- **Timeout (ms)** — how long to wait for a response: 100–30,000 ms, default 5,000.
- **Request headers** — optional HTTP headers, such as `Authorization: Bearer …`. Click **+ Add header** for each one.
- **Request body template (POST only)** — a JSON body with a `{value}` placeholder. The value is inserted as a quoted JSON string, so don't put quotes around the placeholder: write `{"phone": {value}}`, not `{"phone": "{value}"}`.

Only the first `{value}` in the URL template and in the body template is replaced.

#### Try it out

Try the enrichment as it is set up in the form, without saving it and without writing any data:

- **Send test** — enter sample values, one box for each input of the kind (for example a phone number and, optionally, a country), and click **Send test** to see the raw JSON response from the external service (or the outputs of a built-in enrichment). For an input that takes several fields, write the values in one box separated by commas, as they would be joined. This is useful for checking the URL template and headers, and for seeing the structure of the response before you set up the mappings.
- **Try on 5 records** — runs the enrichment for up to five records picked at random from those a [run for existing records](#running-an-enrichment-for-existing-records) would cover, and shows a table with each record's input values and the value each mapped field would get. Choose the entity type, input fields and mappings first. Only fields your [access level](sensitivity.md) lets you see can be used. If–then rules can only be tried this way, since they read several fields: **Send test** isn't offered for them.

Tests time out after at most 15 seconds. For [AI extraction](ai-extraction.md#trying-it-out), the number of tokens used is shown too.

> **Screenshot:** The "Try it out" panel of an enrichment, showing a sample value and the JSON response.
> <!-- screenshot: images/validation-and-lookups-test-panel.png -->

#### Target

Where the enrichment's results go.

**Source** — the [source](sources.md) that enrichment results are stored under: **Use an existing source** (any source except **Manual** and **Merged**), or **Create a new source** by entering a source display name and slug.

**Fields** — map values from the JSON response to entity fields. (For AI extraction, tick the **Fields to fill** instead: there is nothing to map. If–then rules fill the fields their rules set.) Click **+ Add mapping** for each one; at least one mapping is required. Each mapping has:

- **JSON path** — a dot-notation path into the response, e.g. `timezone.name` or `location.country`. Use numeric segments for array elements, e.g. `results.0.name` or `0.country`. If the path points to an array, its values are joined with commas (`, `).
- **Target field** — the entity field to write the value to.

> **Screenshot:** The Fields part of the Target section of a built-in Phone number enrichment, with outputs mapped to New field and to an existing field.
> <!-- screenshot: images/validation-and-lookups-built-in-mappings.png -->

For a built-in enrichment, pick one of its outputs instead of typing a JSON path. As the target field you can also choose **New field**: the field is created when you save the enrichment, named after the first field of its main input and the output (for example `phone_e164`), with the highest [sensitivity](sensitivity.md) of its input fields. Country outputs get the country field type. **Map every output to a new field** adds a row for each output that isn't mapped yet; remove the rows you don't need before saving.

At the bottom of the form, **Also run for the records that already exist** is checked by default: when you create the enrichment, it is also run for every existing record of the entity type that has a value in its main input.

### Managing enrichments

The Enrichments page lists all enrichments with their entity type, input fields (the first, and how many more it has), target source, number of mappings, how many records are queued for it and whether they are active. Enrichments that call a web service of your own are marked **API**, and AI extractions **AI**.

The **Queued** column counts the records waiting to be enriched in the background: after an import, a run for existing records, [another enrichment's results](#chaining-enrichments), or a save when the enrichment failed for a temporary reason. (A record saved on its own is enriched at once, except by AI extraction, which always runs in the background.) If some of them failed for a temporary reason, such as the web service not answering, it also shows how many are **retrying**; each is tried again later, up to five times in all. Records that are [**paused**](#paused-records) wait for an admin to resume them.

From there you can:

- **Edit** — change the configuration (except the machine name).
- **Activate or deactivate** — toggle the **Active** checkbox on the edit page. Inactive enrichments do not fire.
- **Delete** — permanently remove an enrichment.

While an enrichment is active, its input fields and its target fields cannot be removed, and its result source cannot be deleted. Delete the enrichment (or deactivate it) first.

> [!NOTE]
> Deleting an enrichment does not delete its source or the data it produced. Previously enriched values remain on the records under the enrichment's source.

### Running an enrichment for existing records

Enrichments run when records are saved or imported. To run one for records that were saved before the enrichment existed, or again after you changed its mappings or settings, open the enrichment and use one of the two buttons at the bottom of its edit page. Each button shows how many records it would run for. The Enrichments page then shows how many records are queued for it.

- **Run for records not yet enriched** skips records that already have a value from this enrichment in one of its mapped fields. Use it for records saved before the enrichment existed.
- **Run for all existing records** runs it for every record again, for example after adding a mapping or changing its settings. Only values that come out differently are written, so records whose results are the same are left as they are.

Both buttons work the same way otherwise:

- Only records of its entity type that have a value in its main input are run. The main input is taken from the record's highest-priority [source](sources.md) that has one, and the other inputs from the same source where it has them, otherwise as described under [Input](#input). The enrichment's own results are never used (in its result source, the fields it fills are skipped), and neither are the merged values, since they can include the enrichment's own earlier results. An enrichment set to run on changes in one source takes its main input from that source only, so records without a value there are skipped.
- Records are enriched in the background, a batch at a time, so a run over many records can take a while. Failures are retried as described in [How enrichments work](#how-enrichments-work).
- Running an enrichment that is already waiting to run for a record doesn't queue it twice. Inactive enrichments can't be run.
- With a web service of your own, a run calls the service once per record; AI extraction sends records to the AI model up to 10 at a time. Check the rate limits and costs before running an enrichment over many records.
- Grein's reference data is updated from time to time. Records already enriched by a **Country details**, **Currency details** or **Legal form details** enrichment keep the details they got; use **Run for all existing records** to bring them up to date. Records whose details haven't changed are left as they are.

---

[← Back to overview](../README.md)
