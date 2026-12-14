---
title: "09 Agent-to-agent with the A2A tool (coming soon)"
sidebar_label: "09 Agent-to-agent (coming soon)"
sidebar_position: 9
description: Let one agent delegate work to another agent over the open Agent2Agent (A2A) protocol. Today's notebook shows the pattern; the update rebuilds it on the generally available a2a tool.
---

# 09 Agent-to-agent with the A2A tool (coming soon)

**Day 1 · 20 minutes (demo today; hands-on after the update)**

:::note[Coming in the Ignite 2026 update]
This module is being rewritten. Today's notebook demonstrates the *idea* of agent-to-agent delegation by calling two agents in turn from Python. The update will use the **`a2a` tool**, now generally available, so a Foundry agent calls another agent's A2A endpoint itself.[^a2a]
:::

## Learning objectives (after the update)

- Explain what the open **Agent2Agent (A2A)** protocol standardizes, and how it differs from calling a tool over MCP.
- Give a Foundry prompt agent the `a2a` tool pointing at another agent's A2A endpoint.[^a2a]
- Expose a hosted agent over the A2A protocol so other agents, in Foundry or elsewhere, can call it.[^adapter]
- Decide what identity and approval controls apply when one agent delegates to another.

## What you can run today

| Notebook | What it does |
|---|---|
| [`azure-ai-agents/14-agent-to-agent-a2a.ipynb`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/azure-ai-agents/14-agent-to-agent-a2a.ipynb) | Creates a loan advisor agent and a compliance reviewer agent. Python code asks the advisor for a recommendation, wraps it in an A2A-style request envelope, and passes it to the reviewer. Section 3 describes enabling a live incoming A2A endpoint (preview).[^nb14] |

Both agents live in the same project and the hand-off is done by your code, not by the agents over the A2A protocol.

## How it works

**A2A is agent-to-agent; MCP is agent-to-tool.** MCP lets an agent call a tool server's functions. A2A lets an agent hand a *task* to another agent, which plans and responds on its own, possibly on another platform. The two are complementary.[^a2a]

**The `a2a` tool.** In Foundry Agent Service you add an `a2a` tool (`A2ATool` in the Python SDK) that points at a remote A2A endpoint, usually through a project connection that holds its authentication. The generally available `a2a` tool uses A2A protocol 1.0; the older `a2a_preview` tool type remains in preview for existing integrations.[^a2a]

**Hosted agents can speak A2A.** A hosted agent can expose an A2A endpoint through a protocol adapter, which makes it callable by the `a2a` tool. Native A2A passthrough for hosted agents was announced in preview at Ignite 2026.[^adapter][^passthrough]

```mermaid
sequenceDiagram
  participant U as Loan officer
  participant L as Lending agent (prompt agent)
  participant C as Credit-risk agent (hosted, A2A endpoint)
  U->>L: Assess this small-business loan
  L->>C: a2a tool: task + application summary
  C-->>L: Risk grade and rationale
  L-->>U: Recommendation with the risk view attached
```

## Steps

**Today:**

1. Run `14-agent-to-agent-a2a.ipynb`: create the advisor and reviewer agents, run the delegation, and read the A2A-style envelope that is printed.
2. Read section 3 and discuss what changes when the reviewer is owned by another team, on another platform.

**After the update (planned):** deploy the credit-risk agent from [module 10](./10-hosted-agents.md) with an A2A endpoint, connect to it from a lending prompt agent with the `a2a` tool, and inspect the delegated call in traces.

## FSI angle

**Woodgrove Bank**'s small-business lending team owns the intake agent; the credit-risk team owns a separate credit-risk agent with its own models, data access and approvals. With A2A, the lending agent sends the application to the credit-risk agent and gets back a risk grade and rationale, without either team sharing code or data stores. Each agent keeps its own identity, so the audit trail shows which agent made which call.

## Check your understanding

1. What is the difference between connecting an agent to an MCP server and to an A2A endpoint?

   <details><summary>Answer</summary>MCP exposes tools (functions) for the agent to call. A2A exposes another agent, which receives a task and decides itself how to complete it.</details>

2. Which tool type should new integrations use, `a2a` or `a2a_preview`?

   <details><summary>Answer</summary><code>a2a</code>, which is generally available and uses A2A protocol 1.0. <code>a2a_preview</code> remains only for existing integrations.</details>

3. Why is today's notebook not "real" A2A?

   <details><summary>Answer</summary>Both agents are in the same project and your Python code carries the message between them. Neither agent calls the other over the A2A protocol.</details>

[^a2a]: Microsoft Learn, Connect to an A2A agent endpoint from Foundry Agent Service: https://learn.microsoft.com/azure/foundry/agents/how-to/tools/agent-to-agent
[^adapter]: Microsoft Learn, Add a protocol adapter to your hosted agent: https://learn.microsoft.com/azure/foundry/agents/how-to/add-protocol-adapter
[^passthrough]: Azure Updates, "Public Preview: Native A2A passthrough for hosted agents in Foundry Agent Service": https://azure.microsoft.com/updates?id=581313
[^nb14]: `azure-ai-agents/14-agent-to-agent-a2a.ipynb`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/azure-ai-agents/14-agent-to-agent-a2a.ipynb
