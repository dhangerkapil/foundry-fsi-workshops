---
title: "BRK301 cheatsheet"
sidebar_label: "Cheatsheet"
sidebar_position: 2
---


Full guide and citations: [the guide](./index.md). Azure-only path = Parts 1–4. Fabric = Part 5 (F2+). Teams / Agent 365 = Parts 6–7 (read-through).

## Commands in order

```powershell
# 0. Your own clone, pinned
git clone https://github.com/microsoft/ignite26-brk301.git
cd ignite26-brk301
git checkout 6e196c5a51ea9081936b2681190f52e362d0dd89

# 1a. Repo checks (root)
python scripts\check_public_sample.py
python -m unittest discover -s tests -v
az bicep build --file infra\main.bicep --outfile infra\azuredeploy.json

# 1b. Customer service (demos\customer-service-agent)
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e "./src/hotel-servicing-agent[dev]" -e "./web/backend[dev]"
.\.venv\Scripts\python.exe -m pytest --ignore=tests/unit/test_bridge_readiness.py --ignore=tests/unit/test_private_vault_bootstrap.py
.\.venv\Scripts\python.exe scripts\generate_hotel_data.py --scale demo --output .state/data --docs-output .state/docs
.\.venv\Scripts\python.exe scripts\validate_hotel_data.py --output .state/data --docs-output .state/docs
.\.venv\Scripts\python.exe scripts\setup_foundry_iq.py --dry-run --corpus-dir .state/docs
.\.venv\Scripts\python.exe scripts\fabric\cli.py validate

# 1c. Payroll (demos\hotel-payroll-treasurer-agents, new shell)
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[host]"
npm --prefix parquet-reader ci --ignore-scripts
$env:PYTHONPATH = "src;scripts"
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe scripts\fabric_test.py
docker build -f infra/runtime.Dockerfile -t brk301-payroll:local .

# 2. Azure foundation: portal "Deploy a custom template > Build your own template > Load file" with infra\azuredeploy.json
#    (or, general CLI)
az group create --name rg-brk301-lab --location eastus2
az deployment group create --name brk301 --resource-group rg-brk301-lab --template-file infra\main.bicep --parameters scenario=both

# 3. Foundry IQ (customer-service shell, after az login + RBAC propagation)
$env:AZURE_SEARCH_ENDPOINT = "<customerService.AZURE_SEARCH_ENDPOINT>"
$env:AZURE_OPENAI_ENDPOINT = "<AZURE_OPENAI_ENDPOINT>"
$env:AZURE_STORAGE_ACCOUNT_URL = "<customerService.AZURE_STORAGE_ACCOUNT_URL>"
$env:FOUNDRY_IQ_BLOB_CONTAINER = "hotel-docs"
$env:FOUNDRY_IQ_KNOWLEDGE_BASE_NAME = "hotel-foundryiq"
.\.venv\Scripts\python.exe scripts\setup_foundry_iq.py --corpus-dir .state/docs
.\.venv\Scripts\python.exe scripts\setup_foundry_iq.py --verify-only --corpus-dir .state/docs
.\.venv\Scripts\python.exe scripts\verify_deployment.py --property-id HTL-001 --as-of 2026-04-10

# 4. Payroll (WSL if Windows cannot launch az from Python)
Copy-Item config\environment.example.json config\environment.local.json   # managerUpn = you; approverUpns = you + 1
.\.venv\Scripts\python.exe scripts\provision_storage.py --config config\environment.local.json
.\.venv\Scripts\python.exe scripts\provision_foundry_iq.py --config config\environment.local.json
.\.venv\Scripts\python.exe scripts\validate_cloud_ledger.py

# 7. Read-through only (tenant needed)
# scripts\deploy_agents.py --config ... --image <acr>/brk301-payroll@sha256:<digest> --project-endpoint <endpoint>
# scripts\publish_agents.py --config ...   -> hire in Agent 365 -> scripts\bind_instances.py ...
# re-register: --update-existing --workflow-mode collaboration --payroll-teams-chat-id 19:...@thread.v2
```

## Key resource names (token = uniqueString of the RG id; payroll names use their own seed)

| Resource | Name |
| --- | --- |
| Foundry account / project | `brk301-<token>` / `hotel-agents` |
| Models | `gpt-5.4-mini` (2026-03-17, GlobalStandard), `text-embedding-3-small` (1, Standard) |
| Registry | `brk301<token>` (Basic, admin off) |
| Guest Search (S1) / KB | `brk301-guest-<token>` / `hotel-foundryiq` (4 sources `hotel-*-ks`) |
| Guest storage / container | `stbrkguest<token>` / `hotel-docs` |
| Payroll Search (Basic) / KB | `hbf-iq-<token>` / `finance-autopilot-knowledge` |
| Payroll storage | `hbfin<token>`: `finance-ledger`, `hotel-tasks`, `bank-tasks`, `validation`, `runtime-bindings` |
| Hosted agents | `hotel-servicing-agent`, `hotel-finance-autopilot` (Payroll), `banking-operations-autopilot` (Treasurer) |

## Concepts in one line

- **Microsoft IQ**: Work IQ (how people work) + Fabric IQ (how the business runs) + Foundry IQ (policies, documents) + Web IQ (web).
- **Foundry IQ knowledge base**: Search-backed set of knowledge sources; agentic retrieval plans, searches in parallel, reranks, cites.
- **Answer synthesis**: KB returns a cited answer; needs an LLM (`gpt-5.4-mini`, low effort here).
- **Fabric data agent**: read-only Q&A agent over OneLake/semantic models, called over MCP; needs F2+.
- **Work IQ**: M365 context and actions via MCP/A2A/REST; Copilot Credits; repo uses legacy Agent 365 MCP servers.
- **Hosted agent**: your container on Foundry Agent Service; per-session sandbox, own Entra agent identity.
- **Agent identity blueprint / identity / user account**: template with credentials / runtime principal / optional mailbox user (Frontier).
- **Exactly-once ledger**: integer cents, idempotency key, whole-snapshot ETag compare-and-swap.
- **Approval**: above USD 10,000; one of two configured approver object IDs; first decision wins.
- **Modes**: `three_iq` (all IQ evidence + projection) vs `collaboration` (shared Teams chat demo).

## Teardown

```powershell
az group delete --name rg-brk301-lab --yes
az resource delete --ids /subscriptions/<sub>/providers/Microsoft.CognitiveServices/locations/<location>/resourceGroups/rg-brk301-lab/deletedAccounts/<brk301-account>
# Pause/delete any Fabric capacity; delete .state\, .env, config\environment.local.json
```
