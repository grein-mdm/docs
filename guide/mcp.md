# MCP server

Grein's MCP server lets AI apps and agents such as Claude, ChatGPT, Claude Code, VS Code (GitHub Copilot), Cursor and Codex work in your workspace directly. Connect an app once, and you can ask it to find records, check and load data, answer stewardship questions or change the data model, within the access you give it.

The address is `https://app.grein.se/mcp`, and the [API](api.md) must be enabled for your workspace. There are two ways to connect:

| | [As yourself](#connecting-as-yourself) | [With an API key](#connecting-with-an-api-key) |
|---|---|---|
| **Suits** | Chat apps (Claude, ChatGPT) and coding tools that can sign in | Coding tools and automation |
| **Works as** | You, with at most your role and access level | The key, with its role and sensitivity level |
| **Changes recorded as** | Your name | `API — ` and the key's label |
| **Set up by** | Signing in to Grein from the app | Putting the key in the tool's settings |

MCP and the [Grein skill](ai-integrations.md#install-the-grein-skill) give an agent the same abilities, through the same API. MCP needs no script and no Python, and the agent sees Grein's tools in its list of tools. The skill also works in agents without MCP, and teaches the agent more about how to approach each job. You can use both.

## Connecting as yourself

### Add Grein to the app

Add Grein as a custom connector, or remote MCP server, with the address `https://app.grein.se/mcp`. Where you do that depends on the app, and changes from time to time. For example:

- **Claude** (claude.ai, the desktop and mobile apps): add a custom connector in the settings, under **Connectors**.
- **ChatGPT**: add it as an app or connector in the settings. Depending on your ChatGPT plan, this may need developer mode, or an administrator.
- **Claude Code**: run `claude mcp add --transport http grein https://app.grein.se/mcp`, then run `/mcp` in Claude Code and choose to sign in.
- **VS Code and other coding tools**: add the address without an `Authorization` header (see [Setting up your tool](#setting-up-your-tool)); the tool offers to sign in when it first connects.

Leave any field for a client ID or secret empty: Grein doesn't need one.

### Sign in and choose what the app may do

The app opens Grein in your browser. Sign in if you haven't. If you signed in more than 15 minutes ago, Grein asks you to sign in again: an app keeps its access after you sign out, so Grein checks it's really you. Grein then shows which app is asking and where it will send you back, and you choose:

- **Workspace.** An app works in one workspace; to use it in several, connect it once for each. Workspaces that don't have the API enabled, are under maintenance, or don't accept the way you signed in can't be chosen.
- **What the app may do:** **Read only**, **Read and change records** (which includes answering stewardship questions), or **Also change the data model**. You can't give an app more than your own role allows, and on a plan with read-only API access, apps can only read. Start with **Read only**, and connect again with more when you need it.

Click **Allow**, and you're sent back to the app.

![The Connect Claude page: the workspace to connect, what the app may do, and the Allow and Cancel buttons.](../images/mcp-consent.png)

> [!WARNING]
> Only connect apps you trust, and only when you started connecting them yourself. If Grein warns that the app runs on your computer but you didn't just start one, click **Cancel**.

### What the app can do

- **It works as you.** It sees only the fields you can see, and never does more than both your role and the access you chose allow. If an admin changes your role or access level, the app's access changes with it, at once.
- **Its changes are recorded in your name**, in [record histories](viewing-and-editing.md#record-history) and the [audit log](audit.md). Connecting and disconnecting apps are recorded in the audit log too.
- **The connection ends** after 90 days, when you or an admin disconnect it, or when you're removed from the workspace. The app then asks you to connect again.

### Disconnecting an app

Open the menu under your name (top right) and choose **Your account**. **Connected apps** lists every app you connected, with its workspace, what it may do and when it was last used. Click **Disconnect** to end its access at once.

Workspace admins see every app connected to the workspace, and who connected it, under **Settings → Connected AI apps**, and can disconnect any of them.

![Connected apps on the Your account page: Claude, connected to a workspace as a viewer, with a Disconnect button.](../images/mcp-connected-apps.png)

## Connecting with an API key

With an API key, the agent works as the key: with the key's role and sensitivity level, and its changes are recorded as the key's. You need:

- **The address:** `https://app.grein.se/mcp`
- **An API key** for the agent, sent as a Bearer token. Create one for the agent alone, with the lowest role and sensitivity level that does the job. See [Give the agent its own key](ai-integrations.md#give-the-agent-its-own-key).

Keep the key in an environment variable and refer to the variable in the tool's settings, so the key isn't saved in a file that may be shared or committed:

```bash
read -s GREIN_API_KEY && export GREIN_API_KEY   # paste the key; it isn't shown
```

In PowerShell: `$env:GREIN_API_KEY = Read-Host -MaskInput`. Start the AI tool from the same terminal, or set the variable where your system keeps them, so the tool can read it.

### Setting up your tool

These settings send an API key. To connect as yourself instead, leave out the `headers` (in Codex, `bearer_token_env_var`): tools that support signing in then [sign you in](#connecting-as-yourself) when they first connect.

#### Claude Code

Add Grein to `.mcp.json` in your project, or to your user settings to use it in every project:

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

Claude Code fills in `${GREIN_API_KEY}` from the environment when it connects. Run `/mcp` in Claude Code to check that Grein is connected and see its tools.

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

If Cursor fails to connect with "401" or a badly formatted Authorization header, it has sent the variable's name rather than its value. Update Cursor. If that doesn't help, some versions don't fill in variables whose names end in `_KEY` or `_TOKEN`: put the key in a variable with another name, such as `GREIN_SECRET`, and use that in the file.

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
| `describe_workspace` | Viewer | Describes the workspace (entity types, fields, sources, what the connection may do), or one entity type in detail. Agents start here. |
| `list_datatypes` | Viewer | The datatypes a field can have, with their settings. |
| `lookup_values` | Viewer | Finds the codes of a lookup type's values, such as countries or currencies. |
| `search_records` | Viewer | Finds records with [conditions](api.md#list-records) and text search, or counts them. |
| `get_record` | Viewer | One record, with its values in each source, and optionally its history. |
| `list_review_items` | Viewer | Stewardship work: records to correct, possible duplicates, reference questions, enrichment results to choose between. |
| `validate_records` | Editor | Checks records as a [dry run](api.md#checking-before-you-write-dry-runs): what would be created or updated, what would fail, and what would be skipped as [blocked](viewing-and-editing.md#blocking-deleted-records). Writes nothing. |
| `write_records` | Editor | Creates or updates up to 500 records in a source. |
| `merge_entity_type` | Editor | Merges an entity type's records now, so merged values are up to date straight after writing. |
| `answer_review` | Editor | Answers a stewardship question: same or different, which record a reference points to, or which of an enrichment's results is the record. Can be dry run first. |
| `propose_schema_change` | Admin | Checks a change to the data model, with warnings about what it affects. Changes nothing. |
| `apply_schema_change` | Admin | Makes the change: create or change entity types and fields, remove (deactivate) fields, put fields or sources in order, create sources, set up finding duplicates. |

Tools are marked as read-only or destructive, so AI apps that ask before an agent changes something can tell them apart.

The tools work exactly like the [REST API](api.md), with the same checks and the same [rate limit](api.md#rate-limiting): each tool call makes one or more API requests. Changes are recorded in [record histories](viewing-and-editing.md#record-history) and the [audit log](audit.md) as the key's (`API — ` and its label), or, for an app connected as you, as yours.

## Working safely

When an agent connects, Grein tells it to check every change before making it and show you the result, to write only to the source you agreed on, and to let you confirm stewardship answers. Most AI apps also ask you before the agent calls a tool that writes, unless you have allowed it. Beyond that:

- **Give the app the least access that does the job.** Read only (or a Viewer key) to explore and ask questions; more only for the task that needs it. Disconnect the app, or delete the key, when the task is done.
- **Agree on a source** for the agent to write to, such as `ai_assistant`. It can't write to **Merged results** or **Manual entry**.
- **Stewardship answers given through MCP can't be undone**, unlike those on the [Compare page](stewardship.md#comparing-records). Ask the agent to propose answers and wait for yours.
- **Nothing the agent does to the data model deletes data.** Removing a field keeps its values, but they're no longer shown and the field can't be brought back, so check proposed removals carefully.

For example prompts and more on keeping data safe, see [AI tools](ai-integrations.md).

---

[← Back to overview](../README.md)
