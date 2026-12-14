---
title: "7. Deploy to Azure (optional)"
sidebar_label: "7. Deploy to Azure"
sidebar_position: 7
---

# 7. Deploy to Azure (optional)

## Learning objectives

- Map each Azure component in the reference architecture to its responsibility.
- Explain how Durable Functions fans out one idempotent check per commitment and resumes safely.
- Deploy the reference environment with the repo's Bicep template and post-deployment steps.
- Identify the security controls the deployment depends on.

## What you build

A shared evaluation environment in your own resource group: Container Apps for the API and web front end, Azure SQL, a Durable Functions app on Flex Consumption with its Storage account, logging, and role assignments, reusing your existing Foundry project and Azure AI Search service.[^quickstart][^bicep]

**Files used**

- [QUICKSTART.md, "Option B: Deploy to Azure"](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/QUICKSTART.md): the eight deployment steps.
- [scaffold/infra/main.bicep](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/infra/main.bicep) and [main.parameters.json](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/infra/main.parameters.json): infrastructure and the placeholder parameter template.
- [scaffold/functions/function_app.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/functions/function_app.py): the orchestrator and activities.
- [docs/deployment-runbook.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/docs/deployment-runbook.md): release validation and operations.
- [SECURITY.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/SECURITY.md): security guidance.

## How it works

**Durable execution.** Durable Functions is an Azure Functions extension for stateful workflows written as orchestrator and activity functions; the runtime manages state, checkpoints, retries and recovery.[^learn-durable] In the repo, FastAPI creates a run and one check row per active commitment, then starts the orchestrator. The orchestrator asks FastAPI which checks are not done and runs activities in bounded batches with retry and backoff (three attempts, exponential). Each activity calls an internal FastAPI endpoint, which commits the verdict, redlines and audit records before returning success.[^arch][^functions]

**Idempotent by design.** Database unique constraints make concurrent retries safe, a persisted result turns a replay into a no-op, one permanently failed check does not strand later batches, and resume re-triggers the same run over the remaining checks only.[^arch][^runbook]

```mermaid
flowchart LR
  UI[Next.js web app] -->|Entra token| API[FastAPI on<br/>Container Apps]
  API -->|function key| ORCH[Durable orchestrator]
  ORCH -->|batched activities,<br/>internal token| API
  API --> SQL[(Azure SQL:<br/>state, verdicts, audit)]
  API --> IQ[Foundry IQ /<br/>Azure AI Search]
  API --> FM[Foundry models]
  ORCH --> ST[(Storage:<br/>history, queues)]
```

**Security model.** Microsoft Entra ID protects user-facing APIs and supplies the reviewer identity; managed identities are preferred for data-plane access; the Durable starter is protected by a Function key; internal callbacks use a secret token; and the local `DEV_USER` bypass must not be configured in Azure.[^arch] The template grants the API identity the Cognitive Services OpenAI User role on Foundry and Search index and service contributor roles on Search.[^foundryrole][^searchrole]

## Steps

The full commands are in the repo's quickstart; this is the sequence with the first command of each step.[^quickstart]

1. **Private parameter file.** Copy the template and replace every `REPLACE_WITH_...` value. Never commit the populated file.

   ```powershell
   $privateParameters = Join-Path $PWD "contract-review.private.parameters.json"
   Copy-Item scaffold\infra\main.parameters.json $privateParameters
   ```

   Generate the internal callback token and create the single-tenant API app registration with the `access_as_user` scope, as the quickstart describes.
2. **Resource group and registry.**

   ```powershell
   az login
   az account set --subscription <subscription-id-or-name>
   az group create --name <resource-group> --location <region>
   az acr create `
     --resource-group <resource-group> `
     --name <globally-unique-acr-name> `
     --sku Basic
   ```

3. **Build the images** with `az acr build` for the API (`contract-review-api:v1`) and a bootstrap web image.
4. **Deploy Bicep**, read the outputs, register the SPA application with the generated web URL, and create the API's contained Azure SQL user with `sqlcmd`.

   ```powershell
   az deployment group create `
     --name $deploymentName `
     --resource-group <resource-group> `
     --template-file scaffold/infra/main.bicep `
     --parameters "@$privateParameters"
   ```

5. **Deploy the Durable Functions package** as a ZIP with `az functionapp deployment source config-zip`, then set `DURABLE_STARTER_URL` on the API. Treat the Function key as a secret.
6. **Rebuild the front end** with the API URL and Entra settings, and update the web Container App.
7. **Provision Foundry IQ** with `scripts/provision_foundry_iq.py`, as in [module 3](./03-foundry-iq-retrieval.md).
8. **Validate.** `GET /health` reports `status=ok` and `auth_bypass=false`; anonymous `GET /checks` returns 401; preview, run and export work. The runbook adds: no flagged verdict lacks a citation, every affected target has three variants, and reject or escalate export no accepted language.[^quickstart][^runbook]

When you finish, follow the clean-up steps on the [prerequisites](../prerequisites.md#clean-up) page.

## FSI angle

**Woodgrove Bank** (fictional) runs a pilot for its loan-documentation team in a sandbox subscription. A credit agreement with 120 commitments fans out as 120 activities. If the model endpoint throttles midway, failed activities retry with backoff, completed checks are skipped rather than re-run or duplicated, and an operator resumes the run the next morning. The audit records in Azure SQL and the Entra reviewer identity give internal audit the evidence trail it asks for.

:::note[Coming in the Ignite 2026 update]
Today the deployment is a manual sequence with a hand-built parameter file. The update will add an `azd` template with hooks for the post-deployment steps, a lighter "Foundry and Search only" path for workshops, refreshed resource API versions, and a current Node.js LTS front-end image. It will also offer an optional variant that packages the verifier and redline workflow as a hosted agent in Foundry Agent Service, which manages containerization, scaling, identity and versioning.[^learn-hosted]
:::

## Check your understanding

1. An activity times out after the verdict was saved. What happens on retry?

   <details><summary>Answer</summary>The worker finds the persisted result and the retry becomes a no-op; unique constraints prevent duplicate verdicts.</details>

2. Which two secrets protect the path between the API and the Functions app?

   <details><summary>Answer</summary>The Function key on the Durable starter URL, and the internal callback token that activities send to the worker's internal endpoints.</details>

3. Why does the template reuse an existing Foundry project and Search service instead of creating them?

   <details><summary>Answer</summary>So model and search deployment choices stay under the deploying organization's control. It also means deleting the deployment's resource group does not remove them.</details>

[^quickstart]: Repo quickstart, "Option B: Deploy to Azure": [QUICKSTART.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/QUICKSTART.md)
[^bicep]: Repo Bicep template: [scaffold/infra/main.bicep](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/infra/main.bicep)
[^arch]: Repo architecture, "Durable execution", "Security model" and "Failure behavior": [docs/architecture.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/docs/architecture.md)
[^functions]: Repo Durable Functions app: [scaffold/functions/function_app.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/functions/function_app.py#L1-L27)
[^runbook]: Repo deployment runbook: [docs/deployment-runbook.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/docs/deployment-runbook.md)
[^foundryrole]: Repo Bicep module: [scaffold/infra/modules/foundry-role.bicep](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/infra/modules/foundry-role.bicep)
[^searchrole]: Repo Bicep module: [scaffold/infra/modules/search-role.bicep](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/infra/modules/search-role.bicep)
[^learn-durable]: Microsoft Learn, [Durable Functions overview](https://learn.microsoft.com/azure/azure-functions/durable/durable-functions-overview)
[^learn-hosted]: Microsoft Learn, [What are hosted agents?](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
