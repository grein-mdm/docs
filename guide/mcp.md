# Connecting AI Agents with MCP

The Model Context Protocol (MCP) lets AI apps and tools such as Claude, ChatGPT, Claude Code, VS Code (GitHub Copilot), Cursor and Codex use Grein directly. You connect the app once; after that, it can find records, check and load data, answer stewardship questions and change the data model, within what it is allowed.

There are two ways to connect, both at the same address, `https://app.grein.se/mcp`:

- **As yourself.** The app sends you to Grein to sign in, and you choose the workspace and what the app may do. It then works as you, with at most your own role and access level. This is how chat apps such as Claude and ChatGPT connect, and many coding tools can do it too.
- **With an API key.** For coding tools and automation that should work as a key rather than as a person: see [Connecting with an API key](#connecting-with-an-api-key).

MCP is an alternative to the [Grein skill](ai-integrations.md#install-the-grein-skill): both give an agent the same abilities, through the same API. MCP needs no script and no Python, and the agent sees Grein's tools in its list of tools. The skill also works in agents without MCP, and teaches the agent more about how to approach each job. You can use both.

Either way, the [API](api.md) must be enabled for your workspace.

## Connecting as yourself

### Add Grein to the app

Add Grein as a custom connector, or remote MCP server, with the address `https://app.grein.se/mcp`. Where to do that depends on the app, and changes from time to time; for example:

- **Claude** (claude.ai, the desktop and mobile apps): add a custom connector in the settings, under **Connectors**.
- **ChatGPT**: add it as an app or connector in the settings. Depending on your plan, this may need developer mode, or an administrator.
- **Claude Code**: `claude mcp add --transport http grein https://app.grein.se/mcp`, then run `/mcp` in Claude Code and choose to sign in.
- **VS Code and other coding tools**: add the address without an `Authorization` header (see [Setting up your tool](#setting-up-your-tool)); the tool offers to sign in when it first connects.

Leave any field for a client ID or secret empty: Grein doesn't need one.

### Sign in and choose what the app may do

The app opens Grein in your browser. Sign in if you aren't, or again if you signed in more than a few minutes ago: an app keeps its access after you sign out, so Grein checks it is really you. Then Grein shows which app is asking and where it will send you back, and you choose:

- **The workspace.** An app works in one workspace. To use it in several, connect it once for each. Workspaces that don't have the API enabled, that are under maintenance, or that don't accept the way you signed in can't be chosen.
- **What the app may do:** **Read only**, **Read and change records** (also answer stewardship questions), or **Also change the data model**. You can't give an app more than your own role in the workspace allows. Start with Read only, and connect again with more when you need it.

Click **Allow**, and you're sent back to the app.

> [!WARNING]
> Only connect apps you trust, and only when you started connecting them yourself. If Grein warns that the app runs on your computer, but you didn't just start one, click **Cancel**.

### What the app can do

- **It works as you.** It can see only the fields you can see, and never does more than both your role and the access you chose allow. If an admin changes your role or access level, the app's changes with it, at once.
- **Its changes are recorded in your name**, in [record histories](viewing-and-editing.md#record-history) and the [audit log](audit.md). Connecting and disconnecting apps are recorded in the audit log too.
- **The connection ends** after 90 days, when you disconnect it, when an admin disconnects it, or when you are removed from the workspace. The app then asks you to connect again.

### Disconnecting an app

Open your **account page** (your name, top right): **Connected apps** lists every app you connected, with its workspace and when it was last used. Click **Disconnect** to end its access at once.

Workspace admins see every app connected to the workspace, and who connected it, under **Settings → Connected AI apps**, and can disconnect any of them.

## Connecting with an API key

An API key suits coding tools and automation: the agent works as the key, with the key's role and sensitivity level, and its changes are recorded as the key's. You need:

- **The address:** `https://app.grein.se/mcp`
- **An API key** for the agent, sent as a Bearer token. Create one for the agent alone, with the lowest role and sensitivity level that does the job. See [Give the agent its own key](ai-integrations.md#give-the-agent-its-own-key).

Keep the key in an environment variable, and refer to the variable in the tool's settings, so the key isn't saved in a file that may be shared or committed:

```bash
read -s GREIN_API_KEY && export GREIN_API_KEY   # paste the key; it isn't shown
```

In PowerShell: `$env:GREIN_API_KEY = Read-Host -MaskInput`. Start the AI tool from the same terminal, or set the variable where your system keeps them, so the tool can read it.

### Setting up your tool

These settings send an API key. To connect as yourself instead, leave out the `headers` (in Codex, `bearer_token_env_var`): tools that support signing in then [sign you in](#connecting-as-yourself) when they first connect.

#### Claude Code

Add Grein to `.mcp.json` in your project (or to your user settings, to use it in every project):

```json
{
  "mcpServers": {
    "grein": {
      "type": "http",
      "url": "https://app.grein.se/mcp",
      "headers": { "Authorization": "Bearer ${GREIN_API_KEY}" }
    }
  }
}
```

Claude Code fills in `${GREIN_API_KEY}` from the environment when it connects. Run `/mcp` in Claude Code to see that Grein is connected and which tools it offers.

> [!TIP]
> Edit the file rather than using `claude mcp add --header`: the command saves the header as you type it, so a key typed there ends up in the file.

#### VS Code (GitHub Copilot)

Add Grein to `.vscode/mcp.json` in your project. VS Code asks for the key the first time it connects, and stores it securely:

```json
{
  "inputs": [
    {
      "type": "promptString",
      "id": "grein-api-key",
      "description": "Grein API key",
      "password": true
    }
  ],
  "servers": {
    "grein": {
      "type": "http",
      "url": "https://app.grein.se/mcp",
      "headers": { "Authorization": "Bearer ${input:grein-api-key}" }
    }
  }
}
```

Use Copilot in **Agent** mode to use the tools.

#### Cursor

Add Grein to `.cursor/mcp.json` in your project, or `~/.cursor/mcp.json` for every project:

```json
{
  "mcpServers": {
    "grein": {
      "url": "https://app.grein.se/mcp",
      "headers": { "Authorization": "Bearer ${env:GREIN_API_KEY}" }
    }
  }
}
```

If Cursor fails to connect with "401" or a badly formatted Authorization header, it has sent the variable's name rather than its value. Update Cursor; if that doesn't help, some versions don't fill in variables whose names end in `_KEY` or `_TOKEN`, so put the key in a variable with another name, such as `GREIN_SECRET`, and use that in the file.

#### Codex

Add Grein to `~/.codex/config.toml`:

```toml
[mcp_servers.grein]
url = "https://app.grein.se/mcp"
bearer_token_env_var = "GREIN_API_KEY"
```

Or run `codex mcp add grein --url https://app.grein.se/mcp --bearer-token-env-var GREIN_API_KEY`.

#### Other tools

Any tool that supports MCP over **Streamable HTTP** with a custom header works: give it the address and the header `Authorization: Bearer <key>`, preferably from an environment variable or the tool's secret store. Grein doesn't support the older SSE transport.

## The tools

Grein offers only the tools the connection allows: an API key's role, or for an app connected as you, the lower of your role and the access you chose. A read-only connection doesn't see the tools that write.

| Tool | Role | What it does |
|---|---|---|
| `describe_workspace` | Viewer | Describes the workspace (entity types, fields, sources, what the key may do), or one entity type in detail. Agents start here. |
| `list_datatypes` | Viewer | The datatypes a field can have, with their settings. |
| `lookup_values` | Viewer | Finds the codes of a lookup type's values, such as countries or currencies. |
| `search_records` | Viewer | Finds records with [conditions](api.md#list-records) and text search, or counts them. |
| `get_record` | Viewer | One record, with its values in each source, and optionally its history. |
| `list_review_items` | Viewer | Stewardship work: records to correct, possible duplicates, reference questions. |
| `validate_records` | Editor | Checks records as a [dry run](api.md#checking-before-you-write-dry-runs): what would be created or updated, and what would fail. Writes nothing. |
| `write_records` | Editor | Creates or updates up to 500 records in a source. |
| `merge_entity_type` | Editor | Merges an entity type's records now, for entity types that aren't merged automatically. |
| `answer_review` | Editor | Answers a stewardship question: same or different, or which record a reference points to. Can be dry run first. |
| `propose_schema_change` | Admin | Checks a change to the data model, with warnings about what it affects. Changes nothing. |
| `apply_schema_change` | Admin | Makes the change: create or change entity types and fields, remove (deactivate) fields, put fields or sources in order, create sources, set up finding duplicates. |

Tools are marked as read-only or destructive, so tools that ask before they let an agent change something can tell them apart.

The tools work exactly like the [REST API](api.md): the same checks and the same [rate limit](api.md#rate-limiting) (each tool call makes one or more API requests). Changes are attributed to the key, as "API — *label*", or for an app connected as you, to you, in [record histories](viewing-and-editing.md#record-history) and the [audit log](audit.md).

## Working safely

Grein tells the agent, when it connects, to check every change before making it and show you the result, to write only to the source you agreed on, and to let you confirm stewardship answers. Most AI tools also ask you before the agent calls a tool that writes, unless you have allowed it. Besides that:

- **Give the app the least access that does the job.** Read only (or a Viewer key) to explore and ask questions; more only for the task that needs it, and disconnect it, or delete the key, when that is done.
- **Agree on a source** for the agent to write to, such as `ai_assistant`. It can't write to **Merged results** or **Manual**.
- **Stewardship answers given through MCP can't be undone**, unlike those on the [Compare page](stewardship.md#comparing-records). Ask the agent to propose answers and wait for yours.
- **Nothing the agent does to the data model deletes data**: removing a field keeps its values, but they are no longer shown, and the field can't be brought back. Check proposed removals carefully.

For example prompts and more on keeping data safe, see [Working with AI Tools](ai-integrations.md).

---

[← Back to overview](../README.md)
