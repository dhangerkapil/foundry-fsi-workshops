---
title: "02 Tools and MCP"
sidebar_label: "02 Tools and MCP"
sidebar_position: 2
description: Connect Foundry agents to tools through the Model Context Protocol, using the Foundry MCP Server and the public Microsoft Learn MCP server.
---

# 02 Tools and MCP

**Day 1 · 45 minutes · hands-on**

## Learning objectives

- Explain what the **Model Context Protocol (MCP)** adds over built-in tools.
- Attach a remote MCP server to a prompt agent with `MCPTool`, with and without a project connection for authentication.
- Decide when a tool call should **require approval** before it runs.

## What you build

Two agents that reach tools over MCP: a model-and-project discovery agent that uses the Foundry MCP Server, and a compliance research agent that looks up current documentation through the Microsoft Learn MCP server.

| Notebook | Scenario in the repo |
|---|---|
| [`azure-ai-agents/7-mcp-tools.ipynb`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/azure-ai-agents/7-mcp-tools.ipynb) | Explore models, deployments and evaluations in your Foundry project through the Foundry MCP Server |
| [`azure-ai-agents/15-managed-mcp-connectors.ipynb`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/azure-ai-agents/15-managed-mcp-connectors.ipynb) | Compliance documentation lookup through the public Microsoft Learn MCP server |

The Agent Framework version of the same idea, including an interactive approval handler, is in [`agent-framework/agents/azure-ai-agents/8-azure-ai-with-hosted-mcp.ipynb`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/agents/azure-ai-agents/8-azure-ai-with-hosted-mcp.ipynb), covered in [module 06](./06-agent-framework-fundamentals.md).

## How it works

**MCP is a standard contract between an agent and a tool server.** Instead of writing a function tool for every API, you point the agent at an MCP server; the server advertises its tools, and the model chooses which to call. One MCP server can serve many agents.[^nb7]

**`MCPTool` describes the server, not the individual tools.** The notebooks declare the server label and URL. For the Foundry MCP Server (`https://mcp.ai.azure.com`) they also pass a `project_connection_id`, so the call is authenticated with a connection you create in the project; the Learn MCP server is public and anonymous, so it needs no connection.[^nb7][^nb15]

**Approval is a per-tool safety switch.** `require_approval` controls whether the agent pauses and returns an approval request before calling the tool. Both notebooks set it to `"never"` to keep the demo short, and notebook 7 explains the approval flow you would use in production; module 06 runs it interactively.[^nb7][^af8]

```mermaid
flowchart LR
  A[Prompt agent] -->|MCPTool + project connection| F[Foundry MCP Server]
  A -->|MCPTool, anonymous| L[Microsoft Learn MCP server]
  F --> T1[Model, deployment, evaluation tools]
  L --> T2[Documentation search and fetch]
```

## Steps

1. In the Foundry portal, add the **Foundry MCP Server** to your project's tools and copy the connection ID into `FOUNDRY_MCP_CONNECTION_ID` in `.env` (notebook 7 shows the screens).
2. Run `7-mcp-tools.ipynb`: configure `MCPTool(server_label="foundry-mcp", server_url="https://mcp.ai.azure.com", ...)`, create the agent, open a conversation and ask it about models and deployments in your project.
3. Run `15-managed-mcp-connectors.ipynb`: configure `MCPTool` for `https://learn.microsoft.com/api/mcp`, create the compliance research agent and ask documentation questions.
4. Clean up the agents (uncomment the delete calls if needed).

:::tip
If notebook 7 fails with an authentication error, check that you are signed in to the same tenant as the Foundry project (`az account show`) and that the MCP connection exists in the project you configured.
:::

## FSI angle

A compliance analyst at **Woodgrove Bank** needs answers that cite the current product documentation, not the model's training data. Connecting the analyst's agent to a documentation MCP server keeps answers current, and the same server can be reused by the bank's other agents. For any MCP server that can *change* something (book a payment, update a case), Woodgrove sets `require_approval` so a person signs off each call.

:::note[Coming in the Ignite 2026 update]
The update will add a **Toolbox** section. A toolbox bundles an agent's tools (web search, MCP servers, skills and more) behind one versioned, governed MCP endpoint that many agents can share, and **tool search** lets an agent discover the right tool from a large set without loading every tool into its context.[^toolbox][^toolsearch][^blog] Both notebooks in this module will move to a toolbox, and a new Woodgrove "servicing toolbox" will combine a mock core-banking MCP server, web search and tool search. Hands-on practice is available now in the [BRK240 agent platform lab](/labs/w1-brk240-agent-platform-demo).
:::

## Check your understanding

1. What does `project_connection_id` do in the Foundry MCP Server example, and why does the Learn MCP example not need one?

   <details><summary>Answer</summary>It tells Foundry which project connection to use to authenticate calls to the MCP server. The Learn MCP server is public and anonymous, so there are no credentials to supply.</details>

2. When should an MCP tool require approval?

   <details><summary>Answer</summary>When a tool call can change data, move money, send communications or otherwise have consequences that a person should confirm. Read-only lookups usually don't need it.</details>

3. Why is MCP attractive when a bank has dozens of agents?

   <details><summary>Answer</summary>A tool server is built and secured once and reused by every agent, instead of each agent carrying its own copy of the integration code and credentials.</details>

[^nb7]: `azure-ai-agents/7-mcp-tools.ipynb`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/azure-ai-agents/7-mcp-tools.ipynb
[^nb15]: `azure-ai-agents/15-managed-mcp-connectors.ipynb`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/azure-ai-agents/15-managed-mcp-connectors.ipynb
[^af8]: `agent-framework/agents/azure-ai-agents/8-azure-ai-with-hosted-mcp.ipynb`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/agents/azure-ai-agents/8-azure-ai-with-hosted-mcp.ipynb
[^toolbox]: Microsoft Learn, What is Toolbox in Foundry?: https://learn.microsoft.com/azure/foundry/agents/concepts/toolbox-overview
[^toolsearch]: Microsoft Learn, Enable tool search in a toolbox: https://learn.microsoft.com/azure/foundry/agents/how-to/tools/tool-search
[^blog]: Microsoft Foundry Blog, "Build once, reuse across your agent fleet: Tools and Toolboxes in Foundry": https://devblogs.microsoft.com/foundry/build-once-reuse-across-your-agent-fleet-tools-and-toolboxes-in-foundry/
