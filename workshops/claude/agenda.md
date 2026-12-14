---
title: Agenda
sidebar_label: Agenda
sidebar_position: 2
---

# Agenda

The workshop runs as two full days at the durations in the repo's lab catalogue: 36 notebooks, about 14.8 hours of hands-on time, plus 30 minutes of setup.[^1] Notebooks are numbered 01 to 36 across the whole repo, so the number alone gives the running order.[^2] Times below are a suggested local-time plan; adjust breaks to your venue.

:::tip
Run [prerequisites and setup](./prerequisites.md) at least two days before delivery. The facilitator guide treats capacity and role assignment as T-14 and T-2 tasks, not day-of tasks.[^3]
:::

## Two-day agenda

### Day 1: Call Claude well

| Time | Module | Format | Duration |
| --- | --- | --- | --- |
| 08:30–08:45 | Welcome, housekeeping, repo clone | Facilitator talk | 15 min |
| 08:45–09:15 | [00 Setup and preflight](./modules/00-setup.md) | Hands-on | 30 min |
| 09:15–10:35 | [01 Messages API](./modules/01-messages-api.md) — notebooks 01–05 | Hands-on | 80 min |
| 10:35–10:50 | Break | — | 15 min |
| 10:50–12:00 | [02 Prompting and context](./modules/02-prompting-and-context.md) — notebooks 06–09 | Hands-on | 70 min |
| 12:00–12:45 | Lunch | — | 45 min |
| 12:45–14:35 | [03 Structured outputs](./modules/03-structured-outputs.md) — notebooks 10–13 | Hands-on | 110 min |
| 14:35–14:50 | Break | — | 15 min |
| 14:50–16:15 | [04 Documents and citations](./modules/04-documents-and-citations.md) — notebooks 14–17 | Hands-on | 85 min |
| 16:15–17:10 | [05 Model behaviour](./modules/05-model-behaviour.md), part 1 — notebooks 18–19 | Hands-on | 55 min |
| 17:10–17:20 | Day 1 wrap | Discussion | 10 min |

### Day 2: Build agents

| Time | Module | Format | Duration |
| --- | --- | --- | --- |
| 08:30–08:40 | Recap and capacity check | Facilitator talk | 10 min |
| 08:40–09:40 | [05 Model behaviour](./modules/05-model-behaviour.md), part 2 — notebooks 20–21 | Hands-on | 60 min |
| 09:40–11:25 | [06 Tool use](./modules/06-tool-use.md) — notebooks 22–25 | Hands-on | 105 min |
| 11:25–11:40 | Break | — | 15 min |
| 11:40–12:30 | [07 Safety and evaluation](./modules/07-safety-and-evaluation.md), part 1 — notebooks 26–27 | Hands-on | 50 min |
| 12:30–13:15 | Lunch | — | 45 min |
| 13:15–14:05 | [07 Safety and evaluation](./modules/07-safety-and-evaluation.md), part 2 — notebooks 28–29 | Hands-on | 50 min |
| 14:05–16:10 | [08 Claude Agent SDK](./modules/08-claude-agent-sdk.md) — notebooks 30–33 | Hands-on | 125 min |
| 16:10–16:25 | Break | — | 15 min |
| 16:25–18:05 | [09 Foundry Agent Service](./modules/09-foundry-agent-service.md) — notebooks 34–36 | Hands-on, facilitator pre-provisioned | 100 min |
| 18:05–18:15 | Wrap, take-home and feedback | Discussion | 10 min |

Day 2 is long at catalogue durations. To finish by about 17:45, run notebook 36 (a deep-dive notebook whose hosted agents the facilitator deploys in advance) as a facilitator-led walkthrough instead of a hands-on exercise.[^4]

Keep the Agent SDK segment continuous. A cold Agent SDK session costs far more input tokens than a warm one, and the prompt cache it relies on lasts five minutes, so a break makes the room cold again.[^1]

## Half-day variant (golden path)

The repo's facilitator guide documents a measured half-day format covering notebooks 01–13 and 22–25. The other notebooks are self-paced take-home material. Segment durations are compressed against the catalogue.[^3]

| Time | Segment | Duration |
| --- | --- | --- |
| 0:00 | Welcome, housekeeping, repo clone (includes the "no API key set" check) | 15 min |
| 0:15 | [00 Setup and preflight](./modules/00-setup.md) | 30 min |
| 0:45 | [01 Messages API](./modules/01-messages-api.md) — notebooks 02–05 | 25 min |
| 1:10 | Break | 10 min |
| 1:20 | [02 Prompting and context](./modules/02-prompting-and-context.md) — notebooks 06–09 | 40 min |
| 2:00 | [06 Tool use](./modules/06-tool-use.md) — notebooks 22–25 | 45 min |
| 2:45 | Break | 10 min |
| 2:55 | [03 Structured outputs](./modules/03-structured-outputs.md) — notebooks 10–13 | 45 min |
| 3:40 | Wrap and Q&A | 15 min |
| | **Total** | **3 h 55 min** plus a 15-minute buffer |

## One-day variant

A suggested one-day plan: the half-day golden path in the morning, then safety and Foundry agents in the afternoon. Notebook 36 is left as a facilitator demo or take-home.

| Block | Segment | Format | Duration |
| --- | --- | --- | --- |
| Morning | Half-day golden path, as above | Hands-on | 3 h 55 min |
| Lunch | — | — | 45 min |
| Afternoon 1 | [07 Safety and evaluation](./modules/07-safety-and-evaluation.md) — notebooks 26–29 | Hands-on | 100 min |
| Break | — | — | 15 min |
| Afternoon 2 | [09 Foundry Agent Service](./modules/09-foundry-agent-service.md) — notebooks 34–35 | Hands-on, facilitator pre-provisioned | 60 min |
| Close | Wrap and next steps | Discussion | 15 min |

## Planned modules

These modules are designed for the Ignite 2026 update and are not in the timetable yet: [10 Foundry IQ](./modules/10-foundry-iq.md), [11 Toolbox in production](./modules/11-toolbox-in-production.md), [12 Model router](./modules/12-model-router.md), [13 Foundry evaluators](./modules/13-foundry-evaluators.md), [14 Governance](./modules/14-governance.md), [15 Multi-model with Agent Framework](./modules/15-multi-model-agent-framework.md) and the [dispute-desk capstone](./modules/16-capstone-dispute-desk.md). Durations will be published with the update.

[^1]: Repo [README.md](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/README.md) (Learning path and "The capacity problem, stated plainly").
[^2]: Repo [config/lab-catalog.yaml](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/config/lab-catalog.yaml) (module durations).
[^3]: Repo [docs/facilitator/README.md](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/docs/facilitator/README.md) (T-14 to T-0 checklist and "Timing table - half-day format").
[^4]: Repo [notebooks_src/09-foundry-agent-service/36-hosted-claude-agent.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/09-foundry-agent-service/36-hosted-claude-agent.py) (tier "Deep dive"; "Ask the facilitator to deploy both hosted-agent implementations once").
