---
title: "14 Govern Claude agents (coming soon)"
sidebar_label: "14 Governance (coming soon)"
sidebar_position: 14
---

# 14 Govern Claude agents (coming soon)

:::info[Planned module]
This module is planned for the Ignite 2026 update and has no notebooks yet. This page describes what it will teach and why.
:::

## What it will teach

How to answer a risk team's questions about a Claude agent before it ships, using platform controls rather than prompt text. You will:

1. Give each agent its own Microsoft Entra identity and only the role assignments its job needs.
2. Apply Foundry guardrails to an agent at the right intervention points.
3. Trace every agent step into Foundry observability and Azure Monitor.
4. Set token and spend budgets per agent and per run.
5. Document where prompts and outputs are processed for the hosting option you chose.

## Why it matters

**Three questions for any agent.** An Ignite 2026 session on Claude in Foundry framed governance as three questions: where does it run, who can see the data, and what can it do and how would you know. For the third question, the answers it gave were to *declare* with Entra ID (each agent gets its own identity and access), *contain* with Foundry hosted agents and platform policies, and *detect* with Foundry observability and Azure Monitor.[^1]

**Guardrails at four intervention points.** Foundry guardrails are named collections of controls applied to models and agents at four intervention points: user input, tool call, tool response and output. Agent guardrails are in preview.[^2][^3] Because Foundry provides no built-in content filter on Claude deployments, platform guardrails and application controls carry the load.[^4] Which guardrail controls take effect on Claude prompt agents will be verified before the module is published; some preview risks aren't yet supported for agents.[^2]

**Identity is per agent.** The repo already shows that each hosted agent gets a dedicated Entra identity that has no model access until someone grants it, and that the grant belongs at the Foundry account scope.[^5] This module turns that into least privilege by design.

**Data handling for risk teams.** With Claude hosted on Azure, prompts and outputs are processed on Azure infrastructure; Microsoft Learn compares data processing, residency, SLAs and support paths for both hosting options.[^6] The repo's governance pack (residency one-pager, data handling, responsible AI and threat model) will be refreshed to cite these sources.[^7]

```mermaid
flowchart LR
    U["User input"] --> G1["Guardrail: input"]
    G1 --> A["Claude agent<br/>own Entra identity"]
    A --> G2["Guardrail: tool call"]
    G2 --> T["Tool or system of record<br/>(least-privilege role)"]
    T --> G3["Guardrail: tool response"]
    G3 --> A
    A --> G4["Guardrail: output"]
    A -.->|"traces"| OBS["Foundry observability<br/>and Azure Monitor"]
```

## FSI angle

Woodgrove Bank's dispute desk runs a Claude agent that may read case files and write drafts but has no access to the credits ledger. Guardrails screen customer input and tool responses, every step is traced, and the agent has a per-run budget. When someone asks it to issue a credit, the platform blocks the write because the agent's identity isn't authorised, and the attempt appears in the trace. The [capstone](./16-capstone-dispute-desk.md) builds this end to end.

## Related

- Lab: [THR1001: Many domain agents, one governance model](/labs/w5-thr1001-domain-agents-governance)
- [Responsible AI in financial services](/docs/responsible-ai-fsi)
- Earlier modules: [07 Safety and evaluation](./07-safety-and-evaluation.md), [09 Foundry Agent Service](./09-foundry-agent-service.md)

## Check your understanding

1. Why isn't a system-prompt instruction such as "never issue credits" an adequate control?

   <details><summary>Answer</summary>

   Instructions can be ignored, injected around or lost in long sessions. The reliable control is that the agent's identity has no permission to write to the ledger, backed by guardrails and tracing.

   </details>

2. Name the four guardrail intervention points.

   <details><summary>Answer</summary>

   User input, tool call, tool response and output.

   </details>

[^1]: Microsoft Ignite 2026, [BRKSP606: Frontier intelligence you can trust: Claude in Microsoft Foundry](https://ignite.microsoft.com/en-US/sessions/BRKSP606).
[^2]: Microsoft Learn, [Guardrails and controls overview in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview).
[^3]: Microsoft Learn, [Intervention points](https://learn.microsoft.com/azure/foundry/guardrails/intervention-points).
[^4]: Microsoft Learn, [Claude models in Microsoft Foundry: Responsible AI considerations](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/claude-models#responsible-ai-considerations).
[^5]: Repo [notebooks_src/09-foundry-agent-service/36-hosted-claude-agent.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/09-foundry-agent-service/36-hosted-claude-agent.py) and [docs/delivery/lab-tenant.md](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/docs/delivery/lab-tenant.md).
[^6]: Microsoft Learn, [Compare hosting options for Claude models in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/claude-models-hosting-comparison).
[^7]: Repo [docs/governance/](https://github.com/dhangerkapil/foundry-claude-workshop/tree/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/docs/governance).
