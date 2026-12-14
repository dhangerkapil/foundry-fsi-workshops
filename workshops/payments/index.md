---
title: Agentic Payments and Decisioning
sidebar_label: Overview
sidebar_position: 1
---

<img class="workshop-banner" src="/foundry-fsi-workshops/img/ws-payments.svg" alt="" />

In this workshop you deploy **Payments Trust Fabric**, a hosted multi-agent workflow on Microsoft Foundry in which a decision model, Microsoft-Decision-1, screens, routes and decides; policy code turns its calibrated probabilities into outcomes; language models only write; and people sign off on adverse actions.[^readme] You work through four payments lanes (agentic checkout, disputes and chargebacks, merchant integrity, and scams and sanctions), then evaluate and improve the agent with Foundry evaluations, Insights and the Agent Optimizer.[^readme][^evaldoc]

:::info[At a glance]
**Duration:** 1 day (half-day variant on the [agenda](./agenda.md))  
**Level:** 300  
**Audience:** Payments, fraud, disputes and financial-crime solution architects and AI engineers  
**Format:** Instructor-led, hands-on; one `azd up` deployment per attendee or per table  
**Source repo:** [dhangerkapil/decision-model-multi-agent-payments](https://github.com/dhangerkapil/decision-model-multi-agent-payments)
:::

## What you will build

- A hosted agent in Foundry Agent Service, deployed as code with `azd up`, that runs a Microsoft Agent Framework workflow and gets its own Microsoft Entra agent identity.[^readme][^azureyaml]
- A **Shield** and a **Dispatcher** that run in parallel to quarantine prompt-injection attempts and pick a lane, both answered by Microsoft-Decision-1.[^arch]
- Four lane agents that ask several typed questions (`noul`, `choice`, `score`) in one call, and a confidence policy in code that maps the answers to outcomes and human queues.[^arch][^policy]
- Writer agents on three GPT tiers that draft customer letters, memos and warnings, with an Output Judge and a Consistency Guard that check the drafts and the borderline decisions.[^arch]
- A web console on Azure Container Apps with live cases, a decision-only firehose, threshold calibration on a labeled CSV file and a human review queue.[^readme]
- An evaluation and improvement loop: labeled golden sets, a decision-model-versus-LLM benchmark, Foundry batch evaluations with built-in, rubric and custom code evaluators, Insights and the Agent Optimizer.[^evaldoc]

## Who it is for

Solution architects and AI engineers who design payments, fraud, disputes, merchant-acquiring or financial-crime systems, and the risk and model-governance people who review them. You should be comfortable with Python, the Azure CLI and reading JSON. No prior experience with decision models is needed. The pattern also applies outside payments, for example to claims triage or service routing, and the repo explains how to adapt it.[^arch]

:::caution[Demo only]
The repo is a reference implementation for learning. It runs on synthetic data, is not connected to any payment system, has a demo console without sign-in, and uses thresholds tuned on synthetic data. All names in the data are fictitious.[^readme]
:::

## Financial-services scenarios

All companies below are fictional.

| Scenario | Lane | What the decision model decides | Who signs off |
|---|---|---|---|
| **Woodgrove Bank** card disputes: triage a cardholder's dispute, spot first-party misuse signals and start the error-notice clock | Disputes and chargebacks | Reason category, misuse signals, contradicting evidence, recommended outcome | Disputes analyst for anything that isn't a small, clear credit |
| **Contoso Payments** merchant onboarding: compare a new merchant's website with its declared category | Merchant integrity | Category mismatch, prohibited goods, deceptive billing, evidence per website sentence | Underwriter or compliance |
| **Fabrikam Wealth** scam interdiction: a client is coached to move money to a "safe account" | Scams, sanctions and account protection | Scam typology, coaching, vulnerability, true sanctions hit | Scam intervention team (hold and call back); sanctions team |
| **Woodgrove Bank** agent-initiated checkout: a shopping agent's cart includes an add-on the shopper never asked for | Agentic checkout | Mandate match, out-of-scope items, manipulation by the page | The shopper (step-up) or the risk desk |

## Agenda at a glance

Full timings, including a half-day variant, are on the [agenda](./agenda.md) page.

| Block | Module | Format |
|---|---|---|
| Setup | [Prerequisites and setup](./prerequisites.md) | Hands-on |
| 1 | [Microsoft-Decision-1: typed questions, calibrated answers](./modules/01-decision-api.md) | Talk and lab |
| 2 | [The Agent Framework workflow](./modules/02-workflow.md) | Talk and lab |
| 3 | [Run it as a hosted agent](./modules/03-hosted-agent.md) | Lab |
| 4 | [Policy thresholds and human review](./modules/04-policy-human-review.md) | Lab |
| 5 | [Evaluate the decisions and the drafts](./modules/05-evaluate.md) | Lab |
| 6 | [Improve with Insights and the Agent Optimizer](./modules/06-improve.md) | Lab |
| 7 | [Govern the agent (coming soon)](./modules/07-govern.md) | Discussion |
| 8 | [Agent-initiated checkout with a card-network sandbox (coming soon)](./modules/08-checkout-sandbox.md) | Discussion |
| 9 | [From demo to production](./modules/09-demo-to-production.md) | Discussion |

## Ignite 2026 update

:::note[Update in progress]
The repo documents Microsoft-Decision-1 and was last tested in October 2026.[^readme] The update will:

- Move to **Microsoft-Decision-1.1**, now generally available, which is faster, adds image inputs and keeps the same price as the first model.[^bon-decision][^learn-decision] One dispute question will use a receipt or delivery photo.
- Align the Microsoft Entra token scope and the recommended regions with the current Learn guidance, and refresh the Agent Framework and Foundry SDK packages.[^learn-decision]
- Use the generally available Agent Insights surfaces and show the loop from Insights to the optimizer and back to evaluation.[^upd-insights][^learn-optimize]
- Rename the workflow's internal "Model Router" step and add a comparison with the Foundry model router product, which is a different thing.[^learn-router]
- Add a safety rubric for adverse-action wording and a human-annotation step for analyst labels.[^bon-improve]
- Add a governance module (toolbox tools over MCP, guardrails, outbound-domain controls, agent identity) and sign-in for the console.
- Add a module on agent-initiated checkout against a card network's sandbox.
:::

## Related labs

- [LTG1185: Build an AI customer support agent with Microsoft Foundry](/labs/w1-ltg1185-support-agent): another `azd`-deployed agent with evaluations; a good warm-up.
- [LAB663: Build smarter AI systems with model router and agent optimizer](/labs/w4-lab663-model-router-optimizer): the Foundry model router (compare with the workflow's own tier choice in module 2) and the optimizer used in module 6.
- [THR1001: Many domain agents, one governance model](/labs/w5-thr1001-domain-agents-governance): governance patterns for the coming governance module.

Other workshops on this site that pair well: *Operate and Govern Foundry* and *Microsoft IQ for Financial Services*.

[^readme]: Repo README: [README.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/README.md)
[^evaldoc]: Repo evaluation guide: [docs/EVALUATION.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/docs/EVALUATION.md)
[^azureyaml]: Repo azd project: [azure.yaml](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/azure.yaml#L16-L53)
[^arch]: Repo architecture guide: [docs/ARCHITECTURE.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/docs/ARCHITECTURE.md)
[^policy]: Repo confidence policy: [trust_fabric/policy.py](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/src/payments-trust-fabric/trust_fabric/policy.py)
[^bon-decision]: Microsoft Ignite 2026 Book of News, [Microsoft-Decision-1.1 now generally available](https://news.microsoft.com/events/ignite/2026/book-of-news/#microsoft-foundry-microsoft-decision-1-1-now-generally-available)
[^learn-decision]: Microsoft Learn, [Deploy and use Microsoft-Decision-1.1 in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-microsoft-decision)
[^upd-insights]: Azure Updates, [Generally Available: Agent insights in Microsoft Foundry](https://azure.microsoft.com/updates?id=581363)
[^learn-optimize]: Microsoft Learn, [Optimize agent instructions, skills, tools, and models](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
[^learn-router]: Microsoft Learn, [What is model router?](https://learn.microsoft.com/azure/foundry/openai/concepts/model-router)
[^bon-improve]: Microsoft Ignite 2026 Book of News, [Turning production experience into better agents](https://news.microsoft.com/events/ignite/2026/book-of-news/#microsoft-foundry-turning-production-experience-into-better-agents)
