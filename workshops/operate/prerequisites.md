---
title: Prerequisites and setup
sidebar_label: Prerequisites and setup
sidebar_position: 3
---

# Prerequisites and setup

Everything on this page comes from the repositories' own documentation at the pinned commits. Use a sandbox subscription, not production. For general workstation setup, see the site's [environment setup](/docs/environment-setup) page.

## Accounts and access

| You need | Why | Source |
|---|---|---|
| An Azure subscription with at least one **Foundry resource** (kind `AIServices`, or `OpenAI`) | Every lab reads or calls it | [^req] |
| Microsoft Entra sign-in with the Azure CLI (`az login`) | The scripts use Entra tokens only; there are no API keys | [^req] |
| A Microsoft 365 tenant with Agent 365 and the AI Administrator role (optional) | Only for the Agent 365 parts of module 10; everything else runs in Azure alone | [LAB662 guide](/labs/w5-lab662-agent-governance) |
| Rights in your Entra tenant to register an application and assign app roles (optional) | Only if you deploy the module 9 reference yourself | [THR1001 guide](/labs/w5-thr1001-domain-agents-governance) |

### Roles

The repository states that least privilege was **not** tested for its scripts; the test identity held Owner[^rbac]. The request-level guide did test its gateway and reader roles on their own[^rlm-roles].

| What | Role | Scope | Source |
|---|---|---|---|
| Model catalog, deployments, Azure Monitor metrics | **Reader** | Subscription (the catalog is a subscription-scope call) | [^rbac] |
| Inference calls in the scripts | **Foundry User** or an equivalent data-plane role | Foundry resource (or use `-SkipInference`) | [^rbac] |
| Retail Prices API | None (anonymous) | — | [^rbac] |
| Cost Management queries | **Reader** or **Cost Management Reader**. On an Enterprise Agreement, account owners must be allowed to view charges | Subscription | [^rbac] |
| Reading Foundry's diagnostic logs | **Log Analytics Reader** | Workspace | [^rbac] |
| Creating the diagnostic setting | **Monitoring Contributor** (Owner or Contributor also work) | Foundry resource and workspace | [^rbac][^rlm-roles] |
| Deploying the billing audit | **Owner**, or **Contributor** plus **Role Based Access Control Administrator** | The subscription you deploy to, and each subscription with Foundry resources you audit | [^impl-roles] |
| Model lifecycle watch | **Reader** | Subscription | [^watch-req] |

## Models and quota

- **Deployments.** The telemetry script exercises one chat deployment **per publisher** by default, because single-publisher tests hide the most expensive metering mistakes[^quick]. One OpenAI chat deployment is enough to start. Adding an Anthropic Claude deployment unlocks the CCU material, and xAI, DeepSeek, Mistral AI or model router deployments unlock the matching findings.
- **Demo model.** The repository's walkthrough uses `gpt-4.1-mini` as its example chat deployment[^walk]. Learn's retirement schedule lists `gpt-4.1-mini` (2025-04-14) as deprecated[^retire]; check that you can still deploy it, or use any current chat model and substitute its name.
- **Traffic.** Some modules need traffic that is at least a day old, because cost data arrives 8 to 24 hours after usage[^costterms]. Send a few dozen small requests the day before.

## Tools

| Tool | Version | Used by | Source |
|---|---|---|---|
| PowerShell | **7.0 or later** (7.5 or later for `Export-FoundryTokenMetrics.ps1`) | All repository scripts | [^req][^export] |
| Azure CLI | Current, signed in with `az login` | All scripts | [^req] |
| Azure Cloud Shell (Bash) | Built in | The request-level guide's commands (tested with Azure CLI 2.91.0) | [^rlm-tools] |
| Git | Current | Cloning the repositories | General |
| A browser | Current | The Deploy to Azure form, the workbook, Grafana dashboards, Foundry and Agent 365 portals | — |

The model lifecycle watch also runs on Windows PowerShell 5.1[^watch-req].

## Set up the environment

### 1. Clone the repositories at the pinned commits

Keep a read-only reference clone at the commit this site documents.

```powershell
git clone https://github.com/dhangerkapil/foundry-usage-metering.git
cd foundry-usage-metering
git checkout 658a48dd32fa72f29b4b5cd5c2818fceb667c4bd
cd ..
git clone https://github.com/dhangerkapil/foundry-model-catalog-watcher.git
cd foundry-model-catalog-watcher
git checkout 224be1773b4d18f26e92ff6e9bdf8108cfc1755c
```

`Build-FoundryPriceTable.ps1` must stay in the same folder as `Get-FoundryUsageTelemetry.ps1`[^req].

### 2. Sign in and run a read-only check

From the `foundry-usage-metering` folder[^quick]:

```powershell
az login

# Read-only: no tokens spent, for an identity without data-plane access
.\Get-FoundryUsageTelemetry.ps1 -AccountName my-foundry-account -SkipInference
```

`-ResourceGroup` and `-SubscriptionId` are resolved from your `az` context when you leave them out[^quick].

### 3. Turn on Foundry's request logs (modules 4 and 5)

The request-level guide uses Bash in Azure Cloud Shell. Collect your values, then run its Steps 2 and 3 exactly as written[^rlm-values][^rlm-step2][^rlm-step3]:

```bash
SUBSCRIPTION_ID="<subscription-id>"
FOUNDRY_RG="<foundry-resource-group>"
FOUNDRY_NAME="<foundry-resource-name>"
LOCATION="<region>"
LOG_RG="<resource-group-for-the-workspace>"
LOG_WORKSPACE="<workspace-name>"
SETTING_NAME="foundry-request-metering"
GATEWAY_OBJECT_ID="<gateway-identity-object-id>"

FOUNDRY_ID=$(az cognitiveservices account show --subscription "$SUBSCRIPTION_ID" \
  --resource-group "$FOUNDRY_RG" --name "$FOUNDRY_NAME" --query id --output tsv)

if [ "$(az group exists --subscription "$SUBSCRIPTION_ID" --name "$LOG_RG")" = "false" ]; then
  az group create --subscription "$SUBSCRIPTION_ID" --name "$LOG_RG" --location "$LOCATION" \
    --query "properties.provisioningState" --output tsv
fi

az monitor log-analytics workspace create --subscription "$SUBSCRIPTION_ID" \
  --resource-group "$LOG_RG" --workspace-name "$LOG_WORKSPACE" --location "$LOCATION" \
  --retention-time 30 --query "provisioningState" --output tsv

WORKSPACE_ID=$(az monitor log-analytics workspace show --subscription "$SUBSCRIPTION_ID" \
  --resource-group "$LOG_RG" --workspace-name "$LOG_WORKSPACE" --query id --output tsv)

az monitor diagnostic-settings create --subscription "$SUBSCRIPTION_ID" \
  --name "$SETTING_NAME" \
  --resource "$FOUNDRY_ID" \
  --workspace "$WORKSPACE_ID" \
  --logs '[{"category":"RequestResponse","enabled":true},{"category":"AzureOpenAIRequestUsage","enabled":true}]' \
  --query "name" --output tsv
```

Enable exactly these two categories, **Request and Response Logs** and **Azure OpenAI Request Usage**; the guide explains why `allLogs` and `AllMetrics` only add cost[^rlm-step3]. A resource can have at most five diagnostic settings, and two settings can't send the same category to the same workspace, so check what already exists first (the guide's Step 1)[^rlm-step1]. If you run these commands in Git Bash on Windows instead of Cloud Shell, run `export MSYS_NO_PATHCONV=1` first[^rlm-tools].

### 4. Deploy the billing audit (module 5), the day before

Check the implementation guide's prerequisites and roles first[^impl-prereq]. Then either select the **Deploy to Azure** button in the repository's README[^deploy], or deploy the same template with the Azure CLI and a parameters file[^impl-cli]:

```powershell
az group create --subscription <subscription-id> --name rg-foundry-billing-audit --location eastus2
az deployment group create --subscription <subscription-id> --resource-group rg-foundry-billing-audit `
    --template-uri https://raw.githubusercontent.com/dhangerkapil/foundry-usage-metering/main/billing-audit/azuredeploy.json `
    --parameters '@audit.parameters.json'
```

The deployment takes about two minutes, and the first copy runs about an hour later[^impl-check]. The button and the `--template-uri` above deploy from the repository's `main` branch, not from the pinned commit[^impl-cli].

### 5. Prepare the model lifecycle watch (module 8)

From the `foundry-model-catalog-watcher` folder, run it once to write the baseline[^watch-quick]:

```powershell
# First run — writes a baseline, reports nothing
.\Watch-FoundryModels.ps1 -Regions eastus2 -Providers OpenAI,Anthropic
```

### 6. Governance track (modules 9 to 12)

Each module is built on a lab guide with its own prerequisites. Read them before the day, and decide which parts you will demonstrate and which attendees will run:

- [THR1001 guide: Before you start](/labs/w5-thr1001-domain-agents-governance) (Azure subscription, Entra app registration rights, API Management Standard v2)
- [LAB662 guide: Before you start](/labs/w5-lab662-agent-governance) (Azure sandbox for Azure Policy and Foundry; Agent 365 tenant for the rest)
- [LAB684 guide: Before you start](/labs/w5-lab684-zero-trust-for-ai) (browser only)
- [LAB722 guide: Before you start](/labs/w5-lab722-aca-multitenant-agents) (Azure subscription, Azure Container Apps Sandboxes, Foundry hosted agents)

## Clean up

Do this the same day, unless you keep the audit running on purpose.

1. **Delete the demo agent**, if you created one with the demo walkthrough (its Step 7). Deleting it also removed its agent identity in the repository's test[^walk-clean].
2. **Remove the billing audit.** Follow "Remove everything" in the implementation guide[^impl-remove]: remove the copy identity's role assignments **first** (they outlive the identity), then delete the audit's resource group. If you used an existing Automation account or workspace, delete the audit's runbook, schedules and runtime environment, and its six `Foundry*_CL` tables, with the commands in the guide.
3. **Remove the request-log setup**, if you created it only for the workshop[^rlm-remove]:

   ```bash
   az monitor diagnostic-settings delete --subscription "$SUBSCRIPTION_ID" \
     --resource "$FOUNDRY_ID" --name "$SETTING_NAME"

   az monitor log-analytics workspace delete --subscription "$SUBSCRIPTION_ID" \
     --resource-group "$LOG_RG" --workspace-name "$LOG_WORKSPACE" --force true --yes
   ```

   `--force true` deletes the workspace permanently instead of keeping it recoverable for 14 days.
4. **Model lifecycle watch.** Delete `model-watch-state.json` if you don't want to keep the baseline. The script creates no Azure resources; it only needs Reader[^watch-req].
5. **Governance labs.** Follow the **Clean up** section of each lab guide you deployed.

[^req]: Repo: [README.md, "Requirements"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/README.md#L1301-L1316)
[^rbac]: Repo: [README.md, "RBAC"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/README.md#L1317-L1333)
[^rlm-roles]: Repo: [docs/request-level-metering.md, "Roles"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/request-level-metering.md#L114-L128)
[^rlm-tools]: Repo: [docs/request-level-metering.md, "Tools"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/request-level-metering.md#L129-L137)
[^rlm-values]: Repo: [docs/request-level-metering.md, "Values you need"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/request-level-metering.md#L138-L159)
[^rlm-step1]: Repo: [docs/request-level-metering.md, Step 1](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/request-level-metering.md#L160-L213)
[^rlm-step2]: Repo: [docs/request-level-metering.md, Step 2](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/request-level-metering.md#L214-L250)
[^rlm-step3]: Repo: [docs/request-level-metering.md, Step 3](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/request-level-metering.md#L251-L298)
[^rlm-remove]: Repo: [docs/request-level-metering.md, "Remove the test setup"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/request-level-metering.md#L1566-L1579)
[^impl-prereq]: Repo: [docs/billing-audit-implementation-guide.md, steps 1 and 2](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/billing-audit-implementation-guide.md#L32-L155)
[^impl-roles]: Repo: [docs/billing-audit-implementation-guide.md, "To deploy"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/billing-audit-implementation-guide.md#L47-L86)
[^impl-cli]: Repo: [docs/billing-audit-implementation-guide.md, "From the command line"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/billing-audit-implementation-guide.md#L257-L289)
[^impl-check]: Repo: [docs/billing-audit-implementation-guide.md, steps 4 and 5](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/billing-audit-implementation-guide.md#L203-L323)
[^impl-remove]: Repo: [docs/billing-audit-implementation-guide.md, "Remove everything"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/billing-audit-implementation-guide.md#L772-L823)
[^deploy]: Repo: [README.md, "Deploy the billing audit"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/README.md#L28-L54)
[^quick]: Repo: [README.md, "Quick start"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/README.md#L960-L985)
[^export]: Repo: [README.md, "Export the token metrics before they expire"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/README.md#L437-L482)
[^walk]: Repo: [docs/demo-walkthrough.md, "Before you start"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/demo-walkthrough.md#L40-L70)
[^walk-clean]: Repo: [docs/demo-walkthrough.md, "Step 7: Clean up"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/demo-walkthrough.md#L619-L635)
[^watch-req]: Repo: [foundry-model-catalog-watcher README.md, "Requirements"](https://github.com/dhangerkapil/foundry-model-catalog-watcher/blob/224be1773b4d18f26e92ff6e9bdf8108cfc1755c/README.md#L44-L50)
[^watch-quick]: Repo: [foundry-model-catalog-watcher README.md, "Quick start"](https://github.com/dhangerkapil/foundry-model-catalog-watcher/blob/224be1773b4d18f26e92ff6e9bdf8108cfc1755c/README.md#L52-L75)
[^retire]: Learn: [Model retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
[^costterms]: Learn: [Cost and FinOps in Microsoft Foundry, cost terms](https://learn.microsoft.com/azure/foundry/concepts/manage-costs#cost-terms)
