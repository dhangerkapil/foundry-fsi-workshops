---
title: "BRK300 cheatsheet"
sidebar_label: "Cheatsheet"
sidebar_position: 2
---


Public features only (GA + public preview). PowerShell 7 from the repo root unless noted. Full guide: [the guide](./index.md).

## Commands in order

```powershell
# 0. Get ready
git clone https://github.com/microsoft/ignite26-BRK300.git; cd ignite26-BRK300
git checkout f0f2d75552bc76ded01aeb8d365acf6eaea91a60
azd extension install azure.ai.agents; azd ai agent version
python -m venv .venv; .\.venv\Scripts\pip install -r requirements-dev.txt

# 1. Provision + ingest (cost-lean: no web Container App, no hosted-agent deploy)
azd auth login
azd env new brk300-lab
azd env set AZURE_LOCATION westus3
azd env set DEPLOY_WEB_APP false
# optional: azd env set AZURE_SEARCH_LOCATION westus3   (default westcentralus)
azd provision
azd env get-values

# 2. Portal (terminal P)
.\.venv\Scripts\python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
curl.exe --fail-with-body http://127.0.0.1:8000/health      # also /api/source, /api/knowledge-base

# 3. One DIY step at a time (terminal A, port 8088)
cd python\diy-baseline; uv venv; uv pip install uv; .\.venv\Scripts\Activate.ps1
$env:TZ = "UTC"; azd ai agent run diy-baseline --no-client
# terminal B
azd ai agent invoke diy-baseline --local --new-conversation "<question>"
# Ctrl+C, repeat for diy-query-planning, diy-reflection, diy-complexity-routing

# 4. All seven agents (ports 8091-8097), then http://127.0.0.1:8000/demos or /diy-agents
.\.venv\Scripts\python -m scripts.run_diy_agents

# Tests (optional)
.\.venv\Scripts\python -m pytest (Get-ChildItem tests\test_*.py) -q
.\.venv\Scripts\python -m pytest tests/e2e.py -q             # mocked, no Azure
.\.venv\Scripts\python -m pytest tests/e2e.py --live-smoke -v # against your env
```

## Demo questions

| Agent | Question | Expect |
| --- | --- | --- |
| diy-baseline | Which origin won Cocoarynth's September 2026 single-origin bar tasting panel, and what were its flavor notes? | Madagascar (Tsaravola 70%), one search |
| diy-baseline / diy-query-planning | What did the tasting panel think of the Madagascar bar, and why was its bean lot held on arrival? | baseline lopsided; planning 2 queries, OK |
| diy-reflection / foundry-iq-mr1-kb | What happened at the estate that delayed the launch of the Madagascar limited-edition bar with cacao nibs? | rain at estate, lot MG26-L02 8.6% moisture, 1 Sep to 1 Oct |
| diy-complexity-routing / foundry-iq-auto | What is the recommended storage temperature for chocolate bars? | 15-20 °C; direct route / first search only |
| foundry-iq-mr1-search | Who harvested the beans in the lot that was held for moisture, and what was the weather at that farm during harvest? | `sub_queries`, `termination_reason` |

## Key names

| Thing | Name |
| --- | --- |
| Resource group | `rg-<env>` |
| Foundry account / project | `ai-<token>` / `proj-<token>` |
| Deployments | `gpt-5.5` (GlobalStandard 1000), `text-embedding-3-large` (30), `decision-1` = Microsoft-Decision-1 v1 (DataZoneStandard 250) |
| Search (Foundry IQ) | `srch-<token>`, Serverless, `westcentralus` by default, Standard Knowledge Retrieval |
| Storage | `st<token>`, containers `cocoarynth`, `cocoarynth-images` |
| Index / source / KB | `cocoarynth-all-index` / `cocoarynth-all-source` / `cocoarynth-kb-all` (MR1 + gpt-5.5, `auto`, `extractiveData`) |
| Agent env vars | `FOUNDRY_PROJECT_ENDPOINT`, `FOUNDRY_MODEL_DEPLOYMENT_NAME`, `FOUNDRY_IQ_SEARCH_ENDPOINT`, `FOUNDRY_DECISION_DEPLOYMENT_NAME`, `AZURE_TENANT_ID` |
| Ports | portal 8000; single step 8088; run_diy_agents 8091-8097 |

## Concepts in one line

- **Hybrid search + semantic ranker**: BM25 + vector fused with RRF, then top 50 rescored 0-4.
- **Compound vs multi-hop**: two asks in one question vs a clue from hop 1 needed for hop 2.
- **Query planning / reflection**: LLM splits the question / LLM judges evidence and writes follow-ups (max 3 rounds).
- **Complexity router**: Decision-1 returns p(agentic); > 0.8 goes agentic. Fragile: re-measure.
- **Knowledge base / knowledge source**: retrieval orchestrator / pointer to content; call `retrieve()` or the MCP endpoint.
- **Retrieval reasoning effort**: minimal / low / medium (GA), auto (preview); request overrides KB default.
- **Microsoft Retriever 1**: hosted retrieval-planning model, preview; needs one semantic intent, MR1 region, Standard plan; input tokens only.
- **Auto**: search first, then MR1, then your LLM at Medium. Escalation, not routing.
- **`query_type="agentic"`**: MR1 on a plain index, no KB; `debug="agentic"` for subqueries and stop reason.
- **Hosted agent**: Agent Framework agent behind `ResponsesHostServer` `/responses`; run locally with `azd ai agent run`.

## Teardown

```powershell
azd down            # repo's teardown
azd down --purge    # also purge soft-deleted Foundry account (general azd option)
az cognitiveservices account list-deleted -o table   # check nothing is left holding quota
```
