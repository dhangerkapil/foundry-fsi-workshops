---
title: Operate and Govern Foundry
sidebar_label: Overview
sidebar_position: 1
---

<img class="workshop-banner" src="/foundry-fsi-workshops/img/ws-operate.svg" alt="" />

This workshop is for the teams that run Microsoft Foundry after the first agent ships. You learn to measure token usage and cost across every model publisher, reconcile it with what Azure Cost Management bills, watch the model catalog for new and retiring models, and govern agents through gateways, identity and policy. The FinOps track is built on the open-source `foundry-usage-metering` repository[^repo]; the governance track is built on the hands-on lab guides on this site.

:::info[At a glance]
**Duration:** half day (FinOps or governance track) to 1 day (both tracks)  
**Level:** 200–300  
**Audience:** platform and gateway engineers, FinOps practitioners, cloud center of excellence, security and governance teams  
**Format:** short concept sessions, instructor demos and hands-on labs in your own Azure subscription  
**Source repo:** [dhangerkapil/foundry-usage-metering](https://github.com/dhangerkapil/foundry-usage-metering), with [dhangerkapil/foundry-model-catalog-watcher](https://github.com/dhangerkapil/foundry-model-catalog-watcher) as a reference tool
:::

## What you will build

- A clear map of the seven Azure surfaces that report Foundry pricing, usage or cost, and which one to trust for totals, for money and for attribution[^short].
- A cached price table built from the Azure Retail Prices API that refuses to guess a price for a model it can't match[^price].
- Request-level metering behind your own gateway: one diagnostic setting, a dedicated Log Analytics workspace, and a join from your gateway's records to Foundry's logs on `apim-request-id`[^rlm].
- A daily **billing audit**, deployed with one Deploy to Azure form, that checks Foundry's logs and your gateway's records against Cost Management, with a workbook, two Azure Monitor dashboards with Grafana, and a Claude (CCU) negotiated-discount check[^deploy].
- A model lifecycle watch that tells you when a model becomes deployable in your region, and whether it has a published price[^watcher].
- A working understanding of agent governance: agent identity, an AI gateway in front of models and tools, Agent 365, Foundry guardrails, Azure Policy and Zero Trust for AI.

## Who it is for

- **Platform and gateway engineers** who route traffic to Foundry and must show each internal customer what they used.
- **FinOps and finance partners** who need a number that reconciles to the invoice, and an allocation key for chargeback.
- **Cloud center of excellence, security and model-risk teams** who must answer "what agents exist, who owns them, what can they touch, and what stops them".

You should be comfortable with the Azure portal, PowerShell 7 and the Azure CLI. No prior Kusto (KQL) experience is needed; every query is provided.

## Financial-services scenarios

All companies and data are fictional.

| Scenario | What the workshop shows |
|---|---|
| **Contoso Bank internal chargeback.** One shared Foundry resource serves Retail Banking, Cards and Wealth. | The gateway records a line-of-business ID and the `apim-request-id` for each call, the daily billing audit reconciles usage with Cost Management, and month-end chargeback uses Foundry's `project`, `deployment` and `agent.name` cost tags[^analyze]. A cost control (preview) stops the Cards pilot at its budget[^costctl]. |
| **Fabrikam Insurance negotiated-rate assurance.** Procurement negotiated a discount on Claude for claims summarization. | The Claude (CCU) audit rebuilds what the same tokens cost at list price and shows whether the bill carries the contracted discount, as evidence for procurement and third-party risk management[^ccu]. |
| **Woodgrove Capital Markets research desk.** Analysts use reasoning models from more than one publisher. | Provider-aware metering avoids the reasoning-token and cache-token traps that produce a plausible but wrong cost[^mistakes]. |
| **Woodgrove Bank model inventory control.** The model-risk team must review every model before it can be deployed. | The model lifecycle watch feeds a review queue, and an Azure Policy allow-list blocks unreviewed models at deployment time[^policy]. |

## Agenda at a glance

Full timings and the half-day variants are on the [agenda](./agenda.md) page. Setup is on [Prerequisites and setup](./prerequisites.md).

| # | Module | Track | Format | Time |
|---|---|---|---|---|
| 1 | [Concepts: seven cost surfaces](./modules/01-cost-surfaces.md) | FinOps | Talk | 30 min |
| 2 | [Token cost reporting](./modules/02-token-cost-reporting.md) | FinOps | Demo | 30 min |
| 3 | [Lab A: Price a token](./modules/03-price-a-token.md) | FinOps | Hands-on | 30 min |
| 4 | [Lab B: Meter every request](./modules/04-meter-every-request.md) | FinOps | Hands-on | 60 min |
| 5 | [Lab C: Audit the bill every day](./modules/05-audit-the-bill.md) | FinOps | Demo + hands-on | 45 min |
| 6 | [Lab D: Allocate and control (coming soon)](./modules/06-allocate-and-control.md) | FinOps | Demo | 20 min |
| 7 | [Foundry AI Gateway compared with your own gateway](./modules/07-ai-gateway-comparison.md) | FinOps / governance | Talk + demo | 20 min |
| 8 | [Model lifecycle watch](./modules/08-model-lifecycle-watch.md) | FinOps / governance | Demo | 15 min |
| 9 | [Governed agents through an AI gateway](./modules/09-governed-agents-gateway.md) | Governance | Demo | 45 min |
| 10 | [Enterprise agent governance with Agent 365](./modules/10-agent-365-governance.md) | Governance | Demo + hands-on | 40 min |
| 11 | [Zero Trust for AI](./modules/11-zero-trust-for-ai.md) | Governance | Hands-on (browser) | 25 min |
| 12 | [Multi-tenant agent platforms](./modules/12-multitenant-agent-platforms.md) | Governance | Talk + demo | 20 min |
| 13 | [Capstone: Contoso Bank chargeback (coming soon)](./modules/13-fsi-chargeback-capstone.md) | Both | Discussion | 25 min |

## Ignite 2026 update

:::note[Update in progress]
The repository is being updated for the features announced at Microsoft Ignite 2026. The update will:

- Add a new **Allocate and control** lab: chargeback with Foundry's `project`, `deployment` and `agent.name` cost tags, the new cost views in the Foundry portal, and **cost controls (preview)** that alert or block at a dollar or token budget, including how gateway code tells a budget block (`x-ms-budget-cause: budget_exceeded`) apart from a quota or rate-limit 429[^costctl][^analyze].
- Rewrite the gateway comparison for **Azure AI Gateway**, now generally available as a fully managed service, and the **Unified Model API** in API Management, and show gateway-emitted token metrics as a second attribution source[^aigw-ga][^uma][^emit].
- Re-check the model router findings against the new model router options, and re-measure the headline tables with new dates[^router-aigw].
- Replace the demo model used in the walkthroughs, which is now deprecated[^retire].
- Add a Contoso Bank and Fabrikam Insurance storyline to the runbooks and sample gateway records.
- In the model lifecycle watch, fix the scheduled workflow and add a retirement watch.

Pages for modules that don't exist yet are marked **(coming soon)**. Everything else describes the repository as it is today.
:::

## Related labs

- [THR979: Follow the Tokens: finding the real cost of your Foundry models](/labs/w4-thr979-foundry-token-costs)
- [THR1001: Many domain agents, one governance model](/labs/w5-thr1001-domain-agents-governance)
- [LAB662: Design your enterprise agent governance model](/labs/w5-lab662-agent-governance)
- [LAB684: Zero Trust for AI](/labs/w5-lab684-zero-trust-for-ai)
- [LAB722: Operate secure, multi-tenant agentic apps on Azure Container Apps](/labs/w5-lab722-aca-multitenant-agents)
- [LAB663: Build smarter AI systems with model router and agent optimizer](/labs/w4-lab663-model-router-optimizer) and [LAB661: Continuous improvement for agents](/labs/w4-lab661-continuous-improvement), for cost per request and agent quality over time

Before you deliver this workshop, read the site's [delivery guide](/docs/delivery-guide) and [Responsible AI in financial services](/docs/responsible-ai-fsi).

[^repo]: Repo: [README.md](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/README.md#L1-L26)
[^short]: Repo: [README.md, "The short version"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/README.md#L63-L92)
[^price]: Repo: [README.md, "Building the cached price table"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/README.md#L726-L763)
[^rlm]: Repo: [docs/request-level-metering.md](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/request-level-metering.md)
[^deploy]: Repo: [README.md, "Deploy the billing audit"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/README.md#L28-L54)
[^watcher]: Repo: [foundry-model-catalog-watcher README.md](https://github.com/dhangerkapil/foundry-model-catalog-watcher/blob/224be1773b4d18f26e92ff6e9bdf8108cfc1755c/README.md#L1-L42)
[^analyze]: Learn: [Analyze Microsoft Foundry costs in Azure Cost Management](https://learn.microsoft.com/azure/foundry/how-to/analyze-costs-cost-management)
[^costctl]: Learn: [Cost controls overview (preview)](https://learn.microsoft.com/azure/foundry/concepts/cost-controls)
[^ccu]: Repo: [docs/claude-ccu-audit.md](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/claude-ccu-audit.md)
[^mistakes]: Repo: [README.md, "The three mistakes that cost the most"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/README.md#L94-L175)
[^policy]: Learn: [Built-in policies for model deployment in Microsoft Foundry portal](https://learn.microsoft.com/azure/foundry/how-to/model-deployment-policy)
[^aigw-ga]: Azure Updates: [Generally Available: Azure AI Gateway](https://azure.microsoft.com/updates?id=580080); Learn: [AI Gateway concepts](https://learn.microsoft.com/azure/ai-gateway/concepts)
[^uma]: Azure Updates: [Generally Available: Unified Model API in Azure API Management](https://azure.microsoft.com/updates?id=580036)
[^emit]: Learn: [Emit metrics for consumption of large language model tokens (llm-emit-token-metric)](https://learn.microsoft.com/azure/api-management/llm-emit-token-metric-policy)
[^router-aigw]: Azure Updates: [Public Preview: Use model router with AI Gateway](https://azure.microsoft.com/updates?id=581398)
[^retire]: Learn: [Model retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
