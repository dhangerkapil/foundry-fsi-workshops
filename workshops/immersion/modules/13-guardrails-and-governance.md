---
title: "13 Guardrails and governance (coming soon)"
sidebar_label: "13 Guardrails and governance (coming soon)"
sidebar_position: 13
description: A new module on agent guardrails at four intervention points, agent identity with Microsoft Entra Agent ID, publishing to Microsoft Agent 365, egress and cost controls.
---

# 13 Guardrails and governance (coming soon)

**Day 1 optional lab (45 minutes) plus Day 2 governance segment, combined with module 14 (planned)**

:::note[Coming in the Ignite 2026 update]
This is a new module. The repo today covers safety only through red teaming ([module 11](./11-observability-and-evaluation.md)) and your own middleware ([module 07](./07-context-sessions-middleware.md)). The update adds the platform controls a regulated firm needs before an agent reaches customers or production data.
:::

## Why this module

An agent that can call tools can also be tricked into calling them. A customer-uploaded bank statement might carry a hidden instruction; a tool might return content the agent should not trust. Middleware in your code helps, but a bank also needs controls that apply at the platform boundary, an identity for every agent, an inventory of every agent, and limits on where agents can connect and how much they can spend.

## What it will teach

**Agent guardrails at four intervention points.** A guardrail can screen content at **user input**, **tool call** (preview), **tool response** (preview) and **output**. A blocked input never reaches the agent; a blocked tool call is not executed; a blocked tool response stops the agent and is not saved to memory.[^hosted-guardrails][^guardrails] The lab attaches a policy to an agent, then tests it with a prompt-injection hidden in a document the agent retrieves. An updated guardrails experience, including guided set-up, was announced in preview at Ignite 2026.[^guardrails-update]

**What guardrails don't do.** Content safety does not decide whether an agent is *authorized* to call a tool. That still needs tool permissions, managed identities, network controls and human approval for consequential actions. Guardrails can also fail open if a policy is misconfigured or the safety service is unavailable, so test the deployed agent.[^hosted-guardrails]

**Agent identity.** With **Microsoft Entra Agent ID**, a Foundry agent gets its own identity, starts with no permissions, and is granted least-privilege roles on exactly the resources its tools use.[^agentid]

**Inventory and publishing.** When you publish a Foundry agent it appears automatically in the **Microsoft Agent 365** registry, giving administrators one inventory of agents.[^a365]

**Network and spend limits.** Hosted agents can be limited to approved outbound domains, with central governance of those domains in preview; MCP tools can be routed through your own gateway (preview); and **cost controls** (preview) set budgets for model and agent spending.[^hosted-blog][^egress][^mcp-gateway][^cost]

```mermaid
flowchart LR
  U[User input] -->|guardrail| A[Agent]
  A -->|tool call guardrail| T[Tool]
  T -->|tool response guardrail| A
  A -->|output guardrail| O[Response]
  A -. Entra Agent ID, least privilege .-> R[Resources]
  A -. allowed domains only .-> N[Network egress]
  A -. published .-> REG[Agent 365 registry]
```

## Planned steps

1. Attach a guardrail policy to the module 10 hosted agent and enable the tool-call and tool-response intervention points.
2. Send a test document containing an indirect prompt injection and confirm the tool response is blocked.
3. Review the agent's Entra Agent ID and grant it a single least-privilege role.
4. Restrict outbound access to the one API the agent needs, set a cost budget, and publish the agent so it appears in the Agent 365 registry.

## FSI angle

**Woodgrove Bank** is about to publish its servicing agent to staff. Before it does: a guardrail screens customer-uploaded statements at the tool-response point, because an injected instruction in a PDF is a realistic attack; the agent's Entra Agent ID has read-only access to the core-banking API and nothing else; egress is limited to that API's domain; a monthly budget alerts the platform team; and the published agent appears in the Agent 365 registry, where the bank's technology-risk team reviews its sponsor and permissions each quarter. The site's [Responsible AI in financial services](/docs/responsible-ai-fsi) page covers the wider control framework.

## Check your understanding

1. Which intervention point protects against a malicious instruction hidden in a document the agent retrieves?

   <details><summary>Answer</summary>Tool response: content returned by a tool is screened before the agent consumes it.</details>

2. Does a guardrail stop an agent from calling a tool it shouldn't have access to?

   <details><summary>Answer</summary>No. Guardrails screen content. Authorization comes from the agent's identity and permissions, network controls and human approval.</details>

3. Why give each agent its own Entra Agent ID instead of sharing one service identity?

   <details><summary>Answer</summary>So each agent can be granted only the permissions it needs, and every action in the audit trail is attributable to a specific agent.</details>

## Learn more

- Hands-on now: [LAB662: Agent governance](/labs/w5-lab662-agent-governance)
- Ignite 2026 session: [LAB662, Avoiding agent chaos: design your enterprise governance model](https://ignite.microsoft.com/en-US/sessions/LAB662)

[^hosted-guardrails]: Microsoft Learn, Hosted agent content safety overview: https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-guardrails
[^guardrails]: Microsoft Learn, Guardrails and controls overview in Microsoft Foundry: https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview
[^guardrails-update]: Azure Updates, "Public Preview: Updated Guardrails experience in Microsoft Foundry": https://azure.microsoft.com/updates?id=581338
[^agentid]: Microsoft Learn, Use Microsoft Entra Agent ID with Microsoft Foundry: https://learn.microsoft.com/entra/agent-id/integrate-microsoft-foundry-agent
[^a365]: Microsoft Learn, Microsoft Agent 365 integration with Foundry: https://learn.microsoft.com/azure/foundry/agents/concepts/agent-365-integration
[^hosted-blog]: Microsoft Foundry Blog, "Hosted agents in Foundry Agent Service at Ignite 2026": https://devblogs.microsoft.com/foundry/hosted-agents-foundry-agent-service-ignite-2026/
[^egress]: Azure Updates, "Public Preview: Central governance of hosted-agent outbound domains in Foundry Agent Service": https://azure.microsoft.com/updates?id=581328
[^mcp-gateway]: Azure Updates, "Public Preview: Govern MCP tools with your own gateway in Microsoft Foundry Agent Service": https://azure.microsoft.com/updates?id=581498
[^cost]: Azure Updates, "Public Preview: Cost controls for model and agent spending in Microsoft Foundry": https://azure.microsoft.com/updates?id=581323
