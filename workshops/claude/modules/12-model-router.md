---
title: "12 Model router with the Messages API (coming soon)"
sidebar_label: "12 Model router (coming soon)"
sidebar_position: 12
---

# 12 Model router with the Messages API (coming soon)

:::info[Planned module]
This module is planned for the Ignite 2026 update and has no notebooks yet. This page describes what it will teach and why.
:::

## What it will teach

How to let Foundry pick the Claude model per request while your code keeps the Anthropic Messages format, and how to decide whether that trade-off is acceptable for a regulated workload. You will:

1. Deploy model router and the Claude models it may route to, in the same Foundry resource.
2. Call the router through the Messages API with the `anthropic` SDK, then read the response's `model` field to see which model answered.
3. Point Claude Code or the Claude Agent SDK at a model router deployment.
4. Compare cost and quality against a fixed-model baseline on your own evaluation set.
5. Write down the hosting and data-processing consequences before recommending it.

## Why it matters

**Public preview at Ignite 2026.** Model router now accepts Messages API requests in public preview, so Messages-based applications and coding tools get automatic model selection without changing request format.[^1] The Anthropic SDK, Claude Code and the Claude Agent SDK can all call it on the resource endpoint `https://<resource>.services.ai.azure.com/anthropic/v1/messages`; there is no project endpoint for this API.[^2][^3]

**The routing caveat.** Read this before anything else:

- Only Claude models answer Messages requests through the router, and each must be **deployed in the same Foundry resource** as a **Global Standard** deployment of the version listed in the router's supported models table.[^2][^4]
- The Foundry portal selects the **Azure-hosted version (2)** by default, and **model router doesn't use it**. The router routes to the version in its supported models table; Learn's setup steps use version 1, hosted on Anthropic infrastructure.[^5][^3]
- A model router deployment of type **Data Zone Standard** never selects a Claude model.[^6]

For a financial-services team, that means routing Claude through the router today sends those requests to Anthropic-hosted, Global Standard deployments, not to the Azure-hosted, Data Zone Standard (US) deployments you may have chosen for residency reasons in [00 Setup](./00-setup.md). Microsoft Learn compares the data-processing and residency differences between the two hosting options.[^7]

```mermaid
flowchart LR
    App["App / Claude Code / Agent SDK"] -->|"Messages API"| MR["Model router deployment<br/>(Global Standard)"]
    MR --> V1["Claude deployments, router-supported version<br/>Global Standard, same resource"]
    MR -.->|"not used"| V2["Azure-hosted version 2 deployments"]
    MR -.->|"never selects Claude"| DZ["Data Zone Standard router"]
```

**Use a deployment, not Auto, for coding agents.** Coding agents send many large requests and need the higher rate limits of a dedicated model router deployment.[^3]

## FSI angle

Contoso Bank runs an internal assistant where most questions are simple FAQs and a few are complex credit questions. Routing could send simple questions to a smaller Claude model and complex ones to a larger one. The module's exercise is to measure the saving on a synthetic question set and then take the result to the risk team together with the hosting caveat above, because the cheaper path may not meet the bank's data-processing requirements.

## Related

- Lab: [LAB663: Build smarter AI systems with model router and agent optimizer](/labs/w4-lab663-model-router-optimizer)
- Earlier modules: [05 Model behaviour and cost](./05-model-behaviour.md), [08 Claude Agent SDK](./08-claude-agent-sdk.md)

## Check your understanding

1. You deployed a Claude model and a model router in the same resource, but the router never picks Claude. Give three possible causes.

   <details><summary>Answer</summary>

   The Claude deployment uses the Azure-hosted version 2 that the portal selects by default; the router deployment is Data Zone Standard; or your router's model subset doesn't include the Claude model. Also check that requests name the router deployment, not the Claude model.

   </details>

2. Why might a bank that chose Azure-hosted Data Zone Standard (US) Claude deployments decline to use the router for Claude today?

   <details><summary>Answer</summary>

   The router routes Claude only to Global Standard deployments of its supported version, not to Azure-hosted version 2 deployments, so routed requests may not meet the residency and data-processing choices the bank made.

   </details>

[^1]: Azure Updates, [Public Preview: Use the Messages API with model router in Microsoft Foundry](https://azure.microsoft.com/updates?id=581383) (23 November 2026).
[^2]: Microsoft Learn, [Call model router with Responses, Chat Completions, or Messages: Use the Messages API](https://learn.microsoft.com/azure/foundry/openai/how-to/model-router-apis#use-the-messages-api).
[^3]: Microsoft Learn, [Use model router with agents, agent frameworks, and coding tools: Claude Agent SDK and Claude Code](https://learn.microsoft.com/azure/foundry/openai/how-to/model-router-agents#claude-agent-sdk-and-claude-code).
[^4]: Microsoft Learn, [Supported models, regions, and versions for model router](https://learn.microsoft.com/azure/foundry/openai/concepts/model-router-models#supported-models).
[^5]: Microsoft Learn, [Deploy and configure model router: Add Claude models](https://learn.microsoft.com/azure/foundry/openai/how-to/model-router-configure#add-claude-models).
[^6]: Microsoft Learn, [Troubleshoot model router: Claude models](https://learn.microsoft.com/azure/foundry/openai/how-to/model-router-troubleshoot#claude-models).
[^7]: Microsoft Learn, [Compare hosting options for Claude models in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/claude-models-hosting-comparison).
