---
title: "6. Lab D: Allocate and control (coming soon)"
sidebar_label: "6. Lab D: Allocate and control (coming soon)"
sidebar_position: 6
---

# 6. Lab D: Allocate and control (coming soon)

**Track:** FinOps for AI · **Format:** instructor demo today; hands-on lab after the update · **Time:** 20 minutes

:::note[Coming in the Ignite 2026 update]
This lab doesn't exist in the repository yet. The update will add it as the fourth FinOps lab. Until then, deliver it as a short portal demo using the Learn guidance below, or use Part 4 of the [THR979 lab guide](/labs/w4-thr979-foundry-token-costs), which already walks through reconciliation, the `project` tag, budgets and a token cost control.
:::

## Why this lab

Modules 1 to 5 measure and audit. They don't allocate a shared bill to business units, and they don't stop spending. Since Ignite 2026, Foundry can do both natively: cost tags and cost pages for allocation, and **cost controls (preview)** for hard limits[^finops][^costctl-news].

## Learning objectives

- Allocate a shared Foundry resource's spend to projects, agents and model deployments with Cost Management tags.
- Read cost by project, agent and model in the Foundry portal, and know where those numbers come from.
- Create a cost control that alerts and then blocks at a dollar or token budget.
- Make gateway and client code tell a budget block apart from a quota or rate-limit 429.

## What it will teach

**Chargeback tags.** Foundry tags supported model usage with its model deployment (`deployment`) and, when an agent makes the call, the agent's name (`agent.name`); billing data includes agent names starting in November 2026. A `project` tag (preview) attributes cost to Foundry projects, and covers only Models sold by Azure[^portal-costs][^analyze]. In cost analysis, group by **Meter**, then filter by the `deployment` or `agent.name` tag[^analyze].

**Cost views in the Foundry portal.** **Manage > Cost** shows subscription cost, month-end forecast, agent and model spend and highest-spend assets; a project's **Monitor > Cost** tab breaks cost down by agent and model deployment. They use the same Cost Management data as the Azure portal, 8 to 24 hours after usage[^optimize][^portal-costs].

**Cost controls (preview).** A cost control combines a budget (US dollars or tokens), the usage it applies to (a Foundry resource or project, optionally filtered to projects, deployments or agents), budget sharing, a daily, weekly or monthly reset, and threshold actions: **Send alert** through an Azure Event Grid topic, or **Block usage**[^costctl]. Blocked requests fail with HTTP `429` and the header `x-ms-budget-cause: budget_exceeded`; the request that crosses a threshold can still complete, and changes take up to 15 minutes to apply[^costctl][^create]. In this preview, cost controls count GPT and OpenAI o-series models only, don't count provisioned throughput, and keep a running estimate that isn't reconciled with your bill[^hosted-costs].

**Budgets alert; cost controls block.** An Azure Cost Management budget sends alerts and can't block requests[^finops].

**Gateway limits and cost controls work together.** A request must pass the gateway's limits and every cost control that covers it. Use the gateway for per-app or per-user token limits and cost controls for budgets on projects, deployments and agents. A gateway token limit returns `429` for tokens per minute or `403` for a token quota, without the `x-ms-budget-cause` header[^costctl-compare].

```mermaid
flowchart LR
  REQ["Request"] --> GWL{"Gateway token limit"}
  GWL -- "429 or 403, no budget header" --> R1["Retry with backoff or report quota"]
  GWL --> CC{"Foundry cost control"}
  CC -- "429 + x-ms-budget-cause: budget_exceeded" --> R2["Don't retry; tell the owner"]
  CC --> RUN["Request runs; usage counts toward the budget"]
```

**Don't let clients retry a block.** A blocked chat completions request currently carries `Retry-After: 30`, which doesn't mean the budget allows usage again. Client libraries that retry 429 automatically will still retry a block, so check for `x-ms-budget-cause` before retrying, and turn automatic retries off for these calls[^create].

## Planned steps

The lab will follow this outline (subject to change):

1. Open cost analysis for the resource group, group by **Meter**, and filter by the `deployment` tag, then by `agent.name`[^analyze].
2. Open **Manage > Cost** and a project's **Monitor > Cost** tab, and compare them with the billing audit from module 5.
3. In a throwaway project, create a **Tokens** cost control with **Send alert** at 80 percent and **Block usage** at 100 percent, and connect an Event Grid topic that uses the CloudEvents v1.0 schema[^create].
4. Exceed the budget and capture the blocked response's headers (`x-ms-budget-cause`, `x-ms-applicable-policy-id`, `x-ms-budget-window-reset`, `x-ms-cost-control-type`)[^create].
5. Update the gateway pattern from module 4 to record the budget headers and stop retrying on a budget block.

## FSI angle

Contoso Bank gives each line of business its own Foundry project on a shared resource. Month-end chargeback uses the `project` tag for models sold by Azure and the billing audit's CCU rows for Claude. The Cards team's pilot gets a monthly token cost control: an alert to the product owner at 80 percent and a block at 100 percent. The gateway recognizes the budget header and returns a clear "pilot budget reached" message instead of retrying, while the gateway's own per-user token limit keeps any single analyst from exhausting the budget.

## Check your understanding

1. Your gateway sees a 429 from Foundry. How does it decide whether to retry?

<details><summary>Answer</summary>

It checks for the `x-ms-budget-cause: budget_exceeded` header. If present, it's a cost control block that won't clear until the budget allows usage again, so it doesn't retry. Without the header, it's a quota or rate limit, and retrying with backoff helps.

</details>

2. Why might the `project` tag not account for all of a project's spend?

<details><summary>Answer</summary>

The `project` tag (preview) covers only Models sold by Azure. Costs without the tag, such as from models that don't support project-level attribution, aren't assigned to any project.

</details>

3. Finance wants the cost control total to match the invoice. What do you tell them?

<details><summary>Answer</summary>

During the preview, a cost control keeps its own running estimate, which isn't reconciled with the bill. Use Cost Management (or the billing audit) for the invoice figure and the cost control for real-time enforcement.

</details>

## Related Ignite 2026 sessions

- [LIVE77: Token optimization for agents, models, and context in Microsoft Foundry](https://ignite.microsoft.com/en-US/sessions/LIVE77)
- [BRK247: Token economics: Get more from your production AI budget](https://ignite.microsoft.com/en-US/sessions/BRK247)
- [BRK260: The next evolution of AI FinOps: From cost to value](https://ignite.microsoft.com/en-US/sessions/BRK260)
- [LTG1206: Agent FinOps: Designing agents that scale responsibly](https://ignite.microsoft.com/en-US/sessions/LTG1206)

[^finops]: Learn: [Cost and FinOps in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/concepts/manage-costs)
[^costctl]: Learn: [Cost controls overview (preview), how cost controls work](https://learn.microsoft.com/azure/foundry/concepts/cost-controls#how-cost-controls-work)
[^costctl-compare]: Learn: [Cost controls overview (preview), compare with other ways to manage spending](https://learn.microsoft.com/azure/foundry/concepts/cost-controls#compare-cost-controls-with-other-ways-to-manage-spending)
[^create]: Learn: [Create and manage cost controls (preview)](https://learn.microsoft.com/azure/foundry/how-to/create-cost-controls)
[^hosted-costs]: Learn: [Manage costs for hosted agents, limit model spend with cost controls](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent-costs#limit-model-spend-with-cost-controls)
[^analyze]: Learn: [Analyze Microsoft Foundry costs in Azure Cost Management](https://learn.microsoft.com/azure/foundry/how-to/analyze-costs-cost-management)
[^portal-costs]: Learn: [View subscription costs in the Foundry portal (preview)](https://learn.microsoft.com/azure/foundry/how-to/view-subscription-costs)
[^optimize]: Learn: [Cost optimization overview for Microsoft Foundry](https://learn.microsoft.com/azure/foundry/concepts/optimize-costs)
[^costctl-news]: Azure Updates: [Public Preview: Cost controls for model and agent spending in Microsoft Foundry](https://azure.microsoft.com/updates?id=581323)
