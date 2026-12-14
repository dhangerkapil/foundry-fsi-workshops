---
title: "LAB664 cheatsheet"
sidebar_label: "Cheatsheet"
sidebar_position: 2
---


## Commands in order (PowerShell, repo root)

```powershell
# 0. Working copy (never the reference clone)
git clone https://github.com/microsoft/ignite26-LAB664.git C:\labs\ignite26-LAB664
Set-Location C:\labs\ignite26-LAB664
git checkout a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f
powershell -ExecutionPolicy Bypass -File .\infra\setup.ps1

# 1. Azure (own sandbox)
az login
az account set --subscription "<sub-id>"
az group create --name rg-lab664 --location southcentralus
powershell -ExecutionPolicy Bypass -File .\infra\deploy.ps1 -ResourceGroup rg-lab664 -DeployResources          # what-if
powershell -ExecutionPolicy Bypass -File .\infra\deploy.ps1 -ResourceGroup rg-lab664 -DeployResources -Apply   # ARM + ingestion (expect missingRoles first time)

# 2. Grant roles listed in missingRoles, then rerun ingestion
az ad signed-in-user show --query id -o tsv
az role assignment create --role "<role>" --assignee "<principal-id>" --scope "<resource-id>"
powershell -ExecutionPolicy Bypass -File .\infra\deploy.ps1 -ResourceGroup rg-lab664            # preflight: missingRoles empty?
powershell -ExecutionPolicy Bypass -File .\infra\deploy.ps1 -ResourceGroup rg-lab664 -Apply     # "Workbench configuration activated"

# 3. Workbench (steps 7-9)
powershell -ExecutionPolicy Bypass -File .\infra\launch-workbench.ps1    # http://127.0.0.1:8791/

# 4. Optional step 10
azd ai cu            # installs azure.ai.content-understanding (azd >= 1.37.0)
azd ai cu --help
azd auth login
```

## Roles to grant

| Who | On | Role |
|---|---|---|
| Search managed identity | Storage | Storage Blob Data Reader |
| You | Storage | Storage Blob Data Contributor |
| You | Search | Search Service Contributor + Search Index Data Contributor |
| You | Foundry account | Cognitive Services User |
| Search managed identity | Foundry account | Cognitive Services User (template assigns) |

## Key names

| Thing | Value |
|---|---|
| CU Studio | `https://contentunderstanding.ai.azure.com/discover` |
| API version for every analyzer | `2026-06-01-preview` (fixed at build) |
| Model for custom analyzers | `gpt-5.5`; policy agent `gpt-5.2`; triage default `gpt-6.1-sol` |
| Studio projects | `custom-repair-extractor`, `custom-statement-extractor`, `packet_classifier` |
| Analyzer IDs | `repair_extractor_analyzer`, `statement_extractor_analyzer`, `packet_classifier`, `router_analyzer`, `custom_repair_analyzer_v2` |
| Import files (`data\samples`) | `repair-schema.json`, `statement-schema.json`, `classifier-config.json`, `router-config.json`, `repair-fixed-schema.json` |
| Test docs | `towing-invoice.pdf`, `repair-estimate.pdf`, `packet-01-statement.pdf`, `email-statement.pdf`, `classification-packet.pdf`, `packet-01.pdf`, `packet-03.pdf`, `packet-08-estimate.pdf` |
| Packet 8 fix target | rows 1203.20 + 186.00 + 210.80 = 1600.00 subtotal |
| Local config / logs | `.tools\policy-agent-framework.json`, `.tools\logs\cu-requests.jsonl` |

## Concepts in one line

- **Analyzer**: config of content type, extraction options, field schema, models; prebuilt or custom (`baseAnalyzerId: prebuilt-document`).
- **Layout vs fields**: Layout = all text/tables as Markdown; fields = named values from a schema.
- **extract / generate / classify**: printed value / synthesized value / pick from categories.
- **Confidence + grounding**: 0-1 score plus `D(page, polygon)` source per field; blank = omitted, not zero.
- **contentCategories + enableSegment**: split a packet into logical docs, classify, route by `analyzerId`; always include `other`.
- **Model defaults**: analyzers name models; `PATCH /contentunderstanding/defaults` maps them to deployments.
- **Workflow family**: `standard` / `advanced` (labeled data) / `agentic` (preview) sets the contextualization rate.
- **Business rules**: deterministic cents arithmetic, 1-cent tolerance; LLM diagnosis is advisory only.
- **CU skill in Search**: semantic chunks + figure descriptions into an ordinary keyword index (not a Foundry IQ knowledge base).
- **Policy agent**: Agent Framework reviewer, three parallel checks, citations must match retrieved evidence, never decides payment.
- **`azd ai cu`**: preview CLI, Entra ID only, built for coding-agent loops.

## Teardown

```powershell
az group delete --name rg-lab664 --yes --no-wait
az resource delete --ids /subscriptions/<sub-id>/providers/Microsoft.CognitiveServices/locations/<location>/resourceGroups/rg-lab664/deletedAccounts/<aifoundry-account-name>
azd ai cu config unset CU_ENDPOINT
Remove-Item -Recurse -Force .\.tools
```
