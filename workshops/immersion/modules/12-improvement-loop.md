---
title: "12 Improvement loop: Agent Insights and the optimizer (coming soon)"
sidebar_label: "12 Improvement loop (coming soon)"
sidebar_position: 12
description: A new module that closes the loop from production traces to a better agent, using Agent Insights, rubric evaluation and the agent optimizer.
---

# 12 Improvement loop: Agent Insights and the optimizer (coming soon)

**Day 2 · 60 minutes · hands-on (planned)**

:::note[Coming in the Ignite 2026 update]
This is a new module. There is no notebook for it in the repo yet. It builds on [module 11](./11-observability-and-evaluation.md) and on the hosted agent from [module 10](./10-hosted-agents.md).
:::

## Why this module

Module 11 tells you *how good* an agent is. This module answers *what to fix and how*. At Ignite 2026 Microsoft made **Agent Insights** generally available: it analyzes an agent's traces and groups recurring problems into insights you can act on.[^insights-ga][^insights] It also announced, in preview, the ability to **optimize agents from insights**: the **agent optimizer** proposes better instructions, skills, tools or model choices for a hosted agent and tests them against your evaluation set.[^optimize-preview][^optimizer]

## What it will teach

- Turn on Agent Insights for an agent and read the recurring issues it finds across many conversations.[^insights]
- Turn "good" into a number with a **rubric evaluator** built from the agent's instructions and traces.[^rubric]
- Make a hosted agent **optimizer-ready**: keep its baseline configuration (instructions, skills, tools, model) in files the optimizer can read and change.[^ready]
- Run the optimizer with `azd ai agent optimize`, compare candidate versions against the baseline on a held-out test set, and promote only with human review.[^targets]

## How it works (planned)

```mermaid
flowchart LR
  P[Production or synthetic traffic] --> T[Traces]
  T --> I[Agent Insights: recurring issues]
  I --> E[Evaluation set + rubric evaluator]
  E --> O[Agent optimizer: candidate instructions, skills, tools, model]
  O --> C{Beats baseline on held-out set?}
  C -->|Yes, after human review| V[New agent version]
  C -->|No| B[Keep baseline]
  V --> P
```

**Insights find patterns, not single failures.** Instead of reading traces one by one, insights cluster similar problems (for example "agent answers fee questions without checking the fee schedule") and show example conversations.[^insights]

**The optimizer works on a baseline you control.** It detects which targets it can improve from the agent's baseline configuration and proposes changes; you run them against your evaluation set and decide what to deploy.[^targets][^optimizer]

**Discipline matters more than the tool.** Freeze the evaluation data, keep a held-out test set the optimizer never sees, agree the promotion rule before you run, and have a person approve the change. The [LAB663 guide](/labs/w4-lab663-model-router-optimizer) on this site walks through exactly this discipline.

## Planned steps

1. Generate a few hundred synthetic conversations against the module 10 hosted agent, then enable Agent Insights and review the top issues.
2. Create a rubric evaluator for the behavior you care about and score the baseline.
3. Move the agent's instructions and settings into an optimizer-ready baseline.
4. Run the optimizer, compare candidates on the held-out set, and promote one version through the AgentOps pipeline in module 14.

## FSI angle

**Contoso Wealth** replays 500 synthetic client conversations through its advisor agent. Insights shows that the agent sometimes gives allocation suggestions before it has confirmed the client's risk profile. The team writes a rubric for "suitability-compliant advice", the optimizer proposes revised instructions, and the candidate is promoted only after it improves the rubric score on held-out conversations *without* regressing a set of guard cases that the compliance team owns.

## Check your understanding

1. What does Agent Insights add on top of individual traces and evaluation scores?

   <details><summary>Answer</summary>It groups recurring problems across many conversations into actionable insights with examples, so you can see patterns rather than reading traces one at a time.</details>

2. Why keep a held-out test set when using the optimizer?

   <details><summary>Answer</summary>Because the optimizer tunes against the data it sees. A separate set it never sees tells you whether the improvement generalises rather than overfitting.</details>

3. What should happen between "the optimizer found a better version" and "the new version is live"?

   <details><summary>Answer</summary>Human review against a promotion rule agreed in advance, including guard cases owned by risk or compliance, then a normal release through the deployment pipeline.</details>

## Learn more

- Hands-on now: [LAB663: Model router and agent optimizer](/labs/w4-lab663-model-router-optimizer) and [LAB661: Continuous improvement for agents](/labs/w4-lab661-continuous-improvement)
- Ignite 2026 sessions: [BRK251, Agents in production: observe, evaluate and optimize](https://ignite.microsoft.com/en-US/sessions/BRK251), [LAB663](https://ignite.microsoft.com/en-US/sessions/LAB663), [LAB661](https://ignite.microsoft.com/en-US/sessions/LAB661)

[^insights-ga]: Azure Updates, "Generally Available: Agent insights in Microsoft Foundry": https://azure.microsoft.com/updates?id=581363
[^insights]: Microsoft Learn, Find recurring issues with insights: https://learn.microsoft.com/azure/foundry/observability/how-to/agent-insights
[^optimize-preview]: Azure Updates, "Public Preview: Optimize agents from insights in Foundry Agent Service": https://azure.microsoft.com/updates?id=581483
[^optimizer]: Microsoft Learn, What is the agent optimizer?: https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview
[^rubric]: Microsoft Learn, Rubric evaluators: https://learn.microsoft.com/azure/foundry/concepts/evaluation-evaluators/rubric-evaluators
[^ready]: Microsoft Learn, Make your agent optimizer-ready: https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready
[^targets]: Microsoft Learn, Optimize agent instructions, skills, tools, and models: https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets
