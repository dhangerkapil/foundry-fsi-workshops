---
title: Agenda
sidebar_label: Agenda
sidebar_position: 2
---

# Agenda

The day follows the advisor's story: set up safely, meet each IQ on its own, then the team, durability, governance and the quality loop, and finish with Web IQ at batch scale. Module lengths are proposals for this workshop; the repo's own timings are for a 70-minute presenter demo and its rehearsal budgets.[^1][^2]

:::tip[Prepare the environment the day before]
Deploy at least a day ahead. The repo asks for the Work IQ tenant policy, each user's one-time consent and the Microsoft 365 story to be in place before the demo, and some audit records take hours to reach Microsoft Defender.[^3] Attendees work against the instructor's deployment or their own (see [Prerequisites and setup](./prerequisites.md)).
:::

## One-day agenda

| Day | Time block | Module | Format | Duration | Needs |
|---|---|---|---|---|---|
| 1 | 09:00–09:30 | [Overview](./index.md): the advisor's week, the four IQs, the architecture | Talk | 30 min | Nothing |
| 1 | 09:30–10:15 | [1. Set up safely](./modules/01-set-up-safely.md) | Demo and hands-on | 45 min | Azure (Owner) |
| 1 | 10:15–10:30 | Break | | 15 min | |
| 1 | 10:30–11:30 | [2. One agent, four IQs](./modules/02-one-agent-four-iqs.md) | Hands-on | 60 min | Azure; Fabric and a Microsoft 365 tenant for two of the four IQs |
| 1 | 11:30–12:00 | [3. Identity and consent](./modules/03-identity-and-consent.md) | Demo | 30 min | Microsoft 365 tenant |
| 1 | 12:00–12:45 | Lunch | | 45 min | |
| 1 | 12:45–13:45 | [4. The advisor team](./modules/04-the-advisor-team.md) | Hands-on | 60 min | Runs with what you have |
| 1 | 13:45–14:30 | [5. Durable by design](./modules/05-durable-by-design.md) | Hands-on | 45 min | Runs with what you have |
| 1 | 14:30–14:45 | Break | | 15 min | |
| 1 | 14:45–15:15 | [6. Govern it](./modules/06-govern-it.md) | Demo | 30 min | Microsoft 365 tenant for Purview and Defender |
| 1 | 15:15–15:45 | [7. Make it better](./modules/07-make-it-better.md) | Demo | 30 min | Azure |
| 1 | 15:45–16:45 | [8. Lab: Web IQ at scale](./modules/08-web-iq-at-scale.md) | Hands-on | 60 min | Azure only; the first steps run offline |
| 1 | 16:45–17:00 | Wrap-up and [clean-up](./prerequisites.md#clean-up) | Talk | 15 min | |

**Take-home and follow-up sessions:** [9. KYB entity verification (coming soon)](./modules/09-kyb-entity-verification.md), [10. Add-ons](./modules/10-add-ons.md) (the morning note on Azure Functions, the what-if analyst) and [11. Publish to Teams (coming soon)](./modules/11-publish-to-teams.md).

## Half-day variant (about 4 hours)

For an audience that wants the patterns, not the full governance story. The instructor deploys beforehand; attendees work on the shared deployment.

| Time block | Module | Format | Duration |
|---|---|---|---|
| 0:00–0:20 | [Overview](./index.md) and a tour of [Set up safely](./modules/01-set-up-safely.md) (read-through) | Talk | 20 min |
| 0:20–1:20 | [2. One agent, four IQs](./modules/02-one-agent-four-iqs.md) | Hands-on | 60 min |
| 1:20–1:30 | Break | | 10 min |
| 1:30–2:20 | [4. The advisor team](./modules/04-the-advisor-team.md) | Hands-on | 50 min |
| 2:20–3:00 | [5. Durable by design](./modules/05-durable-by-design.md) | Hands-on | 40 min |
| 3:00–3:40 | [8. Lab: Web IQ at scale](./modules/08-web-iq-at-scale.md), offline steps and the forecast | Hands-on | 40 min |
| 3:40–4:00 | Governance highlights from modules 3 and 6, and wrap-up | Talk | 20 min |

## Variant for a governance audience

For CISO, risk and compliance teams, swap modules 4 and 8 for a longer walk through [3. Identity and consent](./modules/03-identity-and-consent.md) and [6. Govern it](./modules/06-govern-it.md), and add the boundary-guard and reviewer tests from module 4. See [Responsible AI in financial services](/docs/responsible-ai-fsi) for the discussion guide.

## What each step takes when it runs

The repo's rehearsal runner checks every demo prompt against a time budget. Last verified on 2026-10-23 and 2026-10-25, for example:[^2]

| Step | Budget | Measured |
|---|---|---|
| The four-IQ client brief (W1) | 180 s | 107–132 s |
| A Foundry IQ question alone | 55 s | 31–39 s |
| A Fabric IQ question alone | 160 s | 93–122 s |
| Review packs for three clients with the crash test (W3) | 600 s | 307 s |

Plan for these waits in hands-on blocks: ask attendees to read the X-ray and the reviewer's verdict while answers stream.

[^1]: docs/DEMO-SCRIPT.md, "Run of show (about 70 minutes)": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/DEMO-SCRIPT.md#L35-L68
[^2]: docs/DEMO-RUNBOOK.md, "Last verified" and "Timing table": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/DEMO-RUNBOOK.md#L18-L57 and https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/DEMO-RUNBOOK.md#L145-L191
[^3]: docs/DEMO-RUNBOOK.md, "One-time setup" and "Before the demo": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/DEMO-RUNBOOK.md#L59-L107
