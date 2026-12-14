---
title: Prerequisites and setup
sidebar_label: Prerequisites and setup
sidebar_position: 3
---

# Prerequisites and setup

These steps follow the repo as it is today (last tested on October 13, 2026 with Azure Developer CLI 1.35.1 and the `azure.ai.agents` extension 1.0.0-beta.19, deploying to `swedencentral` with Data Zone Standard deployments).[^readme-deploy] Some components were in preview when it was tested, so commands and versions can change. For general machine setup, see the site's [environment setup](/docs/environment-setup) page.

## Accounts and roles

- An Azure subscription where you can create resource groups and role assignments: **Owner**, or **Contributor** plus **Role Based Access Control Administrator** (or User Access Administrator).[^readme-deploy]
- `azd up` grants roles for you:[^deploy-roles]

| Principal | Role | Scope | Why |
|---|---|---|---|
| Console identity | Foundry User | Foundry resource | Calls Microsoft-Decision-1 and invokes the hosted agent |
| Console identity | AcrPull | Container registry | Pulls the console image |
| You (the deploying user) | Cognitive Services User | Foundry resource | Runs the tools, the local agent and invocations |
| Hosted agent identity | Foundry User | Foundry resource | Calls Microsoft-Decision-1 on the resource endpoint (granted by the post-deploy hook) |

Model calls through the project endpoint are allowed for a hosted agent by default; the extra role is needed because the solution calls Microsoft-Decision-1 on the resource endpoint.[^deploy-roles][^learn-perms]

## Regions, quota and model deployments

The template deploys one Microsoft-Decision-1 deployment named `decision-model` (optionally a second, `decision-model-2`) and three writer models: `gpt-5.4-mini` (fast), `gpt-5.6-luna` (standard) and `gpt-6-sol` (premium).[^bicep]

- **Region.** Pick a region that offers Microsoft-Decision-1, the three GPT models and hosted agents. The README suggests `eastus2`, `northcentralus` or `swedencentral`.[^readme-deploy] Check availability with the command from the repo:[^deploy-before]

  ```bash
  az cognitiveservices model list --location <region> \
    --query "[?model.name=='Microsoft-Decision-1' || starts_with(model.name, 'gpt-')].{model:model.name, version:model.version}" -o table
  ```

- **Quota.** Defaults are capacity 60 for Microsoft-Decision-1 and 50 / 50 / 20 (thousands of tokens per minute) for the writers. Global Standard quota is shared across regions in a subscription; Data Zone Standard quota is per data zone.[^readme-deploy][^deploy-before]

  ```bash
  az cognitiveservices usage list --location <region> \
    --query "[?contains(name.value, 'Microsoft-Decision-1') || contains(name.value, 'gpt-')].{name:name.value, used:currentValue, limit:limit}" -o table
  ```

- **Model lifecycle.** Check the [model retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) for the writer models before each delivery.

:::note[Coming in the Ignite 2026 update]
Microsoft-Decision-1.1 lists its own preferred regions: `westus`, `southcentralus` and `centralus` in the United States, `swedencentral` and `spaincentral` in Europe, and `australiaeast`. Requests to a deployment in another region are routed to a preferred region, which adds latency.[^learn-decision] The update will recommend these regions.
:::

## Tools

- [Azure Developer CLI](https://learn.microsoft.com/azure/developer/azure-developer-cli/install-azd) 1.27.1 or later, with the Foundry agents extension: `azd extension install azure.ai.agents`.[^readme-deploy]
- [Azure CLI](https://learn.microsoft.com/cli/azure/install-azure-cli), used by the post-deploy step that grants the agent identity access.[^readme-deploy]
- Python 3.10 or later (3.13 recommended) for the post-deploy step and the tools.[^readme-deploy]
- Git, and a browser for the console and the Foundry portal.

## Deploy

```bash
git clone https://github.com/dhangerkapil/decision-model-multi-agent-payments.git
cd decision-model-multi-agent-payments

azd auth login
az login

azd env new <environment-name> --location <region>
azd up
```

`azd up` provisions the Bicep in `infra/`, deploys the hosted agent `decision-payments-agent` (Foundry builds the code), builds and deploys the console, and runs `scripts/grant_agent_access.py` to give the agent identity the Foundry User role. The run takes about 10 to 20 minutes.[^readme-deploy] Then open the console:

```bash
azd env get-value CONSOLE_URL
```

### Optional configuration

Set these before `azd up` with `azd env set <NAME> <value>`.[^readme-config]

| Variable | Default | Meaning |
|---|---|---|
| `DECISION_DEPLOYMENT_SKU` | `GlobalStandard` | `GlobalStandard` or `DataZoneStandard` for Microsoft-Decision-1 |
| `DECISION_DEPLOYMENT_CAPACITY` | `60` | Capacity of each decision deployment; also the agent's per-deployment rate limit |
| `DECISION_SECOND_DEPLOYMENT_SKU` | empty | Adds a second decision deployment for more throughput |
| `LLM_DEPLOYMENT_SKU` | `GlobalStandard` | Deployment type of the writer models |
| `LLM_FAST_CAPACITY`, `LLM_STANDARD_CAPACITY`, `LLM_PREMIUM_CAPACITY` | `50`, `50`, `20` | Writer capacities, in thousands of tokens per minute |

Example from the repo that keeps inference processing in the EU data zone with small capacities:[^readme-config]

```bash
azd env new payments-eu --location swedencentral
azd env set DECISION_DEPLOYMENT_SKU DataZoneStandard
azd env set DECISION_DEPLOYMENT_CAPACITY 30
azd env set LLM_DEPLOYMENT_SKU DataZoneStandard
azd env set LLM_FAST_CAPACITY 20
azd env set LLM_STANDARD_CAPACITY 20
azd env set LLM_PREMIUM_CAPACITY 15
azd up
```

The deployment guide also documents a step-by-step path (`azd provision`, `azd deploy decision-payments-agent`, `python scripts/grant_agent_access.py`, `azd deploy console`) for reviewing each stage or running in a pipeline.[^deploy-steps]

## Check that it works

```bash
azd ai agent invoke decision-payments-agent "AP-02"
```

For a scripted smoke test of the console and the agent:[^readme-try]

```bash
pip install httpx
python tools/e2e_cloud.py --heroes 3 --firehose 0 --skip-calibrate
```

## Run locally (optional)

From the repo root:[^readme-local]

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r src/payments-trust-fabric/requirements.txt
cp src/payments-trust-fabric/.env.example src/payments-trust-fabric/.env   # fill in from `azd env get-values`

# Run the agent locally on http://localhost:8088 and send it a case
azd ai agent run --no-client
azd ai agent invoke --local decision-payments-agent "AP-02"
```

The local agent uses your Azure sign-in, which `azd up` granted Cognitive Services User on the Foundry resource.[^readme-local]

For modules 5 and 6, install the tool dependencies from the repo root:[^evaldoc]

```bash
pip install -r tools/requirements.txt
```

## Troubleshooting

| Symptom | Fix (from the repo) |
|---|---|
| `InsufficientQuota` or `QuotaExceeded` | Lower the capacity, switch the deployment type, use another region, or request more quota |
| `InvalidCapacity`: capacity should be at least 15 | Raise the capacity, for example `azd env set LLM_PREMIUM_CAPACITY 15` |
| Cases come back `HUMAN_TRIAGE` with a 401 or 403 from Microsoft-Decision-1 | Run `python scripts/grant_agent_access.py` and wait 5 to 10 minutes |
| The console shows a placeholder page | Run `azd deploy console` |
| The agent responds slowly the first time | Sessions start on demand; retry after 15 to 30 seconds |

More in the repo's [troubleshooting table](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/docs/DEPLOYMENT.md#troubleshooting).

## Costs

You pay for model tokens, one always-on Azure Container Apps replica for the console, Azure Container Registry (Basic), and Application Insights and Log Analytics ingestion.[^readme-costs] Use the [Azure pricing calculator](https://azure.microsoft.com/pricing/calculator/) for current prices.

## Clean up

```bash
azd down --purge
```

This deletes the resource group and purges the soft-deleted Foundry resource, which frees its name and quota right away.[^deploy-clean]

[^readme-deploy]: Repo README, Deploy to Azure: [README.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/README.md#deploy-to-azure)
[^readme-config]: Repo README, Configuration: [README.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/README.md#configuration)
[^readme-try]: Repo README, Try it: [README.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/README.md#try-it)
[^readme-local]: Repo README, Run locally: [README.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/README.md#run-locally)
[^readme-costs]: Repo README, Costs: [README.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/README.md#costs)
[^deploy-roles]: Repo deployment guide, What gets deployed and who gets access: [docs/DEPLOYMENT.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/docs/DEPLOYMENT.md#what-gets-deployed-and-who-gets-access)
[^deploy-before]: Repo deployment guide, Before you start: [docs/DEPLOYMENT.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/docs/DEPLOYMENT.md#before-you-start)
[^deploy-steps]: Repo deployment guide, Deploy step by step: [docs/DEPLOYMENT.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/docs/DEPLOYMENT.md#deploy-step-by-step)
[^deploy-clean]: Repo deployment guide, Clean up: [docs/DEPLOYMENT.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/docs/DEPLOYMENT.md#clean-up)
[^bicep]: Repo Bicep, model deployments: [infra/main.bicep](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/infra/main.bicep#L58-L123)
[^evaldoc]: Repo evaluation guide: [docs/EVALUATION.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/docs/EVALUATION.md)
[^learn-perms]: Microsoft Learn, [Hosted agent permissions reference](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions)
[^learn-decision]: Microsoft Learn, [Deploy and use Microsoft-Decision-1.1 in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-microsoft-decision)
