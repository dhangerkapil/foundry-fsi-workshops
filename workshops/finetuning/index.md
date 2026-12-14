---
title: Fine-tuning and Model Customization
sidebar_label: Overview
sidebar_position: 1
---

<img class="workshop-banner" src="/foundry-fsi-workshops/img/ws-finetuning.svg" alt="" />

Learn which steps of a financial-services workflow are worth fine-tuning in Microsoft Foundry, and prove it with numbers. Every fine-tuning lab scores the same base model, with no fine-tuning, against the tuned model on the same frozen test set, and reports the paired difference with a 95% confidence interval.[^readme] "No significant difference" is treated as a valid, useful answer.

:::info[At a glance]
**Duration:** 2 days, plus an optional Day 3 (one-day and two-hour formats also available) ·
**Level:** 300–400 ·
**Audience:** ML engineers, data scientists, solution engineers, and model-risk and compliance teams ·
**Format:** concept sessions, hands-on notebooks with saved evidence, a governance clinic and a team capstone ·
**Source repo:** [dhangerkapil/foundry-compute-finetuning](https://github.com/dhangerkapil/foundry-compute-finetuning)
:::

## What you will build

- A **baseline-first evaluation** of a model on 77 banking intents, with a submitted supervised fine-tuning (SFT) job and a before/after evidence pack.[^lab00]
- A **document-to-JSON extractor** and a **closed-label coder** for your track, each compared with the untuned base model on the same frozen test set and a small realistic set.[^lab01][^lab02]
- A **workflow pipeline** (card disputes, settlement exceptions, complaints or claims) where models only extract and code, fixed code computes regulatory clocks and flags, and people make every decision.[^lab03a]
- A read-through of a **reinforcement fine-tuning (RFT)** experiment with an executable unit-test grader on a Microsoft AI (MAI) code model.[^lab04]
- A **serving-cost break-even** between per-token serverless hosting and per-GPU-hour Managed Compute.[^lab05]
- A **priced decision record** and a 12-week MVP plan, reviewed through a model-risk lens.[^capstone]

## Who it is for

The workshop offers three paths.[^agenda]

| Path | Who | What they do |
|---|---|---|
| Observer | Business owners, operations leaders, risk and compliance | Follow the demos, read the evidence packs, complete the capstone |
| Builder (default) | Developers, analysts, solution engineers | Run the prepared notebooks cell by cell; needs an Azure sign-in and basic Python |
| Engineer | ML engineers and data scientists | Also change data, settings and graders, and try the preview lanes; needs Python and Git |

Teams choose **Track A** (payments and capital markets) or **Track B** (banking and insurance). Both tracks get the same lab time and the same scorecard.

## Financial-services scenarios

All companies and data are fictional or public. No model in this workshop decides credit, underwriting, pricing, claims, AML or sanctions outcomes.[^readme]

- **Woodgrove Bank** routes contact-center messages by intent (Lab 0, on the public Banking77 dataset[^b77]) and repairs small fee-calculation functions with RFT (Lab 4).
- **Contoso Payments** (Track A) turns card-dispute letters and custodian settlement messages into checked records, codes them, and sends investigate-only tickets to the right team (Labs 1, 2, 3A and 3B).
- **Fabrikam Insurance** (Track B) codes complaints to a product and issue, flags possible regulatory notices, and prepares first-notice-of-loss and broker-submission tickets for human reviewers (Labs 1, 2, 3C and 3D). Its evidence packs feed the governance clinic.

## Agenda at a glance

See the full [agenda](./agenda.md) for times and the shorter formats, and [prerequisites and setup](./prerequisites.md) for Module 0.

| When | Session | Page |
|---|---|---|
| Before the event | Module 0: setup and readiness (60–90 min, self-paced) | [Prerequisites](./prerequisites.md) |
| Day 1 | M1 When to fine-tune | [Module 1](./modules/01-when-to-fine-tune.md) |
| Day 1 | M2 Training types and where they run | [Module 2](./modules/02-training-types.md) |
| Day 1 | Reading the evidence (results wall) | [Module 3](./modules/03-reading-the-evidence.md) |
| Day 1 | Lab 0 Evaluate first (Banking77) | [Module 4](./modules/04-lab0-evaluate-first.md) |
| Day 1 | Lab 1 Document-to-data extraction | [Module 5](./modules/05-lab1-extraction.md) |
| Day 1 | Lab 2 Closed-label coding, and the RFT variant demo | [Module 6](./modules/06-lab2-taxonomy-coding.md), [Module 7](./modules/07-lab2-rft-variant.md) |
| Day 2 | Lab 3A Disputes · 3B Settlement exceptions (Track A) | [Module 8](./modules/08-lab3a-disputes.md), [Module 9](./modules/09-lab3b-settlement.md) |
| Day 2 | Lab 3C Complaints · 3D Claims and submissions (Track B) | [Module 10](./modules/10-lab3c-complaints.md), [Module 11](./modules/11-lab3d-claims.md) |
| Day 2 | Lab 4 MAI reinforcement fine-tuning for code repair | [Module 12](./modules/12-lab4-mai-rft.md) |
| Day 2 | Lab 5 Serving choices and the cost break-even | [Module 13](./modules/13-lab5-serving.md) |
| Day 2 | M3 Governance and risk clinic | [Module 14](./modules/14-m3-governance.md) |
| Day 2 | Capstone: priced decision record | [Module 15](./modules/15-capstone.md) |
| Day 3 (optional) | Programmed Training and other preview lanes | [Module 16](./modules/16-day3-programmed-training.md) |
| Coming soon | From agent insights to training data | [Module 17](./modules/17-agent-insights-to-training-data.md) |

## Ignite 2026 update

:::note[Update in progress]
The workshop is already current with the main Microsoft Foundry training announcements: Managed Compute (now generally available)[^mcga], LoRA adapter serving (preview)[^adapter], Programmed Training (preview)[^pt], the Developer training tier, and Agent Optimizer as a rung on the decision ladder.[^ft-overview] The update will:

- make every participant path run without maintainer-only build tooling, and add a Linux or dev-container setup path alongside Windows;
- add a project **cost control** (preview) as a budget or block on training and evaluation spend, next to the workshop's own spend guidance[^costctl];
- add a module that turns **agent insights** and evaluations into SFT or RFT training data[^insights];
- extend Lab 5 with **model router using your own deployments** (preview), to test routing between a smaller deployment and a larger fallback model (whether a fine-tuned deployment can take part is unverified; see Lab 5)[^router];
- add a safety and quality check of tuned deployments with the updated **guardrails** experience (preview) in the governance clinic[^guardrails];
- refresh the Python client libraries, re-check preview naming and API versions, and state which comparator models each run uses.
:::

## Related labs

- [LAB661: Continuous improvement for agents](/labs/w4-lab661-continuous-improvement): the evaluate, observe and improve loop that the "agent insights to training data" module builds on.
- [LAB663: Model router and agent optimizer](/labs/w4-lab663-model-router-optimizer): the routing and optimizer rungs that come before, and after, fine-tuning.

[^readme]: Workshop repository, [`README.md`](https://github.com/dhangerkapil/foundry-compute-finetuning/blob/8f1e51dc1040f1b9138317bfd23341af7e8b332f/README.md).
[^agenda]: Workshop repository, [`docs/AGENDA.md`](https://github.com/dhangerkapil/foundry-compute-finetuning/blob/8f1e51dc1040f1b9138317bfd23341af7e8b332f/docs/AGENDA.md).
[^lab00]: Workshop repository, [`docs/labs/lab00.md`](https://github.com/dhangerkapil/foundry-compute-finetuning/blob/8f1e51dc1040f1b9138317bfd23341af7e8b332f/docs/labs/lab00.md).
[^lab01]: Workshop repository, [`docs/labs/lab01.md`](https://github.com/dhangerkapil/foundry-compute-finetuning/blob/8f1e51dc1040f1b9138317bfd23341af7e8b332f/docs/labs/lab01.md).
[^lab02]: Workshop repository, [`docs/labs/lab02.md`](https://github.com/dhangerkapil/foundry-compute-finetuning/blob/8f1e51dc1040f1b9138317bfd23341af7e8b332f/docs/labs/lab02.md).
[^lab03a]: Workshop repository, [`docs/labs/lab03a.md`](https://github.com/dhangerkapil/foundry-compute-finetuning/blob/8f1e51dc1040f1b9138317bfd23341af7e8b332f/docs/labs/lab03a.md).
[^lab04]: Workshop repository, [`docs/labs/lab04.md`](https://github.com/dhangerkapil/foundry-compute-finetuning/blob/8f1e51dc1040f1b9138317bfd23341af7e8b332f/docs/labs/lab04.md).
[^lab05]: Workshop repository, [`docs/labs/lab05.md`](https://github.com/dhangerkapil/foundry-compute-finetuning/blob/8f1e51dc1040f1b9138317bfd23341af7e8b332f/docs/labs/lab05.md).
[^capstone]: Workshop repository, [`docs/capstone/decision-record.md`](https://github.com/dhangerkapil/foundry-compute-finetuning/blob/8f1e51dc1040f1b9138317bfd23341af7e8b332f/docs/capstone/decision-record.md).
[^b77]: Casanueva et al., "Efficient Intent Detection with Dual Sentence Encoders", 2020: https://arxiv.org/abs/2003.04807 · Dataset card (CC BY 4.0): https://huggingface.co/datasets/PolyAI/banking77
[^ft-overview]: Microsoft Learn, Training in Microsoft Foundry: https://learn.microsoft.com/azure/foundry/fine-tuning/overview
[^mcga]: Microsoft Foundry Blog, Serve open models in production with Foundry Managed Compute (20 Nov 2026): https://devblogs.microsoft.com/foundry/managed-compute-ga/
[^adapter]: Microsoft Learn, Adapter deployments for managed compute: https://learn.microsoft.com/azure/foundry/concepts/adapter-deployment-overview
[^pt]: Azure Updates, Public Preview: Programmed Training in Microsoft Foundry: https://azure.microsoft.com/updates?id=581713
[^costctl]: Microsoft Learn, Cost controls overview (preview): https://learn.microsoft.com/azure/foundry/concepts/cost-controls
[^insights]: Azure Updates, Generally Available: Agent insights in Microsoft Foundry: https://azure.microsoft.com/updates?id=581363
[^router]: Azure Updates, Public Preview: Use your model deployments with model router in Microsoft Foundry: https://azure.microsoft.com/updates?id=581388
[^guardrails]: Azure Updates, Public Preview: Updated Guardrails experience in Microsoft Foundry: https://azure.microsoft.com/updates?id=581338
