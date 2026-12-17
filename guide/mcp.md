# Connecting AI Agents with MCP

The Model Context Protocol (MCP) lets AI tools such as Claude Code, VS Code (GitHub Copilot), Cursor and Codex use Grein directly. You connect the tool once; after that, it can find records, check and load data, answer stewardship questions and change the data model, within what its [API key](api-keys.md) allows.

MCP is an alternative to the [Grein skill](ai-integrations.md#install-the-grein-skill): both give an agent the same abilities, through the same API. MCP needs no script and no Python, and the agent sees Grein's tools in its list of tools. The skill also works in agents without MCP, and teaches the agent more about how to approach each job. You can use both.

> [!NOTE]
> Connecting **chat apps** (Claude, ChatGPT, Microsoft Copilot) is not possible yet: they sign in with OAuth rather than an API key. Until then, use a coding tool on your own computer.

## What you need

- **The address:** `https://app.grein.se/mcp`
- **An API key** for the agent, sent as a Bearer token. Create one for the agent alone, with the lowest role and sensitivity level that does the job. See [Give the agent its own key](ai-integrations.md#give-the-agent-its-own-key).
- **The API** enabled for your workspace, as for the [REST API](api.md).

Keep the key in an environment variable, and refer to the variable in the tool's settings, so the key isn't saved in a file that may be shared or committed:

```bash
read -s GREIN_API_KEY && export GREIN_API_KEY   # paste the key; it isn't shown
```

In PowerShell: `$env:GREIN_API_KEY = Read-Host -MaskInput`. Start the AI tool from the same terminal, or set the variable where your system keeps them, so the tool can read it.

## Setting up your tool

### Claude Code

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

### VS Code (GitHub Copilot)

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

### Cursor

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

### Codex

Add Grein to `~/.codex/config.toml`:

```toml
[mcp_servers.grein]
url = "https://app.grein.se/mcp"
bearer_token_env_var = "GREIN_API_KEY"
```

Or run `codex mcp add grein --url https://app.grein.se/mcp --bearer-token-env-var GREIN_API_KEY`.

### Other tools

Any tool that supports MCP over **Streamable HTTP** with a custom header works: give it the address and the header `Authorization: Bearer <key>`, preferably from an environment variable or the tool's secret store. Grein doesn't support the older SSE transport.

## The tools

Grein offers only the tools the key's role allows. A Viewer key's agent doesn't see the tools that write.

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

The tools work exactly like the [REST API](api.md) with the same key: the same roles and sensitivity levels, the same checks, and the same [rate limit](api.md#rate-limiting) (each tool call makes one or more API requests). Changes are attributed to the key, as "API — *label*", in [record histories](viewing-and-editing.md#record-history) and the [audit log](audit.md).

## Working safely

Grein tells the agent, when it connects, to check every change before making it and show you the result, to write only to the source you agreed on, and to let you confirm stewardship answers. Most AI tools also ask you before the agent calls a tool that writes, unless you have allowed it. Besides that:

- **Give the key the lowest role that does the job.** Use Viewer to explore and ask questions; switch to an Editor or Admin key only for the task that needs it.
- **Agree on a source** for the agent to write to, such as `ai_assistant`. It can't write to **Merged results** or **Manual**.
- **Stewardship answers given through MCP can't be undone**, unlike those on the [Compare page](stewardship.md#comparing-records). Ask the agent to propose answers and wait for yours.
- **Nothing the agent does to the data model deletes data**: removing a field keeps its values, but they are no longer shown, and the field can't be brought back. Check proposed removals carefully.

For example prompts and more on keeping data safe, see [Working with AI Tools](ai-integrations.md).

---

[← Back to overview](../README.md)
