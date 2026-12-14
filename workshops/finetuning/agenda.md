---
title: Agenda
sidebar_position: 2
---

# Agenda

The workshop runs in four formats: the full two days, an optional Day 3 for the Engineer path, a one-day cut and a two-hour executive briefing. All times are local and include breaks.[^agenda]

One rule applies to every format: **nobody waits for training in the room.** The facilitator trains the models about 72 hours before the event, because even a small job takes hours. Microsoft Learn's own SFT cost example runs for 2 hours 15 minutes.[^cost] Participants still submit their own small job to learn the steps, then compare against the pre-trained model.

## Before the event

| When | Who | What | Page |
|---|---|---|---|
| 3 weeks before | Facilitator and customer admin | Request roles and quota for every team project | [Prerequisites](./prerequisites.md) |
| 72 hours before | Facilitator | Start the pre-training jobs and create the fallback deployments | Facilitator runbook |
| 1 day before | Facilitator | Run every pre-check (deployments ready, evidence present, quota confirmed) | Facilitator runbook |
| Self-paced, 60–90 min | Every participant | Module 0 setup and readiness, then read M1 | [Prerequisites](./prerequisites.md), [M1](./modules/01-when-to-fine-tune.md) |

## Two-day workshop

### Day 1: foundations and the two patterns

| Day | Time | Module | Format | Duration |
|---|---|---|---|---|
| 1 | 09:00 | Welcome, outcomes, choose Track A or B | Talk | 20 min |
| 1 | 09:20 | [M1 When to fine-tune, and when not](./modules/01-when-to-fine-tune.md) | Talk and examples | 45 min |
| 1 | 10:05 | [M2 Training types and where they run](./modules/02-training-types.md) | Talk and diagrams | 60 min |
| 1 | 11:05 | Break | | 15 min |
| 1 | 11:20 | [Lab 0 Evaluate first](./modules/04-lab0-evaluate-first.md) | Hands-on | 70 min |
| 1 | 12:30 | Lunch | | 45 min |
| 1 | 13:15 | [Lab 1 Document-to-data extraction](./modules/05-lab1-extraction.md) | Hands-on | 105 min |
| 1 | 15:00 | Break | | 15 min |
| 1 | 15:15 | [Lab 2 Closed-label coding](./modules/06-lab2-taxonomy-coding.md), then the [RFT variant](./modules/07-lab2-rft-variant.md) as a demo | Hands-on and demo | 90 min |
| 1 | 16:45 | Results wall: each team posts its before/after numbers ([Reading the evidence](./modules/03-reading-the-evidence.md)) | Group | 30 min |
| 1 | 17:15 | Close | | |

### Day 2: workflows, MAI, serving, governance, decision

| Day | Time | Module | Format | Duration |
|---|---|---|---|---|
| 2 | 09:00 | Recap of Day 1 evidence | Group | 15 min |
| 2 | 09:15 | Lab 3 workflow labs in parallel rooms. Track A: [3A disputes](./modules/08-lab3a-disputes.md) and [3B settlement exceptions](./modules/09-lab3b-settlement.md). Track B: [3C complaints](./modules/10-lab3c-complaints.md) and [3D claims](./modules/11-lab3d-claims.md) | Hands-on | 120 min |
| 2 | 11:15 | Break | | 15 min |
| 2 | 11:30 | [Lab 4 MAI reinforcement fine-tuning for code repair](./modules/12-lab4-mai-rft.md) | Hands-on and demo | 60 min |
| 2 | 12:30 | Lunch | | 45 min |
| 2 | 13:15 | [Lab 5 Serving choices and the break-even](./modules/13-lab5-serving.md) | Hands-on and demo | 60 min |
| 2 | 14:15 | [M3 Governance and risk clinic](./modules/14-m3-governance.md) | Talk and discussion | 45 min |
| 2 | 15:00 | Break | | 15 min |
| 2 | 15:15 | [Capstone: priced decision record and MVP plan](./modules/15-capstone.md) | Team work | 75 min |
| 2 | 16:30 | Readouts and next steps | Group | 30 min |
| 2 | 17:00 | Close | | |

In Lab 3, each team runs one workflow lab and reads the other lab's evidence pack. A team that finishes early runs the second lab.

## Optional Day 3: preview lanes (Engineer path)

Run Day 3 only when preview access is approved for the delivery project. Programmed Training requires explicit access approval.[^pt]

| Day | Time | Module | Format | Duration |
|---|---|---|---|---|
| 3 | 09:00 | [Programmed Training (preview): grounded extraction](./modules/16-day3-programmed-training.md) | Hands-on, offline first | 120 min |
| 3 | 11:00 | Break | | 15 min |
| 3 | 11:15 | DPO and LLM-judge reinforcement recipes[^dpo] | Demo and discussion | 75 min |
| 3 | 12:30 | Lunch | | 45 min |
| 3 | 13:15 | Agentic RFT, from the public `microsoft-foundry/fine-tuning` reference repository[^ref] | Demo | 90 min |
| 3 | 14:45 | The legacy OpenAI fine-tuning lane, for subscriptions that still qualify[^retire] | Talk | 45 min |
| 3 | 15:30 | Close | | |

## One-day cut

Use this when the customer can give only one day. Track choice still applies.

| Day | Time | Module | Format | Duration |
|---|---|---|---|---|
| 1 | 09:00 | Welcome and track choice | Talk | 15 min |
| 1 | 09:15 | [M1](./modules/01-when-to-fine-tune.md) and [M2](./modules/02-training-types.md), condensed | Talk | 60 min |
| 1 | 10:15 | Break | | 15 min |
| 1 | 10:30 | [Lab 0 Evaluate first](./modules/04-lab0-evaluate-first.md) | Hands-on | 75 min |
| 1 | 11:45 | Lunch | | 45 min |
| 1 | 12:30 | [Lab 1](./modules/05-lab1-extraction.md) **or** [Lab 2](./modules/06-lab2-taxonomy-coding.md) (team chooses) | Hands-on | 105 min |
| 1 | 14:15 | Break | | 15 min |
| 1 | 14:30 | [Lab 4](./modules/12-lab4-mai-rft.md) as a demo | Demo | 30 min |
| 1 | 15:00 | [Capstone](./modules/15-capstone.md), shortened to the decision table and MVP thresholds | Team work | 60 min |
| 1 | 16:00 | Readouts and close | Group | |

## Two-hour executive briefing (half-day slot)

No hands-on work. The facilitator drives every demo from saved evidence. Fits a half-day slot with time for discussion.

| Minutes | Module | Format |
|---|---|---|
| 0–25 | [M1](./modules/01-when-to-fine-tune.md): when fine-tuning pays, and when prompting, retrieval or Agent Optimizer is enough | Talk |
| 25–60 | Live before/after evidence demo: a scorecard, the paired interval, and one workflow's priced decision ([Reading the evidence](./modules/03-reading-the-evidence.md), [Lab 3A](./modules/08-lab3a-disputes.md)) | Demo |
| 60–80 | MAI models: what is self-service today and what needs an engagement ([Lab 4](./modules/12-lab4-mai-rft.md)) | Talk |
| 80–105 | The decision framework: capstone record, governance and the 12-week MVP ([Capstone](./modules/15-capstone.md), [M3](./modules/14-m3-governance.md)) | Talk |
| 105–120 | Questions and next steps | Discussion |

[^agenda]: Workshop repository, [`docs/AGENDA.md`](https://github.com/dhangerkapil/foundry-compute-finetuning/blob/8f1e51dc1040f1b9138317bfd23341af7e8b332f/docs/AGENDA.md).
[^cost]: Microsoft Learn, Manage fine-tuning costs in Microsoft Foundry: https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management
[^pt]: Microsoft Learn, What is Programmed Training (preview)?: https://learn.microsoft.com/azure/foundry/fine-tuning/programmed-training/overview
[^dpo]: Microsoft Learn, Fine-tune a model with direct preference optimization: https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning-direct-preference-optimization
[^ref]: microsoft-foundry/fine-tuning (MIT), pinned at commit 295bda3: https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6
[^retire]: Microsoft Learn, Model retirement schedule: https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule
