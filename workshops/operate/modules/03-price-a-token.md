---
title: "3. Lab A: Price a token"
sidebar_label: "3. Lab A: Price a token"
sidebar_position: 3
---

# 3. Lab A: Price a token

**Track:** FinOps for AI · **Format:** hands-on · **Time:** 30 minutes

## Learning objectives

- Build a cached price table for one region from the Azure Retail Prices API.
- Look up a token rate and cost a request, and read the `Status` the lookup returns.
- Recognize the Retail Prices API traps that silently return wrong or empty data.
- Explain how Claude is billed in Claude Consumption Units (CCU), and why it has no retail token meter.

## What you build

A local `prices.json` cache for your region and a few priced requests, including one that the table correctly refuses to price.

**Files used**

- [`Build-FoundryPriceTable.ps1`](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/Build-FoundryPriceTable.ps1): `Build-FoundryPriceTable`, `Get-TokenPrice`, `Measure-RequestCost`, `Get-UnpricedModels`[^files]
- [`README.md`, "Building the cached price table"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/README.md#L726-L959) and ["Azure Retail Prices API: five gotchas"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/README.md#L1047-L1134)
- [`README.md`, "Claude bills in Claude Consumption Units (CCU)"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/README.md#L300-L348)

## How it works

**Never return zero for an unknown model.** Treating "no meter" as "free" bills nothing for real usage. Every lookup in the repository returns a `Status` and a null price when it can't be sure[^mistake3]:

| Status | Meaning | What to do |
|---|---|---|
| `Priced` | A usable rate was found | Use it |
| `NoMeter` | No usable match: a real gap, or a name that can't be mapped without guessing | Alert, and pin an override |
| `BilledOutsideRetailAPI` | The publisher bills through Marketplace (Anthropic) | Correct, not a gap; take cost from Cost Management |
| `UnknownPublisher` | Not in the family map | Add the mapping |
| `Ambiguous` | Several meters with different prices | Narrow by version, context tier or modality |
| `BilledAsCapacity` | Provisioned throughput (PTU) | Billed per PTU-hour, not per token |

**The Retail Prices API has traps.** The repository documents five, each of which returns wrong or empty data without an error[^gotchas]:

1. The service name is `Foundry Models`; `Cognitive Services` returns zero rows with HTTP 200.
2. Some token meters live in other services, such as `Foundry Tools` for Voice Live and the model router fee.
3. `unitOfMeasure` is mixed (`1K`, `1M`, `1/Hour`, `1 Hour` and more), so normalize per row.
4. `meterName` uses abbreviations (`Inp`, `Outp`, `glbl`, `DZ`), not model IDs.
5. `productName` spelling is inconsistent, and the price-type field is `type`.

Learn confirms the API is anonymous, pages at 1,000 records, returns undiscounted retail prices, and treats filter values as case-sensitive from version `2023-01-01-preview`[^retail].

**One model, many prices.** Some models are priced only in context bands, and some ship several dated versions at different prices. Leaving out the version or band returns `Ambiguous`, not a guess. When a cached-input meter is missing, the cost is flagged `CachedRateIsFallback` and is an upper bound[^pricetable].

**Claude is different.** Claude in Foundry bills in CCU at a fixed $0.01 each; tokens convert to CCU at Anthropic's list rates, and a negotiated discount shows up only as fewer CCU[^ccu]. Learn documents how tokens become CCU and where Claude cost appears in Cost Management[^claude-billing]. That is why `Get-TokenPrice` returns `BilledOutsideRetailAPI` for Anthropic.

```mermaid
flowchart LR
  RP["Retail Prices API<br/>serviceName eq 'Foundry Models'"] --> B["Build-FoundryPriceTable<br/>normalize units, parse meter names"]
  B --> C["prices.json cache"]
  C --> G["Get-TokenPrice<br/>Status + price or null"]
  G --> M["Measure-RequestCost<br/>null cost if any price unknown"]
```

## Steps

1. Dot-source the builder and build the cache once (daily is plenty)[^pricetable]:

   ```powershell
   . .\Build-FoundryPriceTable.ps1

   # Build once (daily is plenty). Cached to disk.
   $prices = Build-FoundryPriceTable -Region eastus2 -CachePath .\prices.json
   ```

2. Look up a rate, and cost a request with cached tokens. The repository's example uses `gpt-oss-120b`; substitute a model you have deployed[^pricetable]:

   ```powershell
   Get-TokenPrice -Table $prices -ModelName 'gpt-oss-120b' `
           -Publisher 'OpenAI-OSS' -Sku GlobalStandard -Kind Input

   Measure-RequestCost -Table $prices -ModelName 'gpt-oss-120b' -Publisher 'OpenAI-OSS' `
       -Sku GlobalStandard -InputTokens 10000 -CachedTokens 4000 -OutputTokens 2000
   ```

   Read `Status`, `PricePer1M` and `CachedRateIsFallback` in the output.
3. Try a model that ships several dated versions without `-ModelVersion`, and see `Ambiguous`. Add the version and see `Priced`.
4. Look up an Anthropic model and confirm `BilledOutsideRetailAPI`.
5. Discuss `Get-UnpricedModels`: it takes the price table and the model catalog (from `Get-FoundryModelCatalog` in the telemetry script) and lists models that are deployable but have no usable price. Its own help says to treat the output as an operational alert and run it before trusting any cost figure[^unpriced]. Module 8 shows the same check for newly added models with `-IncludePricing`.

## FSI angle

Woodgrove Capital Markets publishes an internal rate card for its AI platform. Before a model joins the rate card, the platform team runs `Get-UnpricedModels`: a `NoMeter` result blocks onboarding until finance agrees an interim rate, because a silent zero would let a desk run up charges that nobody can allocate. Claude models go on the rate card with a CCU-based rate, sourced from Cost Management rather than the Retail Prices API.

:::note[Coming in the Ignite 2026 update]
The update will re-check the model router pricing findings against the new model router options (using your own deployments, calling it without a deployment, using it with AI Gateway, and the Messages API), and refresh the measured price examples with new dates[^router-aigw].
:::

## Check your understanding

1. Your price lookup returns `NoMeter` for a model that is clearly being billed. What should your metering system do?

<details><summary>Answer</summary>

Raise an alert and record the cost as unknown (null), never zero. Then pin an override or wait for the meter to appear, and take the billed amount from Cost Management in the meantime.

</details>

2. Why does a query on `serviceName eq 'Cognitive Services'` look like "no pricing exists for anything"?

<details><summary>Answer</summary>

Foundry model token meters are under `Foundry Models`. The old service name returns zero rows with HTTP 200, a silent failure rather than an error.

</details>

3. How does a negotiated Claude discount appear on the invoice?

<details><summary>Answer</summary>

Only as fewer CCU. Tokens convert to CCU at list rates with the discount applied in the conversion, so there's no separate discount line.

</details>

[^files]: Repo: [README.md, "What's in here"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/README.md#L999-L1046)
[^mistake3]: Repo: [README.md, mistake 3](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/README.md#L157-L175)
[^gotchas]: Repo: [README.md, "Azure Retail Prices API: five gotchas"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/README.md#L1047-L1134)
[^pricetable]: Repo: [README.md, "Building the cached price table"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/README.md#L726-L763)
[^ccu]: Repo: [README.md, "Claude bills in Claude Consumption Units (CCU)"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/README.md#L300-L348)
[^unpriced]: Repo: [Build-FoundryPriceTable.ps1, `Get-UnpricedModels`](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/Build-FoundryPriceTable.ps1#L1041-L1074)
[^retail]: Learn: [Azure Retail Prices overview](https://learn.microsoft.com/rest/api/cost-management/retail-prices/azure-retail-prices)
[^claude-billing]: Learn: [Claude Consumption Units (CCU) billing in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/claude-models-billing)
[^router-aigw]: Azure Updates: [Public Preview: Use model router with AI Gateway](https://azure.microsoft.com/updates?id=581398)
