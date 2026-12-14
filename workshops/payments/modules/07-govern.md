---
title: "Module 7: Govern the agent (coming soon)"
sidebar_label: "7. Govern (coming soon)"
sidebar_position: 7
---

# Module 7: Govern the agent (coming soon)

:::info[Coming soon]
This module will arrive with the Ignite 2026 update. Until then, run it as a guided discussion using the controls the repo already has, listed below.
:::

## What it will teach

How to put the Payments Trust Fabric under the controls that a bank's security, model risk and compliance teams expect: governed tools instead of local lookups, runtime guardrails, outbound-network limits, agent identity and an agent inventory with a risk view, and sign-in for anything that calls the agent.

## Why it matters

The decision pattern already keeps adverse actions with people, but a production agent also needs to show which data it can reach, which destinations it can call, and who is accountable for it. Model risk and compliance reviewers ask for this evidence before a payments workflow goes live.

## What the repo already has

- **No keys.** The Foundry resource has local (key) authentication disabled; everything uses Microsoft Entra ID.[^readme-arch]
- **Its own identity, least privilege.** The hosted agent has its own Microsoft Entra agent identity, with one extra role (Foundry User on the Foundry resource) granted by the post-deploy hook.[^deploy-roles]
- **Audit trail.** Every decision (question, options, probabilities, latency, tokens, cost) is in the case record, sent to Application Insights as a span, and returned as a tool call.[^readme-how]
- **Known gaps, stated plainly.** The demo console has no sign-in, lookups come from a local JSON file, and the README lists securing and governing the solution as production work.[^readme-prod]

## Planned content

| Topic | What the update will show | Source |
|---|---|---|
| Governed tools | Expose the customer, merchant, agent-registry and watch-list lookups as MCP tools through a Foundry **toolbox**, so the hosted agent discovers and calls them through one MCP endpoint | [^learn-toolbox][^blog-toolbox] |
| Guardrails | Configure runtime safety controls (classifiers, deterministic rules and LLM-based judges) with the updated **Guardrails** experience (preview) | [^upd-guardrails] |
| Outbound domains | Limit where the hosted agent can call with administrator-governed **egress policies** (preview) | [^upd-egress] |
| Identity and inventory | Agent identity in Microsoft Entra, the agent registry and **Dynamic Agent Risk** in Agent 365 (preview) | [^bon-entra][^bon-risk] |
| Caller authentication | Add Microsoft Entra sign-in to the console, and pass an end-user identity to the agent for attribution | [^learn-invoke] |
| Model risk evidence | Package the questions, thresholds, calibration reports and evaluation results for model risk, compliance and sanctions review | [^readme-prod] |

```mermaid
flowchart LR
    C["Case handler, signed in"] --> CON["Console with Entra sign-in"]
    CON --> HA["Hosted agent with Entra agent identity"]
    HA --> TB["Foundry toolbox: MCP lookup tools"]
    HA --> GR["Guardrails"]
    HA --> EG["Egress policy: allowed domains"]
    HA -.-> A365["Agent registry and risk view"]
```

## FSI angle

**Woodgrove Bank** (fictional) runs a model risk review before the disputes lane goes live. The reviewers ask: which systems can the agent read, which external domains can it reach, which identity does it use, and where is the evidence that adverse actions are always human? The governance module will produce one answer per question: the toolbox's tool list, the egress policy, the agent identity's role assignments, and the policy-invariant evaluation results from module 5.

## Check your understanding

1. Which control in the repo already limits what the hosted agent can call in Azure?

<details><summary>Answer</summary>

Its own Microsoft Entra agent identity, which has only the Foundry User role on the Foundry resource in addition to the default project access.

</details>

2. Why move the reference-data lookups to toolbox tools?

<details><summary>Answer</summary>

So the agent reaches systems of record through governed, reusable tools behind one MCP endpoint, instead of local files or custom code in each agent.

</details>

[^readme-arch]: Repo README, Architecture: [README.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/README.md#architecture)
[^readme-how]: Repo README, How it works: [README.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/README.md#how-it-works)
[^readme-prod]: Repo README, From demo to production: [README.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/README.md#from-demo-to-production)
[^deploy-roles]: Repo deployment guide, What gets deployed and who gets access: [docs/DEPLOYMENT.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/docs/DEPLOYMENT.md#what-gets-deployed-and-who-gets-access)
[^learn-toolbox]: Microsoft Learn, [Use a toolbox with a hosted agent](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent)
[^blog-toolbox]: Microsoft Foundry Blog, [Build once, reuse across your agent fleet: Tools and Toolboxes in Foundry](https://devblogs.microsoft.com/foundry/build-once-reuse-across-your-agent-fleet-tools-and-toolboxes-in-foundry/)
[^upd-guardrails]: Azure Updates, [Public Preview: Updated Guardrails experience in Microsoft Foundry](https://azure.microsoft.com/updates?id=581338)
[^upd-egress]: Azure Updates, [Public Preview: Central governance of hosted-agent outbound domains in Foundry Agent Service](https://azure.microsoft.com/updates?id=581328)
[^bon-entra]: Microsoft Ignite 2026 Book of News, [Microsoft Entra expands secure identity and access for agentic AI era](https://news.microsoft.com/events/ignite/2026/book-of-news/#security-microsoft-entra-expands-secure-identity-and-access-for-agentic-ai-era)
[^bon-risk]: Microsoft Ignite 2026 Book of News, [Dynamic Agent Risk within Agent 365 in preview](https://news.microsoft.com/events/ignite/2026/book-of-news/#security-dynamic-agent-risk-within-agent-365-in-preview)
[^learn-invoke]: Microsoft Learn, [Invoke a hosted agent with the Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/invoke-hosted-agent)
