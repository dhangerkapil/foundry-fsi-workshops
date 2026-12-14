---
title: "09 Foundry Agent Service"
sidebar_label: "09 Foundry Agent Service"
sidebar_position: 9
---

# 09 Foundry Agent Service

**Duration:** 100 minutes · **Notebooks:** 34–36 · **SDK:** `azure-ai-projects` (notebook 36 also uses `claude-agent-sdk`) · **Runs:** inside Foundry, through the project endpoint; leaves persistent project resources[^1]

## Learning objectives

1. Register Claude as a versioned prompt agent in Foundry Agent Service, and explain why the legacy Assistants API accepts a Claude agent and then fails every run.
2. Use server-side tools on a Claude agent: code interpreter, web search and MCP.
3. Attach a Foundry Toolbox over MCP, and state the operational cost of the authentication form that works in a lab.
4. Package, deploy and invoke two hosted-agent containers, one running the raw Messages API and one running the Claude Agent SDK, each under its own managed identity.[^2]

## What you build

A card-fraud desk prompt agent, a grounded fraud-pattern lookup through a shared Toolbox, and a surveillance analyst assistant deployed twice as hosted agents, so you can compare who owns the agent loop.

## Notebooks and files

| Notebook | What it covers | Time |
| --- | --- | --- |
| [34-claude-agents-in-foundry.ipynb](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/09-foundry-agent-service/34-claude-agents-in-foundry.ipynb) | Claude prompt agents and server-side tools | 30 min |
| [35-toolbox-and-skills.ipynb](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/09-foundry-agent-service/35-toolbox-and-skills.ipynb) | Toolbox and Skills for Claude agents | 30 min |
| [36-hosted-claude-agent.ipynb](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/09-foundry-agent-service/36-hosted-claude-agent.ipynb) | Hosted agents: bring your own Claude runtime | 40 min |

Supporting files: [src/fsi_workshop/foundry_agents.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/src/fsi_workshop/foundry_agents.py), the two containers in [src/hosted_agents/](https://github.com/dhangerkapil/foundry-claude-workshop/tree/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/src/hosted_agents), the facilitator scripts [scripts/provision_foundry_agents.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/scripts/provision_foundry_agents.py) and [scripts/deploy_hosted_agent.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/scripts/deploy_hosted_agent.py), and [docs/10-foundry-agent-service.md](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/docs/10-foundry-agent-service.md).

## How it works

**Two agent APIs, one runs Claude.** On the same project endpoint, the legacy `/assistants` API accepts a Claude-backed agent (HTTP `200`, visible in the portal) and then fails every run with `invalid_deployment`. The newer agents API runs Claude: you create a versioned agent with a `PromptAgentDefinition` and invoke it through `responses.create` with an `agent_reference`. Creation success is not evidence that runs work.[^3]

**Server-side tools.** On a Claude prompt agent the repo verified `function` (your code fulfils the call), `code_interpreter`, `web_search` and `mcp`. Anthropic's own code execution tool is Anthropic-hosted only, so the Foundry code interpreter fills the gap with a sandbox inside the Azure boundary; it is not presented as equivalent.[^3]

**A Toolbox is one governed MCP endpoint.** A Foundry Toolbox bundles tools such as Foundry IQ, MCP servers, OpenAPI tools and agent-to-agent connections behind a single MCP-compatible endpoint, so any MCP client, including a Claude agent, can consume it.[^4] In the lab, the working MCP auth form stores a raw bearer token in the agent definition. It expires in about an hour and is readable by other project members, so the repo names `project_connection_id` as the pattern to use beyond a lab.[^5] Two more lessons: `toolboxes.create_version()` doesn't promote the new version to default, and skills attached to a toolbox appear to MCP clients as resources at `skill://{name}`, not as tools.[^5][^6]

**Prompt agent or hosted agent.** A prompt agent is a record in your project and Foundry owns the loop. A hosted agent is your container and you own the loop, the dependencies, the patching and the logs.[^7] Foundry builds a hosted agent from a zip containing `main.py` and `requirements.txt`, gives it its own endpoint, and charges compute only while sessions are active.[^8][^7]

```mermaid
flowchart TB
    subgraph Prompt["Prompt agent (Foundry owns the loop)"]
      PA["Claude prompt agent"] --> TB["Toolbox (MCP)"]
      TB --> IDX["Search index"]
      PA --> CI["Code interpreter / web search"]
    end
    subgraph Hosted["Hosted agents (you own the loop)"]
      H1["Messages API container"] --> CL["Claude on Foundry"]
      H2["Agent SDK container"] --> CL
      MI["Per-agent managed identity<br/>Foundry User at account scope"] -.-> H1
      MI -.-> H2
    end
```

**Hosted-agent traps the notebook makes visible.** A plain `io.BytesIO` upload fails with "filename must end with .zip"; an agent can be `active` while every call returns a bare `500` because of a missing async transport or a missing account-scope role for its identity; Agent SDK skills must live under `.claude/skills/`; and a hosted agent is invoked through its own client from `get_openai_client(agent_name=...)`, not through `agent_reference`.[^7]

## Steps

1. Facilitator, before the session: run `python scripts/provision_foundry_agents.py` and `python scripts/deploy_hosted_agent.py`, then grant each hosted agent's identity **Foundry User** at account scope.[^1]
2. Run `34-claude-agents-in-foundry.ipynb`: create a legacy assistant with Claude and with GPT and watch only GPT run; then create a Claude prompt agent version, invoke it, and add server-side tools. Open the Foundry portal to see the versioned agents.
3. Run `35-toolbox-and-skills.ipynb`: confirm the toolbox's `default_version`, compare the three MCP auth forms, run a grounded lookup and read the `mcp_list_tools` and `mcp_call` output types.
4. Run `36-hosted-claude-agent.ipynb`: inspect both containers, read the traffic rule, invoke each with the same surveillance question, and check structurally that the right skill fired.[^2]
5. Read the [cleanup steps](../prerequisites.md#clean-up); nothing in this module deletes agents for you.

## FSI angle

Woodgrove Bank's card-fraud desk needs its triage agent to be a registered, versioned artifact with an owner, not a notebook, so an auditor can see which version was in force on a given day. Fraud patterns come from an authoritative index through a Toolbox rather than model recall. Proseware Securities' surveillance desk runs an analyst assistant as a hosted agent under its own managed identity, following a written triage procedure loaded as a skill, with no API keys or laptop tokens.

:::note[Coming in the Ignite 2026 update]
- Toolbox authentication will move to a project connection, so the service holds and refreshes the credential; Skills creation and tool search will be re-tested. This becomes the [Toolbox in production](./11-toolbox-in-production.md) module.
- The hosted-agent notebook will note the Invocations protocol alongside the Responses protocol that the repo uses, since Foundry hosted agents support both.[^9]
- A two-agent maker-checker dispute desk becomes the [capstone](./16-capstone-dispute-desk.md).
- Package versions will be refreshed and notebooks 34–36 re-run.
:::

## Check your understanding

1. A Claude agent created through the Assistants API shows up in the portal. Why isn't that evidence it works?

   <details><summary>Answer</summary>

   The legacy Assistants API accepts the agent but fails every run with `invalid_deployment`. Only the newer agents API, invoked through the Responses API, runs Claude.

   </details>

2. The toolbox MCP tool works in the lab using `authorization` with a raw token. What is wrong with shipping that?

   <details><summary>Answer</summary>

   The token is stored in the agent definition, expires in about an hour, and is readable by other project members. Use `project_connection_id` so the service holds and refreshes the credential.

   </details>

3. A hosted agent reports `active` but every invocation returns a bare `500`. Name two causes the notebook verified.

   <details><summary>Answer</summary>

   A missing async HTTP transport (`aiohttp`) for `azure.identity.aio` in the container, or no data-plane role at account scope for the hosted agent's own identity.

   </details>

[^1]: Repo [09-foundry-agent-service/README.md](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/09-foundry-agent-service/README.md) and [docs/delivery/lab-tenant.md](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/docs/delivery/lab-tenant.md) (RBAC).
[^2]: Repo notebook sources in [notebooks_src/09-foundry-agent-service/](https://github.com/dhangerkapil/foundry-claude-workshop/tree/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/09-foundry-agent-service).
[^3]: Repo [notebooks_src/09-foundry-agent-service/34-claude-agents-in-foundry.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/09-foundry-agent-service/34-claude-agents-in-foundry.py).
[^4]: Microsoft Learn, [Connect agents to Model Context Protocol servers: Use Foundry Toolboxes as MCP endpoints](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/model-context-protocol#use-foundry-toolboxes-as-mcp-endpoints).
[^5]: Repo [notebooks_src/09-foundry-agent-service/35-toolbox-and-skills.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/09-foundry-agent-service/35-toolbox-and-skills.py).
[^6]: Microsoft Learn, [Create and manage a toolbox in Foundry: Attach skills to a toolbox](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox#attach-skills-to-a-toolbox).
[^7]: Repo [notebooks_src/09-foundry-agent-service/36-hosted-claude-agent.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/09-foundry-agent-service/36-hosted-claude-agent.py).
[^8]: Microsoft Learn, [Deploy a hosted agent from source code](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-code).
[^9]: Microsoft Learn, [Agent Framework: Foundry Hosted Agents](https://learn.microsoft.com/agent-framework/hosting/foundry-hosted-agent).
