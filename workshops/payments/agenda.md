---
title: Agenda
sidebar_position: 2
---

# Agenda

The workshop runs as one day. The deployment takes about 10 to 20 minutes, so start it at the beginning and teach module 1 while it runs.[^readme] Modules 7 and 8 cover content that the Ignite 2026 update will add; until then, run them as guided discussions.

## 1-day agenda

| Day | Time | Module | Format | Duration |
|---|---|---|---|---|
| 1 | 09:00–09:30 | [Overview](./index.md): the decision pattern and why not an LLM for every decision | Talk | 30 min |
| 1 | 09:30–09:50 | [Prerequisites and setup](./prerequisites.md): sign in, `azd env new`, start `azd up` | Hands-on | 20 min |
| 1 | 09:50–10:35 | [Module 1: Microsoft-Decision-1](./modules/01-decision-api.md) | Talk and lab | 45 min |
| 1 | 10:35–10:50 | Break | | 15 min |
| 1 | 10:50–11:50 | [Module 2: The Agent Framework workflow](./modules/02-workflow.md) | Talk and lab | 60 min |
| 1 | 11:50–12:20 | [Module 3: Run it as a hosted agent](./modules/03-hosted-agent.md) | Lab | 30 min |
| 1 | 12:20–13:05 | Lunch | | 45 min |
| 1 | 13:05–13:35 | [Module 4: Policy thresholds and human review](./modules/04-policy-human-review.md) | Lab | 30 min |
| 1 | 13:35–14:20 | [Module 5: Evaluate the decisions and the drafts](./modules/05-evaluate.md) | Lab | 45 min |
| 1 | 14:20–14:50 | [Module 6: Improve with Insights and the Agent Optimizer](./modules/06-improve.md) | Lab | 30 min |
| 1 | 14:50–15:05 | Break | | 15 min |
| 1 | 15:05–15:35 | [Module 7: Govern the agent (coming soon)](./modules/07-govern.md) | Discussion | 30 min |
| 1 | 15:35–15:55 | [Module 8: Agent-initiated checkout with a card-network sandbox (coming soon)](./modules/08-checkout-sandbox.md) | Discussion | 20 min |
| 1 | 15:55–16:20 | [Module 9: From demo to production](./modules/09-demo-to-production.md) and wrap-up | Discussion | 25 min |
| 1 | 16:20–16:30 | Clean up (`azd down --purge`) | Hands-on | 10 min |

## Half-day variant

For a 3.5-hour session, deploy the environment before the session (or use one shared environment per table), and keep the evaluation module to the decision-path harness.

| Day | Time | Module | Format | Duration |
|---|---|---|---|---|
| 1 | 0:00–0:20 | [Overview](./index.md) | Talk | 20 min |
| 1 | 0:20–0:35 | [Prerequisites and setup](./prerequisites.md): confirm the console and `azd ai agent invoke` | Hands-on | 15 min |
| 1 | 0:35–1:15 | [Module 1: Microsoft-Decision-1](./modules/01-decision-api.md) | Talk and lab | 40 min |
| 1 | 1:15–2:00 | [Module 2: The Agent Framework workflow](./modules/02-workflow.md) | Talk and lab | 45 min |
| 1 | 2:00–2:10 | Break | | 10 min |
| 1 | 2:10–2:40 | [Module 4: Policy thresholds and human review](./modules/04-policy-human-review.md) | Lab | 30 min |
| 1 | 2:40–3:10 | [Module 5: Evaluate](./modules/05-evaluate.md) (`tools/evaluate.py` and the benchmark only) | Lab | 30 min |
| 1 | 3:10–3:25 | [Module 9: From demo to production](./modules/09-demo-to-production.md) | Discussion | 15 min |
| 1 | 3:25–3:30 | Clean up | Hands-on | 5 min |

## Delivery notes

- **Quota first.** Each deployment needs quota for Microsoft-Decision-1 and three GPT models (defaults: capacity 60 for the decision model; 50, 50 and 20 for the writers). Check quota a week before, or lower the capacities.[^readme]
- **Role assignments take minutes.** Until the agent identity's role takes effect, cases fail safe to human triage. Plan module 1 to cover that wait.[^deploy]
- **Evaluation runs cost tokens.** Use `--limit` options on the Foundry evaluation tools during the session.[^evaldoc]
- See the site's [delivery guide](/docs/delivery-guide) and [environment setup](/docs/environment-setup) for general logistics.

[^readme]: Repo README, Deploy to Azure: [README.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/README.md#deploy-to-azure)
[^deploy]: Repo deployment guide, Troubleshooting: [docs/DEPLOYMENT.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/docs/DEPLOYMENT.md#troubleshooting)
[^evaldoc]: Repo evaluation guide: [docs/EVALUATION.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/docs/EVALUATION.md)
