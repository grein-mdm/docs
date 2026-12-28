# API quickstart: C#

A C# program that lists your entity types through the [REST API](../guide/api.md), writes two companies and reads back the golden records that changed. It's the shortest path from an API key to working integration code. The same steps are available in [Python](api-quickstart-python.md), [Node.js](api-quickstart-nodejs.md), [PowerShell](api-quickstart-powershell.md) and [curl](api-quickstart-curl.md).

## What you need

- The .NET 8 SDK or later. You don't need any extra packages.
- An [API key](../guide/api-keys.md) with the **Editor** role. Admins create keys under **Settings** → **API Access**. If your plan lets API keys only read, step 3 is refused with `403`.
- The Company entity type and the CRM source from [Your first golden record](first-golden-record.md). To use your own entity type, change the names in the code.

## 1. Set the address and key

Create a console project, and keep the key out of your code by putting it in environment variables:

```bash
dotnet new console -n GreinQuickstart
cd GreinQuickstart
export GREIN_URL="https://app.grein.se"
export GREIN_API_KEY="mdm_..."
```

On Windows, run `setx GREIN_URL "https://app.grein.se"` and `setx GREIN_API_KEY "mdm_..."`, then open a new terminal.

Replace the contents of `Program.cs` with a helper that sends every request with the key. When the [rate limit](../guide/api.md#rate-limiting) is hit, the API answers `429` with the time to wait in `Retry-After`; the helper waits that long and tries again.

```csharp
using System.Net;
using System.Net.Http.Headers;
using System.Net.Http.Json;
using System.Text.Json.Nodes;

var baseUrl = Environment.GetEnvironmentVariable("GREIN_URL")!.TrimEnd('/') + "/api/v1/";
using var http = new HttpClient { BaseAddress = new Uri(baseUrl) };
http.DefaultRequestHeaders.Authorization =
    new AuthenticationHeaderValue("Bearer", Environment.GetEnvironmentVariable("GREIN_API_KEY"));

// Send a request, waiting and retrying if the rate limit is hit.
async Task<JsonNode> Call(HttpMethod method, string path, object? body = null)
{
    for (var attempt = 0; attempt < 5; attempt++)
    {
        using var req = new HttpRequestMessage(method, path);
        if (body is not null) req.Content = JsonContent.Create(body);
        using var res = await http.SendAsync(req);
        if (res.StatusCode == HttpStatusCode.TooManyRequests)
        {
            await Task.Delay(res.Headers.RetryAfter?.Delta ?? TimeSpan.FromSeconds(10));
            continue;
        }
        res.EnsureSuccessStatusCode();
        return JsonNode.Parse(await res.Content.ReadAsStringAsync())!;
    }
    throw new Exception("Still rate-limited after 5 attempts");
}
```

Add the code from steps 2 to 4 to the end of the same file.

## 2. List entity types and fields

```csharp
// Which entity types and fields can this key see?
var entities = await Call(HttpMethod.Get, "entities");
foreach (var et in entities["data"]!.AsArray())
    Console.WriteLine($"{et!["slug"]}: {string.Join(", ", et["fields"]!.AsArray().Select(f => f!["slug"]))}");
```

`GET /entities` returns the entity types and fields the key is cleared to see. Their `slug` values are the names you use in URLs, request bodies and filters: here the entity type `company` and fields such as `org_number` and `employees`.

## 3. Create or update two companies

```csharp
// Create or update two companies in the CRM source, matched on org_number.
var started = DateTimeOffset.UtcNow;
var results = await Call(HttpMethod.Put, "company?source=crm", new object[]
{
    new { org_number = "556100-0001", company_name = "Nordlys Analytics AB", employees = 44 },
    new { org_number = "556100-0011", company_name = "Granskog Data AB", country = "SE" },
});
Console.WriteLine(results.ToJsonString());
```

A `PUT` with an array is a batch upsert into one source, here `crm`, matched on the unique field `org_number`. Nordlys Analytics AB already exists, so its CRM employee count changes from 42 to 44. Granskog Data AB is new, so it's created. Each row gets its own result: if a row fails, the response status is `207 Multi-Status`, that row's result has `error` or `errors`, and the other rows are still written.

## 4. Read the changed golden records

```csharp
// Read the golden records that changed since just before the write.
var since = Uri.EscapeDataString(started.AddMinutes(-5).ToString("o"));
for (var page = 1; ; page++)
{
    var res = await Call(HttpMethod.Get, $"company?source=merged&since={since}&page={page}&pageSize=200");
    foreach (var rec in res["data"]!.AsArray())
        Console.WriteLine($"{rec!["id"]} {rec["company_name"]} {rec["employees"]}");
    if (page >= (int)res["totalPages"]!) break;
}
```

A golden record is what Grein merges from all the sources that know a company: the one row per company you'd want in a dimension table. `source=merged` reads golden records, and `since` returns only the records changed after the given time. The program starts five minutes before the write, to allow for a difference between your clock and the server's. Results come in pages of up to 200 records; the loop follows `page` up to `totalPages`.

Run the program:

```bash
dotnet run
```

Nordlys Analytics AB now has 44 employees in its golden record, because the CRM has priority over the ERP, and Granskog Data AB is listed as a new company.

The program reads responses as `JsonNode` to stay short. In a real integration, define a class for your entity type and use `ReadFromJsonAsync<T>()`. A record can leave out fields that have no value, so make every property nullable.

> [!NOTE]
> Grein merges in the background, usually within half a minute of a write. If step 4 still shows the old values, run the program again a little later, or merge straight away by adding `await Call(HttpMethod.Post, "company/merge");` before step 4: it returns once the merge has finished.

![The history of Nordlys Analytics AB: 44 employees in the merged values, and the CRM change to 44 made by API — Quickstart.](../images/tutorial-api-quickstart-history.png)

## Next steps

- [Keeping another system in sync](keeping-another-system-in-sync.md) turns step 4 into a reliable incremental sync.
- [Analysing a Parquet export](analysing-a-parquet-export.md) downloads all golden records as one file instead of pages of JSON.
- [REST API](../guide/api.md) documents every endpoint, filter and error code. The interactive reference is at <https://app.grein.se/api/docs>.

---

[← Back to tutorials](README.md)
