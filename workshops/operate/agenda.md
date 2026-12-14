---
title: Agenda
sidebar_position: 2
---

# Agenda

The workshop has two tracks. The **FinOps for AI** track (modules 1–8) uses the `foundry-usage-metering` repository and the model lifecycle watch. The **agent governance** track (modules 9–12) uses lab guides on this site. Deliver both in one day, or either track as a half day. Module 13 closes whichever variant you run.

:::tip[Do this the day before]
Cost Management data arrives 8 to 24 hours after usage, and the billing audit's first copy runs an hour after you deploy it[^costterms][^impl]. Send some test traffic and deploy the billing audit the day before, as described in [Prerequisites and setup](./prerequisites.md). Otherwise module 5 has nothing to show.
:::

## One-day agenda

| Day | Time block | Module | Format | Duration |
|---|---|---|---|---|
| 1 | 09:00–09:15 | Welcome, the Contoso Bank scenario and the goals of the day | Talk | 15 min |
| 1 | 09:15–09:45 | [1. Concepts: seven cost surfaces](./modules/01-cost-surfaces.md) | Talk | 30 min |
| 1 | 09:45–10:15 | [2. Token cost reporting](./modules/02-token-cost-reporting.md) | Demo | 30 min |
| 1 | 10:15–10:30 | Break | | 15 min |
| 1 | 10:30–11:00 | [3. Lab A: Price a token](./modules/03-price-a-token.md) | Hands-on | 30 min |
| 1 | 11:00–12:00 | [4. Lab B: Meter every request](./modules/04-meter-every-request.md) | Hands-on | 60 min |
| 1 | 12:00–12:45 | Lunch | | 45 min |
| 1 | 12:45–13:30 | [5. Lab C: Audit the bill every day](./modules/05-audit-the-bill.md) | Demo + hands-on | 45 min |
| 1 | 13:30–13:50 | [6. Lab D: Allocate and control (coming soon)](./modules/06-allocate-and-control.md) | Demo | 20 min |
| 1 | 13:50–14:10 | [7. Foundry AI Gateway compared with your own gateway](./modules/07-ai-gateway-comparison.md) | Talk + demo | 20 min |
| 1 | 14:10–14:25 | [8. Model lifecycle watch](./modules/08-model-lifecycle-watch.md) | Demo | 15 min |
| 1 | 14:25–14:40 | Break | | 15 min |
| 1 | 14:40–15:25 | [9. Governed agents through an AI gateway](./modules/09-governed-agents-gateway.md) | Demo | 45 min |
| 1 | 15:25–16:05 | [10. Enterprise agent governance with Agent 365](./modules/10-agent-365-governance.md) | Demo + hands-on | 40 min |
| 1 | 16:05–16:30 | [11. Zero Trust for AI](./modules/11-zero-trust-for-ai.md) | Hands-on (browser) | 25 min |
| 1 | 16:30–16:50 | [12. Multi-tenant agent platforms](./modules/12-multitenant-agent-platforms.md) | Talk + demo | 20 min |
| 1 | 16:50–17:15 | [13. Capstone: Contoso Bank chargeback (coming soon)](./modules/13-fsi-chargeback-capstone.md) and wrap-up | Discussion | 25 min |

## Half-day variant A: FinOps for AI

For FinOps, platform and gateway teams. About 3 hours 50 minutes.

| Day | Time block | Module | Format | Duration |
|---|---|---|---|---|
| 1 | 0:00–0:10 | Welcome and scenario | Talk | 10 min |
| 1 | 0:10–0:35 | [1. Concepts: seven cost surfaces](./modules/01-cost-surfaces.md) | Talk | 25 min |
| 1 | 0:35–1:05 | [3. Lab A: Price a token](./modules/03-price-a-token.md) | Hands-on | 30 min |
| 1 | 1:05–2:05 | [4. Lab B: Meter every request](./modules/04-meter-every-request.md) | Hands-on | 60 min |
| 1 | 2:05–2:20 | Break | | 15 min |
| 1 | 2:20–3:05 | [5. Lab C: Audit the bill every day](./modules/05-audit-the-bill.md) | Demo + hands-on | 45 min |
| 1 | 3:05–3:25 | [6. Lab D: Allocate and control (coming soon)](./modules/06-allocate-and-control.md) | Demo | 20 min |
| 1 | 3:25–3:40 | [8. Model lifecycle watch](./modules/08-model-lifecycle-watch.md) | Demo | 15 min |
| 1 | 3:40–3:50 | Wrap-up and next steps | Discussion | 10 min |

Swap module 3 for [module 2](./modules/02-token-cost-reporting.md) if the audience is new to token pricing and you want the gentler entry point.

## Half-day variant B: agent governance

For security, identity, platform and model-risk teams. About 3 hours 30 minutes.

| Day | Time block | Module | Format | Duration |
|---|---|---|---|---|
| 1 | 0:00–0:10 | Welcome and scenario | Talk | 10 min |
| 1 | 0:10–0:25 | [1. Concepts: seven cost surfaces](./modules/01-cost-surfaces.md), short version (cost as a governance signal) | Talk | 15 min |
| 1 | 0:25–0:45 | [7. Foundry AI Gateway compared with your own gateway](./modules/07-ai-gateway-comparison.md) | Talk + demo | 20 min |
| 1 | 0:45–1:30 | [9. Governed agents through an AI gateway](./modules/09-governed-agents-gateway.md) | Demo | 45 min |
| 1 | 1:30–1:45 | Break | | 15 min |
| 1 | 1:45–2:25 | [10. Enterprise agent governance with Agent 365](./modules/10-agent-365-governance.md) | Demo + hands-on | 40 min |
| 1 | 2:25–2:50 | [11. Zero Trust for AI](./modules/11-zero-trust-for-ai.md) | Hands-on (browser) | 25 min |
| 1 | 2:50–3:10 | [12. Multi-tenant agent platforms](./modules/12-multitenant-agent-platforms.md) | Talk + demo | 20 min |
| 1 | 3:10–3:20 | [8. Model lifecycle watch](./modules/08-model-lifecycle-watch.md) | Demo | 10 min |
| 1 | 3:20–3:30 | Wrap-up and next steps | Discussion | 10 min |

## Timing notes

- **Module 5** follows the repository's own demo runbook, which is 15 steps in 45 minutes in two parts: Azure OpenAI and other models billed in tokens (24 minutes), then Claude billed in CCU (21 minutes)[^runbook]. In a 45-minute slot, deploy beforehand and present; let attendees deploy their own copy afterwards.
- **Module 4** fits 60 minutes only if the diagnostic setting has been on for a while: a new diagnostic setting can take up to two hours to start delivering logs[^rlm].
- **Modules 9 to 12** are condensed demos of lab guides that take 75 minutes to several hours on their own. Attendees can finish them later, self-paced. Each module page says which parts need a Microsoft 365 tenant with Agent 365.
- For a deeper FinOps day, run the repository's full provider findings demo (about 10 minutes of calls plus discussion) inside module 4[^providerdemo].

[^costterms]: Learn: [Cost and FinOps in Microsoft Foundry, cost terms](https://learn.microsoft.com/azure/foundry/concepts/manage-costs#cost-terms)
[^impl]: Repo: [docs/billing-audit-implementation-guide.md, step 5](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/billing-audit-implementation-guide.md#L290-L323)
[^runbook]: Repo: [docs/billing-audit-demo-runbook.md](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/billing-audit-demo-runbook.md#L1-L13)
[^rlm]: Repo: [docs/request-level-metering.md, "The short answer"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/request-level-metering.md#L19-L76)
[^providerdemo]: Repo: [Invoke-ProviderMeteringDemo.ps1](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/Invoke-ProviderMeteringDemo.ps1#L1-L92)
