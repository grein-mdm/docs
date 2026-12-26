# Grein Master Data Management

Grein keeps one trusted version of your shared business data: customers, suppliers, products, or anything else that several systems hold a copy of. It takes the records from each system, checks and cleans them, matches them and merges them into golden records. Then it serves those golden records to Power BI, Excel, your integrations and your AI tools.

![Data from your CRM, ERP, files and other apps is validated, matched and merged into golden records, enriched and stewarded in Grein, then used in Power BI, Fabric and Excel, integrations and ETL, and AI apps and agents.](images/overview.svg)

## Start here

- **New to Grein?** [Your first golden record](tutorials/first-golden-record.md): one entity type, two sources, two files and a merged result.
- **Building an integration?** Pick an [API quickstart](tutorials/README.md#rest-api) in Python, Node.js, PowerShell, C# or curl.
- **Building reports?** Connect [Power BI, Fabric or Excel](guide/odata.md) to the OData feed.
- **Working with an AI agent?** Connect it [with MCP](guide/mcp.md), or give it the [Grein skill](guide/ai-integrations.md).
- **New to master data management?** Start with the [terminology](guide/terminology.md).

## What Grein does

**Model your data your way.** You define the entity types you manage and their fields, with types, keys and rules. A field can hold a country, a currency amount, a phone number or a reference to another record, and Grein checks every value against its type. [Entity types and fields](guide/entities-and-fields.md)

**Keep every source's version.** Each system writes to a source of its own, so you can always see what the CRM said and what the ERP said. Survivorship rules decide which value goes into the golden record. [Sources](guide/sources.md) · [Merging and survivorship](guide/merging.md)

![A customer expanded in Merged results: a row for each source below the golden record, with the winning value of each field highlighted.](images/viewing-and-editing-expanded-record.png)

**Clean data on the way in.** Transformations tidy values before they're stored, and validation rules reject what doesn't fit, whether the data arrives by import, through the API or by hand. [Transformations and validation](guide/validation-and-lookups.md)

**Fill in what's missing.** Enrichments add data automatically: phone numbers and postal addresses put in standard form, country and currency details, values from your own rules, from any web API, or extracted from free text by AI. [Enrichments](guide/enrichments.md) · [AI extraction](guide/ai-extraction.md)

**Fix what can't be fixed automatically.** Grein looks for possible duplicates, records missing their key and text that may refer to another record, and puts each question to a person on one page. [Data stewardship](guide/stewardship.md)

**Control who sees what.** Roles decide what people and API keys may do; sensitivity labels decide which entity types and fields they may see, in the web interface, the API and reports alike. Every change is recorded. [Users and permissions](guide/users-and-permissions.md) · [Sensitivity labels](guide/sensitivity.md) · [Auditing](guide/audit.md)

**Use it everywhere.** Read and write through the REST API, refresh reports from the OData feed, export CSV or Parquet, or ask questions in plain language. [REST API](guide/api.md) · [OData feed](guide/odata.md) · [Natural language query](guide/ai-query.md)

## How a typical setup goes

For admins, the **Getting started** panel on the workspace's **Home** page tracks the first steps and ticks them off as you go. Once data is in, Home lists what [needs someone's attention](guide/stewardship.md#home-needs-your-attention), most urgent first.

1. **Model the data.** Create an entity type for each kind of master data and add its fields. ([Entity types and fields](guide/entities-and-fields.md))
2. **Add sources.** Create a source for each system that contributes data, and put them in order of trust. ([Sources](guide/sources.md))
3. **Set the rules.** Add transformations, validation rules and enrichments. ([Transformations and validation](guide/validation-and-lookups.md) · [Enrichments](guide/enrichments.md))
4. **Invite people and create API keys.** Give each person and each integration the role and access level it needs. ([Users and permissions](guide/users-and-permissions.md) · [API keys](guide/api-keys.md))
5. **Load data.** Import files, type it in, or send it through the API. ([Importing data](guide/importing-data.md) · [Viewing and editing data](guide/viewing-and-editing.md) · [REST API](guide/api.md))
6. **Review.** Grein merges the sources into golden records and asks about the cases it can't decide. ([Merging and survivorship](guide/merging.md) · [Data stewardship](guide/stewardship.md))
7. **Use the golden records.** Connect reports, integrations and AI tools. ([OData feed](guide/odata.md) · [REST API](guide/api.md) · [AI tools](guide/ai-integrations.md))

## Guide

**Concepts**
- [Terminology](guide/terminology.md)

**Setting up**
- [Entity types and fields](guide/entities-and-fields.md)
- [Hierarchies](guide/hierarchies.md)
- [Sources](guide/sources.md)
- [Transformations and validation](guide/validation-and-lookups.md)
- [Enrichments](guide/enrichments.md)
- [Users and permissions](guide/users-and-permissions.md)
- [Sensitivity labels](guide/sensitivity.md)
- [API keys](guide/api-keys.md)

**Working with data**
- [Importing data](guide/importing-data.md)
- [Viewing and editing data](guide/viewing-and-editing.md)
- [Merging and survivorship](guide/merging.md)
- [Data stewardship](guide/stewardship.md)
- [AI extraction](guide/ai-extraction.md)
- [Natural language query](guide/ai-query.md)
- [Data dictionary](guide/data-dictionary.md)
- [Auditing](guide/audit.md)
- [Removing personal data](guide/personal-data.md)

**Integrations**
- [REST API](guide/api.md)
- [OData feed](guide/odata.md) (Power BI, Fabric, Excel)
- [MCP server](guide/mcp.md)
- [AI tools](guide/ai-integrations.md)

## Tutorials

Step-by-step walkthroughs, from your first golden record to incremental refresh in Power BI. They share one small sample dataset; see the [tutorials page](tutorials/README.md).

> [!TIP]
> Want an AI agent to work in Grein, or to write an integration for you? Install the [Grein skill](skills/grein/SKILL.md) in your agent (see [AI tools](guide/ai-integrations.md)), connect it [with MCP](guide/mcp.md), or point it to [`llms.txt`](llms.txt), an index of this documentation for AI tools, and to your workspace's [OpenAPI description](guide/api.md#openapi-descriptions).
