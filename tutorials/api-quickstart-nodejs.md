# API quickstart: Node.js

A Node.js script that lists your entity types through the [REST API](../guide/api.md), writes two companies and reads back the golden records that changed. It's the shortest path from an API key to working integration code. The same steps are available in [Python](api-quickstart-python.md), [PowerShell](api-quickstart-powershell.md), [C#](api-quickstart-csharp.md) and [curl](api-quickstart-curl.md).

## What you need

- Node.js 18 or later. It has `fetch` built in, so you don't need any packages.
- An [API key](../guide/api-keys.md) with the **Editor** role. Admins create keys under **Settings** → **API Access**. If your plan lets API keys only read, step 3 is refused with `403`.
- The Company entity type and the CRM source from [Your first golden record](first-golden-record.md). To use your own entity type, change the names in the code.

## 1. Set the address and key

Keep the key out of your code by putting it in environment variables:

```bash
export GREIN_URL="https://app.grein.se"
export GREIN_API_KEY="mdm_..."
```

On Windows, run `setx GREIN_URL "https://app.grein.se"` and `setx GREIN_API_KEY "mdm_..."`, then open a new terminal.

Create `grein-quickstart.mjs` (the `.mjs` extension lets the script use `await` at the top level) and start it with a helper that sends every request with the key. When the [rate limit](../guide/api.md#rate-limiting) is hit, the API answers `429` with the number of seconds to wait in `Retry-After`; the helper waits that long and tries again.

```js
const BASE = process.env.GREIN_URL.replace(/\/$/, '') + '/api/v1';
const headers = { Authorization: `Bearer ${process.env.GREIN_API_KEY}` };

// Send a request, waiting and retrying if the rate limit is hit.
async function call(method, path, { query, body } = {}) {
  const url = new URL(BASE + path);
  for (const [k, v] of Object.entries(query ?? {})) url.searchParams.set(k, v);
  for (let attempt = 0; attempt < 5; attempt++) {
    const res = await fetch(url, {
      method,
      headers: body ? { ...headers, 'Content-Type': 'application/json' } : headers,
      body: body ? JSON.stringify(body) : undefined,
    });
    if (res.status === 429) {
      const wait = Number(res.headers.get('Retry-After') ?? 10);
      await new Promise(r => setTimeout(r, wait * 1000));
      continue;
    }
    if (!res.ok) throw new Error(`${res.status}: ${await res.text()}`);
    return res.json();
  }
  throw new Error('Still rate-limited after 5 attempts');
}
```

Add the code from steps 2 to 4 to the end of the same file.

## 2. List entity types and fields

```js
// Which entity types and fields can this key see?
const { data: entityTypes } = await call('GET', '/entities');
for (const et of entityTypes) console.log(et.slug, et.fields.map(f => f.slug));
```

`GET /entities` returns the entity types and fields the key is cleared to see. Their `slug` values are the names you use in URLs, request bodies and filters: here the entity type `company` and fields such as `org_number` and `employees`.

## 3. Create or update two companies

```js
// Create or update two companies in the CRM source, matched on org_number.
const started = new Date();
const results = await call('PUT', '/company', {
  query: { source: 'crm' },
  body: [
    { org_number: '556100-0001', company_name: 'Nordlys Analytics AB', employees: 44 },
    { org_number: '556100-0011', company_name: 'Granskog Data AB', country: 'SE' },
  ],
});
for (const row of results) console.log(row.error || row.errors ? 'error' : 'ok', row);
```

A `PUT` with an array is a batch upsert into one source, here `crm`, matched on the unique field `org_number`. Nordlys Analytics AB already exists, so its CRM employee count changes from 42 to 44. Granskog Data AB is new, so it's created. Each row gets its own result: if a row fails, the response status is `207 Multi-Status`, that row's result has `error` or `errors`, and the other rows are still written.

## 4. Read the changed golden records

```js
// Read the golden records that changed since just before the write.
const since = new Date(started.getTime() - 5 * 60_000).toISOString();
for (let page = 1; ; page++) {
  const res = await call('GET', '/company', {
    query: { source: 'merged', since, page, pageSize: 200 },
  });
  for (const rec of res.data) console.log(rec.id, rec.company_name, rec.employees);
  if (page >= res.totalPages) break;
}
```

A golden record is what Grein merges from all the sources that know a company: the one row per company you'd want in a dimension table. `source=merged` reads golden records, and `since` returns only the records changed after the given time. The script starts five minutes before the write, to allow for a difference between your clock and the server's. Results come in pages of up to 200 records; the loop follows `page` up to `totalPages`.

Run the script:

```bash
node grein-quickstart.mjs
```

Nordlys Analytics AB now has 44 employees in its golden record, because the CRM has priority over the ERP, and Granskog Data AB is listed as a new company.

> [!NOTE]
> Grein merges in the background, usually within half a minute of a write. If step 4 still shows the old values, run the script again a little later, or merge straight away by adding `await call('POST', '/company/merge')` before step 4: it returns once the merge has finished.

![The history of Nordlys Analytics AB: 44 employees in the merged values, and the CRM change to 44 made by API — Quickstart.](../images/tutorial-api-quickstart-history.png)

## Next steps

- [Keeping another system in sync](keeping-another-system-in-sync.md) turns step 4 into a reliable incremental sync.
- [Analysing a Parquet export](analysing-a-parquet-export.md) downloads all golden records as one file instead of pages of JSON.
- [REST API](../guide/api.md) documents every endpoint, filter and error code. The interactive reference is at <https://app.grein.se/api/docs>.

---

[← Back to tutorials](README.md)
