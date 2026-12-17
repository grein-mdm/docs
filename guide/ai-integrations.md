# Working with AI Tools

AI assistants and agents, such as Claude Code, GitHub Copilot, Cursor, Codex or ChatGPT, can work with Grein in two ways:

- **Do the work in Grein.** An agent with an API key finds and analyses records, loads data from a file, proposes corrections and answers to stewardship questions, or sets up entity types and fields, through the [REST API](api.md). The **Grein skill** teaches it how, and [MCP](mcp.md) connects it to Grein's tools.
- **Write an integration.** A coding assistant writes a script or program that loads data into Grein or reads it out, from your workspace's [OpenAPI description](api.md#openapi-descriptions).

Either way, the agent can only do what its [API key](api-keys.md) allows, and Grein gives it ways to check a change before making it. This page shows how to set both up, and how to keep your data safe.

## Give the agent its own key

Create a [new API key](api-keys.md#creating-an-api-key) for the agent, and choose:

- **The lowest role that does the job.** **Viewer** to explore and answer questions, **Editor** to load data or answer stewardship questions, **Admin** only while it sets up the data model. See [API key roles](api-keys.md#api-key-roles).
- **The lowest sensitivity level that covers the fields it needs.** Fields above the key's level don't exist for it: they are left out of everything it reads, including searches and counts.

If the agent will write data, also agree on a [source](sources.md) for it to write to, such as `ai_assistant`, or the source of the system the data comes from. An admin can create one under **Sources**. Writing to its own source keeps the agent's values apart, so you can see exactly what it wrote, and [survivorship rules](merging.md#survivorship-rules) decide how they combine with the rest.

Give the agent the key through an environment variable, never in the conversation:

```bash
read -s GREIN_API_KEY && export GREIN_API_KEY   # paste the key; it isn't shown
```

In PowerShell: `$env:GREIN_API_KEY = Read-Host -MaskInput`. The skill's script calls `https://app.grein.se`; set `GREIN_URL` only to use another Grein address.

> [!WARNING]
> Never paste an API key into a chat with an AI assistant, and don't let it write the key into a file or code. If a key has been exposed, [rotate it](api-keys.md#rotating-a-key). Delete keys you made for a single task when the task is done.

## Agents that work in Grein

### Install the Grein skill

The Grein skill is a folder of instructions and a small helper script in the [Agent Skills](https://agentskills.io) format: [`skills/grein`](../skills/grein/SKILL.md) in this documentation. It tells an agent how Grein works (sources, merging, unique keys), which endpoints to use for each job, and the rules it must follow: dry run first, write to its own source, and let a person confirm what can't be undone. The helper script needs Python 3.

**Claude Code:** copy the folder into your skills folder, for yourself (`~/.claude/skills`) or for one project (`.claude/skills` in the project):

```bash
git clone --depth 1 https://github.com/grein-mdm/docs.git grein-docs
mkdir -p ~/.claude/skills && cp -r grein-docs/skills/grein ~/.claude/skills/
```

Claude uses the skill on its own when a task is about Grein. You can also start it with `/grein`.

**Other agents** that support Agent Skills (several coding agents do) take the same folder; their documentation says where to put it. For an agent without skills, put the folder in your project and tell it to read `skills/grein/SKILL.md` before it starts.

**Claude, ChatGPT and other chat apps:** [connect them to Grein with MCP](mcp.md#connecting-as-yourself): you sign in to Grein, choose a workspace and what the app may do, and it works as you. Don't give a chat app an API key: an uploaded skill can only call the API if its code environment may reach `app.grein.se`, and you can't give it the key safely there.

### Or connect it with MCP

Apps that support MCP, such as Claude, ChatGPT, Claude Code, VS Code, Cursor and Codex, can connect to Grein at `https://app.grein.se/mcp`, as you (you sign in) or with the agent's API key, and then use Grein's tools directly, without the skill's script. [Connecting AI Agents with MCP](mcp.md) shows the setup for each tool. The skill and MCP work well together: the skill tells the agent how to approach each job, MCP gives it the tools.

### What to ask

Start with the job and the entity type, and say what may be changed. For example:

```text
How many of our Swedish suppliers have no VAT number? List the biggest ten by employees.
```

```text
Load suppliers.csv into Grein as suppliers, into the source "erp". Show me the column
mapping and a dry run of the first 20 rows before you write anything.
```

```text
Go through the possible duplicate suppliers in Grein. For each pair, propose same or
different with your reasons, and wait for my answer before you combine anything.
```

```text
Look at products.xlsx and propose a data model for products in Grein: fields,
datatypes and unique key. Don't create anything until I've agreed.
```

The agent starts by reading [`/api/v1/context.md`](api.md#a-description-for-ai-tools), a short description of your workspace, so it uses your entity types and fields rather than guessing.

### How the agent works safely

- **It dry runs first.** Every change can be checked with [`?dryRun=true`](api.md#checking-before-you-write-dry-runs): Grein answers with what would be saved, and with warnings about what a change affects, such as reports that use a renamed field, but writes nothing. The skill tells the agent to show you the dry run and wait for your agreement.
- **It asks before answering stewardship questions.** Answers given through the API can't be undone, unlike those on the [Compare page](stewardship.md#comparing-records). The agent proposes answers, with its reasons, for you to confirm.
- **It writes to its own source**, so it can't overwrite values from other systems or from people's edits.
- **Its changes are attributed to its key**, as "API — *label*", in [record histories](viewing-and-editing.md#record-history) and the [audit log](audit.md).

When you have seen the agent work, you can let it carry on with less checking, for example "answer the pairs where the organisation numbers match, and list the rest for me". Keep the dry runs.

## Writing integrations with an AI assistant

For a recurring job, such as a nightly sync from an ERP, ask an assistant to write the integration rather than doing the work itself.

### What the assistant needs

- **Your workspace's OpenAPI description** (`/api/v1/openapi.json`): every entity type, field, data type, required and unique field, and source, in a format assistants and code generators understand. This is the most important one.
- **The user documentation**, as plain Markdown. [The REST API](api.md) explains behaviour that a schema can't express, such as how upserts match records, how incremental sync works, and how to handle rate limits.
- **An index of the documentation for AI tools**, [`llms.txt`](https://raw.githubusercontent.com/grein-mdm/docs/main/llms.txt), which lists every page with a one-line summary. Assistants that can browse the web can start there and fetch the pages they need.

### 1. Download your workspace's description

```bash
curl -s "https://app.grein.se/api/v1/openapi.json" \
  -H "Authorization: Bearer $GREIN_API_KEY" -o grein-openapi.json
```

Put `grein-openapi.json` in your project folder, or attach it to the conversation. The file contains your data model, not your data, and no key. It only describes what the key may see and do: a Viewer key's description has no endpoints that write.

### 2. Describe the job

Tell the assistant what the integration should do, and point it to the description and the documentation. For example:

```text
Write a Python script that syncs customers from our ERP's CSV export into Grein.

- grein-openapi.json describes our Grein API. Use only the endpoints, fields and
  sources it lists.
- Read https://raw.githubusercontent.com/grein-mdm/docs/main/guide/api.md for how
  the API behaves (upsert, paging, errors, rate limits).
- Write to the source "erp_sync" with a batch upsert (PUT /api/v1/company).
- Map the CSV columns to the fields of CompanyUpsert; ask me if a column has no
  obvious match.
- Read the address from GREIN_URL and the key from GREIN_API_KEY. Never put the key
  in the code.
- Add a --dry-run option that sends the upserts with ?dryRun=true and reports what
  would change.
- On 429 or 503, wait the number of seconds in Retry-After and try again.
- Log rows that fail with 422, with their field errors, and carry on.
```

The more specific you are about the data, the better: name the entity type, the source, which fields to match on, and what should happen to rows that fail.

### 3. Try it on a small sample

Run the integration with its dry run first, then on a handful of records. Open the entity type in Grein and pick the integration's source in the [source dropdown](viewing-and-editing.md#switching-sources) to check what it wrote, then switch to **Merged results** to see the golden records. When the result is right, run it on everything.

### Tips

- **Upsert rather than create.** `PUT /api/v1/{entityType}` creates new records and updates existing ones in one call, matched on the unique fields, so a sync can be run again safely. Ask for it explicitly.
- **For large loads, upload a file.** The [upload endpoint](api.md#upload-a-file) imports a CSV or Parquet file in one request.
- **For reading changes, use `since`.** See [Incremental sync](api.md#incremental-sync).
- **For reports, use OData.** Power BI and Fabric connect to the [OData feed](odata.md) directly; no code is needed.
- **Generate a client instead.** If you'd rather not have an assistant write the API calls, a code generator such as OpenAPI Generator can turn `grein-openapi.json` into a typed client library for most languages.
- **Review the code before you run it**, as you would any code you didn't write. Look in particular at what it deletes: deleting a record's values for a source can't be undone through the API.

## When your data model changes

The OpenAPI description and `context.md` reflect your entity types and fields at the moment they are fetched. An agent fetches `context.md` again at the start of each task. After adding, renaming or removing fields, download the OpenAPI description again and ask the assistant to update the integration: code that refers to a field that no longer exists gets `400` (filters) or has the value ignored (writes).

---

[← Back to overview](../README.md)
