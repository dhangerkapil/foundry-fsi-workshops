---
title: "LTG1203 cheatsheet"
sidebar_label: "Cheatsheet"
sidebar_position: 2
---


**Repo (community):** carlotta94c/ignite26-ltg1203 @ `2a1d352` · **Working copy:** `%USERPROFILE%\IgniteLabs\W1-LTG1203-foundry-toolkit`

## Commands in order

```powershell
# 0. Tools + working copy
winget install Microsoft.FoundryDevPack
azd version; azd extension list            # azd >= 1.37.0, azure.ai.agents >= 1.0.0-beta.22 (Learn)
.\setup-workspace.ps1 -Lab W1-LTG1203       # from the folder where you saved `setup-workspace.ps1`

# 1. Prompt agent (Copilot harness) - from csv-chart-analyst-prompt
Set-Location "$HOME\IgniteLabs\W1-LTG1203-foundry-toolkit\csv-chart-analyst-prompt"
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
az login
azd auth login
azd env new rg-csv-chart-analyst-dev --subscription <subscription-id> --location canadacentral
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"   # every new shell
azd up --no-prompt
.\.venv\Scripts\python.exe chat.py .\sample-data\regional-sales.csv --prompt "<analysis + PNG request>"
azd env get-value FOUNDRY_PROJECT_ENDPOINT
azd env get-value AZURE_AI_PROJECT_ID
pwsh -File .\scripts\assign-agent-role.ps1              # only if the hook failed

# 2. Hosted agent, local (retarget .env AND .vscode\tasks.json endpoint first)
Set-Location ..\csv-chart-analysis-hosted\src\csv-chart-analyst-hosted
uv sync --frozen
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
# VS Code at repo root -> "Debug Caldova Hosted Agent" -> F5 -> Agent Inspector (:8088, debugger :5679)

# 3. Hosted agent deploy (optional; edit azure.yaml ai-project.endpoint first) - from csv-chart-analysis-hosted
$env:AZURE_DEV_USER_AGENT = "microsoft_foundry_skill"
azd env new csv-chart-analyst-hosted-dev --subscription "<subscription-id>"
azd env set AZURE_SUBSCRIPTION_ID <subscription-id>
azd env set AZURE_TENANT_ID <tenant-id>
azd env set AZURE_AI_PROJECT_ID <project-resource-id>
azd env set FOUNDRY_PROJECT_ENDPOINT <project-endpoint>
azd env set AZURE_AI_MODEL_DEPLOYMENT_NAME "gpt-5.4-nano"
azd deploy csv-chart-analyst-hosted --preview --no-prompt
azd deploy csv-chart-analyst-hosted --no-prompt
azd ai agent show csv-chart-analyst-hosted --output json
azd ai agent invoke csv-chart-analyst-hosted "<request>" --protocol responses --new-session
azd ai agent monitor csv-chart-analyst-hosted --tail 100
```

## Key names
Prompt agent `csv-chart-analyst` · hosted agent `csv-chart-analyst-hosted` · model deployment `gpt-5.4-nano` (GlobalStandard, capacity 50) · harness `microsoft_copilot_preview` · tools `filesystem_read`, `filesystem_write`, `shell` · role **Foundry User** (`53ca6127-db72-4b80-b1b0-d745d6d5456d`) on the agent identity · header `Foundry-Features: MicrosoftCopilot=V1Preview`.

## Key concepts (one line each)
- **Foundry Toolkit:** VS Code extension (My Resources, Developer Tools, Help And Feedback): catalog, Agent Builder, Agent Inspector, deploy.
- **azd + azd ai:** terminal/CI lifecycle; `azure.yaml` is the source-controlled definition; `microsoft.foundry` infra provider, no Bicep.
- **Portal:** manage, playground, verify. **DevPack** installs Toolkit, azd ai, Foundry Skill, Canvas.
- **Copilot harness (preview):** Foundry-run runtime for prompt agents; chosen at creation; shell is not a strict boundary.
- **Hosted agent:** your code (Agent Framework here), per-session VM-isolated sandbox, own identity; source deploy `remote_build`, `python_3_13`.
- **Agent Inspector:** connects to a running local server; Overview / Tokens / Events / Tools; doesn't start the server.
- **News:** Copilot harness in Toolkit Agent Builder (preview) · governance policy guidance in Canvas + VS Code (GA) · hosted agents from your own registry (GA).

## Teardown
```powershell
Set-Location "$HOME\IgniteLabs\W1-LTG1203-foundry-toolkit\csv-chart-analyst-prompt"
azd down --purge --force --no-prompt
```
Also delete local `outputs\` folders and any Agent Builder prototype; confirm the resource group is gone.
