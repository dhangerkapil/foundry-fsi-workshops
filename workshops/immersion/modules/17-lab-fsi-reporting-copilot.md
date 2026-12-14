---
title: "17 Lab: FSI agentic reporting copilot (coming soon)"
sidebar_label: "17 Lab: reporting copilot (coming soon)"
sidebar_position: 17
description: An optional capstone lab, being prepared, where a five-stage multi-agent pipeline turns a plain-language request into a governed executive chart.
---

# 17 Lab: FSI agentic reporting copilot (coming soon)

**Optional capstone lab · about 2–3 hours (planned)**

:::note[Coming in the Ignite 2026 update]
This capstone is being adapted from a separate repository, [fsi-agentic-reporting-copilot](https://github.com/dhangerkapil/fsi-agentic-reporting-copilot/tree/13f714461272ba284022dd64c39e0c84d09fe28f) (pinned to commit `13f7144`). Its design is worth teaching as it is, but its agent layer uses **classic** Foundry agents (threads and runs), which are deprecated and retire on 31 March 2027, and it declares hosted-agent protocol 1.0.0, which is no longer supported.[^classic][^migrate] The lab version will rebuild the agents on current APIs before it is published.
:::

## Why this lab

It brings together most of the workshop in one realistic build: a multi-agent workflow, a hosted agent, model-generated code that must be contained, storage access through managed identity, and a human-readable result that a regulator could ask about.

## What the repository does today

- A plain-language request plus JSON time-series files go in; one chart configuration and commentary come out. The business case is **retirement-plan executive reporting**.[^readme]
- Five stages run in sequence (orchestrator, data, transformer, executer, response) inside one hosted agent on the **Invocations** protocol, streaming progress events to a simple UI.[^readme][^host]
- The model writes data-transformation code against a fixed local input/output contract; only the executer touches Blob Storage, with managed identity.[^readme]
- Generated code is checked by an AST guard with an import allow-list, then run in a scrubbed subprocess sandbox with resource limits, and its output is validated before release.[^readme]
- If the request is vague, the data stage returns clarifying questions and the pipeline stops before any code runs.[^readme]

## What the lab will teach

- Build the five stages as an Agent Framework workflow of executors on `FoundryChatClient`, hosted with the current hosting package and protocol 2.0.0.[^framework-hosted]
- Defence in depth for model-generated code: allow-lists, sandboxing, output validation, and the hosted agent's own session isolation as the outer boundary.[^hosted]
- Limit the agent's network egress to the storage endpoint it needs, attach a guardrail at the tool-call and output points, and evaluate chart correctness and commentary with a rubric.[^hosted-blog][^guardrails]

```mermaid
flowchart LR
  Q[Request + JSON files] --> O[Orchestrator]
  O --> D[Data stage: clarify or plan]
  D -->|vague| CQ[Clarifying questions]
  D --> T[Transformer: writes code]
  T --> G[AST guard + sandbox]
  G --> E[Executer: Blob Storage via managed identity]
  E --> R[Response: chart + commentary]
```

## FSI angle (planned scenarios)

- **Contoso Retirement Services**: "Chart the funded ratio for the Contoso 401(k) plan for Q3 against the 90% policy floor", with a threshold line and commentary rules.
- **Woodgrove Bank Treasury**: daily liquidity-coverage and high-quality liquid asset series across several files, where a missing day must fail loudly rather than be interpolated.
- **Fabrikam Insurance**: weekly paid and incurred loss ratios by line of business, where the clarifying-question branch asks which line the user means.

## Check your understanding

1. Why does only the executer stage touch storage?

   <details><summary>Answer</summary>It keeps the model-generated code away from credentials and data stores. The code works only on local files in a fixed contract, and one controlled component moves data in and out with managed identity.</details>

2. Why stop the pipeline when the request is vague?

   <details><summary>Answer</summary>Guessing which plan, metric or period the user meant can produce a confident but wrong executive chart. Asking first is cheaper and safer than running code on an assumption.</details>

[^readme]: `fsi-agentic-reporting-copilot` README: https://github.com/dhangerkapil/fsi-agentic-reporting-copilot/blob/13f714461272ba284022dd64c39e0c84d09fe28f/README.md
[^host]: `fsi-agentic-reporting-copilot` `src/host.py`: https://github.com/dhangerkapil/fsi-agentic-reporting-copilot/blob/13f714461272ba284022dd64c39e0c84d09fe28f/src/host.py
[^classic]: Microsoft Learn, Threads, runs, and messages (classic): https://learn.microsoft.com/azure/foundry-classic/agents/concepts/threads-runs-messages
[^migrate]: Microsoft Learn, Migrate hosted agents to the latest version: https://learn.microsoft.com/azure/foundry/agents/how-to/migrate-hosted-agent-preview
[^framework-hosted]: Microsoft Learn, Host Microsoft Agent Framework agents as Foundry hosted agents: https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents
[^hosted]: Microsoft Learn, Hosted agents in Foundry Agent Service: https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents
[^hosted-blog]: Microsoft Foundry Blog, "Hosted agents in Foundry Agent Service at Ignite 2026": https://devblogs.microsoft.com/foundry/hosted-agents-foundry-agent-service-ignite-2026/
[^guardrails]: Microsoft Learn, Hosted agent content safety overview: https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-guardrails
