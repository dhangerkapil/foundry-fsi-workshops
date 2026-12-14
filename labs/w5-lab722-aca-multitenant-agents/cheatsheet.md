---
title: "LAB722 cheatsheet"
sidebar_label: "Cheatsheet"
sidebar_position: 2
---


Full guide: [the guide](./index.md). Prereqs: PowerShell 7.3+, Python 3.13 x64, Azure CLI, azd 1.35.1+, `aca` Sandbox CLI on `PATH`, `gpt-5.2` GlobalStandard quota in `westus3`, rights to create an Entra app. Use a new, empty resource group.

## Commands in order

```powershell
# 1. Clone + venv
git clone https://github.com/microsoft/ignite26-LAB722.git
Set-Location .\ignite26-LAB722
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r .\infra\local-reactor\requirements.txt

# 2. Sign in + check context
az login
azd auth login
az account set --subscription '<your-subscription-id>'
az account show --query '{subscription:id,tenant:tenantId,state:state}' -o json

# 3. azd environment
azd env new caldova-research --subscription '<your-subscription-id>' --location westus3
azd env set AZURE_RESOURCE_GROUP '<your-new-resource-group>'
azd env set FOUNDRY_PROJECT_NAME reactor
azd env set REACTOR_PYTHON (Resolve-Path .\.venv\Scripts\python.exe).Path
# optional: azd env set FOUNDRY_MODEL_CAPACITY 40

# 4. Deploy (prompts: optional serviceManagementReference, Alice + Bob passwords >= 12 chars)
azd up

# 4b. Resume after a hook failure (no reprovision)
.\scripts\prepare-local-reactor.ps1 -Mode Research

# 5. Load deployment values (workstation path)
$v = Get-Content '.\.build-contexts\research-caldova-research\learner-values.json' -Raw | ConvertFrom-Json
$v | Format-List -Property ($v.PSObject.Properties.Name | Sort-Object)
```

Inside the manual Sandbox (browser terminal, Linux):

```bash
head -45 /opt/lab722-agent/src/reactor/agent_runtime.py
ls -l /opt/lab722-data
sha256sum /opt/lab722-data/* /opt/lab722-agent/src/reactor/agent_runtime.py
# egress test: python3 heredoc from README Part 4 step 4 -> open.fda.gov 200, example.com + bing.com 403
```

## Portals and steps

| Part | Where | Do |
|---|---|---|
| 3 | `containerapps.azure.com` | Frontend + execution apps: Running, Express mode, env vars, identities |
| 3 | `ai.azure.com` > project `reactor` | Hosted agent, Toolbox, connection (Project Managed Identity) |
| 4 | `sandboxes.azure.com` | Create from custom image, tier L, egress Deny + Full, Allow `open.fda.gov` |
| 5 | Frontend URL as `alice` | semaglutide / Obesity: 30 trials; PHASE1 8, PHASE2 4, PHASE3 15, PHASE4 3; 21 safety reports |
| 6 | Private window as `bob` | Inspect Alice's run ID -> 403 Access denied |

## Key names

- Foundry project `reactor`; model `gpt-5.2` (`2025-12-11`, GlobalStandard, capacity 40)
- Hosted agent `reactor-research-orchestrator`
- Toolbox `runtime-research` > OpenAPI tool `reactor-execution` > tools `reactor___clinical_trials`, `reactor___drug_specialist`, `reactor___quality_assurance`
- Connection `reactor-swarm-execution` (OpenAPI, ProjectManagedIdentity, audience `api://<appId>`)
- Express apps: frontend + execution (`lab722-research-*`); Entra app `LAB722 <rg> reactor execution API`
- Header `X-Reactor-Run-Grant`; Sandbox labels `run`, `user`, `customer`, `conversation`, `step`, `purpose: reactor-task`
- Values file `.build-contexts\research-<env>\learner-values.json`

## Concepts in one line

- **ACA Express:** opinionated HTTP hosting mode, user-assigned MI only, no Key Vault refs, own portal.
- **ACA Sandboxes:** per-task microVMs in a sandbox group, boot from image/snapshot, egress proxy outside the VM.
- **Disk image > seed > snapshot:** pinned agent image becomes a verified, identity-free baseline every task boots from.
- **Hosted agent:** your container run by Foundry Agent Service with its own agent identity and VM-isolated sessions.
- **Toolbox:** managed set of tools behind one MCP endpoint, authenticated via a project connection.
- **Run grant:** short-lived, single-use, digest-stored token binding run, user, customer, conversation; injected by code, not the model.
- **Brain vs hands:** agent loop in the Sandbox, model calls relayed by the execution manager's MI; no token in the Sandbox.
- **Independent acceptance:** QA agent + deterministic known-answer checks decide; orchestrator cannot self-certify.
- **Ownership store:** SQLite in the execution container, owner-filtered reads; restart forgets runs.
- **Budgets:** 2 runs global, 1 per owner, 2 task Sandboxes, 12 turns, 180 s per agent.

## Teardown

```powershell
azd down --purge
az ad app list --display-name "LAB722 <your-new-resource-group> reactor execution API" --query "[].appId" -o tsv
az ad app delete --id <appId-from-previous-command>
```

Delete your manual `reactor-manual-inspection` Sandbox, then local `.azure` and `.build-contexts`. Portal check: RG gone, no sandbox group, Foundry account not soft-deleted, Entra app gone. (Repo has no workstation teardown; these are general azd/az commands.)
