---
title: "THR979 cheatsheet"
sidebar_label: "Cheatsheet"
sidebar_position: 2
---


**Repo:** microsoft/ignite26-THR979 @ `039a264` · **Working copy:** `%USERPROFILE%\IgniteLabs\W4-THR979-foundry-token-costs` · Nothing is deployed by the repo.

## Commands in order

```powershell
# 0. Working copy (from the folder where you saved `setup-workspace.ps1`)
.\setup-workspace.ps1 -Lab W4-THR979
Set-Location "$HOME\IgniteLabs\W4-THR979-foundry-token-costs"

# 1. Prices (fix stray 's' on line 32 first: your clone only)
$f = '.\src\powershell\get-prices.ps1'; (Get-Content $f) | Where-Object { $_ -ne 's' } | Set-Content $f -Encoding utf8
.\src\powershell\get-prices.ps1 -ArmRegionName eastus2 -ExportJsonPath .\prices-eastus2.json
Get-Content .\prices-eastus2.json | ConvertFrom-Json | Where-Object meterName -like '*5.4*' | Select-Object meterName, skuName, retailPrice, unitOfMeasure

# 2. One request's tokens (edit $endpoint / $agentName on lines 18-19 first)
az login --tenant <your-tenant> --subscription <your-subscription>
.\src\powershell\run-agent.ps1          # -> src\powershell\response.json, look at "usage"

# 3. Per-deployment report (after app registration + Monitoring Reader on the Foundry resource)
az cognitiveservices account show --name <account> --resource-group <rg> --query id -o tsv
Copy-Item .\src\dotnet\.env.example .\src\dotnet\.env   # fill values
Set-Location .\src\dotnet
dotnet run                               # not F5: launch.json paths are the author's
```

## .env keys
`AZURE_TENANT_ID` · `AZURE_CLIENT_ID` · `AZURE_CLIENT_SECRET` · `FOUNDRY_RESOURCE_ID` (account ID, optional `/projects/<p>`) · `FOUNDRY_MODEL_DEPLOYMENT_NAME` (optional) · `FOUNDRY_LOOKBACK_DAYS` (default 30) · `FOUNDRY_INPUT_PRICE_PER_1K` / `FOUNDRY_OUTPUT_PRICE_PER_1K` (default 0). Real env vars beat `.env`.

## Key concepts (one line each)
- **Metrics used:** `ModelRequests`, `TotalTokens`, `InputTokens`, `OutputTokens` on `Microsoft.CognitiveServices/accounts`, split by `ModelDeploymentName`, daily, account level.
- **Don't use** `ProcessedPromptTokens` / `GeneratedTokens`: Azure OpenAI only.
- **Role:** Monitoring Reader on the Foundry resource (custom role: `Microsoft.Insights/metrics/read`); Reader on the subscription only for the name lookup.
- **App estimate** = in/1000 × in rate + out/1000 × out rate; one rate pair for all deployments; ignores cached tokens and tools.
- **Talk formula** = (input − cached) × input + cached × cached rate + output × output rate + tools.
- **Usage** in minutes (Azure Monitor); **cost** 8–24 h later (Cost Management, negotiated prices, no credits/taxes).
- **Chargeback tags:** `project` (preview, models sold by Azure only), `deployment`, `agent.name`.
- **Budgets** alert (actual or forecast), never block. **Foundry cost controls** (preview) alert or block → 429 `x-ms-budget-cause: budget_exceeded`.
- **Retail Prices API:** unauthenticated, 1,000 rows per page, retail = undiscounted; Marketplace/Claude not in Foundry Models list.
- **Preview metric:** `FoundryModelEstimatedCost` with `ProjectId` dimension.

## Teardown
```powershell
az ad app delete --id <client-id>
Remove-Item .\src\dotnet\.env, .\src\powershell\response.json, .\prices-eastus2.json -ErrorAction SilentlyContinue
```
Portal: remove the Monitoring Reader assignment, test budget, test cost control.
