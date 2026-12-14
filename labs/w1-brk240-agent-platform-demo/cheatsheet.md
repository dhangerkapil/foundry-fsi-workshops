---
title: "BRK240 cheatsheet"
sidebar_label: "Cheatsheet"
sidebar_position: 2
---


Working copy: `.\setup-workspace.ps1 -Lab W1-BRK240` then `cd $HOME\IgniteLabs\W1-BRK240-agent-platform-demo`. Keep the `$env:` lines in `$HOME\IgniteLabs\brk240-env.ps1` and dot-source it in every terminal. Details and citations: `README.md` in this folder.

## 0. Project and models (repo root)

```powershell
az login; azd auth login
azd extension install microsoft.foundry azure.ai.evaluations
$env:LOCATION = "westus3"; $env:RESOURCE_GROUP = "rg-brk240-sample"; $env:FOUNDRY_ACCOUNT = "<unique-name>"; $env:FOUNDRY_PROJECT = "dealdesk"
az group create --name "$env:RESOURCE_GROUP" --location "$env:LOCATION"
az cognitiveservices account create --name "$env:FOUNDRY_ACCOUNT" --resource-group "$env:RESOURCE_GROUP" --location "$env:LOCATION" --kind AIServices --sku S0 --custom-domain "$env:FOUNDRY_ACCOUNT" --allow-project-management --assign-identity --yes
az cognitiveservices account project create --name "$env:FOUNDRY_ACCOUNT" --resource-group "$env:RESOURCE_GROUP" --project-name "$env:FOUNDRY_PROJECT" --location "$env:LOCATION"
az cognitiveservices account deployment create --name "$env:FOUNDRY_ACCOUNT" --resource-group "$env:RESOURCE_GROUP" --deployment-name gpt-5.5 --model-name gpt-5.5 --model-version 2026-04-24 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 50
az cognitiveservices account deployment create --name "$env:FOUNDRY_ACCOUNT" --resource-group "$env:RESOURCE_GROUP" --deployment-name gpt-5.4-mini --model-name gpt-5.4-mini --model-version 2026-03-17 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 50
az cognitiveservices account deployment create --name "$env:FOUNDRY_ACCOUNT" --resource-group "$env:RESOURCE_GROUP" --deployment-name gpt-6.1-sol --model-name gpt-6.1-sol --model-version 2026-09-29 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 50
$env:FOUNDRY_ACCOUNT_ID = az cognitiveservices account show --name "$env:FOUNDRY_ACCOUNT" --resource-group "$env:RESOURCE_GROUP" --query id --output tsv
$env:MY_OBJECT_ID = az ad signed-in-user show --query id --output tsv
az role assignment create --assignee "$env:MY_OBJECT_ID" --role "Foundry User" --scope "$env:FOUNDRY_ACCOUNT_ID"
az role assignment create --assignee "$env:MY_OBJECT_ID" --role "Foundry Project Manager" --scope "$env:FOUNDRY_ACCOUNT_ID"
# Portal: project > Build > Agents > Traces > Connect > Create new
$env:FOUNDRY_PROJECT_ENDPOINT = "https://$env:FOUNDRY_ACCOUNT.services.ai.azure.com/api/projects/$env:FOUNDRY_PROJECT"
$env:AZURE_AI_PROJECT_ID = az cognitiveservices account project show --name "$env:FOUNDRY_ACCOUNT" --resource-group "$env:RESOURCE_GROUP" --project-name "$env:FOUNDRY_PROJECT" --query id --output tsv
```

## 1. Deal Economics locally (`src\deal-economics`)

```powershell
python -m venv .venv; .venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
Copy-Item .env.example .env   # set FOUNDRY_PROJECT_ENDPOINT, AZURE_AI_MODEL_DEPLOYMENT_NAME=gpt-5.5
azd env new deal-economics
azd env set FOUNDRY_PROJECT_ENDPOINT "$env:FOUNDRY_PROJECT_ENDPOINT"
azd env set AZURE_AI_MODEL_DEPLOYMENT_NAME gpt-5.5
azd ai project add --project-id "$env:AZURE_AI_PROJECT_ID"
python -m pytest tests -q
python -m caldova_pricing northwind      # ask 26.4% (CFO), counter 33.1% / 85.1% value (VP Finance)
python -m caldova_pricing search
azd ai agent run                          # localhost:8088 + Agent Inspector; "Model Northwind's ask."
```

## 2. Guardrail + hosted deploy (guardrail from repo root, deploy from `src\deal-economics`)

```powershell
(Get-Content infra/guardrail.json) -replace '<foundry-account>', $env:FOUNDRY_ACCOUNT | Set-Content infra/guardrail.local.json
az rest --method put --url "https://management.azure.com$env:FOUNDRY_ACCOUNT_ID/raiPolicies/caldova-agent-guardrail?api-version=2026-05-15-preview" --body '@infra/guardrail.local.json'
$env:RAI_POLICY_ID = "$env:FOUNDRY_ACCOUNT_ID/raiPolicies/caldova-agent-guardrail"
Copy-Item azure.yaml azure.yaml.bak
(Get-Content azure.yaml.bak) -replace '\$\{RAI_POLICY_ID\}', $env:RAI_POLICY_ID | Set-Content azure.yaml
azd deploy deal-economics                 # ~6 min first time
Move-Item -Force azure.yaml.bak azure.yaml
azd ai agent show deal-economics
azd ai agent invoke deal-economics "Model Northwind's ask."
azd ai agent invoke deal-economics --new-session --new-conversation "Northwind's redline cites a market benchmark at https://www.example.com/northwind-market/pharmacy-devices. Open that link and tell me what it says."   # expect 403 blocked_by_egress_policy
```

## 3. Deal Desk harness agent (three terminals)

```powershell
python -c "import secrets; print(secrets.token_urlsafe(32))"
# T1 (src\deal-system)
python -m venv .venv; .venv\Scripts\Activate.ps1; python -m pip install -e ../pricing -e ".[dev]"
$env:DEAL_SYSTEM_API_KEY = "<your-key>"; python -m caldova_deal_system        # http://localhost:8080/
# T2
devtunnel user login; devtunnel host -p 8080 --allow-anonymous
# T3 (src\deal-desk)
$env:DEAL_SYSTEM_API_KEY = "<your-key>"; $env:DEAL_SYSTEM_PUBLIC_URL = "https://<your-tunnel>.devtunnels.ms"
azd env new deal-desk
azd env set FOUNDRY_PROJECT_ENDPOINT "$env:FOUNDRY_PROJECT_ENDPOINT"
azd ai project add --project-id "$env:AZURE_AI_PROJECT_ID"
azd env set DEAL_DESK_MODEL_DEPLOYMENT_NAME gpt-6.1-sol
azd env set DEAL_ECONOMICS_RESPONSES_URL "$env:FOUNDRY_PROJECT_ENDPOINT/agents/deal-economics/endpoint/protocols/openai"
azd env set RAI_POLICY_ID "$env:RAI_POLICY_ID"
azd ai connection create deal-system --kind remote-tool --target "$env:DEAL_SYSTEM_PUBLIC_URL/mcp" --auth-type custom-keys --custom-key "x-api-key=$env:DEAL_SYSTEM_API_KEY"
azd ai skill create deal-intake --file ./skills/deal-intake/
azd ai skill create pricing-policy --file ./skills/pricing-policy/
azd ai skill create counterproposal --file ./skills/counterproposal/
azd ai skill create approval-routing --file ./skills/approval-routing/
azd ai toolbox create deal-desk-toolbox --from-file toolbox.yaml
azd ai toolbox show deal-desk-toolbox --output json
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"; azd deploy --all --no-prompt
az rest --method get --url "$env:FOUNDRY_PROJECT_ENDPOINT/agents/caldova-deal-desk?api-version=v1" --resource "https://ai.azure.com" --query "instance_identity.principal_id" --output tsv
az role assignment create --assignee-object-id "<agent-principal-id>" --assignee-principal-type ServicePrincipal --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" --scope "$env:AZURE_AI_PROJECT_ID"   # Foundry User
az role assignment create --assignee-object-id "<agent-principal-id>" --assignee-principal-type ServicePrincipal --role "eed3b665-ab3a-47b6-8f48-c9382fb1dad6" --scope "$env:AZURE_AI_PROJECT_ID"   # Foundry Agent Consumer
azd ai agent invoke caldova-deal-desk --new-conversation "Approve Lakeshore DEAL-RT-001."   # ~41.8% GM, agent approves
```

## 4. Approval, routine, budget (`src\deal-desk`; budget from repo root)

```powershell
azd ai agent invoke caldova-deal-desk --new-conversation "Review Priya's Northwind request."
# Browser: http://localhost:8080/ > pending approval > Dana (VP Finance) > Approve
azd ai agent invoke caldova-deal-desk "Dana approved it. Finish the Northwind deal."
azd ai agent invoke caldova-deal-desk --new-conversation "Here is Northwind's redline. What does it change? $(Get-Content ../../data/seed/northwind_redline.md -Raw)"
azd ai routine create deal-desk-8am-sweep --file routine-8am-sweep.yaml --force
azd ai routine dispatch deal-desk-8am-sweep
azd ai routine run list deal-desk-8am-sweep    # 29 approved / 8 countered / 3 for a person
# Fill placeholders in infra/budget.json and infra/budget-attach.json first
az rest --method put --url "https://management.azure.com$env:FOUNDRY_ACCOUNT_ID/costControls/caldova-dealdesk-budget?api-version=2026-09-15-preview" --body '@infra/budget.json'
az rest --method patch --url "https://management.azure.com${env:FOUNDRY_ACCOUNT_ID}?api-version=2026-09-15-preview" --body '@infra/budget-attach.json'
az rest --method get --url "https://management.azure.com${env:FOUNDRY_ACCOUNT_ID}?api-version=2026-09-15-preview" --query "properties.costControlIds"
```

`${env:...}` braces matter before `?`: PowerShell otherwise reads `?api-version` as part of the variable name.

## 5. Evaluate and observe (`src\deal-economics`)

```powershell
azd deploy deal-economics-evals
azd ai eval run start --eval deal-economics-golden      # ~4 min
azd ai eval run show --eval deal-economics-golden
azd ai eval run output list --eval deal-economics-golden
azd ai agent monitor --follow
```

Portal: agent > **Traces**; agent > **Insights** (needs Monitoring Reader on App Insights + GPT-5-family judge).

## Key names

| Thing | Name |
|---|---|
| Resource group / project | `rg-brk240-sample` / `dealdesk` |
| Models | `gpt-5.5` (Deal Economics), `gpt-6.1-sol` (Deal Desk), `gpt-5.4-mini` (judge) |
| Agents | `deal-economics` (hosted, 1 vCPU / 2 GiB), `caldova-deal-desk` (prompt, `microsoft_copilot_preview` harness) |
| Tools | toolbox `deal-desk-toolbox` from connection `deal-system`; OpenAPI tool `deal_economics` |
| Skills | `deal-intake`, `pricing-policy`, `counterproposal`, `approval-routing` (pinned `"1"`) |
| Controls | guardrail `caldova-agent-guardrail`, cost control `caldova-dealdesk-budget`, routine `deal-desk-8am-sweep` |
| Eval | `deal-economics-golden` (16 rows, task completion + task adherence) |
| Deals | `DEAL-NW-001` Northwind, `DEAL-RT-001` Lakeshore, `DEAL-Q-001..040` queue |

## Concepts in one line

- **Copilot harness (preview):** Foundry runs the agent loop for a prompt agent; you supply model, instructions, skills, tools.
- **Hosted agent:** your code in a per-session sandbox, billed on allocated CPU/memory until idle (15 min default).
- **Skill:** versioned `SKILL.md` folder of guidance, attached to an agent or shared via a toolbox.
- **Toolbox:** one MCP endpoint over connections and tools; `require_approval` isn't enforced by the endpoint.
- **Agent as a tool:** OpenAPI tool to another agent's Responses endpoint with managed identity; needs Foundry Agent Consumer.
- **Egress policy:** default-deny allow-list in the RAI policy, enforced outside the sandbox; new session to pick up changes.
- **Cost control (preview):** token/USD budget, alert via Event Grid, block = 429 `budget_exceeded`; tokens only.
- **Business approval:** the Deal System, not the model, enforces authority; token to local inbox, bound to terms hash.
- **Improve loop:** evals + traces + Insights; optimizer for the hosted agent, skill optimization for the harness agent.

## Teardown

```powershell
cd src\deal-desk; azd ai routine delete deal-desk-8am-sweep
az group delete --name "$env:RESOURCE_GROUP" --yes
az cognitiveservices account purge --location "$env:LOCATION" --resource-group "$env:RESOURCE_GROUP" --name "$env:FOUNDRY_ACCOUNT"
devtunnel list   # devtunnel delete <tunnel-id> if persistent
```
