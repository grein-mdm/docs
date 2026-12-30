# Enrichments

An enrichment works out more data from the values a record already has, every time those values change. It can put a phone number in standard form and find its country, split an address into street, postal code and city, add a legal form's details, convert an amount to another currency, fill gaps from a parent record, have your AI model read fields out of free text, set values by if–then rules of your own, or call a web service of yours. The results are stored in a [source](sources.md) of their own and [merged](merging.md) into the golden record (the one row per customer you'd want in your dimension table) like data from any other system.

For example, your CRM sends a customer with the phone number `070-123 45 67` and the country `SE`. A **Phone number** enrichment writes `+46701234567`, `mobile` and `SE` to its own source, Phone lookup, and the merge uses those values by your survivorship rules, as it would a CRM or ERP value.

Admins set up enrichments under **Enrichments** in the sidebar. If your plan doesn't include them, the link shows a lock icon.

![The Enrichments page: each enrichment with its kind, entity type, queued jobs and status.](../images/enrichments-list.png)

## Kinds of enrichment

| Kind | What it does | Inputs |
| --- | --- | --- |
| **Phone number** | Checks a phone number and writes it in standard formats, with its country and line type. | **Phone number**; **Country** (optional) |
| **Postal address** | Splits an address into its parts, puts them in the country's standard form if you like, and writes the address out again in full. | **Address line** (one or more fields); **Postal code**, **City**, **Country** (optional) |
| **Country details**, **Currency details** | Looks the value up in Grein's reference data and adds its codes, name and other details. | **Country** or **Currency** |
| **Currency conversion** | Converts an amount to another currency, at the most recent rate or the rate on a date. | **Amount**; **Convert to**, **Date** (optional) |
| **Legal form details** | Looks up a legal form by code, name or abbreviation and adds its details. | **Legal form**; **Country** (optional) |
| **AI extraction** | Your AI model reads free text and fills in the fields you choose. | **Text** (one or more fields) |
| **If–then rules** | Sets fields to fixed values when a record meets conditions you define. | The fields its conditions use |
| **Inherit from parent** | Fills fields from the records above in a [hierarchy](hierarchies.md), such as a parent company's address. | The hierarchy field and the fields to fill |
| **Extract JSON** | Reads JSON from a field and copies values from it into other fields. | **JSON** (a text or JSON field) |
| **Custom API** | Calls a web service of your own and maps its JSON answer to fields. | **Value** (one or more fields) |

The first input is the main one: an enrichment runs only for records with a value in it. The other inputs are optional and help read it, like the country of a phone number written without a country code. **Postal address** is the exception: it runs for records with a value in [any of its inputs](#postal-address).

A kind that can't be used in your workspace says why in the list. **Postal address** needs address parsing set up on your Grein server. **AI extraction** needs External AI on your plan and a model connected under **Settings > External AI Model**.

Your plan decides which kinds you can use; the others say they aren't included in your plan. An enrichment of a kind your plan doesn't include (after a change of plan, say) is marked **Not in plan** in the list and doesn't run until the plan includes it again.

### Phone number

The **Phone number** enrichment checks a number and writes it out in these forms:

| Output | Example |
| --- | --- |
| **Number (E.164)** | `+46701234567` |
| **International format** | `+46 70 123 45 67` |
| **National format** | `070-123 45 67` |
| **Country** | `SE` |
| **Line type (mobile, fixed_line, …)** | `mobile`, `fixed_line`, `toll_free` and so on |
| **Extension** | `167` |

A number written with a country code (`+1 415 555 2671`) is always read in that country. A number without one is read as a number of the record's country, if you choose a field for the **Country** input (a code or a country's name). When the record has no country, it's read as a number of the **Default country, when no better match is available**, set under **Settings**: with Sweden, `070-123 45 67` becomes `+46701234567`. Without either, and for values that aren't valid phone numbers, nothing is written.

An extension after the number (`ext. 167`, `x167` or `#167`) is kept in the international and national formats (`+1 215 555 0151 ext. 167`). E.164 has no room for one and leaves it out, so map **Extension** to a field of its own if you need both.

### Postal address

The **Postal address** enrichment splits an address into its parts. Its input is one field with the whole address, or one field per address line (**Add address line**), read in order. If the record keeps the postal code, city or country in fields of their own, choose them for the optional inputs: the postal code and city are read with the address lines (unless the lines include them already), and the country is used when the address doesn't name one.

A record without an address line is enriched too, if it has a postal code, city or country in one of those optional inputs. That's common for large organisations with a postal code of their own. The parts it has are standardised as described [below](#postal-addresses-in-standard-form) and put together in the full address, and the street outputs stay empty. A record with only a country gets no full address.

Commas and line breaks separate an address's lines best. A slash, dash, semicolon or vertical bar with spaces around it works too (`Rautatienkatu 73 / 33510 Tampere / Finland`). Without spaces, a slash or dash stays part of the address, as in `10/12`, `c/o` and `Saint-Denis`. Postal codes are found however they are written: `1072 RG`, `WC1V8BP`, `SE 431 51` or `170-56`.

The outputs, which you map to fields under **Target fields**:

| Group | Outputs |
| --- | --- |
| Set aside | **Care of (c/o)** (a first line starting with `c/o`, or `co` in lower case), **Attention (Att:)** (lines such as `Att: Purchasing`, `Attn`, `FAO`, `z. Hd.`, `t.a.v.`). Neither is read as part of the street. |
| Building and street | **Building or venue name**, **Street**, **House number**, **Street and house number, in the country's order**, **Unit (apartment, suite)**, **Floor**, **Staircase**, **Entrance**, **PO box** |
| Area | **Postal code**, **Suburb or neighbourhood**, **City district**, **City**, **Island**, **County or district**, **State or region**, **Part of the country**, **Country** |
| Checks | **Postal code is valid**, **City found in the city list**, **How the country was found (address, field, postcode, city, default)**, **City, local name** |
| Whole address | **Full address, on one line**, **Full address, on several lines**, **Normalised address (for matching)** |

The parts keep the original spelling and capitals unless you standardise them (below). **Normalised address (for matching)** is the whole address in lower case with abbreviations written out (`Main St.` becomes `main street`), for comparing addresses rather than for display.

Address parsing works out which part of the text is which; it doesn't check that the address exists. Addresses in unusual forms, or with nothing between their lines (`Ringvägen 152 Plan 6 355 68 Växjö`), may be split wrongly. Keep the original address in its own field, and treat the parts as a help rather than as checked data.

#### Postal addresses in standard form

With **Standardize the results** set to **Yes** (the default), the same address written in different ways gets the same parts, which helps [duplicate detection](stewardship.md#finding-duplicates) find it. With **No: As written**, the parts stay as written, and only a missing country is filled in from the **Country** input or the default country.

The country comes first, as everything else depends on it. Grein takes the first of these that settles it, and **How the country was found** says which (`address`, `field`, `postcode`, `city` or `default`):

1. A country named in the address, even with a typo (`Swedne`, `Gremany`), if the name has at least six letters and can only mean one country.
2. The record's country, from the **Country** input.
3. A country prefix on the postal code (`SE-123 45`, `D-10115`).
4. The city, looked up in the city list. A city in the default country wins (`Hamilton` stays in New Zealand for a New Zealand workspace); otherwise one city of that name must be at least ten times larger than any other country's (`Paris` is in France, not Texas). The postal code must fit the country, so `London SW1A 2AA` is in the United Kingdom, not Canada.
5. The **Default country, when no better match is available**, if the postal code could be from it.

If none applies, the country is left empty. The default country only helps when it could be right: a postal code that fits its format is read as one of its codes, even when the address is in a neighbouring country with the same format, so a Finnish address without a country can't be told from a Swedish one.

The other parts are then put in the country's form:

| Part | What changes | Examples |
| --- | --- | --- |
| Country | The two-letter code. | `Sweden` → `SE` |
| Postal code | Written in the country's format; a prefix the country doesn't use is removed. **Postal code is valid** says whether the code has the country's form (not whether it exists). A code that doesn't fit is left as written. | `12345` → `123 45` (Sweden), `1050` → `LV-1050` (Latvia), `sw1a2aa` → `SW1A 2AA` |
| Names | Names typed in lower case, streets and cities typed in capitals, and every name and unit in an address written all in capitals get capitals where they belong. Other names, units and floors are left as written. Short state codes go to capitals. | `rue de l'industrie` → `Rue de l'Industrie`, `HORNSGATAN 52` → `Hornsgatan 52`, `ny` → `NY`, `C/O` → `c/o` |
| Street type | Written the way the country's post prefers: in full in the United Kingdom, Ireland, New Zealand, South Africa, Germany, Austria, Switzerland, France, Belgium, Luxembourg, the Netherlands, Sweden, Norway, Finland, Italy, Spain and Portugal; abbreviated in the United States, Canada, Australia and Poland. Other countries' street types are left as written. Only the word in the street type's place changes, so the `St` in `St Kilda Road` stays. | `Downing St` → `Downing Street` (UK), `Hauptstr.` → `Hauptstraße` (Germany), `Kungsg.` → `Kungsgatan` (Sweden), `Main Street North` → `Main St N` (US), `ulica Legnicka` → `ul. Legnicka` (Poland) |
| House number | A word for "number" in front of it is removed. | `nr 29` → `29`, `No. 25` → `25` |
| PO box | The word the country's post uses, in the language that was written where a country has several. In Germany the number is grouped in pairs from the right. | `P.O. Box 5565` → `Box 5565` (Sweden), `PO Box 12` → `Postfach 12` (Switzerland), `Postfach 34141` → `Postfach 3 41 41` (Germany) |
| Unit and floor (US) | The US Postal Service's abbreviation. | `Suite 100` → `Ste 100`, `Floor 3` → `Fl 3` |
| State (US, Canada, Australia) | The postal code of the state or province. | `North Carolina` → `NC`, `Québec` → `QC` |

The city is found in the city list however it's written, in any language and whatever the capitals and accents: `Gothenburg`, `Goteborg` and `GÖTEBORG` are all Göteborg. **Language of city names** decides which name is stored:

| Choice | Stored name |
| --- | --- |
| **The local name of the city** (the default) | The name the city uses itself, in Latin letters: `Göteborg`, `Turku`, `München`. Use this one for post. |
| A language | The city's name in that language: in French `Londres` and `Bruxelles`, in Swedish `Åbo` for Turku. A city without a name in that language gets its local name. |
| **As written** | The name as written. The city is still looked up, so it can still settle the country. |

**Language of city names in the default country** can choose differently for the default country. A company in Belgium can store French names for Belgian cities and English names for all others: set **Language of city names** to English, the default country to Belgium, and **Language of city names in the default country** to French. **City, local name** always gives the local name, so you can store both. A city that isn't in the list (small places may be missing) is left as written, and **City found in the city list** says so. The city list depends on your Grein server; without one, cities are left as written.

#### Street and house number in one field

Map **Street and house number, in the country's order** if you keep both in a single field. The order is the one used in the address's country, even if the address was typed the other way round: `123 Main St` in the United States, `Hauptstraße 123` in Germany, `Calle Mayor, 3` in Spain. If the country isn't known, or Grein doesn't know its order, the two stay in the order they were typed. So does a house number that isn't recognised as one, which can happen in an address such as `Main Street 123, Springfield`. Units, floors and PO boxes aren't included; they have outputs of their own.

#### The full address

**Full address, on one line** and **Full address, on several lines** put the parts back together the way the address's country lays out addresses: street before house number in Sweden and Germany (`Storgatan 1`, `123 45 Stockholm`), house number first in France, the United Kingdom and the United States (`350 Fifth Ave`, `New York, NY 10118`), with a comma in Spain (`Calle Mayor, 3`), and with the province after the city in Italy (`00192 Roma RM`). In other countries, and when the country isn't known, the street and house number stay in the order they were typed, followed by the postal code and city.

A care-of line comes first, and attention lines are left out. A unit or floor that had a line of its own keeps it (`Industrivej 177, 2. tv.`); otherwise it follows the house number (`Storgatan 1 lgh 1102`). The last line is the country's name, except for the default country, which is left off as on domestic mail. The one-line version separates lines with commas. Built from standardised parts, the full address is a clean version of a typed one: map it to a field of its own to keep it next to the original.

### Country, currency and legal form details

These enrichments look a value up in Grein's reference data and add what Grein knows about it. A value Grein doesn't recognise writes nothing.

| Kind | The value can be written as | Outputs |
| --- | --- | --- |
| **Country details** | A two-letter code (`SE`), another standard code (`SWE`, `752`) or the name in English or many other languages (`Sweden`, `Sverige`, `Schweden`) | Code, name, alpha-3 and numeric codes, region, EU membership, currency |
| **Currency details** | Its code (`SEK`) or a common symbol | Code, name, numeric code, symbol, decimal places |
| **Legal form details** | Its ISO 20275 code (`XJHM`), its name (`Aktiebolag`) or an abbreviation (`AB`, `GmbH`, `Oy`) | Code, name, country, state or province, language of the name, name in Latin script, whether it's still in use |

The form lists every output available. Pointed at a plain text field, the **Code** output turns country or currency names written in different ways into one standard code.

Many legal form names are used in several countries: `GmbH` is a German, Austrian and Liechtenstein form. Choose the field with the record's country for the **Country** input, and only that country's forms are considered: `GmbH` with `DE` is the German one. A code always matches, whatever the country. If a value still fits more than one form, those no longer in use are left out; if that doesn't settle it (`Ltd` in the United Kingdom, or `LLC` in the United States, where forms differ by state), nothing is written. Without a country, a name or abbreviation only matches if a single legal form in the world has it.

Grein's reference data is updated from time to time, and records already enriched keep the details they got. Use **Run for all existing records** to bring them up to date: see [Running an enrichment for existing records](#running-an-enrichment-for-existing-records).

Postal code formats and the city list come from [GeoNames](https://www.geonames.org) ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)), country names in other languages from the [Unicode CLDR](https://cldr.unicode.org), and legal forms from the [GLEIF](https://www.gleif.org/en/about-lei/code-lists/iso-20275-entity-legal-forms-code-list) Entity Legal Forms code list.

### Currency conversion

**Currency conversion** converts the amount in an amount field to another currency, for example to compare invoices in euros whatever currency they were sent in.

1. For **Amount**, choose the amount field to convert.
2. For **Convert to**, keep **A specific currency** and choose it with **Convert to currency** under **Settings**, or choose a currency field if it differs between records.
3. For **Date**, keep **Most recent exchange rate**, or choose a date or datetime field, such as the invoice date, to use the rate on that date.
4. Choose the **Exchange rates** (below).
5. Read the statement at the end of the form, under **Please confirm**, and tick the box. You can't save the enrichment without it.

An invoice of USD 1,000 dated 24 December 2026 is converted to EUR 935.02, with these outputs:

| Output | Example |
| --- | --- |
| **Converted amount** | EUR 935.02, rounded to the currency's number of decimals (none for Japanese yen, for example) |
| **Exchange rate** | 0.935016, the value of 1 USD in EUR |
| **Inverse exchange rate** | 1.0695, the value of 1 EUR in USD |
| **Rate date** | 2026-12-24 |
| **Rate source** | European Central Bank (Frankfurter) |

Map **Rate date** and **Rate source** too if you want to be able to explain an amount later. Number fields keep six decimals, so for a currency with a very small value, map the exchange rate that is above 1.

#### Exchange rates

| Choice | What it has |
| --- | --- |
| **Average of central banks** (the default) | The average of the rates that central banks around the world publish. It covers nearly all currencies. |
| **European Central Bank** | The ECB's [euro reference rates](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html), for about 30 currencies, on its working days. |

Both are collected by [Frankfurter](https://frankfurter.dev), and Grein fetches them every night. They are daily rates from 1 January 2000 on. A date without a rate, such as a weekend or a holiday, gets the last one before it, at most 14 days older. A date in the future gets the most recent rate.

Be careful with old dates for the few currencies that have had zeros removed, such as Venezuela's and Zimbabwe's: their historical rates can be far off around those dates.

Your amounts aren't sent anywhere: Grein converts them itself.

#### When an amount is converted

An amount is converted once, when a save or an import changes the amount, the currency or the date. It happens in the background, usually within a minute. The converted amount then stays the same, even though exchange rates change every day. To convert again at newer rates, use **Run for all existing records**, or [run it on a schedule](#running-an-enrichment-on-a-schedule).

Nothing is written when:

- a field you chose for **Convert to** or **Date** is empty in the record
- there is no rate for one of the currencies on that date.

An amount converted earlier then stays. The **Rate date** helps you spot those.

Today's rates are fetched the following night, so an invoice dated today is normally converted at the previous day's rate.

#### Converting a field in place

The result can go into the same field that the amount comes from. Choose **Create a new source** for it in the first step: Grein puts it right below Manual entry, so the merged record shows the converted amount, and the original stays in the source it came from. A value you type in by hand still wins, and isn't converted. If more than one source has the amount, choose the one to convert under **Run on changes in**.

> [!WARNING]
> Converted amounts are indicative. The rates come from third parties and can be delayed, missing or wrong, so check the amounts before you rely on them for accounting, pricing, payments or other decisions.

### AI extraction

**AI extraction** sends the text in its input fields to your workspace's AI model with your **Instructions**, and fills the fields you tick under **Fields to fill**. It never runs during a save: records are queued and sent to the model in the background, up to 10 at a time, and only when a save changed the text. See [AI extraction](ai-extraction.md) for setting it up and what it sends.

### If–then rules

An **If–then rules** enrichment holds an ordered list of rules. Each rule has conditions (**If**) and the fields it sets, each to a fixed value (**Then set**):

| If | Then set |
| --- | --- |
| **Org number** starts with `556` and **Country** = `SE` | **Legal form** to `AB` |
| **Org number** starts with `969` and **Country** = `SE` | **Legal form** to `HB` |
| **Country** = `SE` | **Legal form** to `Other`, **Notes** to `Swedish company` |

- Conditions work like the grid's [advanced filters](viewing-and-editing.md#advanced-filters): a field, an operator (`=`, `≠`, `>`, `<`, `≥`, `≤`, **contains**, **starts with**, **is empty**, **is not empty**) and a value. A rule applies when all its conditions hold; for "either … or", add a rule for each. Text is compared regardless of capitals, and **contains** and **starts with** match the text as typed (`%` and `_` are ordinary characters). Numbers, dates (`YYYY-MM-DD`), times (`HH:MM`) and true/false fields are compared as such. For a country, currency or other lookup field, `=` and `≠` also take a name or another code: `Sweden` is saved as `SE`.
- Order matters: for each field, the first rule from the top that applies sets it. Above, a Swedish org number starting with `556` gets `AB`, not `Other`, and still gets **Notes** from the third rule, as the first two don't set it. Put the most specific rules first, and move rules with their up and down buttons.
- A rule without conditions applies to every record. At the end of the list it works as an "otherwise": it sets the fields no rule above has set.
- Values to set are checked when you save the enrichment, against the field's type and [validation rules](validation-and-lookups.md#validation-rules), so a rule can't set a value the field would refuse. Rules can't set amount or quantity fields.
- Rules only set values. If a record changes so that no rule applies any more, the value set earlier stays until a rule sets another.

The fields the conditions use are the enrichment's input fields, and the fields the rules set are the ones it fills: there is nothing else to choose. Like every enrichment it reads each condition field from the source that was saved, or else from the record's other sources (see [Where inputs are read from](#where-inputs-are-read-from)), so one rule can use the org number from your CRM and the country from your ERP system. To let real data win over a rule's value in the merge, give the rules' source a lower [priority](sources.md#source-priority).

![The Rules section of an If–then rules enrichment with three rules, each with its conditions and the fields it sets.](../images/enrichments-rules.png)

### Inherit from parent

A subsidiary often lacks something its parent company has, such as a mailing address. **Inherit from parent** fills such fields from the records above in the [hierarchy](hierarchies.md). Choose an entity type with a hierarchy, tick the fields under **Fields to fill**, and choose **When to inherit**:

| When to inherit | What a record gets |
| --- | --- |
| **Only when all the fields are empty** (the default) | If it has no value in any of the fields: all of them from the nearest record above that has a value in at least one. |
| **Fill the fields that are empty** | Each empty field on its own, from the nearest record above that has a value in it. |
| **Always, also over existing values** | Each field from the topmost record above that has a value in it. |

Say Fjällhamn Group has the street *Kungsgatan 1* and the city *Stockholm*. Its subsidiary Fjällhamn Bygg only has a city, *Malmö*, and Bygg's own subsidiary, Fjällhamn Solna, has neither:

| When to inherit | Bygg shows | Solna shows |
| --- | --- | --- |
| Only when all the fields are empty | Malmö | Malmö |
| Fill the fields that are empty | Kungsgatan 1, Malmö | Kungsgatan 1, Malmö |
| Always | Kungsgatan 1, Stockholm | Kungsgatan 1, Stockholm |

The second row is an address that doesn't exist. For fields that belong together, keep the default. Filling fields one by one suits fields that have nothing to do with each other, such as an account manager and a segment.

![The settings of an Inherit from parent enrichment, and a try on five companies: four get the address of the company above, one has its own.](../images/enrichments-inherit.png)

It differs from the other kinds in a few ways:

- **It runs after each merge**, not when a record is saved, so there is no **Run on changes in**. It reads the golden records and runs for the merged records and everything below them. A new address on the parent, or a new parent, reaches the records below shortly after. If the entity type isn't [merged automatically](merging.md#automatically), records inherit once you've merged them, and the values show after the next merge.
- **Only a record's own values are passed on**, never one that it inherited.
- **Inherited values don't count when Grein looks for [duplicates](stewardship.md#finding-duplicates)**, or a parent and its subsidiaries would all look alike.
- The hierarchy field itself and unique fields can't be inherited, and a field can be in only one such enrichment.

#### Which value shows

Inherited values are stored in the enrichment's source, and [source priority](sources.md#source-priority) decides whether they or the record's own values show. Create a new source for them, and Grein gives it the right place: last, so that a record's own value wins, or directly after Manual entry with **Always**, so that the inherited one does. If an existing source is in the wrong place, the form says so.

#### Inherited values are never removed

The enrichment adds and replaces values, but never removes one. When a parent loses its address, or a company leaves the group, the companies that inherited the address keep it. It can also be mixed with a record's own: if Solna has inherited *Kungsgatan 1, Stockholm* and later gets the city *Malmö* from the CRM, it shows *Kungsgatan 1, Malmö*.

- To correct one record, [enter the right value](viewing-and-editing.md#inline-editing) in the grid.
- To remove all inherited values, delete the enrichment and then [its source](sources.md#removing-a-source).

The exception is [removing personal data](personal-data.md): what you remove from a record is also removed from the records that inherited it.

### Custom API

A **Custom API** enrichment calls a web service of your own, any URL that answers with JSON. Set the request up in its **Request** section:

| Setting | What to enter |
| --- | --- |
| **Method** | GET or POST. |
| **URL template** | The URL, with `{value}` where the input goes, for example `https://api.example.com/regions?postcode={value}`. The value is URL-encoded. |
| **Timeout (ms)** | How long to wait for an answer: 100 to 30,000 ms, default 5,000. |
| **Request headers** | Optional headers, such as `Authorization: Bearer …`; **Add header** for each. |
| **Request body template** | For POST: a JSON body with `{value}`. The value is inserted as a quoted JSON string, so write `{"phone": {value}}`, not `{"phone": "{value}"}`. |

Only the first `{value}` in the URL and in the body is replaced. With several fields as the **Value** input, their values are joined in order with commas, leaving out empty ones: **Address line 1**, **Address line 2** and **City** send `Storgatan 1, lgh 1102, Stockholm`.

Under **Target fields**, map values from the answer to fields with **Add mapping**. A **JSON path** is a dot-notation path into the answer: with the answer `{"region": {"name": "West"}}`, the path `region.name` gives `West`. Numeric segments pick array elements (`results.0.name`), and a path that ends at a list of plain values gives them joined with `, `. A path that ends at an object, or at a list of objects, gives it as JSON text, or as it is in a [JSON field](entities-and-fields.md#field-types).

#### Services that return several results

A search often finds more than one thing: look a company up by name, and the register answers with every company called something similar. A number in the path, such as `0.orgnr`, always takes the first one, right or wrong. Write `*` instead, and Grein finds the record's own result, or asks someone.

Put the `*` where the number of the result would be:

| The service answers with | Paths |
| --- | --- |
| A list: `[{ "orgnr": "556000-1112", "addresses": [{ "city": "Malmö" }] }, …]` | `*.orgnr`, `*.addresses.0.city` |
| An object with a list in it: `{ "hits": [{ "orgnr": "556000-1112" }, …] }` | `hits.*.orgnr` |

A path can have one `*`, and it must be in the same place in every path that has one, so that all fields get their values from the same result. Use numbers for lists inside a result. A path without a `*` gives the same value whichever result is used.

**Send test** tells you if the service found several results while your paths take a fixed one, and **Choose between them** changes the paths for you. **Try on 5 records** shows how many results each record gets, and whether someone would have to choose.

With a `*` in a path, the form has a **Several results** section:

| Setting | What to choose |
| --- | --- |
| **Also show when choosing** | Paths to details that help a person tell the results apart but aren't stored in a field, such as `*.name` or `*.status`. If you search by name, include the name: Grein also uses it to find an exact match. |
| **Recognise a result by** | The path to something that never changes, such as a registration number. The record then keeps following the chosen company when it moves or changes its name. With **All its values**, someone has to choose again as soon as any detail changes. |
| **Until someone has chosen** | **Leave the fields empty** (the default), or **Use the first result**, if the service puts the best match first and a likely value is better than none. |

![The Several results section: the name and status are shown when choosing, and a result is recognised by its org number.](../images/enrichments-several-results.png)

Grein uses a result without asking when:

- it's the only one, unless someone chose another one, or none, for the same search
- someone chose it for the record before, and the record is still looked up in the same way
- it's the only one with the identifier the record already has from another source (the field that **Recognise a result by** fills)
- it's the only one with exactly the text searched for, apart from case, spaces and punctuation, unless the record already has another identifier.

Otherwise it asks, under **Fix data issues**: see [Choosing between results](stewardship.md#choosing-between-results). Values the enrichment wrote earlier stay while the question is open if they match one of the results. Otherwise, with **Leave the fields empty**, the question counts as an answer without values: see [Values an answer doesn't have](#values-an-answer-doesnt-have).

> [!TIP]
> To let Grein follow a result for an enrichment that already uses `0`, change the `0` to `*`, save, and click **Run for all existing records**.

### Extract JSON

**Extract JSON** reads the JSON in one text or JSON field and lets you copy values from it into other fields, as if a web service had answered with it. Under **Target fields**, add a mapping for each value, with a path written as for a [custom API](#custom-api): with `{"address": {"city": "Malmö"}, "lines": [{"sku": "A-1"}]}`, `address.city` gives `Malmö` and `lines.0.sku` gives `A-1`. **New field** creates a text field named after the path. **Send test** shows the whole parsed JSON, so you can see which paths there are.

A value that isn't valid JSON, or isn't an object or array, is an answer without values: nothing is written or retried, and [earlier values](#values-an-answer-doesnt-have) stay unless you chose to remove them.

## Creating an enrichment

Click **Enrichments** in the sidebar, then **New enrichment**. The first step says what the enrichment does:

1. Enter a **Display name**. The **Machine name** is made from it.
2. Choose the [kind of enrichment](#kinds-of-enrichment).
3. Choose the entity type whose records it reads and fills.
4. Choose the [target source](#target-source) for the results.
5. Click **Next**.

Everything but the display name is fixed once the enrichment is created. The second step has the fields and settings:

1. Under [Input](#input), choose the fields it reads.
2. Fill in what the kind needs: its **Settings** (Phone number, Postal address, Currency conversion, AI extraction, Inherit from parent), its **Rules** (If–then rules) or its **Request** (Custom API).
3. Check the result under [Try it out](#try-it-out).
4. Under [Target fields](#target-fields), choose the fields to fill.
5. Click **Create enrichment**. With **Also run for the records that already exist** ticked (the default), it also runs for every existing record of the entity type with a value in its main input (for **Postal address**, in any of its inputs).

**Back** takes you to the first step. What you entered in the second is kept, unless you choose another kind or entity type.

Without **Also run for the records that already exist**, a new enrichment only runs for records saved or imported from now on, until you [run it for the existing records](#running-an-enrichment-for-existing-records).

### Target source

The target source is where the enrichment's results are stored: **Use an existing source** (any source except **Manual** and **Merged**) or **Create a new source** with a **Source display name** and **Source slug**. A source of its own for each enrichment, or for a group of related ones, makes it easy to see and rank where values came from.

### Input

Each of the kind's inputs takes a field of the entity type; the main input is required. An input that takes several fields has a button to add one, such as **Add address line**. Each field can fill only one input.

**Run on changes in** (optional) limits the enrichment to changes in one source, for example to addresses from the CRM. With **Any source**, the default, a change in any source except the enrichment's own triggers it. A source can't be deleted while an active enrichment runs on changes in it.

### Try it out

Try the enrichment as set up in the form, before you save it. Nothing is saved or written.

- **Send test** runs it for values you type, one box per input (for an input with several fields, type the values separated by commas). For a custom API it shows the service's raw JSON answer, which helps you write the URL template, headers and mappings; for a built-in kind, its outputs.
- **Try on 5 records** runs it for up to five records picked at random from those a run for existing records would cover, and shows each record's inputs and the value each mapped field would get. Choose the inputs and mappings first. It's the only test for If–then rules, which read several fields, and for Inherit from parent, where it shows which record each value would come from.

Only fields your [access level](sensitivity.md) lets you see can be used. A test times out after at most 15 seconds. For AI extraction, the tokens used are shown too.

![Try it out for a postal address enrichment: five records' addresses next to the parts the enrichment found.](../images/enrichments-try-it-out.png)

### Target fields

For a built-in kind, choose one of its outputs for each field you want filled. **New field** creates the field when you save, named after the main input's first field and the output (for example `phone_e164`), with the output's field type and the highest [sensitivity](sensitivity.md) of the input fields. **Map every output to a new field** adds a row for every output not yet mapped; remove the ones you don't need before saving. A custom API and Extract JSON map paths instead (see [Custom API](#custom-api)), AI extraction and Inherit from parent have **Fields to fill**, and If–then rules fill the fields their rules set.

![The Target fields section of a phone number enrichment: the mappings from its outputs to fields.](../images/enrichments-built-in-mappings.png)

### Values an answer doesn't have

A record's input can change so that the enrichment no longer finds a value for every field: a company is renamed, and the one your web service now finds has no PO box. **When an answer has no value for a field**, under **Target fields**, decides what happens to the value the enrichment wrote earlier:

| Choice | What happens | Default for |
| --- | --- | --- |
| **Remove the earlier value** | Every answer counts as complete. A field that it has no value for is emptied in the target source, and the merged record gets its value from another source, if one has it. | New custom APIs |
| **Keep the earlier value** | Values are only added and replaced. A record can then show a mix of old and new results, such as the new company's street with the old one's PO box. | Built-in kinds, and enrichments created before this setting existed |

With **Remove the earlier value**:

- An answer without any values, such as for a phone number that isn't valid, empties all the enrichment's fields. For a custom API, so does the answer *not found* (HTTP 404). Check the URL with **Send test** first: a mistyped one can answer 404 for every record.
- When the main input is emptied in every source, so are the enrichment's fields. For **Postal address**, that takes all of its inputs; while one of them has a value, it runs on that.
- A value that can't be stored because it breaks a validation rule counts as missing.
- When the service fails (a timeout, another HTTP error, or an answer that isn't JSON), nothing is removed. A service that reports its errors as an ordinary JSON answer (HTTP 200) can't be told from one that found nothing.
- Enrichments that use a removed value run again. If their main input is now empty, those that also remove earlier values empty their fields too.
- A field that another active enrichment fills in the same target source is left alone.
- Only the target source changes, and what was removed is in the record's [history](viewing-and-editing.md#record-history). If you import data to the same source and fields, that can be removed too, so give the enrichment a source of its own.

Changing the setting doesn't touch any records by itself. Use **Run for all existing records** to remove values left from earlier answers. It covers the records that have a value in the main input (for **Postal address**, in any of its inputs).

Currency conversion, If–then rules and Inherit from parent don't have the setting: they always keep earlier values.

## How enrichments work

An enrichment runs when a record is saved or imported with a new or changed value in one of its input fields ([Inherit from parent](#inherit-from-parent) runs after each merge instead):

| What changed the record | When the enrichment runs |
| --- | --- |
| A save in the web UI or through the [REST API](api.md) | Right after the save, before the answer is returned, so a slow web service can hold up the save by up to its timeout. AI extraction and currency conversion are queued instead. |
| An [import](importing-data.md), or a file upload through the REST API | In the background shortly after the import, for records whose input values the import added or changed. Re-importing the same values runs nothing. |
| An input field emptied, or the record's values deleted from a source | In the background, on the value that another source has. If no source has a value for the main input any more, the service isn't asked, and the enrichment's earlier values [stay or are removed](#values-an-answer-doesnt-have), as you chose. |
| Another enrichment's results | In the background: see [Chaining enrichments](#chaining-enrichments). |

It doesn't run for its own results, nor for anything saved or imported into its target source. Merged values never trigger it either, since merging only combines what the sources already hold. With **Run on changes in** set, changes in other sources are ignored.

The results then go through the target fields' [transformations](validation-and-lookups.md#transformations) and [validation rules](validation-and-lookups.md#validation-rules). A value that fails is skipped and the others are saved. A field that gets no value [keeps or loses its earlier one](#values-an-answer-doesnt-have), as you chose. Only values that differ from those already stored are written, so an enrichment that gives the same answer again doesn't make the record look changed (to the [OData feed](odata.md) or the REST API's `since` parameter, for example). The results feed into the [merge](merging.md) like any other source's values.

### Where inputs are read from

A record can have values in several sources, so an enrichment reads each input from the source that was saved or imported. When that source has no value for an input, it uses the record's highest-[priority](sources.md#source-priority) source that has one. For example, if the phone number comes from your CRM and the country from an address enrichment, the phone number is read as a number of that country, and saving a new country alone runs the phone enrichment again with the CRM's number.

- An input with several fields is read from one source, never pieced together from several.
- The enrichment never reads its own results: in its target source, the fields it fills are skipped, while other values there (another enrichment's results, when two share a source) are read.
- Merged values are never read, as they can include the enrichment's own earlier results.
- With **Run on changes in**, the main input is read from that source only. A **Postal address** without an address line there needs a postal code, city or country in that source.

### When an enrichment fails

A failed enrichment never undoes the save. If the service couldn't be reached, timed out, or answered that it was busy or had an error (HTTP 429 or 5xx), Grein tries again in the background after about 1, 2, 4 and 8 minutes, and gives up after five attempts. Other errors, such as a 404 or an answer that isn't JSON, aren't retried. (With [**Remove the earlier value**](#values-an-answer-doesnt-have), a 404 isn't an error but means that nothing was found.) A retry uses the record's values at that moment, and is dropped if the record or all its values have been deleted in the meantime. [Scheduled runs](#when-a-scheduled-run-fails) wait longer for a service that is down.

## Chaining enrichments

When one enrichment fills a field that another uses as an input, the second one runs on the first one's results. For example, an address enrichment fills **Postal code**, and a custom API enrichment looks up the sales region for that postal code.

- The second enrichment runs in the background shortly after the first has saved its results, even when the first ran during a save.
- It reads its inputs from the first one's target source, as from any other source that was saved, and the rest from the record's other sources.
- It runs only when the first one's results changed. If the first returns the same values, the chain stops.
- It works when both write to the same target source too. If an address enrichment and a phone enrichment share one, filling **Country** from the address makes the phone enrichment read the phone numbers in that country again.
- An enrichment set to run on changes in one source is only triggered by enrichments that write to that source.

The values from an [Inherit from parent](#inherit-from-parent) enrichment trigger other enrichments in the same way, but nothing triggers it except a merge.

An enrichment can't be saved if its results would lead back to itself, for example when the sales region enrichment fills a field the address enrichment reads. Grein checks this when you create or save an enrichment, and names the enrichments and fields that make up the loop. Inactive enrichments are left out of the check; activating one checks it.

![A changed CRM address runs the Postal address enrichment, whose new postal code triggers the Sales region enrichment; a loop back to Postal address would be refused on save.](../images/enrichments-chaining.svg)

## Paused records

Some loops can't be seen when an enrichment is saved: an outside system, or the web service an enrichment calls, may write a change back into a source that triggers it again, and an AI model may give a slightly different answer each time. So Grein also watches enrichments as they run, and pauses an enrichment for a record instead of running it when:

- it has changed the record 10 times within the last 60 minutes, or
- it was triggered by a chain of 10 or more enrichments, each running on the one before's results. No chain set up on purpose is that long.

A paused record isn't enriched again by that enrichment until an admin resumes it, even when it's saved or imported. The Enrichments page shows the number of **paused** records, and the enrichment's edit page says why they were paused. Fix the cause first, for example by changing the enrichment's input fields or **Run on changes in**, or the outside system that writes back. Then click **Resume paused records**: they're enriched in the background, and the count starts over for all records of that enrichment. If the cause is still there, they're paused again.

## Managing enrichments

The Enrichments page lists each enrichment with its entity type, input fields (the first, and how many more), the source it runs on changes in, its target source, its number of mappings, its queue, its [schedule](#running-an-enrichment-on-a-schedule) and whether it's active. Custom API enrichments are marked **API**, and AI extractions **AI**.

**Queued** counts the records waiting to be enriched in the background: after an import, a scheduled run or one for existing records, another enrichment's results, an AI extraction, a currency conversion, or a save when the enrichment failed for a temporary reason. Records that failed for a temporary reason show as **retrying**, and those waiting for an admin as [**paused**](#paused-records). The counts refresh every 5 seconds while records are waiting to run.

- **Edit** opens the enrichment, where you can change its fields and settings, and turn it on or off with **Enable this enrichment**. Inactive enrichments don't run. **Rename** changes the display name. The kind, entity type, target source and machine name are shown at the top and can't be changed: create a new enrichment instead.
- **Delete** removes the enrichment for good.

While an enrichment is active, its input fields and the fields it fills can't be removed, and its target source can't be deleted. Deactivate or delete it first.

> [!NOTE]
> Deleting an enrichment keeps its source and the values it wrote. They stay on the records under that source, and keep taking part in the merge, until you delete them or the source.

## Running an enrichment for existing records

Enrichments run when records change. To run one for records saved before it existed, or again after you changed its mappings or settings, open it and use one of the buttons under **Run for existing records** (shown for active enrichments). Each shows how many records it covers, and the run uses the saved enrichment, so save your changes first.

| Button | Runs for |
| --- | --- |
| **Run for records not yet enriched** | Records with no value from this enrichment in any of its mapped fields. Those that someone has chosen a result for, or still has to, are left out. Use it after creating an enrichment without **Also run for the records that already exist**. |
| **Run for all existing records** | Every record again, for example after adding a mapping, changing a setting, or to pick up updated reference data. Only values that come out differently are written. |

Both run only for records of the entity type with a value in the main input (for **Postal address**, in any of its inputs), taken from the record's highest-priority source that has one (with **Run on changes in**, from that source only, so records without a value there are skipped). The other inputs are read from the same source where it has them, otherwise as described in [Where inputs are read from](#where-inputs-are-read-from).

An [Inherit from parent](#inherit-from-parent) enrichment only has **Run for all existing records**, which covers every record with a parent.

Records are enriched in the background, a batch at a time, so a large run can take a while; the Enrichments page shows how many are queued. Records that are saved or imported meanwhile go first. A record already waiting for the enrichment isn't queued twice. A custom API is called once per record, and AI extraction sends up to 10 records per call, so check your service's rate limits and costs before running over many records.

## Running an enrichment on a schedule

An answer can change even though the record doesn't: a supplier moves, and your company register has the new address. A **Custom API** or **Currency conversion** enrichment can run for all records regularly, to pick up such changes. Under **Schedule** on the enrichment's page:

1. Under **Run for all records**, choose how often: every week, 2 weeks, 4 weeks, month, 3 months, 6 months or year.
2. Under **Starting on**, enter the date to count from. It sets the weekday or the day of the month: start on the 1st of a month to run at the beginning of each month, or on 31 December to run at the end of each year. In a month without that day, the enrichment runs on the month's last day.
3. Save. The page then shows the date of the **Next run**.

A run starts some time after midnight (UTC) on its date, when Grein has the capacity. You can't choose the time, and a large run can take hours. If a date is missed, for example during maintenance, the run starts afterwards, once. An enrichment that isn't enabled skips its dates.

A run covers the same records as [**Run for all existing records**](#running-an-enrichment-for-existing-records), and only values that come out differently are written. A custom API is called once per record in every run: the page shows how many requests that is, so check your service's rate limits and costs.

An answer without any values never removes anything in a scheduled run, even with [**Remove the earlier value**](#values-an-answer-doesnt-have). An answer with some values does remove the others.

### When a scheduled run fails

- **The service is down or busy**: after a few failures in a row, the run waits and tries again every hour. It's stopped if the service still fails after a day.
- **The service refuses the requests**, for example because an API key has expired: the run is stopped after a few records.
- **Single records get no answer**, for example because the service doesn't find them: the run goes on with the others.

Records without a result keep the values they had. The Enrichments page shows how many there were in the last run, and whether it was stopped; the enrichment's page shows why. When a run is stopped, the workspace's admins also get an email. Once you've fixed the cause, use **Run for all existing records**, or wait for the next date.

---

[← Back to overview](../README.md)
