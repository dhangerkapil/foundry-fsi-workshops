---
title: Prerequisites and setup
sidebar_label: Prerequisites and setup
sidebar_position: 3
description: Accounts, roles, models, tools and the exact set-up steps for the Agentic AI Immersion repo, plus clean-up.
---

# Prerequisites and setup

This page follows the repo's own set-up instructions.[^readme-start] Allow about an hour the first time: most of it is portal work and waiting for role assignments to take effect. The site-wide [environment setup](/docs/environment-setup) page covers tools that every workshop shares.

## Accounts and roles

- An **Azure subscription** where you can create a Microsoft Foundry resource and project, an Azure AI Search service and Application Insights, and where you (or an administrator) can assign Azure roles.
- Sign-in through **Microsoft Entra ID**. The workshop is Entra-only: every notebook uses `DefaultAzureCredential` (your `az login` session) and no API keys.[^readme-start]
- **GitHub Copilot** in VS Code if you plan to run the [bring your own use case](./modules/15-bring-your-own-use-case.md) lab.[^byouc]

Roles go to three identities: **your user**, the **project managed identity** and the **Azure AI Search managed identity**.[^readme-roles]

| Role | Assignee | Scope | Needed for |
|---|---|---|---|
| Foundry User | You and the project managed identity | Foundry account | All notebooks. The project identity does not always get it automatically; missing it causes `ProjectMIUnauthorized` in the evaluation notebooks |
| Cognitive Services OpenAI User | You, project identity, Search identity | Foundry account | Chat and embedding model calls |
| Cognitive Services User | Project identity and Search identity | Foundry account | The Foundry IQ reasoning model (notebook 8) |
| Storage Blob Data Contributor | You (and the project identity) | Project storage account | File search uploads and evaluations |
| Search Index Data Contributor, Search Index Data Reader, Search Service Contributor | You | Azure AI Search | Creating indexes and knowledge bases (notebooks 5 and 8) |
| Search Index Data Reader | Project identity | Azure AI Search | Agent runtime access to the knowledge base |

For the hosted-agent module the deploying identity also needs **Foundry Project Manager** at project scope; invoking only needs **Foundry Agent Consumer**, and developers can use **Foundry User**.[^hosted]

## Models and quota

Deploy these models in your Foundry project (Global Standard is the usual choice):[^readme-start][^env]

| Deployment | Used by |
|---|---|
| `gpt-5.4` | Every notebook (primary chat model, also `FOUNDRY_MODEL` for Agent Framework) |
| `gpt-5.4-mini` | Model router notebook, hosted agents |
| `gpt-5.4-nano` | Model router notebook (skipped if not deployed) |
| `text-embedding-3-large` | AI Search, Foundry IQ and memory notebooks |

The repo does not state token-per-minute quota requirements. A class of 20 running the same notebooks at the same time needs more than the default quota on `gpt-5.4`, so check your subscription's quota in the region you choose before the event (specific figures unverified). The README suggests a region such as East US 2.[^readme-start]

## Tools

- **Option A (recommended): Dev Container.** Docker and VS Code with the Dev Containers extension. The container image ships Python 3.14, Azure CLI, Azure Developer CLI (`azd`), GitHub CLI and Jupyter support.[^devcontainer]
- **Option B: local.** Python 3.12 or later (3.14 recommended, matching the pinned lock file), Azure CLI, and `azd` for the hosted-agent and AgentOps modules.[^readme-start]
- **Docker** to run Redis for `agent-framework/threads/2-redis-chat-message-store-thread.ipynb`.
- For hosted agents: Azure CLI 2.80 or later and the current `azd` with the `azure.ai.agents` extension.[^hosted]

## Set up the environment

### Option A: Dev Container

1. Clone the repo and open it in VS Code.
2. Press `F1` and choose **Dev Containers: Reopen in Container**. The first build takes about five minutes.
3. Your local Azure credentials are mounted into the container.[^readme-start]

### Option B: local set-up

Clone the repo and check Python. The README currently shows an older repository name in its clone command; use the URL below.

```powershell
# Clone the repository
git clone https://github.com/dhangerkapil/agentic-ai-immersion.git
cd agentic-ai-immersion

# Verify Python version
python --version  # Python 3.12+ (3.14 recommended — matches the pinned lock & Dev Container)
```

Create a virtual environment and install the pinned dependencies:[^readme-start]

```powershell
# Create and activate virtual environment
python -m venv .venv
.\.venv\Scripts\activate

# Install dependencies (versions are pinned for consistency)
pip install -r requirements.txt
```

### Sign in to Azure

```powershell
az login           # opens a browser; pick the subscription that has your Foundry project
az account show    # confirm the right subscription is active
```

### Create the Foundry project and deploy models

1. In the [Foundry portal](https://ai.azure.com), select **Create project**. This creates the Foundry resource, a project and default storage.
2. In the project, open **Models + endpoints**, select **Deploy**, and deploy `gpt-5.4`, `gpt-5.4-mini`, `gpt-5.4-nano` and `text-embedding-3-large`. Wait until each shows **Succeeded**.
3. Under **Connections**, add Azure AI Search and Application Insights connections for the search and observability notebooks.[^readme-start]
4. For `7-mcp-tools`, add a **Foundry MCP Server** connection and note its connection ID (the notebook walks through this).[^env]

### Configure `.env`

Copy `.env.example` to `.env` at the repo root (`cp .env.example .env`). The example file is the annotated source of truth for every variable.[^env] The essentials are:

```env
# Microsoft Foundry project — one endpoint shared by every notebook and agent
FOUNDRY_PROJECT_ENDPOINT=https://<your-foundry>.services.ai.azure.com/api/projects/<your-project>
AZURE_AI_MODEL_DEPLOYMENT_NAME=gpt-5.4
EMBEDDING_MODEL_DEPLOYMENT_NAME=text-embedding-3-large

# Cheaper tiers for 13-model-router.ipynb
MODEL_DEPLOYMENT_NAME_MINI=gpt-5.4-mini
MODEL_DEPLOYMENT_NAME_NANO=gpt-5.4-nano

# Agent Framework Foundry client convention (agent-framework/ notebooks)
FOUNDRY_MODEL=gpt-5.4

# Azure OpenAI v1 surface (agent-framework workflows / middleware / threads)
AZURE_OPENAI_ENDPOINT=https://<your-foundry>.openai.azure.com/openai/v1
AZURE_OPENAI_API_KEY=        # leave BLANK — this workshop uses Entra ID (az login), not keys

# Azure AI Search (notebooks 5 & 8, context-providers/2)
AZURE_AI_SEARCH_ENDPOINT=https://<your-search>.search.windows.net
```

The Foundry IQ notebook also needs `PROJECT_RESOURCE_ID`, and the MCP notebook needs `FOUNDRY_MCP_CONNECTION_ID`; both are described in `.env.example`.[^env] The project endpoint is on the project's **Overview** page in the Foundry portal; the Search URL is on the Search resource's **Overview** page in the Azure portal.

### Assign roles

The fastest path is the repo's idempotent set-up script. It assigns every role above to your user, the project identity and the Search identity, and opens storage networking:[^perm]

```powershell
./scripts/setup-permissions.ps1 -SubscriptionId "<sub-id>" -ResourceGroup "<rg>" `
    -AccountName "<foundry-account>" -ProjectName "<project>" `
    -SearchServiceName "<search-service>" -StorageAccountName "<storage>" -OpenStoragePublicAccess
```

<details>
<summary>Prefer to assign roles by hand? These are the commands the script runs.</summary>

```powershell
# ── Fill in your resource names ──
$SUB = "<sub-id>"; $RG = "<rg>"; $ACCOUNT = "<foundry-account>"; $PROJECT = "<project>"
$SEARCH = "<search-service>"; $STORAGE = "<storage-account>"

# Scopes — the Foundry account uses Microsoft.CognitiveServices (NOT ML workspaces)
$ACCOUNT_SCOPE = "/subscriptions/$SUB/resourceGroups/$RG/providers/Microsoft.CognitiveServices/accounts/$ACCOUNT"
$STORAGE_SCOPE = "/subscriptions/$SUB/resourceGroups/$RG/providers/Microsoft.Storage/storageAccounts/$STORAGE"
$SEARCH_SCOPE  = "/subscriptions/$SUB/resourceGroups/$RG/providers/Microsoft.Search/searchServices/$SEARCH"

# Identities
$USER_ID    = az ad signed-in-user show --query id -o tsv
$PROJECT_MI = az rest --method get --url "https://management.azure.com$ACCOUNT_SCOPE/projects/$PROJECT?api-version=2025-04-01-preview" --query identity.principalId -o tsv
$SEARCH_MI  = az search service show -n $SEARCH -g $RG --query identity.principalId -o tsv

# Foundry User role ID (use the GUID — the role was renamed from "Azure AI User")
$FOUNDRY_USER = "53ca6127-db72-4b80-b1b0-d745d6d5456d"

# ── YOU (user) ──
az role assignment create --role $FOUNDRY_USER --assignee-object-id $USER_ID --assignee-principal-type User --scope $ACCOUNT_SCOPE
az role assignment create --role "Cognitive Services OpenAI User" --assignee-object-id $USER_ID --assignee-principal-type User --scope $ACCOUNT_SCOPE
az role assignment create --role "Storage Blob Data Contributor" --assignee-object-id $USER_ID --assignee-principal-type User --scope $STORAGE_SCOPE
az role assignment create --role "Search Index Data Contributor" --assignee-object-id $USER_ID --assignee-principal-type User --scope $SEARCH_SCOPE
az role assignment create --role "Search Index Data Reader" --assignee-object-id $USER_ID --assignee-principal-type User --scope $SEARCH_SCOPE
az role assignment create --role "Search Service Contributor" --assignee-object-id $USER_ID --assignee-principal-type User --scope $SEARCH_SCOPE

# ── PROJECT managed identity ──
az role assignment create --role $FOUNDRY_USER --assignee-object-id $PROJECT_MI --assignee-principal-type ServicePrincipal --scope $ACCOUNT_SCOPE
az role assignment create --role "Cognitive Services OpenAI User" --assignee-object-id $PROJECT_MI --assignee-principal-type ServicePrincipal --scope $ACCOUNT_SCOPE
az role assignment create --role "Cognitive Services User" --assignee-object-id $PROJECT_MI --assignee-principal-type ServicePrincipal --scope $ACCOUNT_SCOPE
az role assignment create --role "Storage Blob Data Contributor" --assignee-object-id $PROJECT_MI --assignee-principal-type ServicePrincipal --scope $STORAGE_SCOPE
az role assignment create --role "Search Index Data Reader" --assignee-object-id $PROJECT_MI --assignee-principal-type ServicePrincipal --scope $SEARCH_SCOPE

# ── AI SEARCH managed identity (Foundry IQ — embeddings + reasoning model) ──
az role assignment create --role "Cognitive Services OpenAI User" --assignee-object-id $SEARCH_MI --assignee-principal-type ServicePrincipal --scope $ACCOUNT_SCOPE
az role assignment create --role "Cognitive Services User" --assignee-object-id $SEARCH_MI --assignee-principal-type ServicePrincipal --scope $ACCOUNT_SCOPE

# ── Storage networking — let the managed Foundry services reach the account (RBAC still enforced) ──
az storage account update -n $STORAGE -g $RG --public-network-access Enabled
```

</details>

:::caution[Things that trip people up]
- **Role propagation** takes 5–15 minutes. A 401 or 403 straight after set-up usually means "wait and retry".[^readme-roles]
- **Storage networking:** evaluations and agent file search need the managed services to reach project storage. If storage is private-only you see `AuthorizationFailure` 403s. The script enables public network access (RBAC still applies); in a locked-down subscription use private endpoints that Foundry can reach instead. Agree this with your security team before the event.
- **Redis** for `threads/2`: start it first with `docker run -d --name redis-workshop -p 6379:6379 redis:7-alpine`.[^readme-roles]
:::

### Verify the set-up

```powershell
python -c "from dotenv import load_dotenv; load_dotenv(); import os; from azure.identity import DefaultAzureCredential; from azure.ai.projects import AIProjectClient; AIProjectClient(endpoint=os.environ['FOUNDRY_PROJECT_ENDPOINT'], credential=DefaultAzureCredential()); print('✅ Connected to Foundry')"
```

Then open `azure-ai-agents/1-basics.ipynb` and run it end to end.[^readme-start]

Facilitators can run the whole notebook set unattended the day before with the repo's validation runner:[^runner]

```powershell
pwsh -NoProfile -File scripts/run-workshop-validation.ps1
```

## Clean-up

The repo does not yet have a single clean-up step, so clean up in three places:

1. **Agents and agent versions.** Most notebooks end with a clean-up cell. In several of them the delete calls are commented out so agents stay visible in the Foundry portal after class; uncomment them, or delete agents from the project's **Agents** page.[^routines]
2. **Notebook-created resources.** The memory notebooks delete their memory stores, and notebook 10 has sections that delete its skills and the hosted agent.[^hosted-nb] The Foundry IQ notebook's clean-up cell (step 11) is fully commented out: uncomment it to delete the agent, knowledge base, knowledge sources and indexes, and remove the project connection it created from the portal.[^iq]
3. **Azure resources.** If you created a dedicated resource group for the workshop, delete it. Do not run `azd down` against a shared Foundry project unless you intend to remove the resources that `azd` environment manages.[^hosted]

:::note[Coming in the Ignite 2026 update]
The update will add an `azd up` template that provisions the project, models, Search, Application Insights and role assignments in one step, restore the delete calls in every notebook, and add a dedicated clean-up page with `azd down`. It will also refresh the pinned SDKs to their current releases and the hosted-agent tooling to the single `azure.yaml` format.[^migrate]
:::

[^readme-start]: Repo README, "Getting Started": https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/README.md#-getting-started
[^readme-roles]: Repo README, "Step 6: Required Azure RBAC Roles & Storage Access": https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/README.md#step-6-required-azure-rbac-roles--storage-access
[^byouc]: Repo `byouc/README.md`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/byouc/README.md
[^hosted]: Repo `hosted-agents/README.md`, prerequisites and deploy: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/hosted-agents/README.md
[^env]: Repo `.env.example`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/.env.example
[^devcontainer]: Repo `.devcontainer/devcontainer.json`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/.devcontainer/devcontainer.json
[^perm]: Repo `scripts/setup-permissions.ps1`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/scripts/setup-permissions.ps1
[^runner]: Repo `scripts/run-workshop-validation.ps1`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/scripts/run-workshop-validation.ps1
[^routines]: For example, the clean-up cell in `azure-ai-agents/11-routines.ipynb`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/azure-ai-agents/11-routines.ipynb
[^iq]: `azure-ai-agents/8-foundry-IQ-agents.ipynb`, step 11: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/azure-ai-agents/8-foundry-IQ-agents.ipynb
[^hosted-nb]: `azure-ai-agents/10-hosted-agent-with-skills.ipynb`, sections 8 and 9: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/azure-ai-agents/10-hosted-agent-with-skills.ipynb
[^migrate]: Microsoft Learn, Migrate hosted agents to the latest version: https://learn.microsoft.com/azure/foundry/agents/how-to/migrate-hosted-agent-preview
