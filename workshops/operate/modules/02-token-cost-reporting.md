---
title: "2. Token cost reporting"
sidebar_label: "2. Token cost reporting"
sidebar_position: 2
---

# 2. Token cost reporting

**Track:** FinOps for AI · **Format:** instructor demo (attendees can repeat it self-paced) · **Time:** 30 minutes

This module is built on the site's lab guide [THR979: Follow the Tokens](/labs/w4-thr979-foundry-token-costs), which uses the public sample repository from the Ignite 2026 theater session of the same name. It is the gentlest entry point to token cost: three small tools, one question, "which model deployment is driving my Foundry bill?"

## Learning objectives

- Look up the list price of input, cached input and output tokens for a model in your region.
- Read the token usage of a single agent request, and price it.
- Report usage and estimated cost per model deployment without a user sign-in, using a read-only role.
- Explain why the estimate and Cost Management will differ, and where chargeback tags come in.

## What you build

Nothing is deployed. You run a PowerShell price lookup, a PowerShell agent call, and a .NET console app against an existing Foundry resource, using an Entra app registration that holds only **Monitoring Reader**[^thr-readme][^thr-setup].

**Files used** (in the THR979 sample repository)

- [`src/powershell/get-prices.ps1`](https://github.com/microsoft/ignite26-THR979/blob/039a26448b26232fc5c8ef0492fe3dbad1c1175a/src/powershell/get-prices.ps1)
- [`src/powershell/run-agent.ps1`](https://github.com/microsoft/ignite26-THR979/blob/039a26448b26232fc5c8ef0492fe3dbad1c1175a/src/powershell/run-agent.ps1)
- [`src/dotnet/Program.cs`](https://github.com/microsoft/ignite26-THR979/blob/039a26448b26232fc5c8ef0492fe3dbad1c1175a/src/dotnet/Program.cs) and [`src/dotnet/setup-app.md`](https://github.com/microsoft/ignite26-THR979/blob/039a26448b26232fc5c8ef0492fe3dbad1c1175a/src/dotnet/setup-app.md)

## How it works

**Three prices per model.** Billing is per token, and input, cached input and output are separate meters[^optimize]. A request's cost is roughly uncached input × input rate + cached input × cached rate + output × output rate, plus any tool charges.

**The Retail Prices API is public and undiscounted.** `https://prices.azure.com/api/retail/prices` needs no authentication, returns up to 1,000 records per page with a `NextPageLink`, and returns retail prices without your discounts. Filter values are case-sensitive from API version `2023-01-01-preview`[^retail]. Anthropic's Claude models have no meter there at all, by design: Claude bills in Claude Consumption Units, not retail token meters[^um-short].

**Azure Monitor gives per-deployment usage.** Foundry resources emit `ModelRequests`, `InputTokens`, `OutputTokens` and `TotalTokens`, which you can split by `ModelDeploymentName`; reading them needs Monitoring Reader[^monitor]. The sample's .NET app queries these with daily granularity and multiplies them by rates you configure, so its "cost" is an estimate at list price[^thr-program].

**Estimate, billed cost, cost-control total.** Usage arrives within minutes; billed cost comes from Cost Management 8 to 24 hours later, at your negotiated prices; cost-control totals are running estimates during the preview[^costterms]. Expect three different numbers for the same month.

```mermaid
flowchart LR
  P["get-prices.ps1"] --> RP["Retail Prices API"]
  R["run-agent.ps1"] --> AG["Prompt agent"] --> DEP["Model deployment"]
  DEP --> AM["Azure Monitor token metrics"]
  APP[".NET app<br/>Monitoring Reader only"] --> AM
  DEP -. "8-24 h later, tagged" .-> CM["Cost Management"]
```

## Steps

The lab guide has the full walkthrough with expected output. In summary:

1. **Price a token.** Fix the one-character typo the guide describes in your working copy, then export your region's price list and filter for your model's meters:

   ```powershell
   .\src\powershell\get-prices.ps1 -ArmRegionName eastus2 -ExportJsonPath .\prices-eastus2.json
   ```

2. **See one request's tokens.** Set your project endpoint and agent name in `run-agent.ps1`, sign in with `az login`, run it, and open `response.json` to read the `usage` block. Run it twice and compare cached tokens.
3. **Report per deployment, unattended.** Create an app registration with a client secret, give its service principal **Monitoring Reader** on the Foundry resource, fill in `.env` from `.env.example`, then from `src\dotnet` run `dotnet run`.
4. **Reconcile and allocate.** After cost data lands, open cost analysis for the resource, group by **Meter**, and filter by the `deployment` tag; then filter by the `project` tag to see each project's share[^analyze].

## FSI angle

Fabrikam Insurance runs a claims-intake agent for three regional cost centres on one Foundry resource. The platform team schedules the .NET report nightly with a read-only identity, so the usage evidence comes from a repeatable job rather than a portal screenshot. Finance then allocates the billed amount using one Foundry project per cost centre and the `project` tag, remembering that the tag covers only Models sold by Azure[^analyze].

:::note[Coming in the Ignite 2026 update]
The update will connect this module to the new **Allocate and control** lab, so the estimate you build here flows into tag-based chargeback and a cost control on the same project.
:::

## Check your understanding

1. Why can't the Retail Prices API tell you what you will actually be billed?

<details><summary>Answer</summary>

It returns undiscounted retail (list) prices. Your bill uses your negotiated prices and discounts, and some publishers, such as Anthropic, bill through Azure Marketplace and aren't in the Foundry Models retail list at all.

</details>

2. What is the smallest role the unattended report needs, and at what scope?

<details><summary>Answer</summary>

Monitoring Reader on the Foundry resource. The subscription-name lookup also uses Reader on the subscription, but the app continues without it.

</details>

3. Finance wants a hard stop, not an email, when a project overspends. Which feature gives that?

<details><summary>Answer</summary>

A Foundry cost control (preview) with a **Block usage** threshold. A Cost Management budget only sends alerts.

</details>

[^thr-readme]: Repo: [ignite26-THR979 README.md](https://github.com/microsoft/ignite26-THR979/blob/039a26448b26232fc5c8ef0492fe3dbad1c1175a/README.md#L13-L35)
[^thr-setup]: Repo: [ignite26-THR979 src/dotnet/setup-app.md](https://github.com/microsoft/ignite26-THR979/blob/039a26448b26232fc5c8ef0492fe3dbad1c1175a/src/dotnet/setup-app.md#L1-L38)
[^thr-program]: Repo: [ignite26-THR979 src/dotnet/Program.cs](https://github.com/microsoft/ignite26-THR979/blob/039a26448b26232fc5c8ef0492fe3dbad1c1175a/src/dotnet/Program.cs#L45-L137)
[^um-short]: Repo: [foundry-usage-metering README.md, "The short version" and "Claude bills in CCU"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/README.md#L63-L92)
[^optimize]: Learn: [Cost optimization overview for Microsoft Foundry](https://learn.microsoft.com/azure/foundry/concepts/optimize-costs)
[^retail]: Learn: [Azure Retail Prices overview](https://learn.microsoft.com/rest/api/cost-management/retail-prices/azure-retail-prices)
[^monitor]: Learn: [Monitor model deployments in Microsoft Foundry Models](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/monitor-models)
[^costterms]: Learn: [Cost and FinOps in Microsoft Foundry, cost terms](https://learn.microsoft.com/azure/foundry/concepts/manage-costs#cost-terms)
[^analyze]: Learn: [Analyze Microsoft Foundry costs in Azure Cost Management](https://learn.microsoft.com/azure/foundry/how-to/analyze-costs-cost-management)
