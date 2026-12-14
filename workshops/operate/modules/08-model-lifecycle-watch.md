---
title: "8. Model lifecycle watch"
sidebar_label: "8. Model lifecycle watch"
sidebar_position: 8
---

# 8. Model lifecycle watch

**Track:** FinOps and governance · **Format:** demo · **Time:** 15 minutes · **Reference tool:** [dhangerkapil/foundry-model-catalog-watcher](https://github.com/dhangerkapil/foundry-model-catalog-watcher)

## Learning objectives

- Explain why "a new model is deployable in our region" needs a polling control rather than a notification feed.
- Run the watcher to create a baseline, then report new models by publisher and region.
- Use the pricing cross-check to flag models that are deployable but have no published price.
- Turn the watcher's output into a model-risk control together with Azure Policy.

## What you build

A baseline of the Foundry model catalog for the regions you deploy into, and a repeatable check that reports what changed, optionally to a webhook or email.

**Files used**

- [`Watch-FoundryModels.ps1`](https://github.com/dhangerkapil/foundry-model-catalog-watcher/blob/224be1773b4d18f26e92ff6e9bdf8108cfc1755c/Watch-FoundryModels.ps1)
- [`README.md`](https://github.com/dhangerkapil/foundry-model-catalog-watcher/blob/224be1773b4d18f26e92ff6e9bdf8108cfc1755c/README.md)
- [`.github/workflows/watch.yml`](https://github.com/dhangerkapil/foundry-model-catalog-watcher/blob/224be1773b4d18f26e92ff6e9bdf8108cfc1755c/.github/workflows/watch.yml): a starter scheduled workflow

## How it works

**No push feed, so poll and compare.** The README tested the obvious candidates (Foundry Notification Center, Azure Service Health alerts, Azure OpenAI webhooks and the Azure Updates RSS feed) and found that each answers a different question. What works is to poll the catalog on a schedule and diff it against a stored baseline[^why]. That finding reflects the author's tests in 2026; check for new notification options before you rely on it.

**One ARM endpoint.** The script calls the per-region model catalog, `GET .../providers/Microsoft.CognitiveServices/locations/{region}/models`. The fields that matter are the publisher (`model.format`), name and version, `lifecycleStatus`, the creation date, the retirement date (`deprecation.inference`) and the deployment types (`skus`)[^how]. Learn documents the same Models - List operation[^models-list].

**Two caveats.** The catalog is per region, so poll every region you deploy into. Entries repeat once per account kind, so the script deduplicates on `region|provider|name|version`; in one test that collapsed 320 raw entries to 107 distinct models[^caveats].

**Is it priced?** `-IncludePricing` checks each new model against the Azure Retail Prices API and gives it a `PriceStatus`: `Priced`, `NoMeterForVersion` or `NoFamilyMeters` (coverage gaps), `BilledOutsideRetailAPI` (Anthropic, expected), `UnknownPublisher` or `LookupFailed`. Matching is scoped to the publisher's product family first, to avoid confident wrong matches[^pricing]. This matters for cost controls too: Learn notes that a model with no price in that region yet, such as a newly released model, isn't counted by a spending budget[^costctl-ts].

**From alert to control.** The README's own advice for regulated environments: "A model we have not assessed is now deployable in our region" is a control, not a newsletter. Feed the output to a review queue, and pair it with Azure Policy restricting which models can be deployed[^extend]. The built-in policy *Foundry model deployments should only use approved models* disables **Deploy** in the catalog for anything not on the allow-list[^policy].

```mermaid
flowchart LR
  CAT["ARM model catalog<br/>per region"] --> W["Watch-FoundryModels.ps1<br/>dedupe, diff baseline"]
  W --> STATE["model-watch-state.json"]
  W -- "-IncludePricing" --> RP["Retail Prices API"]
  W --> Q["Review queue<br/>webhook or email"]
  Q --> POL["Azure Policy allow-list<br/>updated after review"]
```

## Steps

1. Create the baseline (first run reports nothing)[^quick]:

   ```powershell
   .\Watch-FoundryModels.ps1 -Regions eastus2 -Providers OpenAI,Anthropic
   ```

2. Run it again later; it reports only what's new since the baseline[^quick].
3. Add the pricing cross-check[^pricing]:

   ```powershell
   .\Watch-FoundryModels.ps1 -Regions eastus2 -IncludePricing
   ```

4. Send the result to a webhook, or keep the objects for your own pipeline[^alerting]:

   ```powershell
   .\Watch-FoundryModels.ps1 -Regions eastus2 -WebhookUrl https://example.internal/alerts -Quiet
   ```

5. Schedule it daily. The README lists an Azure Automation runbook with a managed identity holding Reader, a timer-triggered Azure Function, or a scheduled GitHub Actions or Azure DevOps pipeline with OIDC federated credentials[^unattended].

:::caution[Known issue]
The starter GitHub Actions workflow has a known issue that is being fixed in the update. Until then, schedule the watcher with Azure Automation or another scheduler that keeps the state file in storage.
:::

## FSI angle

Woodgrove Bank's model-risk team runs the watcher daily for the two regions it deploys into. New models don't go to a chat channel; they open an item in the model inventory queue. The Azure Policy allow-list on the bank's Foundry subscriptions only changes after a model has a validation record, and a `NoMeterForVersion` result also blocks chargeback onboarding until finance agrees a rate. The dated baseline file is kept as evidence of when each model first became deployable.

:::note[Coming in the Ignite 2026 update]
The update will fix the known issue in the scheduled workflow, and add a **retirement watch** that reports models whose retirement date falls within a set number of days, using the retirement date the catalog already returns. Learn's model retirement schedule remains the authoritative list[^retire]. The update will also add the price status and retirement date to the webhook and email payload.
:::

## Check your understanding

1. Why can't you rely on Azure Service Health to tell you a new model is available?

<details><summary>Answer</summary>

Service Health covers outages and planned maintenance for resources you already have. A model you haven't deployed isn't one of your resources, so it never appears there.

</details>

2. A new model shows `NoFamilyMeters`. What are the risks if a team deploys it?

<details><summary>Answer</summary>

You can't forecast or allocate its cost from list prices, and a spending-based cost control won't count it until it has a price in that region. Treat it as a coverage gap: use a token budget or gateway token limits, and agree an interim rate.

</details>

3. Why does the watcher deduplicate catalog entries?

<details><summary>Answer</summary>

The same model appears once per account kind (for example `OpenAI` and `AIServices`). Without deduplication every new model looks like it arrived twice.

</details>

[^why]: Repo: [README.md, "Why this exists"](https://github.com/dhangerkapil/foundry-model-catalog-watcher/blob/224be1773b4d18f26e92ff6e9bdf8108cfc1755c/README.md#L12-L32)
[^quick]: Repo: [README.md, "Quick start"](https://github.com/dhangerkapil/foundry-model-catalog-watcher/blob/224be1773b4d18f26e92ff6e9bdf8108cfc1755c/README.md#L52-L75)
[^alerting]: Repo: [README.md, "Alerting"](https://github.com/dhangerkapil/foundry-model-catalog-watcher/blob/224be1773b4d18f26e92ff6e9bdf8108cfc1755c/README.md#L93-L126)
[^unattended]: Repo: [README.md, "Running it unattended"](https://github.com/dhangerkapil/foundry-model-catalog-watcher/blob/224be1773b4d18f26e92ff6e9bdf8108cfc1755c/README.md#L127-L142)
[^how]: Repo: [README.md, "How it works"](https://github.com/dhangerkapil/foundry-model-catalog-watcher/blob/224be1773b4d18f26e92ff6e9bdf8108cfc1755c/README.md#L143-L172)
[^caveats]: Repo: [README.md, "Caveats"](https://github.com/dhangerkapil/foundry-model-catalog-watcher/blob/224be1773b4d18f26e92ff6e9bdf8108cfc1755c/README.md#L173-L184)
[^pricing]: Repo: [README.md, "Pricing cross-check"](https://github.com/dhangerkapil/foundry-model-catalog-watcher/blob/224be1773b4d18f26e92ff6e9bdf8108cfc1755c/README.md#L185-L243)
[^extend]: Repo: [README.md, "Worth extending"](https://github.com/dhangerkapil/foundry-model-catalog-watcher/blob/224be1773b4d18f26e92ff6e9bdf8108cfc1755c/README.md#L244-L258)
[^models-list]: Learn: [Models - List (Azure AI Services account management REST API)](https://learn.microsoft.com/rest/api/aiservices/accountmanagement/models/list)
[^costctl-ts]: Learn: [Create and manage cost controls (preview), troubleshoot](https://learn.microsoft.com/azure/foundry/how-to/create-cost-controls#troubleshoot-cost-controls)
[^policy]: Learn: [Built-in policies for model deployment in Microsoft Foundry portal](https://learn.microsoft.com/azure/foundry/how-to/model-deployment-policy)
[^retire]: Learn: [Model retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
