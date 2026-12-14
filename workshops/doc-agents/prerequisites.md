---
title: Prerequisites and setup
sidebar_label: Prerequisites and setup
sidebar_position: 3
---

# Prerequisites and setup

This page follows the repo's own quickstart. Commands are copied from the repo at the pinned commit; Windows PowerShell is shown first, macOS and Linux second.[^quickstart] For general workstation set-up, see the site's [environment setup](/docs/environment-setup) page.

## What you need for each part

| Part | Needed | Modules |
|---|---|---|
| Local demo | Python 3.11, Node.js 20 and npm, PowerShell 7+ on Windows (Bash on macOS/Linux), about 2 GB of free disk. No Azure subscription, API key, Docker or real contract.[^quickstart] | 1, 2, 5, 6 |
| Live retrieval and models | A Microsoft Foundry project with a chat deployment and an embedding deployment, an Azure AI Search service with semantic ranking, and the Azure CLI signed in (`az login`).[^quickstart][^runbook] | 3, 4 |
| Full Azure deployment | An Azure subscription where you can create a resource group and registry; permission to create Container Apps, Azure SQL, Storage, Functions, managed identities, role assignments and Entra app registrations; Azure CLI with Bicep; `sqlcmd`.[^quickstart] | 7 |

:::note[Runtime versions]
The repo's quickstart and CI target Node.js 20.[^quickstart][^ci] Node.js 20 has reached end of life on the Node.js release schedule,[^node] so expect a warning on newer machines; the update will move the front end to a current LTS release.
:::

## Models and quota

The checked-in defaults expect these deployment names. Confirm the models are available in your region, then use your actual deployment names.[^quickstart]

| Setting | Default | Used for |
|---|---|---|
| `FOUNDRY_CHAT_DEPLOYMENT` | `gpt-5.6-sol` | Verifier and redline suggester[^envexample] |
| `FOUNDRY_EMBEDDING_DEPLOYMENT` | `text-embedding-3-large` | Chunk and query embeddings[^envexample] |
| `FOUNDRY_IQ_PLANNER_DEPLOYMENT` | `gpt-5.4` | Foundry IQ query planning[^provision] |

The search index is configured for 3,072-dimensional embeddings, so changing embedding families needs a matching index change.[^quickstart] On the Learn retirement schedule, `gpt-5.4` (2026-03-05) retires on 2027-09-02, `gpt-5.6-sol` (2026-07-09) on 2028-01-11, and `text-embedding-3-large` on 2028-02-09.[^learn-retire] A verification run makes several model calls per commitment, so size your tokens-per-minute quota for the number of attendees sharing a deployment (exact needs unverified).

## Roles

For a live run from your workstation, your signed-in identity needs the same data-plane access the Bicep template grants the API's managed identity: **Cognitive Services OpenAI User** on the Foundry resource, and **Search Index Data Contributor** plus **Search Service Contributor** on the Search service.[^foundryrole][^searchrole] For Foundry IQ, Learn also asks you to enable role-based access on the Search service, give it a managed identity, and assign **Cognitive Services User** on the model provider to that identity (and to your user when testing locally), so the knowledge base can call the planner and vectorizer models.[^learn-kb]

## Set up the local environment

### Windows

From the repository root:[^quickstart]

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\scripts\setup_local.ps1
```

The script creates `scaffold/backend/.venv`, installs `requirements-dev.txt`, generates the synthetic DOCX fixtures, copies `.env.example` to `.env`, runs `npm ci` for the front end, and copies `.env.local.example` to `.env.local`. It does not create or contact Azure resources.[^quickstart][^setup]

### macOS or Linux

```bash
python3.11 -m venv scaffold/backend/.venv
scaffold/backend/.venv/bin/python -m pip install --upgrade pip
scaffold/backend/.venv/bin/python -m pip install \
  -r scaffold/backend/requirements-dev.txt
scaffold/backend/.venv/bin/python sample-data/generate_synthetic_data.py
cp scaffold/backend/.env.example scaffold/backend/.env

cd scaffold/frontend
npm ci --no-audit --no-fund
cp .env.local.example .env.local
cd ../..
```

### Start the backend and the front end

```powershell
cd scaffold\backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

In a second terminal:

```powershell
cd scaffold\frontend
npm run dev
```

A working set-up shows `status: ok` at `http://localhost:8000/health`, the FastAPI operations at `http://localhost:8000/docs`, and the review workspace at `http://localhost:3000`.[^quickstart]

## Configure live endpoints (modules 3 and 4)

Edit `scaffold/backend/.env`. Leaving the cloud endpoints empty keeps the deterministic offline fallbacks; filling them switches on Foundry models and Azure AI Search.[^envexample]

```text
FOUNDRY_PROJECT_ENDPOINT=<your Foundry project endpoint>
AZURE_OPENAI_ENDPOINT=<your Foundry resource's Azure OpenAI endpoint>
FOUNDRY_CHAT_DEPLOYMENT=<your chat deployment>
FOUNDRY_EMBEDDING_DEPLOYMENT=<your embedding deployment>
AZURE_SEARCH_ENDPOINT=<your Search endpoint>
AZURE_SEARCH_INDEX=contract-review-chunks
USE_FOUNDRY_IQ=true
FOUNDRY_IQ_KB=contract-review-kb
FOUNDRY_IQ_KS=contract-review-chunks-ks
```

The settings loader reads `.env` from the current directory, so start the backend from `scaffold\backend`. For scripts run from the repository root, set the same values as environment variables in that shell.[^config] Never commit a populated `.env`.[^readme]

## Validate the install (optional)

```powershell
cd scaffold\backend
.\.venv\Scripts\python.exe -m pytest -q

cd ..\frontend
npx tsc --noEmit
npm test
npm run build
npm run test:e2e
```

These are the same checks the repo's CI runs.[^quickstart][^ci]

## Clean-up

The repo does not include a clean-up section. Use these steps after the workshop:

- **Local:** stop both servers, then delete the generated files at the repository root (`e2e.db`, `e2e-export.json`, `eval-report.json`) and `scaffold/backend/contract_review.db`.[^e2e][^evalrun][^config]
- **Foundry IQ objects:** remove the knowledge base and knowledge source with the repo's script:[^provision]

  ```powershell
  .\scaffold\backend\.venv\Scripts\python.exe .\scripts\provision_foundry_iq.py --delete
  ```

  Then delete the `contract-review-chunks` index in the Azure portal if you used a shared Search service.
- **Full Azure deployment (module 7):** delete the resource group you created, for example with `az group delete --name <resource-group>`. The template reuses your existing Foundry and Search resources, so those are not removed with the group.[^quickstart] Also delete the two Entra app registrations you created.

[^quickstart]: Repo quickstart: [QUICKSTART.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/QUICKSTART.md)
[^readme]: Repo README, "Dependencies and configuration files": [README.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/README.md)
[^runbook]: Repo deployment runbook: [docs/deployment-runbook.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/docs/deployment-runbook.md)
[^ci]: Repo CI workflow: [.github/workflows/ci.yml](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/.github/workflows/ci.yml)
[^setup]: Repo setup script: [scripts/setup_local.ps1](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scripts/setup_local.ps1)
[^envexample]: Repo backend settings template: [scaffold/backend/.env.example](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/.env.example)
[^config]: Repo settings loader: [scaffold/backend/app/config.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/config.py#L17-L44)
[^provision]: Repo Foundry IQ provisioning script: [scripts/provision_foundry_iq.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scripts/provision_foundry_iq.py)
[^foundryrole]: Repo Bicep module: [scaffold/infra/modules/foundry-role.bicep](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/infra/modules/foundry-role.bicep)
[^searchrole]: Repo Bicep module: [scaffold/infra/modules/search-role.bicep](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/infra/modules/search-role.bicep)
[^e2e]: Repo end-to-end script: [scripts/run_local_e2e.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scripts/run_local_e2e.py)
[^evalrun]: Repo evaluation script: [scripts/evaluate_run.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scripts/evaluate_run.py)
[^learn-kb]: Microsoft Learn, [Create a knowledge base in Foundry IQ (Azure AI Search): Configure access](https://learn.microsoft.com/azure/search/agentic-retrieval-how-to-create-knowledge-base#configure-access)
[^learn-retire]: Microsoft Learn, [Model retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
[^node]: Node.js, [Node.js releases](https://nodejs.org/en/about/previous-releases)
