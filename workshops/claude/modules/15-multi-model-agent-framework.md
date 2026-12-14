---
title: "15 Multi-model agents with Microsoft Agent Framework (coming soon)"
sidebar_label: "15 Multi-model with Agent Framework (coming soon)"
sidebar_position: 15
---

# 15 Multi-model agents with Microsoft Agent Framework (coming soon)

:::info[Planned module]
This module is planned for the Ignite 2026 update and has no notebooks yet. This page describes what it will teach and why.
:::

## What it will teach

How to combine Claude with other Foundry models in one application-owned workflow, and run it as a Foundry hosted agent. You will:

1. Create an Agent Framework agent backed by a Claude deployment in Foundry, and a second agent backed by a GPT deployment.
2. Compose them in a workflow where each model does the step it is best at.
3. Compare the two Anthropic integrations in Agent Framework: direct model inference, and the Claude Agent SDK runtime.
4. Host the workflow in Foundry Agent Service and call it through its endpoint.

## Why it matters

**Choosing your stack.** An Ignite 2026 session on building Claude agents in Foundry recommended Microsoft Agent Framework when you want multi-model, and Foundry hosted agents as the managed runtime for your agent code.[^1] Modules 08 and 09 cover the Claude Agent SDK and Foundry Agent Service; this module covers the multi-model option.

**Two forms of Anthropic support.** Agent Framework can wrap an Anthropic client so your application owns the agent loop, sessions, middleware and function tools, or it can use the Claude Agent SDK runtime with Claude's own sessions, permissions and built-in tools. It documents using Claude models deployed through Microsoft Foundry.[^2]

**Hosting.** The Agent Framework hosting integration exposes an agent through the Foundry Responses or Invocations protocol with minimal code, and Python can host a native workflow directly.[^3]

**Where the repo is today.** The repo specifies an Agent Framework module but hasn't built it; Agent Framework is deliberately left out of the standard install because it was a prerelease dependency when the repo was validated.[^4][^5] Package versions will be pinned and tested before the module is published.

```mermaid
flowchart LR
    Q["Research request"] --> WF["Agent Framework workflow<br/>(Foundry hosted agent)"]
    WF --> C["Claude agent<br/>long-document analysis"]
    C --> G["GPT agent<br/>client-ready summary"]
    G --> R["Reviewer approval"]
    R --> OUT["Published note"]
```

## FSI angle

Relecloud Wealth's research workflow uses Claude to analyse long fund documents and annual reports with citations, then a GPT model to write a short client summary in the firm's house style. An adviser approves the summary before it reaches a client. The workflow runs as one hosted agent with its own identity, so governance treats it as a single, versioned artifact.

## Related

- Lab: [THR1001: Many domain agents, one governance model](/labs/w5-thr1001-domain-agents-governance)
- Earlier modules: [08 Claude Agent SDK](./08-claude-agent-sdk.md), [09 Foundry Agent Service](./09-foundry-agent-service.md)
- The Agentic AI Immersion workshop on this site covers Agent Framework in depth with OpenAI models.

## Check your understanding

1. When would you choose Agent Framework over the Claude Agent SDK for a Claude agent?

   <details><summary>Answer</summary>

   When the application needs more than one model family, or wants to own the loop, middleware and tools in a framework shared with other agents. Choose the Agent SDK when Claude's own runtime, sessions, permissions and built-in tools are what you want.

   </details>

2. What does hosting the workflow as a Foundry hosted agent add?

   <details><summary>Answer</summary>

   A managed runtime with its own endpoint and Entra identity, so the workflow is a registered, versioned artifact that can be governed, traced and given least-privilege access.

   </details>

[^1]: Microsoft Ignite 2026, [THRSP1157: Building agents with Claude in Foundry: Choosing your stack](https://ignite.microsoft.com/en-US/sessions/THRSP1157).
[^2]: Microsoft Learn, [Agent Framework: Anthropic model provider](https://learn.microsoft.com/agent-framework/integrations/by-component/model-providers/anthropic) and [Anthropic integrations](https://learn.microsoft.com/agent-framework/integrations/by-provider/anthropic).
[^3]: Microsoft Learn, [Agent Framework: Foundry Hosted Agents](https://learn.microsoft.com/agent-framework/hosting/foundry-hosted-agent).
[^4]: Repo [docs/11-agent-framework.md](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/docs/11-agent-framework.md) and [README.md](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/README.md) (Workshop scope and boundaries).
[^5]: Repo [00-setup/README.md](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/00-setup/README.md) (Step 1).
