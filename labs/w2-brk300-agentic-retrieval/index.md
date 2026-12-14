---
title: "BRK300: Building agentic retrieval: From DIY to Foundry IQ"
sidebar_label: "Guide"
sidebar_position: 1
---

:::info[At a glance]
**Week 2** in the learning path  
**Time:** About 4 h core (including 45-60 min of provisioning and ingestion, mostly waiting); add 1-2 h for Go further  
**Needs:** Azure subscription (Owner, or Contributor plus RBAC Administrator) with quota for gpt-5.5 GlobalStandard, text-embedding-3-large and Microsoft-Decision-1; a Foundry IQ (Search) region that supports Microsoft Retriever 1. GA and public-preview features only; no allow-list.  
**Repo:** [microsoft/ignite26-BRK300](https://github.com/microsoft/ignite26-BRK300) at commit `f0f2d75`

[One-page cheatsheet](./cheatsheet.md)
:::


You build agentic retrieval by hand in four Microsoft Agent Framework hosted agents: one hybrid search, then LLM query planning, then reflection, then a complexity router. Then you replace all of that plumbing with one Foundry IQ call in three ways: a knowledge base with Microsoft Retriever 1, a knowledge base with Auto effort, and `query_type="agentic"` on a plain index.[^1][^6] You compare latency, model calls and evidence for the same questions in a local portal.[^9]

:::info[This is the fully runnable Foundry IQ lab for week 2]
**BRK300 runs on public features only.** Everything it uses is either generally available or **public preview**: Microsoft Retriever 1, the agentic query type and Auto reasoning effort are public previews, and Learn lists no registration step for them, only a supported region and the Standard Knowledge Retrieval plan.[^53][^54] The repo labels the `Microsoft-Decision-1` model it deploys as preview; Learn now documents its successor, `Microsoft-Decision-1.1`, as generally available.[^17][^61] The week 2 anchor, [LAB673](/labs/w2-lab673-foundry-iq), can only run its Part 1 without a private preview. BRK300 uses the **same Cocoarynth corpus** as LAB673[^47] and goes deeper on the retrieval loop itself, so do LAB673 Part 1 and this lab together. See *How this relates to LAB673* below.
:::

## At a glance

| | |
| --- | --- |
| **What you build** | One resource group with a Foundry account (gpt-5.5, text-embedding-3-large, Microsoft-Decision-1, one project), a storage account, a Serverless Foundry IQ (Search) service in a separate region, plus ACR, Log Analytics and a Container Apps environment. A post-provision script ingests 55 PDFs with Content Understanding and creates the knowledge source and the knowledge base.[^17][^18][^24][^26] You then run seven hosted agents and a FastAPI portal **locally**.[^9] |
| **Time** | Core path about 4 h: Part 0-1 (setup, provisioning, ingestion) about 1-1.5 h, Parts 2-6 about 2.5 h. Go further: 1-2 h. My estimate; ingestion time depends on Content Understanding (the script waits up to 30 minutes).[^25] |
| **Difficulty** | 200. The code is short and readable. The new ideas (reasoning effort, Retriever 1 decisions, Auto escalation, decision models) are where the time goes. |
| **Cost estimate** | Drivers: a Serverless Search service with the paid **Standard** Knowledge Retrieval plan and the standard semantic ranker (Retriever 1 and the agentic query type have no free tier)[^18]; gpt-5.5 tokens for agents, planning, reflection, Auto escalation and Content Understanding image descriptions during ingestion[^24][^63]; embedding tokens; Decision-1 calls (the response reports token usage)[^61]; Retriever 1 input tokens (output is free)[^51]; Log Analytics, ACR Basic and storage. The optional `web` Container App runs with `minReplicas: 1`, so skip it.[^21] If you deploy hosted agents, each session is billed on allocated CPU and memory.[^57] I give no numbers: see [Foundry IQ pricing](https://azure.microsoft.com/pricing/details/search) and [Azure OpenAI pricing](https://azure.microsoft.com/pricing/details/cognitive-services/openai-service/). The speakers quoted Retriever 1 at USD 0.10 per million input tokens.[^79] |
| **Needs** | Azure subscription where you can create resources and role assignments. Model quota for gpt-5.5 GlobalStandard (the template asks for 1,000K TPM), text-embedding-3-large and Microsoft-Decision-1 DataZoneStandard.[^17] A Foundry IQ region that supports Retriever 1 (default West Central US).[^4][^55] Windows 11, PowerShell 7, Python 3.12+, uv, Git, azd with the `azure.ai.agents` extension.[^2] Docker isn't needed. |
| **Can run self-paced?** | **Yes.** No Skillable VM, no M365 tenant, no private preview. The risks are quota (gpt-5.5 capacity) and regional availability of `Microsoft-Decision-1` DataZoneStandard, which I couldn't verify on Learn; Learn's region table lists `Microsoft-Decision-1.1` (unverified for version 1).[^62] |

## Why this matters

A bank's architecture, security and model-risk teams will ask about any agent that reads internal documents. This lab gives you concrete answers, and shows where the answers stop.

- **Auditability.** Every DIY step logs a JSON line with the step, its start time, duration, queries, result counts, model and token counts.[^32][^35] The Foundry IQ agents return the knowledge base's activity log (each search, each Retriever 1 decision, each planning call, with tokens) and turn it into the same steps.[^40] Answers cite document titles, and the agent is told to say what's missing rather than guess.[^31] That's the trace a model-risk reviewer wants: which query found which chunk, and why the loop stopped.
- **Model risk.** Retriever 1 is a task-specific model that only decides whether to search again and what to search for. It doesn't write answers.[^53][^54] The knowledge base runs in `extractiveData` mode, so retrieval returns raw chunks and your governed chat model writes the answer.[^26] The router in step 4 uses a decision model that returns **probabilities**, so a threshold can be validated against labeled questions.[^61] The speakers were blunt that routers need evaluation.[^72] Auto with Retriever 1 trades some evidence recall for speed (64% vs 69% in their evals), which is exactly the kind of trade-off a validator must sign off.[^81]
- **Data residency.** By default the template puts Search in **West Central US** and the models in whatever `AZURE_LOCATION` you choose. Retrieval data and model calls can therefore sit in different regions.[^16] The chat model is a GlobalStandard deployment.[^17] For US-only processing, Learn describes DataZoneStandard as keeping inference inside the data zone, and lists gpt-5.5 as DataZoneStandard in US regions too.[^61][^62] Retriever 1 runs in only a few regions (West US 3, West Central US, North Europe, Japan East).[^55]
- **Human approval.** This lab has none. It's a retrieval lab. BRK305 frames human oversight and approval as the target for agents that act on the business.[^86]
- **Cost control.** Retrieval reasoning effort is the main lever. Auto tries one search first, then Retriever 1, and only then the LLM.[^53] The speakers reported a multi-hop question 14 times faster and simple questions 4.5 times cheaper than the DIY router. Those are vendor numbers from one demo corpus, so re-measure on your own data.[^82]

## Concepts you need

**Foundry IQ.** Azure AI Search, renamed. It adds knowledge bases, knowledge sources and agentic retrieval on top of the index and query APIs.[^52] Pablo Castro called it the evolution of Azure AI Search, "the same thing".[^83] SDK and resource names keep the old names (`SearchClient`, `azure-search-documents`, `Microsoft.Search/searchServices`).[^66]

**Hybrid search and semantic ranker.** The baseline query combines BM25 keyword search with vector search over `text_vector` and fuses them with Reciprocal Rank Fusion.[^67] The semantic ranker then rescores the top 50 results with a Microsoft-hosted model. `@search.rerankerScore` runs from 0 (irrelevant) to 4 (answers the question completely).[^56] The repo uses that scale as a quality gate: the knowledge-base agents keep only chunks scoring 2.0 or higher.[^39]

**Agentic retrieval and query planning.** A multi-query pipeline: a model can split a complex question into focused subqueries, the subqueries run in parallel, each result set is semantically reranked, and the results are merged into extractive data or an answer, with references and an activity log.[^51] The DIY steps rebuild that pipeline by hand so you can see each piece.[^6]

**Compound and multi-hop questions.** A compound question asks two things at once, and one query gives "lopsided results".[^68] A multi-hop question needs a fact from the first results (a lot code, an estate name) to write the next query.[^69] Query planning fixes the first case; reflection or Retriever 1 fixes the second.

**Knowledge source and knowledge base.** A knowledge source points at content, here the `searchIndex` kind over `cocoarynth-all-index`. A knowledge base lists its sources, the models it may use, a default retrieval reasoning effort and an output mode. Agents call its `retrieve` action, or its MCP endpoint.[^52][^65] In this repo, one source (`cocoarynth-all-source`) feeds one knowledge base (`cocoarynth-kb-all`).[^28]

**Retrieval reasoning effort.** How much planning happens before retrieval. In the GA `2026-10-01` API you get `minimal` (no model planning), `low` (one LLM planning pass) and `medium` (adds one iterative retry; not offered in West Central US). `auto` is preview.[^54] A request setting overrides the knowledge base default.[^54]

**Microsoft Retriever 1 (MR1).** A public-preview retrieval model hosted inside Foundry IQ. There's nothing to deploy. It reads the question and the top results, then either stops or proposes a follow-up query.[^53][^74] It needs the Standard Knowledge Retrieval plan, a supported region, and a request with **exactly one semantic intent**. With several intents, the request falls back to ordinary Minimal retrieval and returns `206`.[^53] It's billed on input tokens only.[^51] On 23 Nov an Azure Update also announced an "IQ Retriever Zero" public preview, described as an iterative retrieval model that searches again within a budget.[^73] How it relates to MR1 is unverified; this lab uses MR1.

**Auto effort.** An escalation ladder, not a router: one search first; if the top result is relevant enough, return. Otherwise Retriever 1 searches again, and only if needed does it hand off to your Azure OpenAI model at Medium.[^53] Matt Gotteiner described it as "an escalation strategy rather than a complexity router strategy".[^76]

**Agentic query type.** `query_type="agentic"` on an ordinary search call. Retriever 1 plans and reranks within one index, with no knowledge base.[^42][^53] `debug="agentic"` returns the subqueries, a termination reason (`modelStopped`, `maxRuntimeExceeded` or `modelFailed`) and token usage.[^53][^80]

**Hosted agent (Agent Framework).** Your own agent code, exposed through Foundry protocols. `ResponsesHostServer` serves an Agent Framework agent on an OpenAI-compatible `/responses` endpoint; `azd ai agent run` serves it on port 8088 by default.[^58][^59] Deployed, each hosted agent gets its own Entra agent identity and endpoint and runs in per-session sandboxes.[^57] In this lab you run them **locally** with `azd ai agent run`, which installs dependencies, injects your azd environment variables and starts the server.[^59]

**`azd ai agent` extension.** The `azure.ai.agents` azd extension adds `azd ai agent init/run/invoke`. `invoke --local` targets your local server instead of the deployed endpoint.[^59][^60] Learn asks for azd 1.37.0 or later.[^60]

**Decision model (Microsoft-Decision-1).** A Foundry model that answers typed questions (true/false, choice, scale) with **probabilities** instead of text, called on the resource's `/providers/microsoft/v1/systemone` path. Learn warns that scores are sensitive to wording and tells you to validate thresholds on labeled examples.[^61] The template deploys `Microsoft-Decision-1` version 1, which the repo calls a preview model; Learn documents `Microsoft-Decision-1.1` as GA.[^17][^61] Step 4 uses it as a fast complexity router.[^11]

## How this relates to LAB673

| | [LAB673](/labs/w2-lab673-foundry-iq) | BRK300 (this lab) |
| --- | --- | --- |
| Corpus | 55 Cocoarynth PDFs in four folders, restored from index snapshots | The same 55 PDFs, re-ingested with Content Understanding into **one** index[^47][^22] |
| Focus | Managed Foundry IQ: knowledge bases, answer synthesis and citations (Part 1), then entity and topic graphs (Parts 2-3) | Building the retrieval loop yourself, then replacing it with MR1, Auto and the agentic query type |
| Agent | Notebooks call the knowledge base directly | Agent Framework hosted agents with one `search_knowledge` tool[^31] |
| Runs without a private preview? | Part 1 only | All of it |

Do LAB673 Part 1 first if you can: it teaches the knowledge base and references model. This lab then shows **why** a knowledge base helps: you write the planner, reflection loop and router yourself, measure them, and watch one `retrieve()` call replace them.[^84] LAB673's graph parts answer a different class of question (relationships and enumeration). BRK307 says knowledge graphs are "not for everything".[^85] A managed Enterprise Knowledge Graph knowledge source reached public preview on 23 Nov, so graph retrieval no longer has to wait for LAB673's private preview.[^75]

## Architecture

```mermaid
flowchart LR
  subgraph PC["Your PC (local)"]
    CLI["azd ai agent invoke --local"]
    Portal["FastAPI portal :8000<br/>/source, /knowledge-base, /diy-agents"]
    subgraph Agents["Hosted agents run locally (ResponsesHostServer)"]
      D1["diy-baseline :8091"]
      D2["diy-query-planning :8092"]
      D3["diy-reflection :8093"]
      D4["diy-complexity-routing :8094"]
      F1["foundry-iq-mr1-kb :8095"]
      F2["foundry-iq-auto :8096"]
      F3["foundry-iq-mr1-search :8097"]
    end
  end
  subgraph RG["rg-ENV in AZURE_LOCATION"]
    AI["Foundry account ai-TOKEN<br/>gpt-5.5, text-embedding-3-large, decision-1<br/>project proj-TOKEN"]
    ST["Storage stTOKEN<br/>containers: cocoarynth, cocoarynth-images"]
    Misc["ACR, Log Analytics, Container Apps env<br/>(web app only if DEPLOY_WEB_APP=true)"]
  end
  subgraph SR["Foundry IQ service srch-TOKEN in AZURE_SEARCH_LOCATION (default westcentralus, Serverless)"]
    IDX["cocoarynth-all-index"]
    KS["knowledge source cocoarynth-all-source"]
    KB["knowledge base cocoarynth-kb-all<br/>models: MR1 + gpt-5.5, default auto"]
    MR1["microsoft-retriever-1 (built in)"]
  end
  CLI --> Agents
  Portal --> Agents
  Portal --> IDX
  Portal --> KB
  Agents -->|"agent model + DIY planning/reflection"| AI
  D4 -->|"/providers/microsoft/v1/systemone"| AI
  D1 & D2 & D3 & D4 -->|"hybrid + semantic search"| IDX
  F1 & F2 -->|"retrieve()"| KB
  F3 -->|"query_type=agentic"| IDX
  KB --> KS --> IDX
  KB --> MR1
  KB -->|"Auto escalation, query vectors"| AI
  ST -->|"indexer + Content Understanding skill"| IDX
```

**Deployment.** `infra/main.bicep` creates `rg-<env>` and passes four knobs: `searchSku` (default `serverless`), `searchLocation` (default `westcentralus`), `principalId` and `deployWebApp` (default `true`).[^16] `infra/resources.bicep` deploys gpt-5.5 (GlobalStandard, 1,000K TPM), text-embedding-3-large (30K TPM) and `Microsoft-Decision-1` as `decision-1` (DataZoneStandard, 250).[^17] The Search service turns on `knowledgeRetrieval: 'standard'` and `semanticSearch: 'standard'`.[^18] Storage has shared-key access and public blob access switched off.[^19] Role assignments give **you** (the deploying principal) Search Service Contributor, Search Index Data Contributor, Storage Blob Data Contributor, Azure AI User and Azure AI Project Manager (Learn now names the last two Foundry User and Foundry Project Manager).[^60] They give the **Search managed identity** Cognitive Services User on the Foundry account (for vectorizing and Auto planning) and Storage Blob Data Contributor (for the indexer).[^20]

**Ingestion.** After provisioning, the `postprovision` hook runs `scripts/preingest.py` through `uv`. Windows uses `pwsh`.[^15] The script uploads the PDFs into one container and creates the index. The index has a semantic configuration (title + chunk) and an Azure OpenAI vectorizer at 3,072 dimensions.[^23] It then creates a data source, a skillset and an indexer. The skillset uses the **Content Understanding skill** for semantic chunking (700 tokens), image extraction and page metadata, then the Azure OpenAI embedding skill.[^24] Finally it creates the knowledge source and the knowledge base. The base lists `KnowledgeBaseMicrosoftRetriever1Model()` and gpt-5.5, with default effort `auto` and output `extractiveData`.[^26]

**A request.** You send a question with `azd ai agent invoke --local`, or through the portal, which posts to the agent's `/responses` endpoint.[^46] The gpt-5.5 agent may call `search_knowledge` **once**: `max_function_calls=1` stops it from adding searches of its own, so every difference you see comes from the tool.[^29] In DIY steps the tool runs searches, planning, reflection and routing itself. In Foundry IQ agents the tool makes one `retrieve()` or one agentic `search()`.[^39][^42] The tool returns `{"evidence", "activity"}`. The agent answers only from the evidence and cites document titles in square brackets.[^31] Locally the code authenticates with `AzureDeveloperCliCredential`; inside Foundry hosting it switches to `ManagedIdentityCredential`.[^29]

## Before you start

**Tools** (from the repo README, plus Learn's azd minimum):[^2][^60]

| Tool | Version / note |
| --- | --- |
| Azure Developer CLI | 1.37.0 or later, plus `azd extension install azure.ai.agents` |
| Python | 3.12 or later on your PC. The agents declare `requires-python >=3.12`; deployed agents use the `python_3_13` runtime.[^14][^43] |
| uv | Needed by the post-provision hook and by every agent folder[^15][^3] |
| Git, VS Code | Open `brk300.code-workspace`: each agent folder is its own workspace folder with its own `.venv`[^12] |
| PowerShell 7 | The Windows hook runs `pwsh`[^15] |

**Packages to notice.** DIY agents pin `azure-search-documents==12.1.0b1`. The Foundry IQ agents and the portal (`app/requirements.txt`) need `12.2.0b1` for the knowledge base and agentic query APIs.[^43][^10]

**Azure resources, quota and regions.**

- **Models.** gpt-5.5 version `2026-04-24` GlobalStandard is listed in every US region in the Learn table, and text-embedding-3-large too.[^62] The template asks for **1,000K TPM** of gpt-5.5. A sandbox subscription may not have that, so check quota first.[^17] Learn's table lists `Microsoft-Decision-1.1` DataZoneStandard in all nine US regions it covers (including West US 3 and East US 2). It doesn't list version 1, which the template deploys, so that's unverified.[^62]
- **Content Understanding.** The skill needs the Foundry account (`AZURE_LOCATION`) in a Content Understanding region: in the US that's East US, East US 2, South Central US, West US, West US 2 or West US 3.[^63][^64]
- **Search region.** Retriever 1 and the agentic query type need a region with Retriever 1 and the Standard Knowledge Retrieval plan. Otherwise creating the knowledge base fails.[^55] Defaults: Serverless in West Central US. West US 3 also supports Retriever 1, the Auto initial pass, Serverless **and** Medium effort; West Central US doesn't support Medium.[^55][^54]
- **My recommendation:** `AZURE_LOCATION=westus3`. Leave `AZURE_SEARCH_LOCATION` at the repo default for a faithful run. Or set it to `westus3` too, to keep everything in one region (my suggestion, not the repo's).
- **Roles.** Bicep creates role assignments, so you need Owner, or Contributor plus Role Based Access Control Administrator.[^60]

**Windows notes.** The repo's commands are written for bash (`.venv/bin/...`, `source`, `TZ=UTC cmd`, `lsof`).[^3][^13] There's no dev container or Codespaces configuration in the repo. But two parts are Windows-aware: the `postprovision` hook has a `windows`/`pwsh` branch, and `scripts/run_diy_agents.py` switches to `.venv\Scripts` on Windows.[^15][^44] The steps below give PowerShell equivalents (my translations). One caveat: the `TZ=UTC` workaround for an `azure-identity` token-expiry bug. The portal applies it in-process and only calls `time.tzset()` where it exists, which isn't on Windows.[^7][^49] Whether Windows Python honours a `TZ` variable set before the agent process starts is unverified. If a long-running agent starts returning 401 after about an hour, restart it, or run the agents from WSL (my suggestion).

**The other repos.** The session also listed `pamelafox/brk300-working-repo`; a public GitHub search on 13 Dec found no such repository. The long-named `microsoft/ignite26-BRK300-building-agentic-retrieval-from-diy-to-foundry-iq` has the same head commit (`f0f2d75`) in my capture. Use `microsoft/ignite26-BRK300`, which holds everything shown in the session.[^1]

**Keep cost down.** Set `DEPLOY_WEB_APP=false` and run `azd provision`, not `azd up`. The local portal and agents don't need the Container App, and `azd up` would also deploy seven hosted agents to Foundry.[^5][^14] Do the whole lab in one sitting, then `azd down`.[^2]

## Lab steps

The repo's self-paced path is its README "Steps" plus the per-step questions in `AGENTS.md`.[^3][^8] I've split it into parts, with a cost-lean provisioning route. Commands are PowerShell 7 from the repo root unless a step says otherwise. The repo's bash originals sit next to them where they differ.

### Part 0: Get ready (about 20 min, no Azure cost)

1. **Clone and pin the commit.**

   ```powershell
   git clone https://github.com/microsoft/ignite26-BRK300.git
   cd ignite26-BRK300
   git checkout f0f2d75552bc76ded01aeb8d365acf6eaea91a60
   ```

2. **Install the agents extension and check it.**[^2][^60]

   ```powershell
   azd extension install azure.ai.agents
   azd ai agent version
   ```

3. **Create the root virtual environment** for the portal, scripts and tests. Repo (bash): `python3 -m venv .venv` then `.venv/bin/pip install -r requirements-dev.txt`.[^3]

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\pip install -r requirements-dev.txt
   ```

4. **Optional: run the offline tests.** `AGENTS.md` says the E2E suite starts an isolated server and mocks the Azure-dependent browser APIs, so it needs no Azure resources.[^12] PowerShell doesn't expand `tests/test_*.py` for native commands, so pass the files explicitly:

   ```powershell
   .\.venv\Scripts\python -m pytest (Get-ChildItem tests\test_*.py) -q
   .\.venv\Scripts\python -m playwright install chromium
   .\.venv\Scripts\python -m pytest tests/e2e.py -q
   ```

   **What you should see:** passing tests. Read `tests\test_diy_agents.py`: it checks that every step has its own port and labeled examples.[^95]

5. **Diff the steps before you run them.** Each `main.py` repeats the previous step and adds one capability.[^6]

   ```powershell
   git diff --no-index python/diy-baseline/main.py python/diy-query-planning/main.py
   git diff --no-index python/foundry-iq-mr1-kb/main.py python/foundry-iq-auto/main.py
   ```

   **What you should see:** the second diff is a handful of lines. Minimal effort becomes Auto; the rest is the docstring, comments, logger and agent name.[^41]

**Checkpoint:** tools installed, extension present, and you can name the one capability each DIY step adds.

### Part 1: Provision and ingest (45-60 min, mostly waiting)

1. **Sign in and create an environment.** The repo just runs `azd auth login` and `azd up`;[^3] creating the environment first lets you set the cost-lean options before anything is deployed.

   ```powershell
   azd auth login
   azd env new brk300-lab
   azd env set AZURE_LOCATION westus3
   azd env set DEPLOY_WEB_APP false
   # optional, to keep Search in the same region as the models:
   # azd env set AZURE_SEARCH_LOCATION westus3
   ```

   > [!note] Under the hood
   > `main.parameters.json` maps `AZURE_SEARCH_SKU` (default `serverless`), `AZURE_SEARCH_LOCATION` (default `westcentralus`) and `DEPLOY_WEB_APP` (default `true`) onto the Bicep parameters.[^16] A search service can't change region or move to or from Serverless. Changing either setting later creates a **new** service and re-runs ingestion.[^10]

2. **Provision.** The repo uses `azd up`. Because you set `DEPLOY_WEB_APP=false`, use `azd provision`, the route `AGENTS.md` documents for local-only work.[^5]

   ```powershell
   azd provision
   ```

   **What you should see:** a Bicep deployment, then the hook output. Expect a possible "Azure RBAC is still propagating; retrying" line, and finally a summary like `cocoarynth-all-index: 55 uploaded, 0 unchanged, 0 deleted, N documents processed.`[^25]

   > [!note] Under the hood
   > `ingest_with_retry` retries on 403 for up to 30 x 10 s, because new role assignments take time to propagate. The indexer runs with `batchSize: 1` and the script polls it for up to 30 minutes.[^25] The data source, skillset and indexer are sent with REST API `2026-05-01-preview` through `put_preview_resource`; the skillset uses Content Understanding semantic chunking, which arrived in that preview.[^24] Learn says that feature is GA in `2026-10-01`.[^63] Then `create_knowledge_base()` creates one knowledge source over the index and one knowledge base with **two** models, MR1 and gpt-5.5.[^26]

3. **Look at the outputs.**

   ```powershell
   azd env get-values
   ```

   **What you should see:** `FOUNDRY_IQ_SEARCH_ENDPOINT`, `FOUNDRY_PROJECT_ENDPOINT`, `FOUNDRY_MODEL_DEPLOYMENT_NAME=gpt-5.5`, `FOUNDRY_DECISION_DEPLOYMENT_NAME=decision-1`, `AZURE_TENANT_ID`, and the storage names. The agents read exactly these variables.[^16][^29]

4. **Start the portal and browse the knowledge source.** Repo (bash): `.venv/bin/python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000`.[^3]

   ```powershell
   .\.venv\Scripts\python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
   ```

   In a second terminal:

   ```powershell
   curl.exe --fail-with-body http://127.0.0.1:8000/health
   curl.exe --fail-with-body http://127.0.0.1:8000/api/source
   curl.exe --fail-with-body http://127.0.0.1:8000/api/knowledge-base
   ```

   Then open <http://127.0.0.1:8000>. Visit **Knowledge source > Documents**, open `hold-notice-mg26-l02.pdf`, view its **Chunks**, and **Search** for `storage temperature`. Then open **Knowledge base > Configuration**.[^13]

   **What you should see:** 55 PDFs; chunks with page numbers; reranker scores on search results; and a knowledge base definition listing `microsoftRetriever1` and gpt-5.5, `auto` effort and `extractiveData` output.[^26] `AGENTS.md` lists `/api/sources`, but the route in `app/main.py` is `/api/source`.[^13][^50]

   > [!note] Under the hood
   > The portal loads your azd environment through `dotenv-azd`, with no `.env` file needed. It authenticates with `AzureDeveloperCliCredential`, and switches to `ManagedIdentityCredential` when `RUNNING_IN_PRODUCTION` is set.[^13][^49] The portal's search page runs the same hybrid + semantic query the DIY agents use, plus extractive captions.[^27]

**Checkpoint:** you can point at the index, the knowledge source and the knowledge base. You can explain which identity reads Blob storage during indexing (the Search service's managed identity) and which one reads it in the portal (yours).

### Part 2: DIY step 1: the baseline (about 20 min)

1. **Start the agent in terminal A.** `azd ai agent run` expects the virtual environment inside the step folder.[^3] Repo (bash): `uv venv && uv pip install uv`, then `source .venv/bin/activate`, then `TZ=UTC azd ai agent run diy-baseline --no-client`.

   ```powershell
   cd python\diy-baseline
   uv venv; uv pip install uv
   .\.venv\Scripts\Activate.ps1
   $env:TZ = "UTC"
   azd ai agent run diy-baseline --no-client
   ```

   **What you should see:** dependency installation, then a server listening on port 8088, with telemetry noise. `--no-client` stops `run` from opening Agent Inspector.[^8][^59]

2. **Ask the single-fact question from terminal B.**[^8]

   ```powershell
   azd ai agent invoke diy-baseline --local --new-conversation "Which origin won Cocoarynth's September 2026 single-origin bar tasting panel, and what were its flavor notes?"
   ```

   **What you should see:** Madagascar (Tsaravola 70%), with red berry and raspberry, citrus zest, bright but balanced acidity and low bitterness, citing `sensory-panel-report-2026-09.pdf`.[^48] In terminal A there's one `INFO:diy-baseline:{"step": "search", ...}` line with the rewritten query and `result_count: 5`.[^30]

3. **Now ask the compound question.**

   ```powershell
   azd ai agent invoke diy-baseline --local --new-conversation "What did the tasting panel think of the Madagascar bar, and why was its bean lot held on arrival?"
   ```

   **What you should see:** a partial answer. The single query mostly returns hold records and misses most of the tasting notes. The portal labels this example "Fails".[^8][^45] In the session the agent found only "red berry".[^68]

   > [!note] Under the hood
   > `hybrid_search` sends the query text plus a `VectorizableTextQuery` (k=50 on `text_vector`; the index vectorizes it), with `query_type=SEMANTIC` and `top=5`. It returns `@search.reranker_score` for each chunk.[^30] The `@tool` decorator turns `search_knowledge` into a function tool. `ResponsesHostServer(agent)` exposes the agent on `/responses`.[^31][^58] `--new-conversation` matters: without it, `invoke` reuses the previous conversation, and the agent can answer from history without searching.[^8]

4. Press **Ctrl+C** in terminal A. Every single-step run listens on 8088.[^3]

**Checkpoint:** you can explain why one good hybrid query fails on a two-part question.

### Part 3: DIY step 2: query planning (about 15 min)

1. In terminal A, repeat Part 2 step 1 in `python\diy-query-planning`, replacing the agent name in `azd ai agent run`.
2. Ask the compound question, then the multi-hop question:[^8]

   ```powershell
   azd ai agent invoke diy-query-planning --local --new-conversation "What did the tasting panel think of the Madagascar bar, and why was its bean lot held on arrival?"
   azd ai agent invoke diy-query-planning --local --new-conversation "What happened at the estate that delayed the launch of the Madagascar limited-edition bar with cacao nibs?"
   ```

   **What you should see:** the compound question now succeeds. The log shows a `query_planning` step with two queries and a `parallel_search` step with one search per query. The multi-hop answer says the estate cause is missing.[^8][^32]

   > [!note] Under the hood
   > `ask_llm` asks gpt-5.5 for a `QueryPlan` (one to five queries) as **structured output** (`response_format`). `asyncio.TaskGroup` runs the searches in parallel.[^32] `combine_results` keeps each chunk once, with its best reranker score, and sorts by score. That's a simple stand-in for what the knowledge base does when it merges subquery results.[^33][^51] `ActivityLog` records timings and token counts for each step.[^32]

**Checkpoint:** you can say why planning fixes compound questions but not multi-hop ones: the planner can't know the lot code before the first search.[^69]

### Part 4: DIY step 3: reflection (about 15 min)

1. Run `diy-reflection` the same way, then ask the multi-hop question:

   ```powershell
   azd ai agent invoke diy-reflection --local --new-conversation "What happened at the estate that delayed the launch of the Madagascar limited-edition bar with cacao nibs?"
   ```

   **What you should see:** the full chain. Four days of rain cut drying short at Tsaravola Estate. Lot MG26-L02 arrived at 8.6% moisture, was held and re-dried, and the launch slipped from 1 September to 1 October.[^48] The log shows planning, round-1 search, a `reflection` with `sufficient: false` and follow-up queries that use names found in round 1, a round-2 search, and a final reflection.[^8][^35] The session's run took about 11-12 s, almost all of it waiting on gpt-5.5.[^70][^93]

   > [!note] Under the hood
   > `Reflection` is a typed schema: `sufficient`, `missing`, `follow_up_queries`. The prompt tells the model to word follow-ups "the way the missing document would describe it" and not to repeat searches. Reflection runs at reasoning effort `low`, which the authors measured as the best trade-off.[^34] The loop stops when evidence is sufficient, when there are no follow-ups, or after `MAX_ROUNDS = 3`.[^35]

**Checkpoint:** you can draw the plan, search, reflect, search, reflect timeline and say which steps cost LLM calls.

### Part 5: DIY step 4: complexity routing with Microsoft-Decision-1 (about 20 min)

1. Run `diy-complexity-routing`, then ask a simple and a multi-hop question:[^8]

   ```powershell
   azd ai agent invoke diy-complexity-routing --local --new-conversation "What is the recommended storage temperature for chocolate bars?"
   azd ai agent invoke diy-complexity-routing --local --new-conversation "What happened at the estate that delayed the launch of the Madagascar limited-edition bar with cacao nibs?"
   ```

   **What you should see:** for the first question, a `complexity_routing` step with `route: "direct"`, a low `agentic_probability`, then one search. The answer is 15-20 °C, from `storage-handling-guide.pdf`.[^38][^48] For the second, `route: "agentic"` and the full reflection loop.

   > [!note] Under the hood
   > The router calls Decision-1 on the **resource** endpoint, `.../providers/microsoft/v1/systemone`, not the project endpoint. It sends a `choice` question with two written criteria and reads back `probabilities`.[^36][^37] A question routes agentic only if p(agentic) > 0.8. The comments record the calibration: simple questions scored ≤ 0.12 and multi-hop ≥ 0.95, and a different wording of the criteria scored the estate question only 0.32.[^36][^38] That's the fragility Pamela warned about.[^72] `ROUTER = "chat"` switches to a gpt-5.5 router that also returns a reason.[^11] Learn's guidance for the decision model matches the authors' experience: scores change with how you word the question and options, so validate on labeled examples.[^61]

**Checkpoint:** you can explain why a router adds a model call to **every** question, and what you'd need (labeled questions, a threshold) to trust it.

### Part 6: Foundry IQ: replace the plumbing (about 45 min)

1. **Stop any single step.** Then start all seven agents from the repo root. Repo (bash): `.venv/bin/python -m scripts.run_diy_agents`.[^3]

   ```powershell
   .\.venv\Scripts\python -m scripts.run_diy_agents
   ```

   **What you should see:** `Starting <name> on port 8091...` through 8097, then only activity, startup and error lines. The script creates any missing step `.venv`, sets `TZ=UTC`, and runs `azd ai agent run <name> --no-client --port <port>`.[^44] Keep the portal from Part 1 running, or restart it.

2. **Open <http://127.0.0.1:8000/demos>** and click through the session's demos in slide order. Or open **/diy-agents**, pick an agent and **Ask agent**. The page shows the answer, a latency waterfall, every step with tokens, and the evidence.[^9][^45]

3. **MR1 knowledge base vs DIY reflection.** Ask the estate question on `diy-reflection`, then on `foundry-iq-mr1-kb`.

   **What you should see:** the same answer from MR1 in about a second. Expect search 1 (few relevant chunks), an MR1 `retrieval_decision` "search again", search 2 (harvest report found), then "finish". In the session's run that was 1.0 s versus 10.9 s for DIY reflection.[^93] Your numbers will differ.

   > [!note] Under the hood
   > The whole `search_knowledge` tool is one `retrieve()` call. It sends **one** `KnowledgeRetrievalSemanticIntent` with the full question, `KnowledgeRetrievalMinimalReasoningEffort()` (overriding the base's `auto` default), `include_activity=True`, `output_mode="extractiveData"`, and `reranker_threshold=2.0` on the source.[^39] One intent is what allows MR1 to plan; with several, MR1 is skipped and the service returns `206`.[^53] `describe_activity` maps the service's `searchIndex`, `modelQueryPlanning` and `agenticReasoning` records onto the DIY step names. It labels an MR1 planning record `retrieval_decision`.[^40]

4. **Agentic search on the index, no knowledge base.** On `foundry-iq-mr1-search`, ask the estate question, then the question that never names the estate:[^45]

   > Who harvested the beans in the lot that was held for moisture, and what was the weather at that farm during harvest?

   **What you should see:** one `agentic_search` step with `sub_queries` (one iteration per follow-up), a `termination_reason` such as `modelStopped`, and planning and ranking token counts.[^42][^53]

   > [!note] Under the hood
   > `search_client.search(..., query_type="agentic", agentic_options=AgenticSearchOptions(max_runtime_in_seconds=30), debug="agentic", top=10)`, then `results.get_debug_info()`.[^42] The session's slide presents it as changing the query type of the baseline call to `agentic`; the speakers called it the easiest way to adopt MR1.[^80] Learn lists what agentic execution doesn't support: `skip`, `orderby`, facets, highlighting, captions, answers and others.[^53]

5. **Auto effort: one call, three behaviors.** On `foundry-iq-auto`, ask the storage, estate and compound questions in turn.[^45]

   **What you should see:**

   | Question | Expected path (from the session's demo) |
   | --- | --- |
   | Storage temperature | First search is strong enough; no model calls[^71] |
   | Estate delay (multi-hop) | Search, then MR1 "search again", then search, then MR1 "finish"[^96] |
   | Tasting panel + hold (compound) | Search, MR1 decides to escalate, then a gpt-5.5 `query_planning` step with several queries[^97] |

   > [!note] Under the hood
   > The only code change from the MR1 agent is `KnowledgeRetrievalAutoReasoningEffort()`.[^41] Auto needs exactly one MR1 model plus one external model in the knowledge base. That's why `create_knowledge_base` lists both.[^54][^26] Auto's initial pass runs only in regions marked "Auto initial pass", for single-intent requests over supported sources such as a search-index source.[^53][^55] The compound case costs **more** than the DIY router path: it walks every stage before reaching the LLM.[^78]

6. **Query the knowledge base directly.** Open **Knowledge base > Query**, ask the estate question and expand the activity log.[^13] Compare it with the agent's activity. The portal sends a `messages` request, not a single intent, with `max_runtime_in_seconds=120`, and relies on the base's `auto` default.[^27] Learn says Auto's default path needs exactly one semantic intent; other requests skip the initial pass and MR1 and start with the external model at Medium, and Medium isn't offered in West Central US.[^53][^54] So on the default region expect either an LLM-planned path or an error here. That's my inference from Learn, unverified: note what you see.

7. **Optional: live smoke test** against your environment.[^12]

   ```powershell
   .\.venv\Scripts\python -m pytest tests/e2e.py --live-smoke -v
   ```

8. Stop everything with **Ctrl+C**. The script stops every agent.[^44]

**Checkpoint:** fill in this table in `notes.md` for the three questions: retrieval time, model calls and evidence found, for `diy-complexity-routing` versus `foundry-iq-auto`. Compare with the session's table (DIY 1.9 / 8.0 / 15.7 s versus Foundry IQ 0.5 / 4.9 / 1.1 s). That table averaged four runs over six sources with gpt-5.6-luna on both sides, not this repo's gpt-5.5 and one source, so expect different numbers.[^82]

## Go further

Each exercise changes one thing and asks you to predict the activity log before you run it. Copy the agent folder first (for example `python\foundry-iq-mr1-kb` to a scratch name) so the original stays intact. Exercises 2-6 go beyond what the repo ships.

1. **Re-measure the router (repo-supported).** `AGENTS.md` says the routing criteria and the 0.8 threshold were measured on demo questions and must be re-measured if you change either.[^11] Ask `diy-complexity-routing` the seven LAB673 mysteries in `questions.yaml` plus five simple fact questions of your own. Record `agentic_probability` for each and pick the threshold that never routes a mystery to `direct`. Then set `ROUTER = "chat"` and compare latency and tokens.[^36][^48] Reword one criterion and watch the scores move, as Learn warns.[^61]
2. **Break MR1 on purpose (beyond the repo).** In your copy of `foundry-iq-mr1-kb`, send two `KnowledgeRetrievalSemanticIntent` objects (split the compound question by hand). Predict first: Learn says MR1 planning is skipped, ordinary Minimal runs per intent, and the call returns `206` with a warning in the `agenticReasoning` record.[^53] Confirm that no `retrieval_decision` step appears.[^40]
3. **Move the reranker threshold (beyond the repo).** Change `reranker_threshold=2.0` to `1.0`, then `3.0`, and ask the estate question each time.[^39] The repo's comment says fewer, cleaner chunks help MR1 notice missing evidence, and the session's slide warns that a lower threshold costs less but misses multi-hop evidence.[^26][^98] Count MR1 turns and chunks.
4. **Try Low effort with gpt-5.5 (beyond the repo).** Swap `KnowledgeRetrievalMinimalReasoningEffort()` for `KnowledgeRetrievalLowReasoningEffort()`. The knowledge base already lists gpt-5.5, so this is allowed; a base with **only** MR1 would reject Low.[^26][^53] Expect a gpt-5.5 `query_planning` step and no MR1 decision. If you provisioned Search in West US 3, also try Medium; in West Central US it isn't available.[^54]
5. **Score evidence against ground truth (beyond the repo).** `questions.yaml` defines the scoring rule: an evidence item counts as found when the answer cites any one of its documents.[^94] Write a short script that posts each mystery to `POST /api/diy/ask` for `diy-reflection` and `foundry-iq-auto`, then computes the share of evidence items cited.[^45][^46] It's a home-made version of the evidence-recall measure behind the session's 64% vs 69% slide.[^81]
6. **Add a Files knowledge source (beyond the repo).** The Files knowledge source is GA: you upload files to a managed source with no storage account or indexer.[^77] Add one with a synthetic policy PDF to a copy of the knowledge base, then re-run the Auto questions. Learn lists File sources as eligible for the Auto initial pass, so the escalation ladder should still apply.[^53]

## Troubleshooting

| Symptom | Likely cause | Fix | Source |
| --- | --- | --- | --- |
| Agent calls start failing with 401 about an hour after start | `AzureDeveloperCliCredential` reads azd's UTC expiry as local time | Run with `TZ=UTC` as the repo does; on Windows, restart the agent or use WSL | [^7][^49] |
| `azd ai agent run` can't find dependencies or uses the wrong Python | It expects the `.venv` inside the step folder | In the step folder: `uv venv; uv pip install uv`, activate, rerun | [^3][^8] |
| Second step won't start, or connection refused on 8088 | Every single-step run listens on 8088 | Ctrl+C the previous step, or use `scripts.run_diy_agents` (ports 8091-8097) | [^8][^59] |
| Answer appears without any `search` log line | `invoke` reused the earlier conversation | Always pass `--new-conversation` | [^8] |
| Portal says "`<step>` is not running on port N" | Agents not started on the portal's machine | Start `python -m scripts.run_diy_agents` from the repo root | [^87][^9] |
| Portal returns 503 "Foundry IQ is unavailable" | Wrong azd environment, expired sign-in, or corpus not provisioned | `azd env select`, `azd auth login`, check `azd env get-values` | [^87][^13] |
| Hook loops on "Azure RBAC is still propagating", then fails with 403 | New role assignments haven't propagated after 30 x 10 s | Wait a few minutes and run `azd provision` again; it re-runs ingestion | [^25][^10] |
| "Indexer ... did not finish within 0:30:00" or failed items | Slow Content Understanding analysis (8-minute polling window per document) or throttling | Check indexer errors in the portal, then `azd provision` again | [^25][^63] |
| Indexer errors from the Content Understanding skill | Foundry account not in a Content Understanding region | Recreate with `AZURE_LOCATION` in a supported region (westus3) | [^64][^63] |
| Knowledge base creation fails when it adds Retriever 1 | Search region without MR1, or no Standard Knowledge Retrieval plan | Keep `AZURE_SEARCH_LOCATION` at westcentralus or use westus3 | [^55][^18] |
| Retrieve returns `206` and no `microsoft-retriever-1` record | More than one intent, or MR1 prerequisites not met | Send one semantic intent with the full question | [^53] |
| Deployment fails with insufficient quota for gpt-5.5 | Template asks for 1,000K TPM GlobalStandard | General: request quota, or lower `capacity` in your copy of `resources.bicep` | [^17] |
| `decision-1` deployment fails in your region | Template deploys version 1; Learn only lists 1.1 | General: pick a region from Learn's table, or switch the router to `ROUTER = "chat"` | [^62][^11] |
| Router step returns 429 | Decision deployment rate limit (capacity 250) | Code retries 3 times using `retry-after`; raise capacity or slow down | [^37][^17] |
| pytest: "file or directory not found: tests/test_*.py" | PowerShell doesn't expand globs for native commands | General: pass `(Get-ChildItem tests\test_*.py)` | general |

## Clean up

1. Stop the agents and the portal with **Ctrl+C**.
2. Delete everything the template created. The repo's teardown is:[^2]

   ```powershell
   azd down
   ```

   Soft-deleted Foundry accounts can keep holding model quota for up to 48 hours. A Learn sample uses `--purge` to release it at once (a general azd option; the repo doesn't mention it):[^88]

   ```powershell
   azd down --purge
   ```

3. **Portal check.** Confirm `rg-<env>` is gone. Then check for a soft-deleted `ai-<token>` account, which Learn lists with `az cognitiveservices account list-deleted -o table`, and purge it if it's still holding quota.[^88] The Search service lives in a different region but the same resource group, so it goes with the group.[^16][^18]
4. Locally, the `.azure\` folder keeps your environment values; delete it if you won't reuse the environment.[^59]

## Self-check

1. Why does the baseline fail the tasting-panel-and-hold question, and what fixes it?
   <details><summary>Answer</summary>One hybrid query mixes two information needs, so the top five chunks are lopsided toward the hold records. Query planning splits it into one query per need and runs them in parallel.[^68][^32]</details>
2. Why can't query planning answer the estate question?
   <details><summary>Answer</summary>It's multi-hop: the lot code and estate name only appear in the first results, so a planner that runs before any search can't write the second query. Reflection (or MR1) can.[^69][^34]</details>
3. What stops the DIY reflection loop?
   <details><summary>Answer</summary>Evidence judged sufficient, no follow-up queries, or `MAX_ROUNDS = 3`.[^35]</details>
4. Why does every DIY agent set `max_function_calls=1`?
   <details><summary>Answer</summary>So the agent model can't add searches of its own; every difference you measure comes from the `search_knowledge` tool.[^29]</details>
5. What does the complexity router cost on every question, and what threshold does it use?
   <details><summary>Answer</summary>One extra Decision-1 call before any retrieval; questions route agentic only if p(agentic) > 0.8.[^36][^38]</details>
6. What must a retrieve request look like for MR1 to plan, and what happens otherwise?
   <details><summary>Answer</summary>Exactly one semantic intent with the full question, on a supported region and the Standard Knowledge Retrieval plan. Otherwise ordinary Minimal runs and the call returns 206.[^53]</details>
7. Describe Auto's escalation ladder and what the knowledge base must contain.
   <details><summary>Answer</summary>One search first; if the top result is relevant enough, return. Otherwise MR1 searches again, then hands off to the external model at Medium. The base needs exactly one MR1 model and one external model.[^53][^54]</details>
8. Why did Auto cost more than the DIY router on the compound question?
   <details><summary>Answer</summary>It walks every stage (search, MR1) before reaching the LLM planner, which the DIY router skipped straight to.[^78][^82]</details>
9. What does `query_type="agentic"` give you without a knowledge base, and what can't you combine with it?
   <details><summary>Answer</summary>MR1 planning and reranking within one index, with subqueries, a termination reason and token usage via `debug="agentic"`. It doesn't support `skip`, `orderby`, facets, captions, answers and several other options, nor Purview-enabled indexes.[^42][^53]</details>
10. Which identity reads Blob storage during indexing, and which one does the portal use locally?
    <details><summary>Answer</summary>The Search service's system-assigned identity (Storage Blob Data Contributor) for the indexer; your own azd sign-in through `AzureDeveloperCliCredential` for the portal.[^20][^49]</details>

## Explaining it to a customer

**Talk track**

- Hybrid search with semantic ranking still answers most single-fact questions well, fast and cheaply. Start there and measure.[^90][^56]
- Compound and multi-hop questions need planning and a second look. Building that yourself means owning a planner, a reflection policy, a router, prompts and thresholds.[^92]
- Foundry IQ moves that loop into one `retrieve()` call, with a small retrieval model (MR1) deciding whether to search again. In the session's demo the multi-hop question ran 14 times faster than the DIY router path.[^84][^82]
- Auto is an escalation ladder, not a router: search first, then MR1, then your own model only when needed, so simple questions don't pay for planning.[^53][^76]
- Every call can return an activity log of searches, decisions and tokens, plus references, which is the evidence trail a reviewer needs. Run your own evaluations on your own questions before you trust any of the numbers.[^40][^89]

**Likely objections from a bank**

- *"Our data and inference must stay in the US."* The lab's defaults put Search in West Central US and gpt-5.5 on GlobalStandard.[^16][^17] For production, pick a US region with MR1 (West US 3 or West Central US) and use DataZoneStandard deployments, which Learn lists for gpt-5.5 and Decision-1.1 in US regions.[^55][^62]
- *"A new model deciding what to retrieve is a model-risk item."* MR1 only plans retrieval; it never writes the answer, and with `extractiveData` your governed model does.[^54][^26] Each MR1 decision is logged with tokens.[^40] It's a public preview under supplemental terms, and the vendor's quality numbers came from Microsoft's own evals; Auto with MR1 recalled less evidence than Auto alone (64% vs 69%).[^53][^81]
- *"Users must only see documents they're entitled to."* Foundry IQ can sync ACLs, honour Purview sensitivity labels and run queries under the caller's Entra identity.[^52] This lab does none of that, and direct agentic search doesn't support Purview-enabled indexes yet.[^53]
- *"What about network isolation?"* The lab uses public endpoints on Search and storage.[^18][^19] Learn warns that a private connection from an agent to Foundry IQ doesn't automatically protect Search's own outbound connections to models and sources.[^52] Pablo Castro listed isolation and permission propagation as the first production questions.[^91]
- *"Can we predict the cost?"* MR1 bills input tokens only, output is free, and the speakers quoted USD 0.10 per million input tokens.[^51][^79] Auto can cost more on compound questions, so track tokens from the activity log per question type.[^78][^51]

## Sessions to pair with this lab

- [BRK300](https://ignite.microsoft.com/en-US/sessions/BRK300): *Building agentic retrieval: From DIY to Foundry IQ* (Pamela Fox, Matt Gotteiner). The session this repo supports.
  - [07:40] the baseline fails the compound question: "lopsided results".
  - [13:06] reflection finds the estate cause but takes about 12 s.
  - [19:41] Microsoft Retriever 1 introduced: search first, then decide.
  - [26:08] Auto on simple, multi-hop and compound questions.
  - [32:35] the `agentic` query type for teams without knowledge bases.
- [BRK297](https://ignite.microsoft.com/en-US/sessions/BRK297): *The shift from RAG to context: Grounding agents with Foundry IQ* (Pablo Castro).
  - [08:01] Foundry IQ as the evolution of Azure AI Search.
  - [10:11] project-managed knowledge bases on the serverless plan.
  - [36:12] why a small task-specific retrieval model; [38:30] sub-700 ms agentic retrieval.
  - [40:39] production questions: network isolation and access control.
- [BRK307](https://ignite.microsoft.com/en-US/sessions/BRK307): *Foundry IQ: Knowledge graphs for better enterprise context* (Matt Gotteiner, Lewis Liu). The graph side that LAB673 Parts 2-3 cover.
  - [05:50] graphs run on the same Foundry IQ engine, behind a feature flag.
  - [16:00] counting questions where plain RAG fails.
  - [38:31] "Knowledge graph is not for everything": know your questions first.
- [BRK305](https://ignite.microsoft.com/en-US/sessions/BRK305): *Microsoft IQ: Build trusted AI agents that know your business*. The governance frame for agents that act.
  - [01:11] agents that take actions need human oversight and approval.
  - [11:17] give agents the same playbook as employees: who approves what.
  - [41:47] safety, control, audit and compliance in the Microsoft IQ foundation.

## References

[^1]: Repo: [README.md#L15-L22](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/README.md#L15-L22)
[^2]: Repo: [README.md#L24-L38](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/README.md#L24-L38)
[^3]: Repo: [README.md#L40-L82](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/README.md#L40-L82)
[^4]: Repo: [README.md#L84](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/README.md#L84)
[^5]: Repo: [AGENTS.md#L29](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/AGENTS.md#L29)
[^6]: Repo: [AGENTS.md#L56-L64](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/AGENTS.md#L56-L64)
[^7]: Repo: [AGENTS.md#L75](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/AGENTS.md#L75)
[^8]: Repo: [AGENTS.md#L66-L96](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/AGENTS.md#L66-L96)
[^9]: Repo: [AGENTS.md#L98-L108](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/AGENTS.md#L98-L108)
[^10]: Repo: [AGENTS.md#L116](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/AGENTS.md#L116)
[^11]: Repo: [AGENTS.md#L118](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/AGENTS.md#L118)
[^12]: Repo: [AGENTS.md#L122-L161](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/AGENTS.md#L122-L161)
[^13]: Repo: [AGENTS.md#L17-L54](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/AGENTS.md#L17-L54)
[^14]: Repo: [azure.yaml#L10-L174](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/azure.yaml#L10-L174)
[^15]: Repo: [azure.yaml#L175-L186](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/azure.yaml#L175-L186)
[^16]: Repo: [infra/main.bicep#L11-L72](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/infra/main.bicep#L11-L72) and [infra/main.parameters.json#L14-L22](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/infra/main.parameters.json#L14-L22)
[^17]: Repo: [infra/resources.bicep#L12-L33](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/infra/resources.bicep#L12-L33) and [#L122-L171](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/infra/resources.bicep#L122-L171)
[^18]: Repo: [infra/resources.bicep#L207-L239](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/infra/resources.bicep#L207-L239)
[^19]: Repo: [infra/resources.bicep#L241-L255](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/infra/resources.bicep#L241-L255)
[^20]: Repo: [infra/resources.bicep#L189-L205](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/infra/resources.bicep#L189-L205) and [#L297-L342](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/infra/resources.bicep#L297-L342)
[^21]: Repo: [infra/resources.bicep#L364-L465](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/infra/resources.bicep#L364-L465)
[^22]: Repo: [scripts/preingest.py#L44-L52](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/scripts/preingest.py#L44-L52)
[^23]: Repo: [scripts/preingest.py#L55-L170](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/scripts/preingest.py#L55-L170)
[^24]: Repo: [scripts/preingest.py#L173-L290](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/scripts/preingest.py#L173-L290), [#L26](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/scripts/preingest.py#L26), [#L341-L352](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/scripts/preingest.py#L341-L352) and [app/config.py#L26-L27](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/app/config.py#L26-L27)
[^25]: Repo: [scripts/preingest.py#L30-L31](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/scripts/preingest.py#L30-L31), [#L355-L393](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/scripts/preingest.py#L355-L393) and [#L436-L477](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/scripts/preingest.py#L436-L477)
[^26]: Repo: [app/foundry_iq.py#L31-L33](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/app/foundry_iq.py#L31-L33) and [#L129-L170](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/app/foundry_iq.py#L129-L170)
[^27]: Repo: [app/foundry_iq.py#L106-L127](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/app/foundry_iq.py#L106-L127) and [#L181-L209](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/app/foundry_iq.py#L181-L209)
[^28]: Repo: [app/naming.py#L21-L33](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/app/naming.py#L21-L33)
[^29]: Repo: [python/diy-baseline/main.py#L21-L38](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/python/diy-baseline/main.py#L21-L38)
[^30]: Repo: [python/diy-baseline/main.py#L41-L78](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/python/diy-baseline/main.py#L41-L78)
[^31]: Repo: [python/diy-baseline/main.py#L61-L93](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/python/diy-baseline/main.py#L61-L93)
[^32]: Repo: [python/diy-query-planning/main.py#L41-L142](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/python/diy-query-planning/main.py#L41-L142)
[^33]: Repo: [python/diy-query-planning/main.py#L97-L105](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/python/diy-query-planning/main.py#L97-L105)
[^34]: Repo: [python/diy-reflection/main.py#L138-L177](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/python/diy-reflection/main.py#L138-L177)
[^35]: Repo: [python/diy-reflection/main.py#L25](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/python/diy-reflection/main.py#L25) and [#L180-L206](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/python/diy-reflection/main.py#L180-L206)
[^36]: Repo: [python/diy-complexity-routing/main.py#L22-L34](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/python/diy-complexity-routing/main.py#L22-L34)
[^37]: Repo: [python/diy-complexity-routing/main.py#L91-L109](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/python/diy-complexity-routing/main.py#L91-L109) and [#L227-L249](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/python/diy-complexity-routing/main.py#L227-L249)
[^38]: Repo: [python/diy-complexity-routing/main.py#L211-L257](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/python/diy-complexity-routing/main.py#L211-L257)
[^39]: Repo: [python/foundry-iq-mr1-kb/main.py#L138-L175](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/python/foundry-iq-mr1-kb/main.py#L138-L175)
[^40]: Repo: [python/foundry-iq-mr1-kb/main.py#L68-L135](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/python/foundry-iq-mr1-kb/main.py#L68-L135)
[^41]: Repo: [python/foundry-iq-auto/main.py#L143-L147](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/python/foundry-iq-auto/main.py#L143-L147) (compare [python/foundry-iq-mr1-kb/main.py#L143-L146](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/python/foundry-iq-mr1-kb/main.py#L143-L146))
[^42]: Repo: [python/foundry-iq-mr1-search/main.py#L49-L96](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/python/foundry-iq-mr1-search/main.py#L49-L96)
[^43]: Repo: [python/diy-baseline/pyproject.toml#L5-L13](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/python/diy-baseline/pyproject.toml#L5-L13), [python/foundry-iq-mr1-kb/pyproject.toml#L5-L14](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/python/foundry-iq-mr1-kb/pyproject.toml#L5-L14) and [app/requirements.txt#L2](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/app/requirements.txt#L2)
[^44]: Repo: [scripts/run_diy_agents.py#L32-L122](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/scripts/run_diy_agents.py#L32-L122)
[^45]: Repo: [app/diy_agents.py#L26-L133](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/app/diy_agents.py#L26-L133)
[^46]: Repo: [app/diy_agents.py#L218-L240](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/app/diy_agents.py#L218-L240) and [app/main.py#L206-L211](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/app/main.py#L206-L211)
[^47]: Repo: [data/README.md#L1-L13](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/data/README.md#L1-L13)
[^48]: Repo: [data/cocoarynth/questions.yaml#L21](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/data/cocoarynth/questions.yaml#L21) and [#L64-L86](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/data/cocoarynth/questions.yaml#L64-L86)
[^49]: Repo: [app/main.py#L46-L70](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/app/main.py#L46-L70) and [app/config.py#L7-L13](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/app/config.py#L7-L13)
[^50]: Repo: [app/main.py#L139-L141](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/app/main.py#L139-L141)
[^51]: Learn: [Agentic retrieval in Foundry IQ (Azure AI Search)](https://learn.microsoft.com/azure/search/agentic-retrieval-overview)
[^52]: Learn: [What is Foundry IQ?](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-foundry-iq)
[^53]: Learn: [Use Microsoft Retriever 1 in Foundry IQ (Azure AI Search)](https://learn.microsoft.com/azure/search/agentic-retrieval-how-to-use-microsoft-retriever)
[^54]: Learn: [Set the retrieval reasoning effort](https://learn.microsoft.com/azure/search/agentic-retrieval-how-to-set-retrieval-reasoning-effort)
[^55]: Learn: [Supported regions for Foundry IQ (Azure AI Search)](https://learn.microsoft.com/azure/search/search-region-support)
[^56]: Learn: [Semantic ranking in Foundry IQ (Azure AI Search)](https://learn.microsoft.com/azure/search/semantic-search-overview)
[^57]: Learn: [What are hosted agents?](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
[^58]: Learn: [Foundry Hosted Agents (Agent Framework hosting)](https://learn.microsoft.com/agent-framework/hosting/foundry-hosted-agent)
[^59]: Learn: [Run a hosted agent locally with the Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/run-hosted-agent-locally)
[^60]: Learn: [Install the Azure Developer CLI Foundry extensions](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions)
[^61]: Learn: [Deploy and use Microsoft-Decision-1.1 in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-microsoft-decision)
[^62]: Learn: [Region availability for Foundry Models sold by Azure](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure-region-availability)
[^63]: Learn: [Azure Content Understanding skill](https://learn.microsoft.com/azure/search/cognitive-search-skill-content-understanding)
[^64]: Learn: [Azure Content Understanding in Foundry Tools region and language support](https://learn.microsoft.com/azure/ai-services/content-understanding/language-region-support)
[^65]: Learn: [Query a knowledge base using the retrieve action or MCP endpoint](https://learn.microsoft.com/azure/search/agentic-retrieval-how-to-retrieve#call-the-mcp-endpoint)
[^66]: Repo: [AGENTS.md#L11-L13](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/AGENTS.md#L11-L13)
[^67]: Learn: [Relevance scoring in hybrid search using Reciprocal Rank Fusion (RRF)](https://learn.microsoft.com/azure/search/hybrid-search-ranking)
[^68]: Session: [BRK300](https://ignite.microsoft.com/en-US/sessions/BRK300) at [07:40], "we get these lopsided results because it's trying to do everything with a single query"
[^69]: Session: [BRK300](https://ignite.microsoft.com/en-US/sessions/BRK300) at [09:54], "it's kind of like a scavenger hunt for your search engine"
[^70]: Session: [BRK300](https://ignite.microsoft.com/en-US/sessions/BRK300) at [13:06], "we're up to 12 seconds total for retrieval time"
[^71]: Session: [BRK300](https://ignite.microsoft.com/en-US/sessions/BRK300) at [26:08], "all we need to do is just search and we get great results"; slide 40 of [the BRK300 deck](https://ignite.microsoft.com/en-US/sessions/BRK300), "1 search, 0 model calls"
[^72]: Session: [BRK300](https://ignite.microsoft.com/en-US/sessions/BRK300) at [17:18], "you do want to have a really good evaluation to decide whether it's going to make the right decision"
[^73]: News: [[In preview] Public Preview: IQ Retriever Zero in Foundry IQ](https://azure.microsoft.com/updates?id=581343)
[^74]: Session: [BRK300](https://ignite.microsoft.com/en-US/sessions/BRK300) at [20:45], "It's built into FoundryIQ, so I just swap the model I'm using"; slide 30, "reads the question + top results"
[^75]: News: [[In preview] Public Preview: Enterprise Knowledge Graph in Foundry IQ](https://azure.microsoft.com/updates?id=581333)
[^76]: Session: [BRK300](https://ignite.microsoft.com/en-US/sessions/BRK300) at [24:00], "it uses an escalation strategy rather than a complexity router strategy"
[^77]: News: [[Launched] Generally Available: Files knowledge source for Foundry IQ](https://azure.microsoft.com/updates?id=581368)
[^78]: Session: [BRK300](https://ignite.microsoft.com/en-US/sessions/BRK300) at [30:26], "because I'm kind of walking this whole stage, not jumping straight to the LLM, I'm spending a little bit more"
[^79]: Session: [BRK300](https://ignite.microsoft.com/en-US/sessions/BRK300) at [31:28], "we are charging 10 cents for a million input tokens, and output tokens are absolutely free"
[^80]: Session: [BRK300](https://ignite.microsoft.com/en-US/sessions/BRK300) at [32:35], "There's actually a new agentic query type in FoundryIQ"; slide 50, "just change query type to agentic"
[^81]: Session: [BRK300](https://ignite.microsoft.com/en-US/sessions/BRK300) at [29:23], "we're not necessarily getting as complete of evidence"; slide 45, "64% evidence recall, vs. 69%"
[^82]: Session: [BRK300](https://ignite.microsoft.com/en-US/sessions/BRK300) at [31:28], "On this multi-hop example on Coco Rinth, we are 14 times faster"; slides 47 and 49 (latency and cost table, "Up to 4.5× cheaper per question")
[^83]: Session: [BRK297](https://ignite.microsoft.com/en-US/sessions/BRK297) at [08:01], "think of FoundryIQ as this is the evolution of Azure AI Search. It's the same thing."
[^84]: Session: [BRK300](https://ignite.microsoft.com/en-US/sessions/BRK300) at [32:35], "replacing the agentic retrieval loop with a single retrieve tool call"
[^85]: Session: [BRK307](https://ignite.microsoft.com/en-US/sessions/BRK307) at [38:31], "Knowledge graph is not for everything"
[^86]: Session: [BRK305](https://ignite.microsoft.com/en-US/sessions/BRK305) at [41:47], "How do you have human oversight? How do you have a human approved things as part of the AI interaction?"
[^87]: Repo: [app/main.py#L77-L115](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/app/main.py#L77-L115)
[^88]: Learn: [Deploy Claude models in Microsoft Foundry using Bicep or Terraform: Clean up resources](https://learn.microsoft.com/azure/developer/ai/how-to/deploy-claude-foundry#clean-up-resources)
[^89]: Session: [BRK300](https://ignite.microsoft.com/en-US/sessions/BRK300) at [33:40], "of course run your own evaluations on your own data"
[^90]: Session: [BRK300](https://ignite.microsoft.com/en-US/sessions/BRK300) at [04:15], "this can cover a huge percentage of your questions when you use this hybrid search"
[^91]: Session: [BRK297](https://ignite.microsoft.com/en-US/sessions/BRK297) at [40:39], "do you have full network isolation ... Do you propagate the access control information"
[^92]: Session: [BRK300](https://ignite.microsoft.com/en-US/sessions/BRK300) at [31:28], "I have to maintain these prompts. I have to tune all these thresholds."; slide 48, "To DIY your own similar setup, you own"
[^93]: Session: [BRK300](https://ignite.microsoft.com/en-US/sessions/BRK300) at [20:45], "So you're going to notice, first off, it took less than a second."; slide 33, "DIY reflection 10.9 s" vs "Foundry IQ with Microsoft Retriever 1 1.0 s", "10.0 of the 10.9 s is waiting on gpt-5.5"
[^94]: Repo: [data/cocoarynth/questions.yaml#L1-L4](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/data/cocoarynth/questions.yaml#L1-L4)
[^95]: Repo: [tests/test_diy_agents.py#L91-L103](https://github.com/microsoft/ignite26-BRK300/blob/f0f2d75552bc76ded01aeb8d365acf6eaea91a60/tests/test_diy_agents.py#L91-L103)
[^96]: Session: [BRK300](https://ignite.microsoft.com/en-US/sessions/BRK300) at [26:08], "We ask Microsoft Retriever One, it says, nope, search again"; slide 42, "2 searches, 2 microsoft-retriever-1 turns, ~1.2 s"
[^97]: Session: [BRK300](https://ignite.microsoft.com/en-US/sessions/BRK300) at [27:11], "Microsoft Retriever 1 is actually signaling I think that we need to escalate to the next stage"; slide 44, "5 searches, 2 microsoft-retriever-1 turns, 1 LLM call, ~5 s"
[^98]: Slides: slide 47 of [the BRK300 deck](https://ignite.microsoft.com/en-US/sessions/BRK300), "A lower score threshold costs less but misses multi-hop evidence"
