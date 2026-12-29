# Loading and updating records

Needs an Editor key (an Admin key to create the source).

## 1. Agree where the data goes

- **Entity type:** which one the rows belong to. If none fits, the data model needs changing first ([modelling.md](modelling.md)).
- **Source:** the system the data comes from, such as `erp`. Every value you write is stored under that source, and merged with the other sources' values by survivorship. Check `GET /api/v1/sources`. If there's no fitting source, ask the user whether to create one (`POST /api/v1/sources`, Admin key). Never write to a source that belongs to another system without asking.
- **Unique key:** `context.md` lists the entity type's unique fields. Upserts match on them, and refuse rows without them. If the source has its own key (`source_keys` in `GET /api/v1/entities/{entityType}`), its rows are matched on that instead. Rows that lack a key value are refused: if it's a few, leave them out and list them for the user. If the source as a whole doesn't have the key, see [below](#a-source-without-the-shared-key). Don't get such rows in with `POST`: it matches nothing, so the next load creates them all again.

## 2. Map the columns

Map each column of the file to a field slug, and show the user the mapping as a table: column, field, datatype, and an example value before and after.

- Columns without a field: leave them out, or propose new fields ([modelling.md](modelling.md)).
- Values: write them in the field's format ([api.md](api.md#writing-records-e)). Convert dates to `YYYY-MM-DD`, datetimes to `YYYY-MM-DDTHH:MM:SS` without a time zone, numbers to JSON numbers, amounts to `{ "amount", "currency" }`. Leave lookup values (country names, currency codes) as they are: Grein translates them, and a dry run shows the result.
- Reference fields: write the referenced record's value in the field's lookup field (such as the supplier's organisation number), not its `id`. The record must already exist, so load the referenced entity type first. When a field refers to its own entity type (a parent), load the parents before the children, or use the file upload, where they can be in the same file in any order. In a dry run of an array upsert, a child whose parent is new in the same request shows as an error, as nothing is stored. A row that would put a record below itself is refused (`that would make a loop`): ask the user which parent is right.
- Empty cells: leave the field out of the row. `null` clears a value that is already stored.

## 3. Dry run a sample

Send the first 20–50 rows as an array upsert with `?dryRun=true`:

```bash
python3 scripts/grein.py PUT "/api/v1/company?dryRun=true" --data @sample.json
```

Check every result:

- `action` `create` or `update`: does it match what the user expects? Many unexpected `create`s mean the key values don't match the stored records (formatting, leading zeros, spaces).
- `values`: how the values would be stored, after transformations and lookups.
- `warnings`: values that would be stored but flagged as breaking a rule.
- Rows with `errors`: fix the mapping, or show the user which rows are wrong.

Show the user a summary (creates, updates, warnings, errors) before writing anything.

## 4. Write

- **Up to a few thousand rows:** array upserts of about 500 rows each, without `dryRun`:

  ```bash
  python3 scripts/grein.py PUT /api/v1/company --data @batch-001.json
  ```

  A `207` answer means some rows failed. Collect them, with their errors, and report them at the end. Don't stop the load for them.

- **Larger files:** upload the file in one request. It is much faster, but has no dry run, so dry-run a sample through the upsert first:

  ```bash
  python3 scripts/grein.py UPLOAD /api/v1/company/upload companies.csv --source erp
  ```

  Columns are matched to field slugs (case doesn't matter); other columns are ignored. The answer counts created, updated, skipped and blocked rows, and lists the errors by row. Blocked rows are records that an admin deleted and blocked from coming back: they are left out on purpose.

On `429` or `503`, the script waits and retries; a write that got one of those wasn't saved.

## A source without the shared key

Many systems have only their own id for a customer, not the organisation number that is the unique key. Give the source a key of its own, so that its rows can be upserted again and again. This needs an Admin key and the user's agreement:

1. Make sure there is a field for the system's id, such as `time_tracking_id`, with `is_unique` and `is_required` false. Add it if not.
2. Make it the key for this source only, and take the shared key out of this source's key. Both are needed. `source_keys` replaces the field's whole list: include the entries it already has.

   ```bash
   python3 scripts/grein.py PATCH "/api/v1/entities/company/fields/time_tracking_id?dryRun=true" --data '{"source_keys":[{"source":"time_tracking","is_required":true,"is_unique":true}]}'
   python3 scripts/grein.py PATCH "/api/v1/entities/company/fields/org_number?dryRun=true" --data '{"source_keys":[{"source":"time_tracking","is_required":false,"is_unique":false}]}'
   ```

   Show the user the result, then send both without `dryRun`.
3. Upsert to that source with the id in every row. `org_number` can be left out.

What to tell the user:

- New rows become *incomplete* records: stored, but not in the golden records until a person matches them, once, to the record they belong to (`review/pairs`, kind `incomplete`). Later loads find them by the id, before and after that.
- A record that exists only in this source stays incomplete until it gets the shared key.
- Rows that do have an `org_number` should include it, but aren't matched on it: a company that another source has too gets a second record. `match: "same"` with `combine: true` on `org_number` joins them ([modelling.md](modelling.md#duplicate-detection)); it combines records without a person, so ask first.

## 5. Check the result

- `GET /api/v1/{entityType}/count?source=<your source>`: as many records as rows?
- Merging runs shortly after the load. To check golden records at once, `POST /api/v1/{entityType}/merge` first, then read without `source`.
- `GET /api/v1/{entityType}/corrections?source=<your source>`: records left incomplete, or with values that break a rule.
- New possible duplicates appear in `GET /api/v1/{entityType}/review/pairs` as they are found (if duplicate detection is set up).

Report what was created, updated and skipped, which rows failed and why, and what is left to correct.

## Keeping another system in sync

For a recurring sync, write code rather than doing it by hand. The tutorial shows the pattern: <https://raw.githubusercontent.com/grein-mdm/docs/main/tutorials/keeping-another-system-in-sync.md>. Read changes with `?since=` (the highest `updatedAt` seen, minus a few minutes), remove what `GET /api/v1/{entityType}/deleted?since=` lists, and upsert in batches.
