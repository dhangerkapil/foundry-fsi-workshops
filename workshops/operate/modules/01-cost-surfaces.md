---
title: "1. Concepts: seven cost surfaces"
sidebar_label: "1. Seven cost surfaces"
sidebar_position: 1
---

# 1. Concepts: seven cost surfaces

**Track:** FinOps for AI · **Format:** talk with a short live run · **Time:** 30 minutes

## Learning objectives

- Name the seven Azure surfaces that report Foundry pricing, usage or cost, and what each is good for.
- Explain why "Monitor for totals, Cost Management for money, inline for attribution" is the rule of thumb.
- Tell usage, billed cost and cost-control totals apart, and know how late each one arrives.

## What you build

Nothing is deployed. You run the repository's telemetry script against your own Foundry resource and see the same tokens through several surfaces side by side.

**Files used**

- [`README.md`, "The short version"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/README.md#L63-L92)
- [`Get-FoundryUsageTelemetry.ps1`](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/Get-FoundryUsageTelemetry.ps1), with [`Build-FoundryPriceTable.ps1`](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/Build-FoundryPriceTable.ps1) beside it

## How it works

**Seven surfaces, not interchangeable.** The repository compares seven surfaces that expose model pricing, usage or cost, with figures it measured rather than documentation claims[^intro]:

| Surface | Measured lag | All publishers? | Use it for |
|---|---|---|---|
| Azure Monitor metrics | About 1 minute | Yes, one schema | Token totals, reconciliation, bypass detection |
| `usage` block on the inference response | Zero | Yes, but each provider shapes it differently | Per-tenant attribution |
| `AzureOpenAIRequestUsage` log | p50 5 s | OpenAI models only | Per-request settlement |
| `RequestResponse` log | p50 120 s | Yes, with caveats | Per-request tokens for other publishers |
| ARM model catalog | Real time | Yes | Model inventory and lifecycle |
| Azure Retail Prices API | Real time (cache daily) | No, Anthropic is absent | Unit list prices |
| Cost Management Query | Hours, throttled | Aggregate only for Anthropic | The invoice; nightly reconciliation |

The table is the repository's summary[^short]. Treat the lags and figures as measurements on its test accounts in October 2026; the README says to re-measure before relying on any number[^dates].

**Monitor for totals.** Azure Monitor is the only surface where `InputTokens`, `OutputTokens` and `TotalTokens` carry the same names and dimensions for every publisher[^short]. Learn documents the same model metrics for Foundry resources, split by deployment and model[^monitor].

**Cost Management for money.** Monitor is close to the bill, not equal to it. Over 124 deployment-days of OpenAI-path traffic, billed quantities matched Monitor exactly on 86; busy days landed within about 5 percent[^short]. Learn defines cost as Cost Management charges at the prices you pay, before credits and taxes, arriving 8 to 24 hours after usage[^costterms].

**Inline for attribution.** Monitor has no tenant dimension. It can tell you a deployment used 40,000 tokens, not which of your internal customers used them. Only the request path, your gateway, knows that[^short].

**A fourth number: cost-control totals.** Foundry now distinguishes usage (minutes), cost (8 to 24 hours) and cost-control totals, which are running estimates that aren't reconciled with your bill during the preview[^costterms][^analyze]. The repository also warns that the portal's `FoundryModelEstimatedCost` metric isn't a billing source: over one reconciliation window it reported 3.6 percent of what was actually billed[^monitor-cannot].

```mermaid
flowchart LR
  GW["Your gateway<br/>whose tokens"] --> F["Microsoft Foundry"]
  F --> AM["Azure Monitor<br/>how many tokens"]
  F --> LOGS["Request logs<br/>which request"]
  F --> CM["Cost Management<br/>how many dollars"]
  RP["Retail Prices API<br/>list price per token"] --> GW
  CAT["ARM model catalog<br/>what exists"] --> GW
```

The repository reads the bottom tier as independent loops: Monitor is the system of record for how many tokens, Cost Management for how many dollars, the gateway for whose tokens, and the request logs for which request. A persistent gap between the gateway and Monitor is a bypass or a parsing defect[^arch].

## Steps

1. Sign in: `az login`.
2. Run every telemetry tier against your resource, including the slow, throttled cost query[^quick]:

   ```powershell
   .\Get-FoundryUsageTelemetry.ps1 -AccountName my-foundry-account `
       -LookbackMins 60 -IncludeCost
   ```

3. Read the output section by section: the catalog and deployments, the price table, the inline calls (one chat deployment per publisher, streamed and non-streamed), the Azure Monitor token metrics, the near-real-time cost join, and the billed cost from Cost Management[^quick][^files].
4. Compare the Monitor token total for one deployment with what the inline calls reported, then with Cost Management for an earlier day.

## FSI angle

Contoso Bank's finance team asks why the AI platform's "cost today" dashboard never matches the month-end invoice. The answer is that the dashboard multiplies Monitor tokens by list prices from the Retail Prices API, while the invoice uses the bank's negotiated prices and arrives a day later. The platform team relabels the dashboard "estimated, list price", adds a nightly reconciliation against Cost Management, and attributes tokens to lines of business only from the gateway's records.

:::note[Coming in the Ignite 2026 update]
The update will add cost-control totals and the new cost pages in the Foundry portal (cost by project, agent and model) to the list of surfaces, and explain which number to show to which audience[^analyze][^costctl].
:::

## Check your understanding

1. Which surface can attribute token usage to an individual internal customer, and why can't Azure Monitor?

<details><summary>Answer</summary>

Only the inline `usage` block captured in your gateway's request path. Azure Monitor's token metrics are split by API, region, deployment, model and version; they have no tenant or caller dimension.

</details>

2. Your Monitor total and your Cost Management quantity for yesterday differ by 4 percent. Is something broken?

<details><summary>Answer</summary>

Not necessarily. The repository measured exact matches on most deployment-days and differences of a few percent on busy days, with quiet days sometimes billed in part. Reconcile over whole days and investigate persistent or growing gaps.

</details>

3. Why shouldn't the `FoundryModelEstimatedCost` metric drive chargeback?

<details><summary>Answer</summary>

It's an estimate, not a billing source. In the repository's reconciliation window it reported a small fraction of the billed amount. Use Cost Management for money.

</details>

[^intro]: Repo: [README.md#L1-L26](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/README.md#L1-L26)
[^short]: Repo: [README.md, "The short version"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/README.md#L63-L92)
[^dates]: Repo: [README.md#L56-L61](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/README.md#L56-L61)
[^monitor-cannot]: Repo: [README.md, "What Monitor cannot do"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/README.md#L421-L436)
[^arch]: Repo: [README.md, "Recommended architecture"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/README.md#L1161-L1225)
[^quick]: Repo: [README.md, "Quick start"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/README.md#L960-L998)
[^files]: Repo: [README.md, "What's in here"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/README.md#L999-L1046)
[^monitor]: Learn: [Monitor model deployments in Microsoft Foundry Models](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/monitor-models)
[^costterms]: Learn: [Cost and FinOps in Microsoft Foundry, cost terms](https://learn.microsoft.com/azure/foundry/concepts/manage-costs#cost-terms)
[^analyze]: Learn: [Analyze Microsoft Foundry costs in Azure Cost Management](https://learn.microsoft.com/azure/foundry/how-to/analyze-costs-cost-management)
[^costctl]: Learn: [Cost controls overview (preview)](https://learn.microsoft.com/azure/foundry/concepts/cost-controls)
