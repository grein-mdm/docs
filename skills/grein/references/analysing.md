# Finding and analysing data

Any key can do this. Nothing here changes data.

## Answering a question

1. Read `GET /api/v1/context.md` to find the entity type and the fields the question is about. If a field the question needs isn't there, the key may not be allowed to see it: say so rather than answer without it.
2. Translate the question into filters and conditions. "Swedish suppliers with more than 50 employees and no VAT number" becomes:

   ```bash
   python3 scripts/grein.py GET "/api/v1/supplier/count?country=SE&employees.gt=50&vat_number.null"
   ```

3. Count first. Read the records only when the count is small enough to read (a few hundred), with `--all` to follow the pages:

   ```bash
   python3 scripts/grein.py GET "/api/v1/supplier?country=SE&employees.gt=50&vat_number.null&pageSize=200" --all
   ```

4. Answer with the numbers and the query you used, and list record ids when the user may want to look at the records in Grein.

Notes:

- Reads default to the golden records (`merged`). Ask about one system's view with `?source=<slug>`.
- `q` searches text in every field the key may see; conditions search one field. Use `q` to find a record by a name you're unsure of, then filter on exact fields.
- All conditions are combined with AND. For "A or B", make two requests and combine the results by `id`.
- A country, currency or other lookup filter takes the code: find it with `GET /api/v1/lookups/country?q=Norway`.
- A field missing from a record has no value. `{field}.null` finds those records.

## Bigger analyses

For more than a few thousand records, don't page through the API in a conversation:

- `GET /api/v1/{entityType}/export` (same filters) downloads a Parquet file. Analyse it with pandas, DuckDB or Polars:

  ```bash
  python3 scripts/grein.py GET "/api/v1/supplier/export?country=SE" --out suppliers.parquet
  ```

- For recurring reports, point the user to the OData feed for Power BI, Fabric or Excel: <https://raw.githubusercontent.com/grein-mdm/docs/main/guide/odata.md>.

## Explaining a value

"Why does Acme have 120 employees?":

1. Find the record: `GET /api/v1/company?q=Acme`.
2. `GET /api/v1/company/{id}/sources` shows every source's value and which source the merged value came from (`merged.from`). `null` there means it was computed from several sources, as an average or a median.
3. The field's survivorship rule (`GET /api/v1/entities/company`, the field's `survivorship`) says why that source won. With `source-priority`, the order is `GET /api/v1/sources`.
4. `GET /api/v1/company/{id}/history` shows when each value changed and who changed it.

A source's value listed under `invalid` breaks a rule of the field, and merging skips it.

## Data quality questions

- Records with something to correct: `GET /api/v1/{entityType}/corrections` (see [stewardship.md](stewardship.md)).
- Possible duplicates: `GET /api/v1/{entityType}/review/pairs`, with `total` for how many.
- Fill rate of a field: compare `GET /{entityType}/count` with `GET /{entityType}/count?{field}.notnull`.
