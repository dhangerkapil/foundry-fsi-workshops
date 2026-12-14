---
title: Prerequisites and setup
sidebar_label: Prerequisites and setup
sidebar_position: 3
---

# Prerequisites and setup

This page follows the repo's own setup instructions.[^1][^2] For general guidance on lab environments, see [Environment setup](/docs/environment-setup).

## Accounts and subscription

- **A paid Azure subscription** (pay-as-you-go, Microsoft Customer Agreement or Enterprise Agreement). Claude in Foundry requires an Azure Marketplace subscription and bills through Claude Consumption Units.[^3] Free trial, student, credit-based and CSP subscriptions, and Enterprise accounts in South Korea, can't deploy Claude.[^2][^4]
- **Check eligibility at T-14 days.** The workshop assumes an instructor-provisioned lab tenant rather than learners bringing their own subscription, because a predictable minority of a class otherwise can't participate.[^2]
- **The first Claude deployment accepts Anthropic's commercial terms** for the organisation, through a portal "Agree and Proceed" step or automatically in infrastructure as code. Make sure your procurement function knows before you deploy.[^2]

## Roles

The repo distinguishes three grants.[^5]

| Who | Role | Scope | When |
| --- | --- | --- | --- |
| Learners (through an Entra group) | Foundry User or Cognitive Services User | Foundry account | Before the event |
| Workshop owner | Contributor or Owner, plus Marketplace purchase permissions | Resource group and subscription | Setup only |
| Each hosted agent's runtime identity (module 09) | Foundry User | Foundry account | After the hosted agents are deployed |

Account scope matters: project scope governs agent orchestration, while account scope governs model inference. A hosted agent without the account-scope grant starts cleanly and then fails on its first model call.[^5]

## Model deployments and quota

The notebooks ask for **roles** (`opus`, `sonnet`, `small`, `embedding`) rather than deployment names; `config/models.yaml` maps each role to a deployment in your resource.[^6]

| Role | Deployment in the repo today | Notes |
| --- | --- | --- |
| `opus` | `claude-opus-5` (Hosted on Azure) | Agent SDK notebooks and reasoning-heavy labs |
| `sonnet` | `claude-sonnet-5` (Hosted on Azure) | Default for most labs |
| `small` | falls back to Sonnet when no Haiku deployment exists | Preflight shows a warning |
| `embedding` | `text-embedding-3-large` | Claude has no embeddings model |

Claude rate limits are measured in requests per minute (RPM), uncached input tokens per minute (ITPM) and output tokens per minute (OTPM).[^4] On the repo's reference deployment, twelve learners running the same Messages API cell at once exceed Sonnet's input-token limit, so check headroom with preflight using the real class size.[^1] Request quota increases at T-14; they are a support request, not a slider.[^7]

Module 09 also needs, provisioned by the facilitator: a Foundry project, an existing Azure AI Search index for the Toolbox lookup (`fraud-patterns-index` by default, not created by the repo), the shared Toolbox, and two hosted agents.[^8]

:::note[Coming in the Ignite 2026 update]
Roles will map to Claude Opus 5.5, Sonnet 5.5 and Haiku 5.5, all generally available hosted on Azure and available as Data Zone Standard (US) deployments.[^4] The update will also add infrastructure as code for the resource, deployments, search index and role assignments; Microsoft Learn already documents a Bicep and Terraform path for Claude in Foundry.[^9]
:::

## Tools

| Tool | Version | Check |
| --- | --- | --- |
| Python | 3.10 or later | `py -3 --version` (Windows) or `python3 --version` |
| Azure CLI | 2.60 or later | `az version` |
| VS Code with Jupyter, or Jupyter | — | Notebooks are the lab format |

The `agent-sdk` extra downloads about 240 MB, almost all of it the bundled Claude Code binary, so you don't need Node.js. Install it before the workshop, not during it.[^2]

## Set up your environment

### Option A: dev container

Open the repo in VS Code and choose **Reopen in Container**. The dev container installs Python, the Azure CLI and every dependency. You still need to run `az login`.[^1]

### Option B: local setup

Commands from the repo README:[^1]

```bash
git clone https://github.com/dhangerkapil/foundry-claude-workshop.git && cd foundry-claude-workshop

python -m venv .venv
# Windows:      .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate
pip install -e ".[dev,notebooks,agent-sdk,agents]"

cp .env.example .env                                # then edit
cp config/models.example.yaml config/models.yaml    # then edit

az login
python -m fsi_workshop.cli preflight
```

Install all four extras. Without `notebooks` you can't open a lab; without `agent-sdk`, notebooks 30–33 fail; without `agents`, notebooks 34–36 and the facilitator scripts fail.[^2]

### Configure

1. In `.env`, set the subscription, tenant and resource group, the Foundry endpoints, and a label for your environment. Don't add `ANTHROPIC_API_KEY`: preflight fails if any API-key variable is set.[^2]
2. In `config/models.yaml`, set your deployment names. Set either `foundry.resource` or `foundry.base_url`, not both; the Anthropic SDK treats them as mutually exclusive.[^2]

### Sign in and verify

```powershell
az login --tenant <your tenant guid>
az account set --subscription <your subscription guid>
fsi-workshop validate-config
fsi-workshop preflight --class-size 12
```

`validate-config` makes no network calls. `preflight` checks identity, roles, deployments, quota headroom for your class size, package versions and API-key hygiene, then makes one capped Claude call. **Don't start notebook 01 until it is green.**[^1][^2] Other useful commands:

```bash
python -m fsi_workshop.cli run-live-smoke              # one real Claude call
python -m fsi_workshop.cli generate-data               # rebuild synthetic datasets
./scripts/workshop.sh gates                            # every offline gate
```

### Facilitator pre-provisioning for module 09

```powershell
python scripts/provision_foundry_agents.py   # shared Toolbox and prompt agents (idempotent)
python scripts/deploy_hosted_agent.py        # both hosted-agent containers; builds take minutes
```

After deployment, grant each hosted agent's runtime identity **Foundry User** at the Foundry **account** scope and allow two to five minutes for propagation.[^5][^8]

## Clean up

The repo never deletes agents in code: deletion is a human decision taken after an inventory.[^10]

```bash
python scripts/provision_foundry_agents.py --all    # inventory everything in the project
python scripts/deploy_hosted_agent.py --status      # hosted agents and versions (read-only)
```

- Registered hosted agents have no managed-hosting compute charge once their sessions reach the idle timeout; delete them for ownership or hygiene reasons using the snippets in the cleanup runbook.[^10]
- After deleting a hosted agent, remove its orphaned role assignments with `az role assignment list --scope <account-id>`.[^10]
- Deleting a Foundry account doesn't release quota immediately; a soft-deleted account holds it for up to 48 hours. Purge it the day you tear down:[^10]

```bash
az cognitiveservices account list-deleted -o table
az cognitiveservices account purge --name <account-name> --resource-group <resource-group> --location <region>
```

Locally, delete `.venv`, `.env`, `config/models.yaml` and `.artifacts/` to reset.[^2]

[^1]: Repo [README.md](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/README.md) (Getting started; The capacity problem, stated plainly).
[^2]: Repo [00-setup/README.md](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/00-setup/README.md) (sections 4, 6, 7 and 15).
[^3]: Microsoft Learn, [Claude models in Microsoft Foundry: How Claude models are hosted and billed](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/claude-models#how-claude-models-are-hosted-and-billed).
[^4]: Microsoft Learn, [Claude models in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/claude-models) (Deployment types and regions; Quotas and rate limits); [Configure Claude Code for Microsoft Foundry](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/configure-claude-code) (unsupported subscription types).
[^5]: Repo [docs/delivery/lab-tenant.md](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/docs/delivery/lab-tenant.md) (section 5, RBAC).
[^6]: Repo [config/models.example.yaml](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/config/models.example.yaml) and [.env.example](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/.env.example).
[^7]: Repo [notebooks_src/01-messages-api/01-hosting-and-capacity-probe.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/01-messages-api/01-hosting-and-capacity-probe.py) (section 4, mitigations).
[^8]: Repo [scripts/provision_foundry_agents.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/scripts/provision_foundry_agents.py#L43-L70) and [09-foundry-agent-service/README.md](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/09-foundry-agent-service/README.md).
[^9]: Microsoft Learn, [Deploy Claude models in Microsoft Foundry using Bicep or Terraform](https://learn.microsoft.com/azure/developer/ai/how-to/deploy-claude-foundry).
[^10]: Repo [docs/delivery/cleanup.md](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/docs/delivery/cleanup.md).
