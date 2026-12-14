---
title: "THR979: Follow the Tokens: Finding the Real Cost of Your Foundry AI Models"
sidebar_label: "Guide"
sidebar_position: 1
---

:::info[At a glance]
**Week 4** in the learning path  
**Time:** 2.5–3.5 hours over two sittings (Azure cost data lags usage by 8–24 h), plus 1 hour for Go further  
**Needs:** Azure subscription with a Foundry resource, at least one model deployment that has some traffic, and one prompt agent; Entra rights to create an app registration; Owner or User Access Administrator on the Foundry resource to assign Monitoring Reader  
**Repo:** [microsoft/ignite26-THR979](https://github.com/microsoft/ignite26-THR979) at commit `039a264`

[One-page cheatsheet](./cheatsheet.md)
:::


Toni Pohl's MVP theater talk answers one question: which model deployment is actually driving my Foundry bill? The repo gives you three small tools: a PowerShell price lookup against the public Azure Retail Prices API, a PowerShell agent call that shows per-request token usage, and an unattended .NET console app that pulls per-deployment token metrics from Azure Monitor and multiplies them by rates you configure.[^1][^3] This guide adds the FSI layer the talk only hints at: reconciling the estimate with Cost Management, charging back per business unit, forecasting and budget alerts.[^30][^31]

## At a glance

| | |
|---|---|
| **What you build** | Nothing is deployed by the repo. You create an Entra app registration with **Monitoring Reader** on your Foundry resource, run `get-prices.ps1`, `run-agent.ps1` and the `GetFoundryUsage` .NET 10 app against an existing Foundry resource and agent.[^2][^4] |
| **Time** | 2.5–3.5 hours. The code runs in seconds; the time goes on the app registration and RBAC, generating traffic, and waiting for cost data, which appears 8 to 24 hours after usage.[^30] |
| **Difficulty** | 300. Small codebase, but you must reason about metric dimensions, price meters and billing scopes. |
| **Cost estimate** | Drivers: only the tokens you generate for test traffic (input, cached input and output are priced separately),[^42][^33] plus optional Log Analytics ingestion if you add diagnostic settings.[^34] The price lookup is unauthenticated and read-only;[^36] the .NET app only reads metrics.[^8] No prices are quoted here; use `get-prices.ps1` output or the pricing pages linked from Learn.[^33] |
| **Needs** | .NET 10 SDK, PowerShell 7+, Azure CLI (for `run-agent.ps1`).[^2] An Azure subscription where you can register an app and assign roles. |
| **Can run self-paced?** | **Yes.** The README says the session is self-paced.[^1] Caveats: `get-prices.ps1` has a typo that stops it parsing (fix in Part 1), the VS Code launch files point at the author's local path, and you must bring your own deployment and agent.[^22][^19] |

## Why this matters

Your bank customers already ask the question from the talk: "how much did that agent cost my cost centre?"[^40] For a regulated institution this is a control, not a curiosity:

- **Cost control and chargeback.** Shared Foundry resources serve several business units. Finance needs an allocation key, and Foundry now tags supported model charges with `project`, `deployment` and `agent.name` so Cost Management can split the bill; the `project` tag is preview and covers only models sold by Azure.[^31]
- **Forecasting and early warning.** Cost Management budgets alert on actual or forecasted cost but never stop consumption; Foundry cost controls (preview) can block requests with HTTP 429.[^37][^32]
- **Auditability.** The .NET path runs non-interactively with a read-only role, so the evidence comes from a repeatable job rather than someone's portal screenshot.[^9][^1]
- **The platform moved during Ignite.** The talk says billing stops at the resource;[^48] since then Foundry added cost pages, cost tags and cost controls (preview), and the Ignite 2026 Foundry roundup links a FinOps guide (`aka.ms/Ignite26/foundryfinops`).[^73][^70] Learn wins: treat the repo as the near-real-time, usage-based view and Cost Management as the billed truth.[^30]
- **Model risk and data residency.** Cheaper is not automatically acceptable: Global deployments may process prompts in any Azure region, Data Zone keeps processing in the US data zone, so a "cheapest deployment" recommendation must respect the residency decision.[^38]

## Concepts you need

**Tokens, three prices, one formula.** Billing is per token, and input, cached input and output are separate meters; in the demo, the cached-input retail price was a tenth of the input price.[^42] The talk's per-request formula is (input − cached) × input rate + cached × cached rate + output × output rate, plus any tool charges.[^45] Rule of thumb for estimates: 100 tokens ≈ 75 English words.[^41] The speaker's other levers: exploit caching, shorten instructions and tool results, cap output, and use a Foundry Toolbox when an agent has many tools.[^46][^47]

**Usage vs cost vs cost-control totals.** Foundry distinguishes three numbers. *Usage* (tokens, requests) reaches Azure Monitor within minutes. *Cost* comes from Cost Management at your negotiated prices, before credits and taxes, 8–24 hours later. *Cost-control totals* are real-time estimates that aren't reconciled with your bill during preview.[^30] The repo's estimate is a fourth kind: usage × retail rates you typed in.[^8]

**Azure Monitor model metrics.** Foundry resources (`Microsoft.CognitiveServices/accounts`) emit `ModelRequests`, `InputTokens`, `OutputTokens` and `TotalTokens` automatically, splittable by `ModelDeploymentName`, `ModelName` and more; viewing them needs Monitoring Reader.[^34] The repo deliberately uses this "Models" family rather than the older Azure OpenAI metrics, which can miss non-OpenAI models.[^3] Learn now also lists a preview `FoundryModelEstimatedCost` metric (estimated USD, not an invoice) with a `ProjectId` dimension, something the repo predates.[^35]

**Retail Prices API.** `https://prices.azure.com/api/retail/prices` is unauthenticated, returns up to 1,000 records per page with a `NextPageLink`, and returns retail prices without discount. USD is authoritative; other currencies are for reference.[^36] Partner models billed through Azure Marketplace (for example Claude, billed in Claude Consumption Units) aren't in the Foundry Models retail list.[^43][^31]

**Cost Management budgets vs Foundry cost controls (preview).** A budget sends alerts on actual or forecasted cost and is evaluated every 24 hours.[^37] A cost control is a Foundry policy: a dollar or token budget on a resource, project, deployment, agent or session, a reset period, and alert or block thresholds. Blocked calls return 429 with `x-ms-budget-cause: budget_exceeded`.[^32][^70]

**Chargeback tags.** Foundry adds `deployment` and, from November 2026, `agent.name` tags to model charges, and a `project` tag (preview) for models sold by Azure, so you can allocate a shared resource's spend to business units.[^31]

## Architecture

```mermaid
flowchart LR
  subgraph WS["Your workstation (PowerShell 7, .NET 10)"]
    GP["get-prices.ps1"]
    RA["run-agent.ps1"]
    APP["GetFoundryUsage (.NET)"]
    ENV[".env: tenant, client, secret, FOUNDRY_RESOURCE_ID, price per 1K"]
  end
  GP -- "GET, no auth, follows NextPageLink" --> RP["Azure Retail Prices API"]
  RP -- "prices.json; you copy rates" --> ENV
  RA -- "token for ai.azure.com via az CLI" --> PROJ["Foundry project endpoint /openai/v1"]
  PROJ --> AG["Your prompt agent"] --> DEP["Model deployments on the Foundry resource"]
  RA -- "response.json incl. usage" --> WS
  DEP -- "platform metrics" --> AM["Azure Monitor: ModelRequests, Input/Output/TotalTokens"]
  ENV --> APP
  APP -- "ClientSecretCredential (Entra app)" --> AM
  APP -- "GET subscription displayName" --> ARM["Azure Resource Manager"]
  APP --> OUT["Console: per-deployment requests, tokens, estimated cost"]
  DEP -. "8-24 h later, tagged project/deployment/agent.name" .-> CM["Cost Management (beyond repo)"]
```

Walk-through:

1. `get-prices.ps1` builds an OData filter for `serviceName eq 'Foundry Models'` plus region and optional meter-name substring, pages through results and writes a sorted JSON file.[^23]
2. `run-agent.ps1` gets an Entra token from Azure CLI for `https://ai.azure.com`, creates a conversation, then posts a Responses request with an `agent_reference` to your agent, and saves the full payload, including token usage, to `response.json`.[^24][^25]
3. `GetFoundryUsage` loads `.env`, strips any `/projects/<name>` suffix to get the parent account ID, authenticates as the app registration, and queries four metrics over the look-back window with daily granularity and a `ModelDeploymentName eq '*'` filter that splits results per deployment.[^12][^13]
4. It sums each time series per deployment and computes cost locally as tokens / 1000 × configured rate. Azure Monitor itself returns no cost in this path.[^14][^15]

## Before you start

- **Tools:** .NET 10 SDK, PowerShell 7+, Azure CLI.[^2] The app references `Azure.Identity` 1.21.0 and `Azure.Monitor.Query` 1.7.1; `dotnet run` restores them.[^18]
- **Azure:** a Foundry resource with at least one model deployment that has had traffic in the last 30 days (the default window), and a prompt agent in a project for `run-agent.ps1` (reuse one from the W1 labs).[^16][^21] Any region with your model works; the repo lists region identifiers for the price filter, but availability varies by region.[^26][^21]
- **RBAC:** you need rights to create an Entra app registration and client secret, and to assign **Monitoring Reader** on the Foundry resource. A custom role needs `Microsoft.Insights/metrics/read`. The subscription name lookup also needs subscription-level **Reader**, but the app continues without it.[^9][^7] To see cost in Cost Management you need **Cost Management Reader** on the resource group or subscription.[^30]
- **Windows:** everything is native PowerShell and .NET; no dev container needed.
- **Keep cost down:** generate a handful of requests only, on your cheapest deployment; skip diagnostic settings unless you want KQL (Log Analytics ingestion is charged).[^34]
- **Working copy:** keep the reference clone read-only. From the folder where you saved `setup-workspace.ps1` run `.\setup-workspace.ps1 -Lab W4-THR979` to get a pinned clone in `%USERPROFILE%\IgniteLabs\W4-THR979-foundry-token-costs`.

## Lab steps

### Part 1: Find the price of a token (PowerShell)

1. Open the working copy and fix the typo. Line 32 of `get-prices.ps1` contains a stray `s` before `param(`, so PowerShell can't parse the script.[^22] In **your** clone only:
   ```powershell
   Set-Location "$HOME\IgniteLabs\W4-THR979-foundry-token-costs"
   $f = '.\src\powershell\get-prices.ps1'
   $lines = Get-Content $f; $lines[31]   # should print: s
   $lines | Where-Object { $_ -ne 's' } | Set-Content $f -Encoding utf8
   ```
   (Workaround written for this guide, not from the repo.)
2. Export the Foundry Models price list for your region. The parameters are from the script; the defaults are `westus2`, `USD` and `prices.json`.[^22]
   ```powershell
   .\src\powershell\get-prices.ps1 -ArmRegionName eastus2 -ExportJsonPath .\prices-eastus2.json
   ```
   You should see `Page 1...`, then `Retrieved N price records across M page(s).` and `Exported JSON to ...`.[^23]
3. Find your model's meters and note `retailPrice` and `unitOfMeasure` for input, cached input and output:
   ```powershell
   Get-Content .\prices-eastus2.json | ConvertFrom-Json |
     Where-Object meterName -like '*5.4*' |
     Select-Object meterName, skuName, retailPrice, unitOfMeasure
   ```
   Convert each to "per 1,000 tokens" (divide by 1,000 if the unit is per million), because that's what the .NET app expects; the repo README shows this conversion for two models.[^5][^6]

:::note[Under the hood]
The filter clauses are joined at lines 43–50 and appended to the base URI without an `api-version` (lines 54–55); the `while ($uri)` loop at lines 63–73 follows `NextPageLink` until it's empty.[^23] Learn confirms the 1,000-record page size, that `retailPrice` is the undiscounted retail price, and that filter values are case sensitive from the `2023-01-01-preview` version onwards.[^36] The script's `.EXAMPLE` block calls it `./prices.ps1`; the real file name is `get-prices.ps1`.[^22]
:::

**Checkpoint:** you have input, cached-input and output rates per 1K tokens for one deployment, and you know they're retail, not your negotiated price.[^36][^32]

### Part 2: See the tokens of one request (developer view)

1. Edit lines 18–20 of `src\powershell\run-agent.ps1` in your clone: set `$endpoint` to your project endpoint (`https://<account>.services.ai.azure.com/api/projects/<project>`) and `$agentName` to your prompt agent.[^24]
2. Sign in and run:
   ```powershell
   az login --tenant <your-tenant> --subscription <your-subscription>
   .\src\powershell\run-agent.ps1
   ```
   You should see `Sending message to <agent>...`, the agent's text answer, and `Response written to: ...response.json`.[^25]
3. Open `response.json` and find the `usage` block: input, cached and output token counts for this single request. Run the script a second time and compare cached tokens.[^44]
4. Price the request with the talk's formula and your Part 1 rates.[^45]

:::note[Under the hood]
Line 24 asks Azure CLI for an access token scoped to `https://ai.azure.com`; lines 34–39 create a conversation and lines 43–57 post to `/openai/v1/responses` with `agent_reference` and the conversation ID.[^24][^25] Lines 59–65 print only `output_text` items; lines 67–69 save everything else. The speaker's warning matters: most major models return usage, but the shape isn't universally standardized, so don't hard-code one schema.[^44]
:::

**Checkpoint:** you can explain where per-request cost comes from and why caching changes it.

### Part 3: Per-deployment usage, unattended (admin view)

1. **App registration.** In Entra ID create an app registration (for example `GetFoundryUsage`), note the client and tenant IDs, and add a client secret. Skip *API permissions*: access comes from RBAC, not OAuth scopes.[^4] Record the secret expiry so you can rotate it.[^9]
2. **RBAC.** On the Foundry resource: *Access control (IAM)* > *Add role assignment* > **Monitoring Reader** > select the app's service principal. Keep the scope as narrow as possible.[^4][^9] The speaker made the same point on stage.[^49]
3. **Configure.** Get the resource ID and create `.env`:
   ```powershell
   az cognitiveservices account show --name <account> --resource-group <rg> --query id -o tsv
   Copy-Item .\src\dotnet\.env.example .\src\dotnet\.env
   ```
   Fill `AZURE_TENANT_ID`, `AZURE_CLIENT_ID`, `AZURE_CLIENT_SECRET`, `FOUNDRY_RESOURCE_ID` (account ID, optionally `/projects/<name>`), and the two `FOUNDRY_*_PRICE_PER_1K` values from Part 1. Optional: `FOUNDRY_MODEL_DEPLOYMENT_NAME`, `FOUNDRY_LOOKBACK_DAYS` (default 30).[^5][^11] `.env` holds a live secret and is Git-ignored; never commit it.[^5]
4. **Run** (not F5: `.vscode/launch.json` and `tasks.json` point at `C:\Repo\Session\GetFoundryModelUsage`):[^19][^20]
   ```powershell
   Set-Location .\src\dotnet
   dotnet run
   ```
   You should see subscription name and ID, project name, `Using parent account for model usage: ...`, then a block per deployment with total requests, total, input and output tokens and `Estimated total cost`.[^7] The README sample also shows "Results cover the account's deployments..."; that line is commented out in the code, so don't expect it.[^7][^12]
5. **Cross-check** in the Azure portal: *Monitor* > *Metrics*, scope your resource, add *Input Tokens*, then *Add splitting* by `ModelDeploymentName`.[^34]

:::note[Under the hood]
- `DotEnv.Load` reads `.env` from the **current directory** and only sets variables that aren't already set, so real environment variables win (lines 10, 248–276).[^12][^17]
- `GetAccountResourceId` accepts a 9- or 11-segment `Microsoft.CognitiveServices/accounts` ID and returns the first 9 segments: metrics are always account level, even when you give a project ID (lines 194–212).[^16][^3]
- The query uses namespace `Microsoft.CognitiveServices/accounts`, `Total` aggregation, 1-day granularity and `ModelDeploymentName eq '*'` to split per deployment (lines 45–63), and a 403 prints a Monitoring Reader hint (lines 71–79).[^13][^14]
- Cost is `InputTokens/1000 × input rate + OutputTokens/1000 × output rate` with **one** rate pair for every deployment, formatted with your OS currency symbol (`C2`, lines 122–130). Cached tokens and tool charges are ignored.[^15]
:::

**Checkpoint:** you have a per-deployment usage and estimated-cost report that runs without a user sign-in.

### Part 4: From estimate to chargeback, forecast and budget (FSI extension, beyond the repo)

Do this after cost data has landed (8–24 hours).[^30]

1. **Reconcile.** Azure portal > your Foundry resource > *Resource Management* > *Cost analysis*. Group by **Meter**, then add a **Tag** filter on `deployment`. Compare with Part 3. Expect differences: retail vs negotiated prices, cached tokens, credits and taxes.[^31][^30]
2. **Chargeback.** Filter by the `project` tag (preview) to see each project's share of a shared resource. One project per business unit gives you a clean allocation key; it doesn't cover Marketplace or Claude models yet.[^31]
3. **Forecast and alert.** Cost Management > *Budgets* > create a monthly budget on the resource group with an **Actual** alert and a **Forecasted** alert. Remember: budgets alert, they don't block.[^37]
4. **Optional, preview:** in the Foundry portal, *Manage* > *Cost* > *Cost Control*, create a token budget on one project with an alert at 80% and a block at 100%, then exceed it and observe the 429.[^32][^59]

**Checkpoint:** you can show the same month's spend three ways (estimate, Cost Management, cost control) and explain why they differ.[^30]

## Go further

1. **Native estimated cost (beyond repo, preview).** Add `FoundryModelEstimatedCost` to the `metricNames` array (line 63) and a `ProjectId` split, and compare with your hand-computed estimate.[^35][^13] (Unverified with this SDK version.)
2. **Per-deployment rates (beyond repo).** Replace the single `FOUNDRY_*_PRICE_PER_1K` pair with a map keyed by deployment name, loaded from your `get-prices.ps1` export.[^15][^23]
3. **Count what failed.** Split `ModelRequests` by `StatusCode` in metrics explorer; throttled and failed calls are counted as requests, which matters for "average cost per request".[^35]
4. **Break caching on purpose.** Send the same long system prompt twice via `run-agent.ps1`, then change one early word; watch cached tokens in `response.json`. Prompt caching needs an identical prefix.[^33] BRK247 claims up to 90% of tasks can be cached, so measure your own hit rate.[^55]
5. **Nightly job (beyond repo).** The speaker runs it nightly in an Azure Function.[^50] Swap the client secret for `ClientCertificateCredential`, as `setup-app.md` recommends, and write rows to storage for Power BI.[^10][^51]
6. **Add a partner model.** Deploy a non-OpenAI model, generate traffic, and confirm it appears in the app's output but its cost meters sit under the resource group.[^3][^31]

## Troubleshooting

| Symptom | Likely cause | Fix | Source |
|---|---|---|---|
| `get-prices.ps1`: "The assignment expression is not valid" | Stray `s` on line 32 | Delete that line in your clone (Part 1) | [^22] |
| F5 fails, program not found | Launch/task files hard-code `C:\Repo\Session\...` | Use `dotnet run` from `src\dotnet` | [^19][^20] |
| `Required environment variable 'AZURE_TENANT_ID' is not set` | `.env` not in the current directory | Run from `src\dotnet` or set real env vars | [^12][^16] |
| Exit code 2, `FOUNDRY_RESOURCE_ID must be a full ...` | Wrong resource ID shape | Use the `az cognitiveservices account show` ID | [^16] |
| `Model usage query failed (403 ...)` | Monitoring Reader missing or not yet propagated | Assign on the account; wait and retry | [^14][^4] |
| `Could not read the subscription name` | App lacks subscription Reader | Ignore, or grant Reader | [^27] |
| Estimated cost is 0 | Price variables unset (default 0) | Set both `FOUNDRY_*_PRICE_PER_1K` | [^16] |
| Cost shown in € or another symbol | `C2` uses your OS culture | Read it as the currency of your rates | [^15] |
| `No usage data found ...` | No traffic in window, wrong account or deployment filter | Check metrics explorer; widen `FOUNDRY_LOOKBACK_DAYS` | [^15][^34] |
| Claude or other partner model missing from prices | Billed via Azure Marketplace | Use Marketplace pricing; analyse at resource-group scope | [^43][^31] |
| `run-agent.ps1`: "Azure authentication failed" | Not signed in | `az login` | [^24] |
| Estimate ≠ Cost Management (general) | Retail vs negotiated, cached tokens, credits, lag | Wait 8–24 h; compare scope and filters | [^30][^31] |

## Clean up

The repo creates no Azure resources and has no teardown script. Remove what you created:

```powershell
az ad app delete --id <client-id>
Remove-Item .\src\dotnet\.env, .\src\powershell\response.json, .\prices-eastus2.json -ErrorAction SilentlyContinue
```

Then in the portal check: the Monitoring Reader assignment is gone from the Foundry resource's IAM blade, any test budget is deleted in Cost Management, and any test cost control is removed in the Foundry portal.

## Self-check

1. Why does the app query the parent account even when you give it a project ID?
   <details><summary>Answer</summary>Model metrics are emitted on the `Microsoft.CognitiveServices/accounts` resource; the code strips the project suffix and results cover the whole account.[^3][^16]</details>
2. Which role does the app need, and on what scope?
   <details><summary>Answer</summary>Monitoring Reader on the Foundry resource, as narrow as possible; a custom role needs `Microsoft.Insights/metrics/read`.[^9]</details>
3. Why not use `ProcessedPromptTokens` and `GeneratedTokens`?
   <details><summary>Answer</summary>They are Azure OpenAI-specific and can omit non-OpenAI models; the Models metrics cover all models.[^3][^34]</details>
4. Name two reasons the app's estimate overstates or understates your bill.
   <details><summary>Answer</summary>It uses retail rates you typed in and one rate pair for all deployments, and ignores cached tokens and tool charges; the bill uses negotiated prices.[^15][^36][^30]</details>
5. How quickly do usage and cost appear?
   <details><summary>Answer</summary>Usage within minutes; cost 8 to 24 hours after usage.[^30]</details>
6. Can a Cost Management budget stop an agent from spending?
   <details><summary>Answer</summary>No. Budgets only alert; Foundry cost controls (preview) can block, returning 429.[^37][^32]</details>
7. How would you charge a shared Foundry resource back to three business units?
   <details><summary>Answer</summary>One project per unit and the `project` cost tag (preview, models sold by Azure only) in Cost Management.[^31]</details>
8. Why is a partner model's price missing from `get-prices.ps1` output?
   <details><summary>Answer</summary>Partner models such as Claude are billed through Azure Marketplace, not the Foundry Models retail list.[^43][^31]</details>
9. What is the cheapest change a developer can make to cut output cost?
   <details><summary>Answer</summary>Cap output length; output tokens are the expensive ones.[^47][^33]</details>

## Explaining it to a customer

- Tokens are the meter: input, cached input and output are priced differently, so prompt design is a cost lever.[^42][^45]
- Developers see per-request usage in every response and should log it next to the business transaction.[^44]
- Admins get per-deployment usage from Azure Monitor within minutes, with a read-only, non-interactive identity.[^3][^30]
- Finance gets the billed truth in Cost Management, split by project, deployment and agent tags.[^31]
- Guardrails: budgets to forecast and alert, Foundry cost controls or AI Gateway token limits to enforce. AI Gateway went GA at Ignite, and model router behind the gateway is in preview.[^37][^32][^60][^71][^72]

**Likely objections**

- *"A client secret on a monitoring job will fail our audit."* Use a certificate credential or managed identity; the role is read-only Monitoring Reader at resource scope.[^10][^9]
- *"Will this number match the invoice?"* No, it's an estimate at retail rates; reconcile with Cost Management, which uses negotiated prices before credits and taxes.[^36][^30]
- *"We need hard stops, not emails."* Cost Management budgets don't block; Foundry cost controls can block at a threshold but are preview and not reconciled with the bill.[^37][^32]
- *"Can we allocate cost to business units on a shared resource?"* Yes for models sold by Azure via the preview `project` tag; Marketplace and Claude models need resource-level tags.[^31]
- *"Cheaper Global deployments: what about residency?"* Global may process in any region; Data Zone keeps processing in the US data zone. Price that decision in, don't optimise around it.[^38]

## Sessions to pair with this lab

- [THR979](https://ignite.microsoft.com/en-US/sessions/THR979), *Follow the Tokens*: [05:24] where prices come from and the Retail Prices demo; [13:56] usage block in an agent response; [16:10] the cost formula; [20:30] Azure Monitor per-model demo and Monitoring Reader.[^48][^49]
- [BRK247](https://ignite.microsoft.com/en-US/sessions/BRK247), *Token economics*: [08:00] cost by project, agent and model; [15:00] model router cost reduction; [35:26] 70/30 PTU-plus-spillover sizing; [43:15] budgets down to a session.[^52][^53][^54][^56]
- [LIVE77](https://ignite.microsoft.com/en-US/sessions/LIVE77), *Token optimization*: [02:29] fleet cost views; [05:47] creating a cost control; [06:59] a request blocked by the control.[^57][^58][^59]
- [BRK425](https://ignite.microsoft.com/en-US/sessions/BRK425), *AI Gateway*: [19:39] session affinity to reuse cached tokens; [27:21] cost, token and request limit policies; [43:38] chargeback built in.[^62][^60][^61]

## References

[^1]: Repo: [README.md#L13-L17](https://github.com/microsoft/ignite26-THR979/blob/039a26448b26232fc5c8ef0492fe3dbad1c1175a/README.md#L13-L17)
[^2]: Repo: [README.md#L19-L35](https://github.com/microsoft/ignite26-THR979/blob/039a26448b26232fc5c8ef0492fe3dbad1c1175a/README.md#L19-L35)
[^3]: Repo: [src/dotnet/README.md#L5-L21](https://github.com/microsoft/ignite26-THR979/blob/039a26448b26232fc5c8ef0492fe3dbad1c1175a/src/dotnet/README.md#L5-L21)
[^4]: Repo: [src/dotnet/README.md#L23-L42](https://github.com/microsoft/ignite26-THR979/blob/039a26448b26232fc5c8ef0492fe3dbad1c1175a/src/dotnet/README.md#L23-L42)
[^5]: Repo: [src/dotnet/README.md#L44-L60](https://github.com/microsoft/ignite26-THR979/blob/039a26448b26232fc5c8ef0492fe3dbad1c1175a/src/dotnet/README.md#L44-L60)
[^6]: Repo: [src/dotnet/README.md#L62-L80](https://github.com/microsoft/ignite26-THR979/blob/039a26448b26232fc5c8ef0492fe3dbad1c1175a/src/dotnet/README.md#L62-L80)
[^7]: Repo: [src/dotnet/README.md#L82-L108](https://github.com/microsoft/ignite26-THR979/blob/039a26448b26232fc5c8ef0492fe3dbad1c1175a/src/dotnet/README.md#L82-L108)
[^8]: Repo: [src/dotnet/README.md#L110-L136](https://github.com/microsoft/ignite26-THR979/blob/039a26448b26232fc5c8ef0492fe3dbad1c1175a/src/dotnet/README.md#L110-L136)
[^9]: Repo: [src/dotnet/setup-app.md#L1-L38](https://github.com/microsoft/ignite26-THR979/blob/039a26448b26232fc5c8ef0492fe3dbad1c1175a/src/dotnet/setup-app.md#L1-L38)
[^10]: Repo: [src/dotnet/setup-app.md#L40-L72](https://github.com/microsoft/ignite26-THR979/blob/039a26448b26232fc5c8ef0492fe3dbad1c1175a/src/dotnet/setup-app.md#L40-L72)
[^11]: Repo: [src/dotnet/.env.example#L1-L13](https://github.com/microsoft/ignite26-THR979/blob/039a26448b26232fc5c8ef0492fe3dbad1c1175a/src/dotnet/.env.example#L1-L13)
[^12]: Repo: [src/dotnet/Program.cs#L10-L43](https://github.com/microsoft/ignite26-THR979/blob/039a26448b26232fc5c8ef0492fe3dbad1c1175a/src/dotnet/Program.cs#L10-L43)
[^13]: Repo: [src/dotnet/Program.cs#L45-L63](https://github.com/microsoft/ignite26-THR979/blob/039a26448b26232fc5c8ef0492fe3dbad1c1175a/src/dotnet/Program.cs#L45-L63)
[^14]: Repo: [src/dotnet/Program.cs#L65-L113](https://github.com/microsoft/ignite26-THR979/blob/039a26448b26232fc5c8ef0492fe3dbad1c1175a/src/dotnet/Program.cs#L65-L113)
[^15]: Repo: [src/dotnet/Program.cs#L115-L137](https://github.com/microsoft/ignite26-THR979/blob/039a26448b26232fc5c8ef0492fe3dbad1c1175a/src/dotnet/Program.cs#L115-L137)
[^16]: Repo: [src/dotnet/Program.cs#L192-L243](https://github.com/microsoft/ignite26-THR979/blob/039a26448b26232fc5c8ef0492fe3dbad1c1175a/src/dotnet/Program.cs#L192-L243)
[^17]: Repo: [src/dotnet/Program.cs#L245-L277](https://github.com/microsoft/ignite26-THR979/blob/039a26448b26232fc5c8ef0492fe3dbad1c1175a/src/dotnet/Program.cs#L245-L277)
[^18]: Repo: [src/dotnet/GetFoundryUsage.csproj#L1-L15](https://github.com/microsoft/ignite26-THR979/blob/039a26448b26232fc5c8ef0492fe3dbad1c1175a/src/dotnet/GetFoundryUsage.csproj#L1-L15)
[^19]: Repo: [src/dotnet/.vscode/launch.json#L1-L14](https://github.com/microsoft/ignite26-THR979/blob/039a26448b26232fc5c8ef0492fe3dbad1c1175a/src/dotnet/.vscode/launch.json#L1-L14)
[^20]: Repo: [src/dotnet/.vscode/tasks.json#L1-L18](https://github.com/microsoft/ignite26-THR979/blob/039a26448b26232fc5c8ef0492fe3dbad1c1175a/src/dotnet/.vscode/tasks.json#L1-L18)
[^21]: Repo: [src/powershell/ReadMe.md#L5-L17](https://github.com/microsoft/ignite26-THR979/blob/039a26448b26232fc5c8ef0492fe3dbad1c1175a/src/powershell/ReadMe.md#L5-L17)
[^22]: Repo: [src/powershell/get-prices.ps1#L1-L39](https://github.com/microsoft/ignite26-THR979/blob/039a26448b26232fc5c8ef0492fe3dbad1c1175a/src/powershell/get-prices.ps1#L1-L39)
[^23]: Repo: [src/powershell/get-prices.ps1#L41-L84](https://github.com/microsoft/ignite26-THR979/blob/039a26448b26232fc5c8ef0492fe3dbad1c1175a/src/powershell/get-prices.ps1#L41-L84)
[^24]: Repo: [src/powershell/run-agent.ps1#L1-L30](https://github.com/microsoft/ignite26-THR979/blob/039a26448b26232fc5c8ef0492fe3dbad1c1175a/src/powershell/run-agent.ps1#L1-L30)
[^25]: Repo: [src/powershell/run-agent.ps1#L32-L72](https://github.com/microsoft/ignite26-THR979/blob/039a26448b26232fc5c8ef0492fe3dbad1c1175a/src/powershell/run-agent.ps1#L32-L72)
[^26]: Repo: [src/powershell/available-azure-regions.md#L1-L55](https://github.com/microsoft/ignite26-THR979/blob/039a26448b26232fc5c8ef0492fe3dbad1c1175a/src/powershell/available-azure-regions.md#L1-L55)
[^27]: Repo: [src/dotnet/Program.cs#L147-L190](https://github.com/microsoft/ignite26-THR979/blob/039a26448b26232fc5c8ef0492fe3dbad1c1175a/src/dotnet/Program.cs#L147-L190)
[^30]: Learn: [Cost and FinOps in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/concepts/manage-costs)
[^31]: Learn: [Analyze Microsoft Foundry costs in Azure Cost Management](https://learn.microsoft.com/azure/foundry/how-to/analyze-costs-cost-management)
[^32]: Learn: [Cost controls overview (preview)](https://learn.microsoft.com/azure/foundry/concepts/cost-controls)
[^33]: Learn: [Cost optimization overview for Microsoft Foundry](https://learn.microsoft.com/azure/foundry/concepts/optimize-costs)
[^34]: Learn: [Monitor model deployments in Microsoft Foundry Models](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/monitor-models)
[^35]: Learn: [Azure OpenAI monitoring data reference](https://learn.microsoft.com/azure/foundry/openai/monitor-openai-reference#metrics)
[^36]: Learn: [Azure Retail Prices overview](https://learn.microsoft.com/rest/api/cost-management/retail-prices/azure-retail-prices)
[^37]: Learn: [Tutorial: Create and manage budgets](https://learn.microsoft.com/azure/cost-management-billing/costs/tutorial-acm-create-budgets)
[^38]: Learn: [Deployment types for Microsoft Foundry Models](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/deployment-types)
[^40]: Session: [THR979](https://ignite.microsoft.com/en-US/sessions/THR979) at [01:06], "Azure Billing gives us at some point, but it doesn't give us detailed information"
[^41]: Session: [THR979](https://ignite.microsoft.com/en-US/sessions/THR979) at [03:11], "100 tokens are roughly 75 words in English language"
[^42]: Session: [THR979](https://ignite.microsoft.com/en-US/sessions/THR979) at [08:39], "if you look at the cash tokens, the retail price is 1/10 of that"
[^43]: Session: [THR979](https://ignite.microsoft.com/en-US/sessions/THR979) at [09:43], "if you're using other model vendors like Entropic, for example, they often do their own billing"
[^44]: Session: [THR979](https://ignite.microsoft.com/en-US/sessions/THR979) at [15:03], "it's not universally standardized"
[^45]: Session: [THR979](https://ignite.microsoft.com/en-US/sessions/THR979) at [16:10], "we subtract the cash tokens from the input tokens"
[^46]: Session: [THR979](https://ignite.microsoft.com/en-US/sessions/THR979) at [18:15], "the Foundry toolbox reduces the amount of requests or token product usage"
[^47]: Session: [THR979](https://ignite.microsoft.com/en-US/sessions/THR979) at [19:25], "Another tip is to control the output length."
[^48]: Session: [THR979](https://ignite.microsoft.com/en-US/sessions/THR979) at [20:30], "the standard Azure billing just gives you the cost per resource, so per Foundry project"
[^49]: Session: [THR979](https://ignite.microsoft.com/en-US/sessions/THR979) at [21:35], "you need to give this application monitor reader rights"
[^50]: Session: [THR979](https://ignite.microsoft.com/en-US/sessions/THR979) at [21:35], "We want to run this application every night in an Azure function"
[^51]: Session: [THR979](https://ignite.microsoft.com/en-US/sessions/THR979) at [23:46], "I'm using Power BI here"
[^52]: Session: [BRK247](https://ignite.microsoft.com/en-US/sessions/BRK247) at [08:00], "segment your assets and the cost per project, per agent, per model"
[^53]: Session: [BRK247](https://ignite.microsoft.com/en-US/sessions/BRK247) at [15:00], "model router cost, what happens is actually reducing the spend by about 90%"
[^54]: Session: [BRK247](https://ignite.microsoft.com/en-US/sessions/BRK247) at [35:26], "So 70% on PTU, 30% spilled over"
[^55]: Session: [BRK247](https://ignite.microsoft.com/en-US/sessions/BRK247) at [39:55], "up to 90% of tasks can be cached"
[^56]: Session: [BRK247](https://ignite.microsoft.com/en-US/sessions/BRK247) at [43:15], "apply your budgets and controls on the Foundry resource in a project, in a model, in an agent, or down to a specific session"
[^57]: Session: [LIVE77](https://ignite.microsoft.com/en-US/sessions/LIVE77) at [02:29], "you can split it per project, per agent, per model"
[^58]: Session: [LIVE77](https://ignite.microsoft.com/en-US/sessions/LIVE77) at [05:47], "they can be on the project, on the agent, on the deployment"
[^59]: Session: [LIVE77](https://ignite.microsoft.com/en-US/sessions/LIVE77) at [06:59], "we get the invocation error stopped by the cost control"
[^60]: Session: [BRK425](https://ignite.microsoft.com/en-US/sessions/BRK425) at [27:21], "cost limit, token limit, request limit"
[^61]: Session: [BRK425](https://ignite.microsoft.com/en-US/sessions/BRK425) at [43:38], "cost transparency and chargeback are built into it"
[^62]: Session: [BRK425](https://ignite.microsoft.com/en-US/sessions/BRK425) at [19:39], "pin sessions to specific backend models so you can reuse cached tokens"
[^70]: News: [Public Preview: Cost controls for model and agent spending in Microsoft Foundry](https://azure.microsoft.com/updates?id=581323)
[^71]: News: [Generally Available: Azure AI Gateway](https://azure.microsoft.com/updates?id=580080)
[^72]: News: [Public Preview: Use model router with AI Gateway](https://azure.microsoft.com/updates?id=581398)
[^73]: News: [What's new in Microsoft Foundry | Ignite 2026](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-ignite-2026/)
