---
title: "05 Model router (coming soon)"
sidebar_label: "05 Model router (coming soon)"
sidebar_position: 5
description: Route each request to the most cost-effective model that can answer it well, using Foundry model router. Today's notebook simulates routing; the update rebuilds it on the real service.
---

# 05 Model router (coming soon)

**Day 1 · 30 minutes today (demo), 40 minutes after the update (hands-on)**

:::note[Coming in the Ignite 2026 update]
This module is being rewritten. Today the repo has a notebook that **simulates** routing with a keyword classifier. The update will rebuild it on **model router**, which judges each request and sends it to a suitable model for you.[^router] The rest of this page describes what you can run today and what the new module will teach.
:::

## Learning objectives (after the update)

- Explain how model router picks a model per request, and the three **routing modes**: Balanced, Quality and Cost.[^router]
- Call model router two ways: with **Auto** (`model="auto"`, preview, nothing to deploy) and through your own **model router deployment** for production traffic.[^router][^configure]
- Use a model router deployment as the model for a Foundry agent, and read which model answered each request.
- Compare cost and quality against a single-model baseline on your own prompts before you switch, and set a **cost control** alert.[^router][^costcontrols]

## What you can run today

| Notebook | What it does |
|---|---|
| [`azure-ai-agents/13-model-router.ipynb`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/azure-ai-agents/13-model-router.ipynb) | Creates three prompt agents on `gpt-5.4-nano`, `gpt-5.4-mini` and `gpt-5.4`, classifies each wealth-management question with keywords, and sends it to the cheapest tier that should cope. Section 4 explains when to use a real model router deployment instead.[^nb13] |

The notebook is a useful way to show *why* routing matters (most banking FAQs don't need a frontier model), but the classifier is hand-written. It does not call model router.

## How it works

**One model name, many models behind it.** Model router is a Microsoft-trained routing model. You call a single name; it judges how demanding the request is and sends it to a small, fast model or a frontier model accordingly. The response's `model` field tells you which model answered.[^router]

**Routing modes set the trade-off.** **Balanced** (the default) picks the most cost-effective model within a small quality range of the best one; **Quality** always picks the best model; **Cost** accepts a wider quality band for lower spend.[^router]

**Auto or your own deployment.** Auto (preview) needs no deployment: set `model` to `auto` on your Foundry endpoint. Your own `model-router` deployment gives you dedicated rate limits, your own routing mode and model subset, and your own content filter, which is what most regulated workloads will want.[^router][^configure] Model router version `2025-11-18` is generally available, and support for the Responses API, which Foundry agents use, is generally available.[^router][^responsesga]

**Governance stays with you.** Admins choose which models a deployment may route to, and Azure Policy can enforce the approved subset; content filters are set once on the deployment and apply to all routed traffic.[^router]

```mermaid
flowchart LR
  Q1["Branch hours?"] --> MR[Model router deployment]
  Q2["Roth vs traditional IRA?"] --> MR
  Q3["Tax impact of rebalancing this portfolio"] --> MR
  MR -->|Balanced mode| S[Small fast model]
  MR --> M[Mid-size model]
  MR --> F[Frontier reasoning model]
```

## Steps

**Today:**

1. Deploy `gpt-5.4-mini` and `gpt-5.4-nano` alongside `gpt-5.4`, and set `MODEL_DEPLOYMENT_NAME_MINI` and `MODEL_DEPLOYMENT_NAME_NANO` in `.env`. The notebook skips any tier you haven't deployed.
2. Run `13-model-router.ipynb` and look at which tier each question was sent to.
3. Read section 4 and discuss what a keyword classifier gets wrong that a trained router would get right.

**After the update (planned):** deploy `model-router`, point a prompt agent at it, replay a mixed set of questions, compare cost and quality with a single-model baseline, then try Auto.

## FSI angle

**Northwind Payments** runs a cardholder support desk. Most questions are "Why was my card declined?" or "When will my refund arrive?", but some are chargeback disputes that need careful reasoning over scheme rules. Model router in Balanced mode sends the first kind to a small model and the second to a frontier model, behind one deployment that Northwind's risk team has limited to approved models. A cost-control budget alerts the team if monthly spend on the support agent passes its threshold.[^costcontrols]

## Check your understanding

1. What is the difference between today's notebook and model router?

   <details><summary>Answer</summary>The notebook uses hand-written keyword rules to choose among three agents. Model router is a trained routing model behind one endpoint that judges each request and picks among dozens of models, with routing modes, failover and governance.</details>

2. When would you choose your own model router deployment over Auto?

   <details><summary>Answer</summary>For production traffic: when you need dedicated rate limits, your own routing mode and approved model subset, a custom content filter, or Data Zone Standard processing.</details>

3. Before switching a production agent to model router, what should you measure?

   <details><summary>Answer</summary>Quality, cost and latency on your own prompts compared with your current single-model baseline, ideally with an evaluation set you also use for regression testing.</details>

## Learn more

- Hands-on now: [LAB663: Model router and agent optimizer](/labs/w4-lab663-model-router-optimizer)
- Ignite 2026 session: [LAB663](https://ignite.microsoft.com/en-US/sessions/LAB663)

[^router]: Microsoft Learn, What is model router?: https://learn.microsoft.com/azure/foundry/openai/concepts/model-router
[^configure]: Microsoft Learn, Deploy and configure model router: https://learn.microsoft.com/azure/foundry/openai/how-to/model-router-configure
[^responsesga]: Azure Updates, "Generally Available: Model router now supports the Responses API protocol in Microsoft Foundry": https://azure.microsoft.com/updates?id=581393
[^costcontrols]: Azure Updates, "Public Preview: Cost controls for model and agent spending in Microsoft Foundry": https://azure.microsoft.com/updates?id=581323
[^nb13]: `azure-ai-agents/13-model-router.ipynb`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/azure-ai-agents/13-model-router.ipynb
