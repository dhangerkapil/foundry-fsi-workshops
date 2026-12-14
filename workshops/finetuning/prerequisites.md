---
title: Prerequisites and setup
sidebar_label: Prerequisites and setup
sidebar_position: 3
---

# Prerequisites and setup (Module 0)

Allow **60 to 90 minutes before the event**. Module 0 uses an existing Microsoft Foundry project and does not create any cloud resource.[^setup] Clone the public [workshop repository](https://github.com/dhangerkapil/foundry-compute-finetuning); the pages on this site describe it at commit [`8f1e51d`](https://github.com/dhangerkapil/foundry-compute-finetuning/tree/8f1e51dc1040f1b9138317bfd23341af7e8b332f). Your facilitator supplies the project details.

:::tip[Observers]
Observers need nothing installed. Read [M1](./modules/01-when-to-fine-tune.md) and [Reading the evidence](./modules/03-reading-the-evidence.md) before the event.
:::

## What you need

| Item | Detail |
|---|---|
| Azure sign-in | A Microsoft Entra account in the tenant your facilitator names. The harness uses Entra credentials through `DefaultAzureCredential`; you never add API keys.[^setup][^dac] |
| Microsoft Foundry project | Supplied by the facilitator: project endpoint, resource endpoint, region, subscription, resource group, and an existing comparison ("frontier") deployment. |
| Python | 3.12 or later. The pinned environment was resolved and tested on Python 3.14 on Windows.[^req] |
| Tools | Git, Azure CLI, PowerShell, and JupyterLab (installed by the pinned requirements). |
| Disk and network | The repository is large (about 2,400 files, mostly saved evidence and frozen data packs). Clone it before the day. |

## Roles

Ask the project administrator to confirm these assignments for your user:[^setup][^rbac]

- At the **Foundry resource** scope: **Foundry Owner** alone, or **Foundry User** plus **Foundry Account Owner**. Fine-tuning needs both data-plane permissions (working with model data) and control-plane permissions (deploying). Learn's SFT guide asks for "the Foundry User role for training, or the Foundry Owner role if you also deploy the fine-tuned model."[^sft]
- At the **subscription** scope: **Cognitive Services Usages Reader** (or an existing role that includes `Microsoft.CognitiveServices/locations/usages/read`) so the readiness check can read quota. A role on a resource group, resource or project is not enough for this check.

Some portal views still show the previous names: Azure AI User, Azure AI Owner and Azure AI Account Owner.[^rbac]

## Quota, models and regions

- The workshop default model is **gpt-oss-20b**. It supports SFT on the Data Zone (US only) and Global training types, and its tuned model serves on serverless **Global Standard** only.[^ft-overview]
- Check that your model, project region and training type form a supported combination in Learn's supported-models and global-training-region tables, then review quota with the facilitator before any job.[^ft-overview]
- A successful quota read does **not** prove that a training submission will be admitted. The readiness check says so explicitly.[^setup]
- The facilitator pre-trains models and prepares the base and tuned deployments before the event, including a Managed Compute deployment for the untuned base model where the base cannot be served serverless (see [Lab 0](./modules/04-lab0-evaluate-first.md)).

## Set up your environment

These are the repository's Module 0 commands, run in PowerShell from the repository root.[^setup]

### 1. Create a Python environment

```powershell
git clone 'https://github.com/dhangerkapil/foundry-compute-finetuning.git' fsi-finetuning-workshop
cd fsi-finetuning-workshop
python --version
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r setup/requirements.txt
.\.venv\Scripts\python.exe -m pip install -e harness --no-deps
```

This installs the shared `fsi_ft` harness package from the local `harness` folder. Optionally verify the notebook kernel:

```powershell
.\.venv\Scripts\python.exe setup/check_notebook.py
```

The labs check SHA-256 hashes of frozen files byte for byte. The repository's `.gitattributes` keeps line endings fixed, so a normal clone with Git for Windows defaults passes. If a later check reports a hash mismatch, tell your facilitator and use the saved evidence for that lab.

### 2. Fill in local connection settings

```powershell
if (-not (Test-Path -LiteralPath .env)) { Copy-Item .env.template .env }
notepad .env
```

Fill every placeholder with the values your facilitator gives you: the project endpoint, the Azure OpenAI-compatible endpoint, subscription, tenant, resource group, account and project names, region, and `FRONTIER_DEPLOYMENT` (the existing comparison deployment). `AZURE_CONFIG_DIR` is optional. `.env` is git-ignored; never commit it and never add keys.[^setup]

### 3. Sign in and check readiness

```powershell
# Optional, only when your facilitator provided a separate profile:
$env:AZURE_CONFIG_DIR = '<your-profile-directory>'
az login --tenant '<your-tenant-id>'
.\.venv\Scripts\python.exe setup/check_env.py
```

You should see a JSON report with `ok: true`, successful authentication, project and inventory checks, the configured deployment and model quota entries. The checks are read-only and do not print credentials or IDs. An HTTP 403 on `quota_inventory` means the subscription-level Usages Reader role is missing.[^setup]

### 4. Build the example evidence pack offline

```powershell
.\.venv\Scripts\python.exe -m fsi_ft evidence --config harness/tests/fixtures/evidence/config.json --output evidence/fixture
```

Open `evidence/fixture/scorecard.html` and `examples.md`. These numbers are labelled **fixture**: invented test cases for checking the harness, not model results. [Reading the evidence](./modules/03-reading-the-evidence.md) uses this pack for practice.

### 5. Check the CLI and offline tests

```powershell
.\.venv\Scripts\python.exe -m fsi_ft --help
.\.venv\Scripts\python.exe -m pytest harness/tests -q
```

The tests check data, metric, statistics, evidence and client contracts. They do not submit training jobs or create deployments.

## How live steps run today

Every notebook starts in **review mode**: it reads the frozen data and the saved evidence packs and makes no cloud calls. Builder mode makes paid calls in your configured project. Some live runners (long base-model evaluations, Managed Compute lifecycles and bounded training runs) are run by the facilitator from a prepared environment rather than by participants; the participant steps read their saved receipts.[^lab00] Ask your facilitator which steps are live for your delivery.

## Cost guidance

Review mode costs nothing. Builder steps that submit a job or create a deployment cost money; each lab page lists its planning figures, and the facilitator agrees a spend limit for the delivery before live steps are enabled. Training is billed by tokens for SFT and DPO and by training time for RFT; you are not charged for queue time, failed jobs, or jobs cancelled before training begins.[^cost]

## Clean up

Preview the resources the harness recorded, without deleting anything:

```powershell
.\.venv\Scripts\python.exe -m fsi_ft cleanup
```

Only add `--execute` after you have finished with the resources listed for your work. Module 0 creates nothing, so the list is usually empty. Later labs record their deployments so you can remove them; Managed Compute is billed hourly per accelerator while a deployment exists, so remove deployments you no longer need.[^setup][^mc]

## Self-check

<details><summary>Why keep the same test set and prompt for the base and the tuned model?</summary>

So that any difference comes from the model, not from easier items or a better prompt. The harness records the test-set and prompt hashes and rejects a pairing where they differ.

</details>

<details><summary>Why does a successful quota read not guarantee a training slot?</summary>

Quota inventory shows limits and usage. Admission of a specific training job depends on the model, training type, region and service capacity at submission time.

</details>

:::note[Coming in the Ignite 2026 update]
The update will add a Linux or dev-container setup path (the pinned environment is tested on Windows today), make every participant step independent of maintainer-only build tooling, refresh the pinned Python client libraries, and show how to set a **cost control** (preview) budget or block on the workshop project.[^costctl]
:::

[^setup]: Workshop repository, [`setup/README.md`](https://github.com/dhangerkapil/foundry-compute-finetuning/blob/8f1e51dc1040f1b9138317bfd23341af7e8b332f/setup/README.md) (Module 0).
[^req]: Workshop repository, [`setup/requirements.txt`](https://github.com/dhangerkapil/foundry-compute-finetuning/blob/8f1e51dc1040f1b9138317bfd23341af7e8b332f/setup/requirements.txt).
[^lab00]: Workshop repository, [`docs/labs/lab00.md`](https://github.com/dhangerkapil/foundry-compute-finetuning/blob/8f1e51dc1040f1b9138317bfd23341af7e8b332f/docs/labs/lab00.md).
[^rbac]: Microsoft Learn, Role-based access control for Microsoft Foundry: https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry
[^sft]: Microsoft Learn, Fine-tune a model with supervised fine-tuning: https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning
[^ft-overview]: Microsoft Learn, Training in Microsoft Foundry (supported models, training types, regions): https://learn.microsoft.com/azure/foundry/fine-tuning/overview
[^dac]: Azure SDK for Python, DefaultAzureCredential: https://learn.microsoft.com/python/api/azure-identity/azure.identity.defaultazurecredential
[^cost]: Microsoft Learn, Manage fine-tuning costs in Microsoft Foundry: https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management
[^mc]: Microsoft Learn, Managed compute in Microsoft Foundry: https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview
[^costctl]: Microsoft Learn, Cost controls overview (preview): https://learn.microsoft.com/azure/foundry/concepts/cost-controls
