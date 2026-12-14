---
title: Environment setup
sidebar_position: 2
---

This page covers the setup that every workshop shares: the Azure subscription and roles, a Foundry resource and project, model deployments and quota, the local tools, keyless sign-in, region choice, and how to keep cost under control and clean up. Each workshop's **Prerequisites and setup** page adds the exact models, regions and commands its repository expects.

:::tip[Check the current docs]
Microsoft Foundry changes quickly. Version numbers and limits on this page come from the cited Microsoft Learn pages at the time of writing. If a command fails, re-check the linked page first.
:::

## Checklist

| Item | Why you need it | Section |
| --- | --- | --- |
| Azure subscription with Owner, or Contributor + User Access Administrator | Create resources and assign roles to people and managed identities | [Subscription and roles](#azure-subscription-and-roles) |
| A region that offers your models and features | Not every model or feature is in every region | [Choose a region](#choose-a-region) |
| A Foundry resource and project | The workspace for models, agents, evaluations and traces | [Create a Foundry resource and project](#create-a-foundry-resource-and-project) |
| Model deployments with enough quota | Agents call deployed models; quota limits tokens per minute | [Model deployments and quota](#model-deployments-and-quota) |
| Local tools | Run the notebooks, scripts and `azd` templates | [Tools](#tools) |
| Microsoft Entra sign-in | Keyless authentication with role-based access | [Sign in with Microsoft Entra ID](#sign-in-with-microsoft-entra-id-instead-of-keys) |
| A budget and a clean-up plan | Avoid surprise charges after the workshop | [Cost control and clean-up](#cost-control-and-clean-up) |

## Azure subscription and roles

Use a dedicated sandbox subscription, or at least a dedicated resource group, for workshops.

**Roles for the person running setup.** Most workshop templates create resources **and** assign roles to managed identities (for example, the project's managed identity). That needs two kinds of permission:

- **Owner** on the subscription or resource group covers both.
- **Contributor** can create and manage resources but can't assign roles in Azure RBAC.[^roles-privileged] Pair it with **User Access Administrator** or **Role Based Access Control Administrator** to add role assignments. The Foundry `azd` extension documentation gives Contributor plus Role Based Access Control Administrator as one combination that lets you create resources and assign project roles during provisioning.[^azd-ext]

With the Azure CLI, Contributor or Owner on the resource group is enough to create the Foundry resource and project. You still need a role that can assign roles, such as Owner, to grant access to other team members.[^quickstart]

**Roles for workshop participants.** The minimum for building in a project is the **Foundry User** role, assigned to each user and to the project's managed identity.[^rbac] If the person who creates a project in the Foundry portal can assign roles, both assignments are added automatically; this doesn't happen when you deploy from an SDK or the CLI.[^rbac] For a team, use a Microsoft Entra security group instead of individual users.[^quickstart]

:::note[Role names changed]
The Foundry roles were renamed. **Foundry User**, **Foundry Owner**, **Foundry Account Owner** and **Foundry Project Manager** were previously Azure AI User, Azure AI Owner, Azure AI Account Owner and Azure AI Project Manager. Role IDs and permissions didn't change, so older repos and scripts may still use the old names. Learn recommends using role definition IDs in scripts during the rename.[^rbac][^quickstart]
:::

Other roles you may need:

| Task | Role | Notes |
| --- | --- | --- |
| View quota usage across a subscription | **Cognitive Services Usages Reader** at subscription scope | A resource-group assignment doesn't authorize the subscription-scoped usages API.[^quota] |
| Request more quota | For example, **Quota Request Operator** | Free-tier subscriptions aren't eligible.[^quota] |
| Publish agents | **Foundry Project Manager** (minimum) on the Foundry resource | [^rbac] |
| Deploy a fine-tuned model | **Foundry Owner**, or Foundry User plus Foundry Account Owner | Fine-tuning needs data-plane and control-plane permissions.[^rbac] |
| Read agent traces | **Log Analytics Reader** on the connected Application Insights resource | Assigning it needs role-assignment permission, which Contributor alone doesn't grant.[^quickstart] |
| Purge a deleted Foundry resource | Contributor at subscription scope, or Cognitive Services Contributor | Contributor assigned only at resource-group scope can't purge.[^purge] |

**Subscription type matters for Claude.** Claude models in Foundry need a paid Azure subscription with a billing account in a country or region where Anthropic sells the models. Some subscription types, such as Cloud Solution Provider subscriptions, aren't supported.[^claude-deploy]

## Choose a region

Pick one region per workshop environment and check it before you create anything. Learn suggests this order:[^regions]

1. Pick a candidate project region from the Foundry region list.
2. Confirm that each feature you need (agents, evaluations, Foundry IQ, guardrails and so on) is supported there.
3. Check quota for each model in that region. In the Foundry portal, go to **Manage** > **Quota** and turn on **Show all** to see models you haven't deployed yet.

Things that commonly decide the region for financial-services teams:

- **Data residency.** If processing has to stay in the United States or the EU, you need a region inside that data zone and a Data Zone deployment type (see the next section).
- **Model availability by deployment type.** For example, Claude models are offered as Global Standard, and some Hosted on Azure Claude versions are also offered as Data Zone Standard (US).[^claude-concepts]
- **Preview features.** Previews often start in a few regions. Each workshop's prerequisites page and each lab guide name the regions their repos were written for.
- **Private networking.** For network-isolated agents, the virtual network must be in the same region as the Foundry resource.[^networking]

## Create a Foundry resource and project

A Foundry **resource** holds model deployments, connections and quota. A **project** inside it organizes your agents, evaluations and traces. Most workshop templates create both for you with `azd up`. If you set up manually, follow the Learn quickstart. These are its Azure CLI steps, which need Azure CLI 2.80.0 or later and a Bash shell (such as Azure Cloud Shell or WSL).[^quickstart]

```bash
az login

az group create --name my-foundry-rg --location eastus

az cognitiveservices account create \
    --name my-foundry-resource \
    --resource-group my-foundry-rg \
    --kind AIServices \
    --sku S0 \
    --location eastus \
    --custom-domain my-foundry-resource \
    --assign-identity \
    --allow-project-management true

az cognitiveservices account project create \
    --name my-foundry-resource \
    --resource-group my-foundry-rg \
    --project-name my-foundry-project \
    --location eastus
```

Notes from the quickstart:[^quickstart]

- `--custom-domain` must be globally unique. If the name is taken, the command fails with `CustomDomainInUse`.
- `--allow-project-management` can't be changed after you create the resource.
- In the portal, sign in to [Microsoft Foundry](https://ai.azure.com), select **Create new project**, and use **Advanced options** to set the resource group and region.

Then get the project endpoint, which most workshop `.env` files ask for:[^quickstart]

```bash
az cognitiveservices account project show \
    --name my-foundry-resource \
    --resource-group my-foundry-rg \
    --project-name my-foundry-project \
    --query 'properties.endpoints."AI Foundry API"' --output tsv
```

**Connect Application Insights.** Before you run agent exercises, connect an Application Insights resource to the project so traces are stored. Review the tracing security, privacy, retention and cost notes first.[^quickstart] Several workshops rely on traces for evaluation and AgentOps modules.

## Model deployments and quota

### Deployment types

When you deploy a model you choose a deployment type. It decides where inference is processed, how you pay and how much latency varies.[^deploy-types]

| Deployment type | SKU code | Where prompts and responses are processed | Billing |
| --- | --- | --- | --- |
| Global Standard | `GlobalStandard` | Any Azure region | Pay per token |
| Data Zone Standard | `DataZoneStandard` | Within the Microsoft-defined data zone (US, EU or APAC) | Pay per token |
| Standard | `Standard` | Within the Azure geography you choose | Pay per token |
| Global, Data Zone and Regional Provisioned | `GlobalProvisionedManaged`, `DataZoneProvisionedManaged`, `ProvisionedManaged` | As for the matching standard type | Reserved provisioned throughput units (PTU) |
| Global and Data Zone Batch | `GlobalBatch`, `DataZoneBatch` | As for the matching standard type | Discounted, asynchronous, 24-hour target |

Source: Learn deployment types comparison.[^deploy-types] Not every model supports every type; check the model's availability page.[^deploy-types]

Learn's guidance is to start with **Global Standard**: it gets new models first, has the lowest price, the broadest region coverage and the highest default quota.[^deploy-types] Data stored at rest stays in the resource's Azure geography for all types; the type only changes where **inference** is processed.[^deploy-types]

:::info[Why Data Zone matters in financial services]
Many banks, insurers and asset managers have policies or contractual commitments about where customer data is processed. A Global deployment may process prompts and responses in any Azure region. A **Data Zone** deployment keeps that processing inside the US, EU or APAC data zone, and the EU data zone follows the EU Data Boundary.[^deploy-types] Data Zone Standard also has higher default quota than geography-based types.[^deploy-types]

For workshops with synthetic data, Global Standard is usually fine. Use the workshop to **practice the deployment type you will need in production**, so that quota, model availability and region surprises show up early. You can enforce allowed deployment types with Azure Policy.[^deploy-types]
:::

### Check quota before the workshop

Quota is assigned per subscription, per region, per model and per deployment type, in tokens per minute (TPM). Each deployment takes part of that quota; when it runs out, you must reduce another deployment or request more.[^quota]

Ways to check:

- **Foundry portal:** **Manage** > **Quota**. The **Token per minute** tab shows allocations for standard deployments; the **Provisioned throughput unit** tab covers PTU. You can edit allocations and select **Request quota**. Allow up to 15 minutes for changes to show.[^quota]
- **Azure CLI:** list the models and SKUs offered in a region before you deploy:[^quickstart]

  ```bash
  az cognitiveservices model list \
      --location eastus \
      --query "[?model.name=='gpt-5-mini'].{version:model.version,skus:join(',',model.skus[].name)}" \
      --output table
  ```

- **REST APIs:** the **Usages** API returns current usage and limits for a region; the **Model Capacities** API shows where a model has deployable capacity.[^quota]

To request more quota, use **Manage** > **Quota** > **Request quota** in the Foundry portal (public preview). Approval isn't guaranteed, and priority goes to customers who already use their existing quota.[^quota] Claude models have their own rate limits (requests, uncached input tokens and output tokens per minute) that vary by model, deployment type, hosting version and subscription type.[^claude-concepts]

:::warning[A 429 isn't always a quota problem]
Learn distinguishes three causes of HTTP 429: your deployment's rate limit, temporary system capacity pressure, and a temporary rate-limit adjustment on shared Standard deployments. Read the error message and the `x-ratelimit-*` headers before you request more quota, and retry with the `retry-after-ms` back-off.[^quota]
:::

## Tools

Install these once on the machine you will use. Each workshop lists any extra tools.

| Tool | Used for | Install and verify |
| --- | --- | --- |
| **Azure CLI** (`az`) | Sign-in, resource and role commands. The `az cognitiveservices account project` commands need 2.80.0 or later.[^quickstart] | [Install the Azure CLI](https://learn.microsoft.com/cli/azure/install-azure-cli)[^az-install]; check with `az version`, then `az login` |
| **Azure Developer CLI** (`azd`) with the Foundry extensions | Provisioning and deploying workshop templates and hosted agents. The `azd ai` extensions need `azd` 1.37.0 or later.[^install-ext] | Install `azd`, then `azd ext install microsoft.foundry` for the core bundle, or `azd ext install azure.ai.agents` for just the agent commands; check with `azd ext list`, then `azd auth login`[^install-ext] |
| **Python** | Notebooks, SDK samples and hosted agents | Learn's minimum for Foundry development is Python 3.10.[^devenv] Install **3.12 or later** as a baseline. Individual repos state their own minimum or recommended version (some recommend 3.13 or 3.14), and Learn's hosted-agent quickstart uses Python 3.13 or later,[^hosted-qs] so check each workshop's prerequisites. Use a virtual environment.[^devenv] |
| **VS Code** with **Microsoft Foundry Toolkit** | Browse models and agents, build and debug agents, inspect traces | Install VS Code, the .NET Runtime (a Foundry Toolkit dependency) and the Foundry Toolkit extension; confirm **Foundry Toolkit** appears in the Activity Bar.[^toolkit] |
| **Docker** (Docker Desktop on Windows or macOS) | Dev containers, where a repo provides a `devcontainer.json` | The VS Code Dev Containers extension uses a container as the development environment.[^devcontainers] Not every workshop needs it. |
| **Git** | Clone the workshop repositories | [git-scm.com](https://git-scm.com/downloads)[^devenv] |

**One-command option.** Foundry DevPack installs `azd` with the `azd ai` extensions, the Microsoft Foundry Skill for coding agents and, when VS Code is present, the Foundry Toolkit. On Windows it is `winget install Microsoft.FoundryDevPack`. It doesn't install VS Code itself.[^devenv]

:::tip[Work outside synced folders]
Clone repositories into a local folder that isn't synced by OneDrive or similar tools. Virtual environments, `node_modules` and container volumes create many small files that slow down or break sync.
:::

## Sign in with Microsoft Entra ID instead of keys

All workshops assume **keyless** authentication: you sign in with `az login` or `azd auth login`, and code uses `DefaultAzureCredential`, which tries a sequence of credential types until one returns a token.[^entra-keyless]

Why it matters:

- Foundry role assignments apply only when you authenticate with Microsoft Entra ID. An API key grants full access with no role restrictions.[^rbac]
- Microsoft Entra authentication needs the resource's custom subdomain; regional endpoints don't support it.[^auth-tools]
- Once every caller uses tokens, you can disable key-based (local) authentication on the resource,[^entra-keyless] or enforce it with the Azure Policy **Azure AI Services resources should have key access disabled (disable local authentication)**.[^disable-local]

If a workshop repo still reads an API key from `.env`, treat that as a shortcut for the lab, not a pattern to copy into production.

## Private networking

The workshops run on public endpoints to keep setup short. If your organization requires private networking even for sandboxes, plan it before you create the resource: network injection for Foundry Agent Service must be configured when you create the Foundry account and can't be added later, and the virtual network must be in the same region as the Foundry resource.[^networking] See Learn's guide to [network isolation for Microsoft Foundry](https://learn.microsoft.com/azure/foundry/how-to/configure-private-link).[^private-link]

## Cost control and clean-up

### Before the workshop

- **Estimate** with the Azure pricing calculator, and read how each Foundry meter accrues.[^finops]
- **Set an Azure Cost Management budget** on the resource group or subscription. Budgets send alerts on billed cost; they can't block requests.[^cost-analysis]
- **Cap model spend with Foundry cost controls (preview).** A cost control sets a spending or token budget on a Foundry resource or project and can **block usage** when a threshold is reached. Blocked requests fail with HTTP 429 and the header `x-ms-budget-cause: budget_exceeded`.[^cost-controls] During the preview, cost-control spend is an estimate that isn't reconciled with your bill.[^cost-controls-overview]
- **Prefer pay-per-token deployments** for workshops. Batch deployments cost 50% less than Global Standard when a step isn't time-sensitive.[^deploy-types]

### During and after

- Cost appears in Azure Cost Management and the Foundry portal **8 to 24 hours** after usage, so a same-day check can look lower than the final bill.[^cost-analysis]
- Not every resource a workshop creates bills only per request, so an idle environment can still cost money. Clean up the same day, and check each workshop's clean-up section for anything extra it creates.

### Clean up

If you deployed with `azd`, run this from the workshop folder:

```bash
azd down --purge
```

`azd down` deletes the Azure resources the environment created. If the `azd` environment created the Foundry project, that includes the project's resource group and everything in it.[^hosted-qs] The `--purge` flag permanently deletes resources that are soft-deleted by default, such as key vaults, without asking for confirmation.[^azd-ref] Don't run it against a shared or production resource group.[^azd-ext]

If you created resources manually, delete the resource group:[^quickstart]

```bash
az group delete --name my-foundry-rg --yes --no-wait
az group exists --name my-foundry-rg   # returns false when deletion finishes
```

Remove resource locks first; a resource group with locks can't be deleted.[^delete-rg]

**Soft delete and quota.** A deleted Foundry resource can be recovered for 48 hours, and during that time you can't create another resource with the same name unless you purge it.[^purge] If you delete a resource programmatically while it still has deployments, its quota stays unavailable for 48 hours unless you purge the resource.[^quota] To purge, Learn gives this command (needs Contributor at subscription scope or Cognitive Services Contributor):[^purge]

```bash
az resource delete --ids /subscriptions/{subscriptionId}/providers/Microsoft.CognitiveServices/locations/{location}/resourceGroups/{resourceGroup}/deletedAccounts/{resourceName}
```

Foundry projects don't support soft delete, so a deleted project can't be recovered.[^ha]

## Troubleshooting

| Symptom | Likely cause | What to do |
| --- | --- | --- |
| `unrecognized arguments` or `'project' is misspelled` from `az cognitiveservices account project` | Azure CLI older than 2.80.0 | Run `az upgrade`.[^quickstart] |
| `CustomDomainInUse` | The custom subdomain is taken | Choose another resource name.[^quickstart] |
| `DeploymentModelNotSupported` | Model, version or SKU isn't offered in the region | List models in the region and pick a supported combination.[^quickstart] |
| Deployment fails with quota exceeded | Not enough TPM for that model, region and deployment type | Free quota from other deployments, request more, or use another region.[^deploy-types] |
| `azd ai agent init` fails | `azd` older than 1.37.0 or old extensions | Run `azd version` and upgrade `azd` and the Foundry extensions.[^hosted-qs] |
| Can't reuse a resource name after deleting it | The resource is soft-deleted | Purge it, or wait 48 hours.[^purge] |
| Authorization errors from code that worked with a key | Missing Foundry User role for your identity or the project's managed identity | Assign Foundry User to both identities, then retry once the assignment has propagated.[^rbac] |

[^roles-privileged]: Microsoft Learn, [Azure built-in roles for Privileged](https://learn.microsoft.com/azure/role-based-access-control/built-in-roles/privileged) (Contributor, Owner, User Access Administrator, Role Based Access Control Administrator).
[^azd-ext]: Microsoft Learn, [Install the Azure Developer CLI Foundry extensions](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions) and [Microsoft Foundry agent extension overview](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/azure-ai-foundry-extension).
[^quickstart]: Microsoft Learn, [Quickstart: Set up Microsoft Foundry resources](https://learn.microsoft.com/azure/foundry/tutorials/quickstart-create-foundry-resources).
[^rbac]: Microsoft Learn, [Role-based access control for Microsoft Foundry](https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry).
[^quota]: Microsoft Learn, [Manage Azure OpenAI in Microsoft Foundry Models quota](https://learn.microsoft.com/azure/foundry/openai/how-to/quota).
[^purge]: Microsoft Learn, [Recover or purge deleted Microsoft Foundry resources](https://learn.microsoft.com/azure/ai-services/recover-purge-resources).
[^claude-deploy]: Microsoft Learn, [Deploy and use Claude models in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-claude).
[^regions]: Microsoft Learn, [Microsoft Foundry feature availability across cloud regions](https://learn.microsoft.com/azure/foundry/reference/region-support).
[^claude-concepts]: Microsoft Learn, [Claude models in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/claude-models).
[^networking]: Microsoft Learn, [Networking options for Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/networking-options).
[^deploy-types]: Microsoft Learn, [Deployment types for Microsoft Foundry Models](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/deployment-types).
[^az-install]: Microsoft Learn, [How to install the Azure CLI](https://learn.microsoft.com/cli/azure/install-azure-cli).
[^install-ext]: Microsoft Learn, [Install the Azure Developer CLI Foundry extensions](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions).
[^devenv]: Microsoft Learn, [Prepare your development environment](https://learn.microsoft.com/azure/foundry/how-to/develop/install-cli-sdk).
[^hosted-qs]: Microsoft Learn, [Quickstart: Deploy your first hosted agent](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent).
[^toolkit]: Microsoft Learn, [Install Microsoft Foundry Toolkit for Visual Studio Code](https://learn.microsoft.com/azure/foundry/how-to/develop/install-foundry-toolkit-visual-studio-code).
[^devcontainers]: Visual Studio Code documentation, [Developing inside a Container](https://code.visualstudio.com/docs/devcontainers/containers).
[^entra-keyless]: Microsoft Learn, [Configure keyless authentication with Microsoft Entra ID](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/configure-entra-id).
[^auth-tools]: Microsoft Learn, [Authenticate requests to Foundry Tools](https://learn.microsoft.com/azure/ai-services/authentication).
[^disable-local]: Microsoft Learn, [Disable local authentication in Foundry Tools](https://learn.microsoft.com/azure/ai-services/disable-local-auth).
[^private-link]: Microsoft Learn, [How to configure network isolation for Microsoft Foundry](https://learn.microsoft.com/azure/foundry/how-to/configure-private-link).
[^finops]: Microsoft Learn, [Cost and FinOps in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/concepts/manage-costs).
[^cost-analysis]: Microsoft Learn, [Analyze Microsoft Foundry costs in Azure Cost Management](https://learn.microsoft.com/azure/foundry/how-to/analyze-costs-cost-management).
[^cost-controls]: Microsoft Learn, [Create and manage cost controls (preview)](https://learn.microsoft.com/azure/foundry/how-to/create-cost-controls).
[^cost-controls-overview]: Microsoft Learn, [Cost controls overview (preview)](https://learn.microsoft.com/azure/foundry/concepts/cost-controls).
[^azd-ref]: Microsoft Learn, [Azure Developer CLI reference: azd down](https://learn.microsoft.com/azure/developer/azure-developer-cli/reference#azd-down).
[^delete-rg]: Microsoft Learn, [Delete resource groups and resources](https://learn.microsoft.com/azure/azure-resource-manager/management/delete-resource-group).
[^ha]: Microsoft Learn, [High availability and resiliency for Microsoft Foundry projects and Agent Services](https://learn.microsoft.com/azure/foundry/how-to/high-availability-resiliency).
