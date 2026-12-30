# Stewardship: correcting values, duplicates, references and enrichment results

Reading needs any key; answering needs an Editor key. **Answers given through the API can't be undone.** Propose answers and let a person confirm them, unless they have explicitly asked you to answer on your own. Even then, dry-run each answer and stop at anything unclear.

A stewardship pass goes in this order: values to correct, then pairs (which settle which records exist), then references, then enrichment results.

## Values to correct

```bash
python3 scripts/grein.py GET /api/v1/supplier/corrections
```

`counts` says how many records need correcting, in all and per source; the page is of the source with the most (`source`), or the one you ask for with `?source=`. Each record has:

- `incomplete` and `missing`: the record lacks part of its unique key, so it isn't merged. Find the value (in another source, from the user, or from its other values), or leave it for a pair (below): an incomplete record often belongs to a record that already exists.
- `invalid` and `errors`: values that break a field's rule, with the message. They are stored but left out of the golden record.

Correct a value by writing it again in the **same source**, with `PUT /api/v1/{entityType}/{id}` and `?dryRun=true` first:

```json
{ "source": "erp", "email": "info@acme.com" }
```

Show the user each proposed correction (old value, new value, why) before writing. Don't invent values: if the right value can't be derived from the data, list the record for a person to fix. Values in the `manual` source can't be written through the API; leave those to a person in Grein.

## Pairs: possible duplicates and incomplete records

```bash
python3 scripts/grein.py GET "/api/v1/supplier/review/pairs?pageSize=20"
```

Each pair is two records that may be the same thing:

- `kind: "incomplete"`: `a` lacks part of its key, `b` is a complete record it may belong to. Answering *same* moves `a`'s values into `b`.
- `kind: "duplicate"`: two complete records. Answering *same* keeps one (`keep`, by default the older) and moves the other's values into it.

To judge a pair, read:

- `records`: each record's values, and the sources they come from.
- `score`: how alike Grein finds them (0–1). It is a hint, not an answer.
- `preview`: what the kept record would hold after combining, and `reasons`, why each field would get its value.
- `collisions`: fields where the same source gave the two records different values. Each lists both `values`, the merged value either choice gives (`outcomes`) and the default (`newer`).

Decide on the evidence: identifiers (organisation number, VAT number, email domain) outweigh similar names. Two branches of one company, or a parent and a subsidiary, are usually *different*. When in doubt, say so and leave the pair for a person.

Present your proposals to the user as a table: the pair, your answer, the deciding evidence and, for *same*, which record to keep and any collision choices. After they confirm, answer each pair, with a dry run of *same* first:

```bash
python3 scripts/grein.py POST "/api/v1/supplier/review/pairs?dryRun=true" --data '{"kind":"duplicate","a":41,"b":42,"answer":"same","keep":42,"choices":{"17:3":41}}'
python3 scripts/grein.py POST /api/v1/supplier/review/pairs --data '{"kind":"duplicate","a":41,"b":42,"answer":"same","keep":42,"choices":{"17:3":41}}'
python3 scripts/grein.py POST /api/v1/supplier/review/pairs --data '{"kind":"duplicate","a":43,"b":51,"answer":"different"}'
```

`choices` maps a collision's `key` to the id of the record whose value to keep. Combining changes the list, so fetch the pairs again after each batch of answers rather than working from an old page. A `404` means the pair was answered or changed meanwhile; skip it.

## References

For text fields that may name a record of another entity type (a company name on a contact):

```bash
python3 scripts/grein.py GET /api/v1/contact/review/references
```

Each question is a `text` in a `field`, said by `records` records, with up to five `candidates` of the `entityType` and their values. Propose `link` (with the candidate's id) when one candidate is clearly what the text means, and `not_linked` when none is; leave it to a person when two are plausible.

```bash
python3 scripts/grein.py POST /api/v1/contact/review/references --data '{"field":"company_name","text":"Fjallvind","answer":"link","referenceId":7}'
```

A link is written to every record whose field says the text.

## Enrichment results

An enrichment can look a record up in an outside service and find several results, such as companies with similar names. Those that Grein can't decide are listed here:

```bash
python3 scripts/grein.py GET /api/v1/prospect/review/results
```

Each question has the `recordId`, the `search` text, and up to 20 `results`: `values` (what would be written, by field) and `details` (not stored, such as a name or a status). `total` is how many the service found; if it is more than 20, the right one may not be listed.

Compare each result with the record's other values (`GET /api/v1/{entityType}/{id}`): a matching identifier, address or email domain decides; the order of the results is only a hint. Propose `use_result` with the result's number (`result`, from 0) when one is clearly the record. Propose `none` only when none of them is: it removes the values the enrichment wrote. Leave the rest to a person. After the user confirms, dry-run each answer, then send it:

```bash
python3 scripts/grein.py POST "/api/v1/prospect/review/results?dryRun=true" --data '{"recordId":1997,"enrichment":"company_register","version":1,"answer":"use_result","result":0}'
python3 scripts/grein.py POST /api/v1/prospect/review/results --data '{"recordId":1997,"enrichment":"company_register","version":1,"answer":"use_result","result":0}'
```

Send the `version` you read. A `409` means the question changed or was answered meanwhile: fetch the list again.

## Finding duplicates

If `GET /api/v1/entities/{entityType}` shows `duplicate_detection.status` `off`, Grein looks for no duplicates. Setting it up needs an Admin key: see [modelling.md](modelling.md#duplicate-detection).

## Report

End with what was answered (combined, kept apart, linked, results chosen, corrected) with record ids, and what was left for a person and why.
