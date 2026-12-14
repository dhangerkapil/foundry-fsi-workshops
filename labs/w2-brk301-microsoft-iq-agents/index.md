---
title: "BRK301: Building context-aware agents with Microsoft IQ"
sidebar_label: "Guide"
sidebar_position: 1
---

:::info[At a glance]
**Week 2** in the learning path  
**Time:** 6–8 h core (offline + Azure + read-through); +3–4 h with Fabric capacity; full tenant build is multi-day  
**Needs:** Azure subscription (Owner) for the core path; paid Fabric F2+ capacity for Fabric IQ; Microsoft 365 Copilot + Agent 365 (Frontier) tenant for Work IQ, publishing and the Teams scenario (read-through)  
**Repo:** [microsoft/ignite26-brk301](https://github.com/microsoft/ignite26-brk301) at commit `6e196c5`

[One-page cheatsheet](./cheatsheet.md)
:::


One hotel story, three agents. **Hotel Guest Services** is a Foundry hosted agent grounded in Foundry IQ (policies), Fabric IQ (reservations) and Work IQ (mail and Teams context); **Hotel Payroll** and **Hotel Treasurer** are two separately hired "agents with accounts" that coordinate a USD 15,000 payroll top-up in a Teams group chat, with a human approval gate and an exactly-once synthetic ledger[^1][^10]. In your Azure sandbox you can build and test the grounding and ledger layers for real; the Fabric layer needs paid capacity, and the Agent 365 / Teams layer needs an M365 Copilot + Agent 365 tenant, so this guide treats it as a guided read-through.

## At a glance

| | |
| --- | --- |
| **What you build** | Azure foundation from the repo's portal template (Foundry account + project, `gpt-5.4-mini`, ACR, two Azure AI Search services, two storage accounts)[^15]; the `hotel-foundryiq` knowledge base over 95 synthetic hotel documents[^22][^24]; the payroll policy knowledge base and a live exactly-once ledger test on Blob Storage[^45][^46]; optionally the Fabric lakehouses and data agent[^36] |
| **Time** | Part 1 offline ≈ 1.5 h · Parts 2–4 Azure ≈ 3 h · Part 5 Fabric ≈ 3–4 h (optional) · Parts 6–7 read-through ≈ 1.5–2 h |
| **Difficulty** | Level 200 session, but the repo is a level-300/400 build: many preview APIs, strict identity checks, no one-command deploy[^6][^8] |
| **Cost estimate** | No prices here. Drivers: the customer-service Azure AI Search service is **Standard (S1)** and bills while it exists[^17][^35]; payroll Search is **Basic**[^19]; ACR Basic[^13]; `gpt-5.4-mini` and embedding tokens; hosted-agent session compute is billed on allocated CPU/memory while sessions run, see the Foundry Agent Service pricing page linked from Learn[^74]; Fabric F-capacity if you do Part 5[^73]. The repo warns Search and registry charge "before any agent is used"[^2] |
| **Needs** | Azure subscription where you can create role assignments (Owner, or Contributor + User Access Administrator)[^2]; Python **3.13**, Node 22+, Docker Desktop, Azure CLI, azd with the `azure.ai.agents` extension[^3][^7][^32]; for Part 5 a paid F2+ Fabric capacity[^73]; for Parts 6–7 Agent 365 licences and the Frontier programme for agent user accounts[^78][^79] |
| **Can run self-paced?** | **Partly.** Offline tests, Azure infra, both Foundry IQ knowledge bases and the cloud ledger test run in Azure alone. Fabric IQ needs capacity. Work IQ, Agent 365 hiring, Teams chat and human approval need an M365 Copilot + Agent 365 tenant; the hosted runtimes refuse to start without those bindings[^30][^61] |

## Why this matters

Payroll funding with approval is a treasury-operations pattern every bank architect recognises, so read Act 2 as an FSI reference design, not a hotel toy:

- **Separation of duties as identity, not prompt.** Hotel Payroll can *see* the shortfall but cannot move money; only the `banking_operations` role can call `execute_transfer`, and the ledger rejects any other role in code[^48]. In BRK301 Marco framed separate agent identities as "the principle of least privilege"[^97]. In a bank that maps to maker/checker and to Entra Conditional Access applied per agent blueprint[^78].
- **Human approval that is authenticated, not conversational.** The approval request binds exact source, destination, amount, currency and idempotency key; only one of two configured approver object IDs in the configured tenant can decide, and the first valid decision wins atomically[^48][^55]. The runtime authenticates the Teams or mail sender's object ID and ignores display names or a quoted "Approved"[^10][^51].
- **Exactly-once financial effects.** Amounts are integer cents; every state change is a whole-snapshot compare-and-swap on an Azure Blob ETag, so eight concurrent identical requests produce one transaction (Part 4 proves it on your own storage account)[^46][^49].
- **System of record vs analytics.** The ledger is authoritative; Fabric is only an analytical projection and never the write authority[^6][^60]. That is the line regulators expect between the book of record and the reporting estate.
- **Auditability and residency.** Entra sign-in and audit logs distinguish the blueprint, the agent identity and the agent's user account, and in on-behalf-of calls record the human as subject and the agent as actor[^78]; publishing to Microsoft 365 moves agent metadata and responses under Microsoft 365 data-handling and residency commitments, which you must review before you publish[^80].
- **Cost control.** Work IQ is metered in Copilot Credits with admin cost controls[^76]; Agent 365 lets admins set per-agent budgets (BRK302)[^105].

## Concepts you need

**Microsoft IQ.** The umbrella announced at Ignite 2026 for enterprise context: Work IQ (how employees work), Fabric IQ (how the business operates), Foundry IQ (policies and authoritative documents) and Web IQ (the web)[^72][^110][^120]. BRK305 described the four as "complete understanding of the business from teams communications, the business data, the institution knowledge, and the public knowledge"[^102]. Each IQ is standalone; you combine them per agent[^70].

**Foundry IQ knowledge base and agentic retrieval.** Azure AI Search is now Foundry IQ. A *knowledge base* references one or more *knowledge sources*; at query time *agentic retrieval* uses an optional LLM to plan sub-queries, search sources in parallel, rerank and return either extractive data or a synthesised answer with citations[^70]. The repo builds four index-backed knowledge sources and one knowledge base, `hotel-foundryiq`, with `outputMode: answerSynthesis`, `retrievalReasoningEffort: low` and `gpt-5.4-mini` as planner[^23], exactly the portal settings Ayca showed[^92]. Learn lists `gpt-5.4-mini` as a supported knowledge-base model for the `2026-05-01-preview` API the repo uses[^71].

**Fabric IQ, semantic model, ontology and data agent.** Fabric IQ lifts OneLake data into business language through semantic models and ontologies (preview); a *data agent* is a configurable Q&A agent over Fabric sources, publishable to Microsoft 365, Foundry and Copilot Studio[^72]. Data agents need a **paid F2+** (or P1+) capacity and they stay focused on read-only, governed access[^73]. Marco's point: delegate the large data dictionary, example queries and acronym list to a standalone data agent, "a microservice in agent form", instead of bloating every agent's context[^93][^94]. The repo calls its data agent over its MCP endpoint[^27].

**Work IQ.** The workplace intelligence layer over Microsoft 365, exposed through A2A, a remote MCP server and REST; it is billed per use (Copilot Credits) independent of Copilot licensing, and every request is policy-evaluated and user-scoped[^76]. The repo's agent calls three Agent 365 MCP servers (`mcp_M365Copilot`, `mcp_MailTools`, `mcp_TeamsServer`) with explicit tool allowlists[^29]. **Learn note:** those workload-specific servers are now described as a legacy experience kept for backward compatibility; new projects should use the Work IQ MCP endpoint[^77]. Learn wins on the product fact; follow the repo for the lab.

**Hosted agent.** Your container, run by Foundry Agent Service in a per-session sandbox, with a dedicated endpoint and an automatically created Entra **agent identity** used for model and tool calls[^74]. Protocols include Responses, Invocations, Invocations (WebSocket) and Activity (for Teams/Microsoft 365 channels)[^74]. Hotel Guest Services exposes `responses` and `invocations_ws` (voice)[^32]; the two payroll agents expose only `activity`[^58].

**Agent 365, agent identity blueprint, agent identity, agent's user account.** Agent 365 uses Entra Agent ID. A *blueprint* is the template that holds credentials and inheritable permissions; *agent identities* are created from it; an optional *agent's user account* gives the agent a mailbox, Teams presence and OneDrive, and is available only to tenants in the **Frontier preview programme**[^78]. Agent 365 needs a per-user licence[^79]. This is what the repo means by "agents with accounts"[^60], and what Marco meant by "its whole own M365 subscription"[^95]. Execution modes: S2S, OBO and Agentic-User[^78].

**Publishing and hiring.** Publishing a Foundry agent compiles a Teams app manifest, enables the Activity protocol and sets `BotServiceTenant` (organisation scope, admin approval) or `BotServiceRbac` (just you)[^80]. The payroll scripts publish each blueprint with `publishAsAutopilot` at `Tenant` scope; hiring an instance is a separate admin/user step[^54][^42].

**Ad hoc collaboration over Teams.** The payroll agents are not orchestrated by a framework; Hotel Payroll only knows it may contact Hotel Treasurer, and they talk over Teams and mail like people do[^98][^100]. The runtime still enforces a bound peer, a bound chat ID and a hop limit[^51][^50].

## Architecture

```mermaid
flowchart LR
  Dev["Your PC: PowerShell 7, Python 3.13 venvs, Docker"]
  subgraph RG["Azure resource group: infra/main.bicep"]
    subgraph Shared["Shared"]
      Acct["Foundry account brk301-token<br/>AIServices S0, local auth off"]
      GPT["gpt-5.4-mini 2026-03-17<br/>GlobalStandard"]
      ACR["ACR Basic, admin user off"]
    end
    subgraph CS["scenario customer-service"]
      Emb["text-embedding-3-small"]
      SrchCS["AI Search S1 brk301-guest-token<br/>KB hotel-foundryiq, 4 knowledge sources"]
      StCS["Storage stbrkguest-token<br/>container hotel-docs"]
    end
    subgraph PR["scenario payroll"]
      SrchPR["AI Search Basic hbf-iq-token<br/>KB finance-autopilot-knowledge"]
      StPR["Storage hbfin-token<br/>finance-ledger, hotel-tasks, bank-tasks,<br/>validation, runtime-bindings"]
    end
  end
  subgraph AS["Foundry Agent Service, project hotel-agents (post-deployment)"]
    HGS["hotel-servicing-agent<br/>Hotel Guest Services"]
    PAY["hotel-finance-autopilot<br/>Hotel Payroll"]
    TRE["banking-operations-autopilot<br/>Hotel Treasurer"]
  end
  subgraph FAB["Microsoft Fabric, paid F2+"]
    DA["Data agent HotelOperationsAgent via MCP"]
    NB["Reservation notebook"]
  end
  subgraph M365["Microsoft 365 + Agent 365 tenant"]
    Teams["Teams chat and mailboxes"]
    WIQ["Agent 365 MCP servers: Copilot, Mail, Teams"]
    A365["Entra Agent ID: blueprint, identity, agent user"]
  end
  Dev --> SrchCS
  Dev --> SrchPR
  Dev --> StPR
  Teams --> HGS
  HGS --> SrchCS
  HGS --> DA
  HGS --> NB
  HGS --> WIQ
  HGS --> GPT
  SrchCS --> GPT
  Teams <--> PAY
  Teams <--> TRE
  PAY --> SrchPR
  TRE --> SrchPR
  TRE --> StPR
  PAY --> StPR
  Approver(["Human approver"]) --> Teams
  A365 -. governs .-> HGS
  A365 -. governs .-> PAY
  A365 -. governs .-> TRE
```

**Walk-through.**

1. **Template.** `infra/main.bicep` takes `scenario` (`both`, `customer-service`, `payroll`), `location`, `searchLocation`, `operatorObjectId` (defaults to `deployer().objectId`), `modelCapacity` and `embeddingCapacity` (both default 10), and derives all names from `uniqueString(resourceGroup().id)`[^11]. It reuses the demo-specific modules: the Foundry account/project/model[^16], the customer-service Search + archive + project connection[^17], and the payroll storage[^18] and Search[^19] modules[^14].
2. **Keyless by default.** The Foundry account has `disableLocalAuth: true`; both Search services have `disableLocalAuth: true`; storage has `allowSharedKeyAccess: false`; ACR has `adminUserEnabled: false`[^16][^17][^18][^13]. Everything is RBAC: your user gets the Foundry User role on the project and Cognitive Services OpenAI User on the account[^12], AcrPush on the registry, and the account and project managed identities get AcrPull[^13]. The Foundry role was renamed from Azure AI User; the role ID is unchanged[^80].
3. **Customer service request flow.** The hosted agent builds a Microsoft Agent Framework `Agent` with seven function tools: `search_hotel_knowledge` (Foundry IQ), `query_hotel_operations_data` (Fabric data agent MCP), `manage_reservation` (Fabric notebook job), and four Work IQ tools[^25]. Instructions force Foundry IQ for policy questions and Fabric for current records[^33]. The session demo showed the same IQs wired through a Foundry **toolbox** as MCP servers[^91]; the repo keeps a toolbox definition (including a weather-only Web IQ entry) and a toolbox transport as building blocks, but the runtime above calls the IQs directly[^34][^25].
4. **Payroll flow.** One container image hosts both roles, selected by `FINANCE_ROLE`[^58]. On each Teams or mail activity, the runtime authenticates the sender against the bound approvers and peer, ignores its own messages, and applies mode-specific IQ gates before effect tools run[^51][^52]. The ledger lives in `finance-ledger/state.json` and the runtime bindings in `runtime-bindings/instances.json` on the payroll storage account[^18].
5. **Outputs.** The deployment returns `NEXT_STEPS_URL`, tenant/subscription/RG, Foundry names and endpoints, registry, a `customerService` object (Search endpoint, storage URL, container, KB name) and a `payroll` object (a ready-made `config` block, storage URLs, Search endpoint)[^15].

## Before you start

**What runs where.** Be honest with yourself about the boundary before you spend money:

| Part | Needs | Self-paced for you? |
| --- | --- | --- |
| 1 Offline checks, synthetic data, ledger tests | Laptop only | Yes |
| 2 Azure foundation (portal template) | Azure subscription, Owner or Contributor + User Access Administrator[^2] | Yes |
| 3 Foundry IQ knowledge base for Hotel Guest Services | Part 2 (`customer-service`) | Yes |
| 4 Payroll policy knowledge base + live exactly-once ledger test | Part 2 (`payroll`), a second directory user as approver | Yes (WSL recommended) |
| 5 Fabric IQ lakehouses, data agent, finance projection | Paid F2+ capacity in a Fabric-enabled tenant[^73] | Optional |
| 6 Hotel Guest Services in Teams with Work IQ | M365 Copilot / Work IQ billing, Agent 365 licence, Frontier for agent user accounts[^76][^78][^79] | Read-through |
| 7 Hotel Payroll + Hotel Treasurer in a Teams chat | Same as Part 6 plus two human approvers | Read-through |

**Tools and versions.** Python **3.13** (`requires-python = ">=3.13"` for the hosted agent; 3.12 is not enough), Node.js 22 or later, Azure CLI, azd with the agent extension, Docker[^3][^7][^130]. The customer-service `azure.yaml` asks for `azure.ai.agents >= 1.0.0-beta.4`[^32]; Learn installs it with `azd ext install azure.ai.agents` and wants azd 1.37.0 or later[^131]. Keep one virtual environment per demo: the two projects pin different SDKs[^3].

**Windows notes.** The repo's own commands are PowerShell, so most of the lab is native Windows[^134][^136]. One exception: the payroll cloud scripts launch `az` through Python's `subprocess` without a shell[^144]. On this machine Python could not launch another `.cmd`-shim CLI that way (`FileNotFoundError [WinError 2]`), and Azure CLI on Windows is also an `az.cmd` shim, so expect the same for Part 4 (unverified for `az` itself). If it bites, run Part 4 from WSL Ubuntu using the README's Linux form (`.venv/bin/python`, `PYTHONPATH=src:scripts`)[^141].

**Azure resources, models, quota, region.** Register `Microsoft.CognitiveServices`, `Microsoft.Search`, `Microsoft.Storage` and `Microsoft.ContainerRegistry`; check quota for `gpt-5.4-mini` `2026-03-17` GlobalStandard and `text-embedding-3-small` `1` Standard[^2]. Pick a `location` that offers hosted agents (East US 2 is on the Learn list)[^74] and, for payroll, equals the resource group's region: `provision_storage.py` refuses otherwise[^144]. The Search region must support agentic retrieval[^71]; the template lets you move only Search with `searchLocation`[^11].

**RBAC you get from the template.** Foundry User on the project, Cognitive Services OpenAI User on the account, AcrPush, Search Service Contributor + Search Index Data Contributor, Blob Data Contributor on the document container and on each payroll container[^12][^13][^132][^18]. Wait for propagation before data access[^133].

**Keep cost down.** Use a dedicated resource group[^2]. Do Parts 2–4 in one sitting and delete the group the same day: a dedicated Search service is billed hourly for its lifetime and cannot be paused[^35]. If you only want one act, deploy `scenario=customer-service` (S1 Search) or `scenario=payroll` (Basic Search)[^11][^17][^19]. Pause a Fabric F capacity whenever you stop working[^135].

## Lab steps

Work in **your own clone**, never in a shared capture folder. Pin it to the guide's commit:

```powershell
git clone https://github.com/microsoft/ignite26-brk301.git
cd ignite26-brk301
git checkout 6e196c5a51ea9081936b2681190f52e362d0dd89
```

### Part 1: Offline checks (no Azure)

1. **Repository checks** from the repo root:[^136]
   ```powershell
   python scripts\check_public_sample.py
   python -m unittest discover -s tests -v
   az bicep build --file infra\main.bicep --outfile infra\azuredeploy.json
   ```
   You should see the publication checks and template tests pass. `az bicep build` compiles locally; no sign-in needed. It is the same drift check CI runs[^136][^137].
2. **Customer-service environment and tests** (from `demos\customer-service-agent`):[^134]
   ```powershell
   py -3.13 -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -e "./src/hotel-servicing-agent[dev]" -e "./web/backend[dev]"
   .\.venv\Scripts\python.exe -m pytest --ignore=tests/unit/test_bridge_readiness.py --ignore=tests/unit/test_private_vault_bootstrap.py
   .\.venv\Scripts\python.exe scripts\validate_technical_naming.py
   .\.venv\Scripts\python.exe scripts\validate_configuration.py
   ```
3. **Synthetic hotel data and a Foundry IQ dry run**:[^138]
   ```powershell
   .\.venv\Scripts\python.exe scripts\generate_hotel_data.py --scale demo --output .state/data --docs-output .state/docs
   .\.venv\Scripts\python.exe scripts\validate_hotel_data.py --output .state/data --docs-output .state/docs
   .\.venv\Scripts\python.exe scripts\setup_foundry_iq.py --dry-run --corpus-dir .state/docs
   ```
   Expect `Validated 95 documents and <n> chunks.`[^139]
   > [!note] Under the hood
   > The loader reads only `*.generated.md` files, routes each to one of four indexes by folder (properties, policies, dining-local, operations), demands exactly 95 unique documents and splits text into ≤1,600-character chunks[^22][^24]. Each chunk keeps `property_id`, `valid_from` and `valid_to`, which is what makes property- and date-scoped retrieval possible later.
4. **Validate the Fabric definitions** (Windows form of the README's `validate` command; it does not authenticate):[^140]
   ```powershell
   .\.venv\Scripts\python.exe scripts\fabric\cli.py validate
   ```
5. **Payroll environment, ledger tests and runtime image** (new shell, from `demos\hotel-payroll-treasurer-agents`):[^141]
   ```powershell
   py -3.13 -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -e ".[host]"
   npm --prefix parquet-reader ci --ignore-scripts
   $env:PYTHONPATH = "src;scripts"
   .\.venv\Scripts\python.exe -m unittest discover -s tests -v
   .\.venv\Scripts\python.exe scripts\fabric_test.py
   docker build -f infra/runtime.Dockerfile -t brk301-payroll:local .
   ```
   > [!note] Under the hood
   > `test_ledger.py` is the best reading in the repo: twelve threads hammer one approved transfer and exactly one transaction survives, reserve ends at USD 35,000[^142]. The image is a Python 3.13 slim runtime with a Node parquet reader whose entry point is `hotel_payroll_treasurer_agents.host`[^143].

**Checkpoint:** all suites green, 95 documents validated, a local `brk301-payroll:local` image.

### Part 2: Deploy the Azure foundation

1. Create a **new** resource group in your chosen region. In the portal open **Deploy a custom template > Build your own template in the editor > Load file**, load `infra\azuredeploy.json` from your pinned clone (the route the repo documents when you cannot use the button), save[^173].
2. Set parameters: `scenario` = `both`, `location` = the resource group region, `searchLocation` = same unless Search capacity is short, leave `operatorObjectId` as yourself, `modelCapacity`/`embeddingCapacity` 10[^145]. **Review + create**, then **Create**.
   If you prefer the CLI, the same template deploys with the pattern the payroll scripts use (general Azure CLI, not a documented repo step):
   ```powershell
   az group create --name rg-brk301-lab --location eastus2
   az deployment group create --name brk301 --resource-group rg-brk301-lab --template-file infra\main.bicep --parameters scenario=both
   ```
3. Open **Deployments > your deployment > Outputs** and save them privately; `customerService` and `payroll` are the bindings for Parts 3–4[^146].

You should see one Foundry account `brk301-<token>` with project `hotel-agents` and two model deployments, a Basic registry, Search services `brk301-guest-<token>` (S1) and `hbf-iq-<token>` (Basic), and storage accounts `stbrkguest<token>` and `hbfin<token>` (the two payroll names hash the group ID with their own seed, so their suffix differs)[^11][^16][^17][^18][^19].

:::note[Under the hood]
Every name derives from `uniqueString(resourceGroup().id)`, so the same resource group always yields the same names[^11]; the payroll scripts rely on that to "reuse the button's deterministic storage and Search resource names"[^147]. Local auth is disabled everywhere, so every later step is Entra plus RBAC[^16][^17][^18]. Note what the template does **not** create: no hired agents, Fabric workspace, ledger contents or Teams chat[^146].
:::

**Checkpoint:** deployment succeeded and you have both output objects.

### Part 3: Foundry IQ for Hotel Guest Services

1. Sign in yourself (`az login`) to the tenant and subscription in the outputs, and wait a few minutes for role assignments[^133]. In the customer-service shell, set the variables `setup_foundry_iq.py` reads (it does not read `.env`):[^139]
   ```powershell
   $env:AZURE_SEARCH_ENDPOINT = "<customerService.AZURE_SEARCH_ENDPOINT>"
   $env:AZURE_OPENAI_ENDPOINT = "<AZURE_OPENAI_ENDPOINT>"
   $env:AZURE_STORAGE_ACCOUNT_URL = "<customerService.AZURE_STORAGE_ACCOUNT_URL>"
   $env:FOUNDRY_IQ_BLOB_CONTAINER = "hotel-docs"
   $env:FOUNDRY_IQ_KNOWLEDGE_BASE_NAME = "hotel-foundryiq"
   ```
2. **Load the corpus and create the knowledge base**, then verify definitions and content:[^139][^148]
   ```powershell
   .\.venv\Scripts\python.exe scripts\setup_foundry_iq.py --corpus-dir .state/docs
   .\.venv\Scripts\python.exe scripts\setup_foundry_iq.py --verify-only --corpus-dir .state/docs
   ```
   Expect `Created or updated 4 indexes and hotel-foundryiq.` then `Foundry IQ definitions and all indexed document content/metadata match.`[^139]
3. **Exercise agentic retrieval end to end** with the repo's pre-deployment verifier:[^149]
   ```powershell
   .\.venv\Scripts\python.exe scripts\verify_deployment.py --property-id HTL-001 --as-of 2026-04-10
   ```
   You should get JSON with per-index chunk counts, the four knowledge sources, direct semantic, vector and property-isolation query counts, and a synthesised answer containing `[ref_id:...]` citations.
4. In the Foundry portal open the project, **Build > Knowledge**, and compare the knowledge base with Ayca's demo: answer synthesis, `gpt-5.4-mini`, low reasoning effort, four Search sources[^70][^92].

:::note[Under the hood]
Ingestion writes chunks with 1,536-dimension `text-embedding-3-small` vectors and an integrated vectorizer, then creates one `*-ks` knowledge source per index and the `hotel-foundryiq` knowledge base[^22][^23]. The script refuses to overwrite populated indexes unless you pass `--replace-existing`[^139]. At query time the agent's `search_hotel_knowledge` tool sends a `filterAddOn` per source that enforces the validity window and the property (or chain-wide) scope, and rejects a reservation-plus-property question unless the property ID was first confirmed from Fabric[^150]. Query planning runs as the Search service's managed identity, which the template granted Cognitive Services User on the Foundry account[^132]; Learn requires Basic tier or higher for that managed-identity pattern[^71].
:::

**Checkpoint:** verifier prints a cited answer; you can explain why `property_id` and `valid_from/valid_to` live in every chunk.

### Part 4: Payroll policy knowledge and the exactly-once ledger

Use the payroll shell (or WSL, see Windows notes).

1. Copy and fill the configuration:[^151]
   ```powershell
   Copy-Item config\environment.example.json config\environment.local.json
   ```
   Merge the `payroll.config` output (tenant, subscription, resource group, location, `searchLocation`, Foundry account/project/model)[^15]. Set `managerUpn` to **your** UPN and `approverUpns` to **you plus one other real directory user**: storage provisioning requires the signed-in user to be the manager and two distinct approvers[^144], and the ledger test requires you to be one of them[^46]. Nothing is sent to the approvers in this part. The Fabric block can stay as placeholders until Part 5.
2. **Storage bindings and the finance knowledge base**:[^147]
   ```powershell
   .\.venv\Scripts\python.exe scripts\provision_storage.py --config config\environment.local.json
   .\.venv\Scripts\python.exe scripts\provision_foundry_iq.py --config config\environment.local.json
   ```
   Expect `"sharedKeys": "disabled"` and `.state/storage-output.json`, then JSON naming `finance-autopilot-knowledge` with three policy documents[^144][^45].
3. **Prove exactly-once on real Blob Storage** (not a documented numbered step; it is the repo's own cloud check for "exactly one ledger effect" in step 7 of the deploy checklist):[^46][^147]
   ```powershell
   .\.venv\Scripts\python.exe scripts\validate_cloud_ledger.py
   ```
   Expect evidence with `createIfAbsent`, `staleEtagRejected`, `concurrentIdenticalRequests: 8`, `committedTransactions: 1`, debit and credit of 1,500,000 cents, and `restartPersistence`, also written to `.state/evidence/cloud-ledger.json`[^46].
4. In the portal open `hbfin<token>` > **validation** container (use your Entra account, keys are off) and read the `cas-<guid>.json` snapshot[^18][^46].

:::note[Under the hood]
`BlobStateStore` writes the **whole** snapshot with `If-Match: <ETag>`; a 412 `ConditionNotMet` makes the ledger re-read and retry, so only one writer wins[^49]. `request_approval` binds source, destination, amount, currency and idempotency key and only triggers above USD 10,000 (1,000,000 cents)[^48][^152]; `decide` accepts only the configured tenant and approver object IDs, first decision wins[^55]; `execute_transfer` refuses any role but `banking_operations` and replays the original transaction for a repeated key[^48]. The finance knowledge base mirrors Part 3 (answer synthesis, low effort) over a three-document policy index[^45].
:::

**Checkpoint:** evidence JSON shows one committed transaction from eight concurrent calls.

### Part 5 (optional): Fabric IQ

Only if you have a paid F2+ capacity in a tenant where you may create Fabric workspaces[^73]. The repo ships `fabric/capacity.bicep` (F2–F16) if you need to create one as an Azure resource[^153]; pause it whenever idle[^135].

1. Authenticate with the Fabric CLI and plan against your capacity (commands from the repo):[^140]
   ```powershell
   fab auth login --tenant "<target-tenant-id>"
   fab api capacities
   .\.venv\Scripts\python.exe -m scripts.fabric.cli plan --auth-mode fab `
     --tenant-id "<target-tenant-id>" --discover-remote --capacity-id "<approved-capacity-id>" `
     --source-root "<canonical-source-root>" --state "<private-state-path>"
   ```
2. For a fresh workspace, `apply --foundation-only` first, upload data to `HotelOperations/Files/data/generated` (`scripts\upload_onelake_files.py`), run the `HotelInitialLoad` notebook, then apply the downstream semantic model, report and ontology[^154][^155].
3. The CLI never publishes the data agent: configure it natively, then run the `HotelDataAgentRuntimePublish` notebook, which calls the published MCP endpoint and fails unless every isolation fixture passes[^156]. That endpoint is `FABRIC_DATA_AGENT_MCP_URL`[^30].
4. Payroll's analytical projection uses `scripts/provision_fabric.py --config ... --environment dev`; `provision_onelake_reader.py` needs the hired agents from Part 7[^157].

:::note[Under the hood]
The data agent is the "microservice in agent form": data dictionary, ≥10 example queries per source and an acronym compendium are quality gates the CLI enforces before any write[^158][^94]. Several helper scripts (`load_tables.py`, `create_data_agent.py`, `publish_data_agent.py`) are deliberate placeholders[^159][^8].
:::

**Checkpoint:** a published data agent answers "what reservations does Maria Garcia have?" in the Fabric UI.

### Part 6 (read-through): Hotel Guest Services in Teams

The repo's sequence is as follows[^160]. Fill `.env` and the azd environment from the outputs, following `config/azd.env.example`; deploy `hotel-servicing-agent` with the existing `azure.yaml` while **reusing** the project (do not provision a second one); deploy the Agent 365 bridge as a Container App with its own identity and Key Vault secret URIs; publish and hire through Agent 365 with admin consent; test read-only questions from the walkthrough in Teams[^154][^10].

:::note[Under the hood]
The hosted runtime refuses to start without Fabric IDs, Agent 365 blueprint and instance IDs, the Key Vault secret location and three Work IQ MCP URLs[^30]. For Work IQ it performs a three-step token exchange: blueprint client credentials (scoped to the instance via `fmi_path`), then the instance token, then a `user_fic` delegated token for the agent's own user[^161]. That is the Agentic-User execution mode, which needs Frontier[^78]. Learn's publish flow then compiles the Teams manifest and enables the Activity protocol[^80].
:::

**Checkpoint (read-through):** map each walkthrough beat (Foundry IQ, Fabric IQ, Work IQ, combined) to the tool that serves it[^10][^25].

### Part 7 (read-through): Hotel Payroll and Hotel Treasurer

1. Push the Part 1 image to your registry with Entra auth and keep its `@sha256:` digest[^147].
2. Register both hosted versions; the script refuses mutable tags and non-matching project endpoints:[^162]
   ```powershell
   .\.venv\Scripts\python.exe scripts\deploy_agents.py --config config\environment.local.json --image <registry>.azurecr.io/brk301-payroll@sha256:<digest> --project-endpoint <AZURE_AI_PROJECT_ENDPOINT>
   ```
3. Publish (`scripts\publish_agents.py --config ...`), hire both through Agent 365, then bind the hires with `scripts\bind_instances.py --config ... --hotel-user-upn ... --bank-user-upn ... --fabric-mcp-url ...`[^54][^163].
4. Create the Payroll Funding Teams chat with both hires and the approvers, then re-register with `--update-existing --workflow-mode collaboration --payroll-teams-chat-id 19:...@thread.v2`[^164].
5. Rehearse the walkthrough: shortfall USD 15,000, approval, payroll USD 25,000, reserve USD 35,000, one transaction; verify the ledger, not the chat[^10].

:::note[Under the hood]
Each agent gets its own blueprint and instance identity; the script grants **the instance identity** Blob Reader on bindings, Contributor on the ledger and its own task container, Search Index Data Reader and Cognitive Services OpenAI User[^165], matching Learn's rule that blueprints cannot hold Azure RBAC roles[^78]. Publication requests Mail.Send, ChatMessage.Send and `DataAgent.Execute.All` as optional scopes[^166]. A human's "approve" only counts after the runtime maps an authenticated sender to an approver, then `decide` and `execute_transfer` run under `banking_operations`[^51][^167].
:::

**Checkpoint (read-through):** you can explain why a quoted "Approved" from Hotel Payroll can never move money.

## Go further

1. **Break exactly-once on purpose** (offline, in your clone). In `blob_store.py` drop the `etag`/`match_condition` options from `upload_blob` and rerun `tests\test_blob_store.py`: `test_update_requires_exact_etag` should fail[^49][^174]. Then predict, without running it against shared state, what the eight concurrent calls in `validate_cloud_ledger.py` could do to balances once the store no longer rejects stale writers[^46]. Revert.
2. **Move the approval threshold.** Change `approval_threshold_cents` in `LedgerConfig` and watch `test_below_and_exact_threshold_need_no_approval` fail; then explain to yourself why the policy belongs in the ledger, not in the prompt[^152][^168].
3. **Native versus vector retrieval.** Rerun `setup_foundry_iq.py --retrieval-mode native --replace-existing` and then `verify_deployment.py`. Predict the result first: the verifier's vector query targets `content_vector`, which native mode does not create[^139][^149].
4. **Tune the knowledge base.** Change `retrievalReasoningEffort` to `medium` or `outputMode` to `extractiveData` in `build_knowledge_base`, reload with `--replace-existing`, and compare latency and answers; the verifier insists on answer synthesis, so see what fails[^23][^149]. Learn lists `minimal/low/medium` and the models each API version supports[^70][^71].
5. **Add a finance policy.** Add a fourth document to `policies/finance-policies.json` and rerun `provision_foundry_iq.py` (it upserts); query `finance-autopilot-knowledge` in the portal[^45]. *Small step beyond the repo's demo content.*
6. **Map the Work IQ migration.** Compare the repo's legacy Agent 365 servers with the toolbox's `workiq.svc.cloud.microsoft/mcp` entry and Learn's guidance to use Work IQ MCP for new projects[^29][^34][^77]. *Reading exercise; beyond what the runtime supports today.*

## Troubleshooting

| Symptom | Likely cause | Fix | Source |
| --- | --- | --- | --- |
| `py -3.13` not found or pip resolution fails | Python 3.12 only | Install 3.13; one venv per demo | [^130][^3] |
| Deployment fails on a role assignment | Missing Owner / User Access Administrator | Use the right role at RG scope | [^2] |
| Deployment fails: provider not registered | Providers missing | Register the four providers | [^2] |
| Model deployment quota error | `gpt-5.4-mini` GlobalStandard quota in region | Lower `modelCapacity` or change region | [^11] (general) |
| Search service creation fails for capacity | Regional Search shortage | Set `searchLocation` | [^11] |
| 403 from Search or Blob right after deploying | RBAC propagation | Wait, retry | [^133] |
| `Refusing to update populated ... without --replace-existing` | Indexes already loaded | Add `--replace-existing` deliberately | [^139] |
| `Expected 95 corpus documents, found n` | Wrong `--corpus-dir` or edited corpus | Point at `.state/docs` or `foundryiq-docs` | [^24] |
| Payroll script: `FileNotFoundError [WinError 2]` | `az` is a `.cmd` shim, launched without a shell | Run Part 4 from WSL | general (unverified) |
| `Azure CLI is not signed in as the configured project manager` | `managerUpn` differs from your UPN (guest accounts have a different UPN) | Use the UPN from `az ad signed-in-user show` | [^144] |
| `Resource group location does not match the selected config` | `location` differs from RG region | Align them | [^144] |
| `Authenticated operator must be one of the eligible project approvers` | You are not in `approverUpns` | Add yourself | [^46] |
| Fabric `UserNotLicensed` | No Fabric entitlement | Activate licence; not an empty estate | [^140] |
| Data agent query fails across workspaces | Capacities in different regions | Same-region capacities | [^73] |
| Script prints "reserved by the approved plan" | Deliberate placeholder | Use the native Fabric/Foundry flow | [^159] |
| Hosted agent exits: `Required environment variable is not set` | Missing Fabric / Agent 365 / Work IQ bindings | Complete Parts 5–6 values first | [^30] |
| `azd` tries to create a project or a 202-capacity model | `azure.yaml` declares `ai-project` | Reuse the existing project; do not provision | [^169][^154] |
| `Collaboration requires the manager-configured Payroll Funding Teams group` | No valid `19:...@thread.v2` chat ID | Re-register with `--payroll-teams-chat-id` | [^50] |
| Redeploy into the same RG fails on the Foundry account name | Soft-deleted account holds the name for 48 h | Purge it | [^170] |

## Clean up

The repo's instruction is to delete your dedicated demo resources and never use a group that holds other workloads[^2]. In the portal delete the resource group, or (general Azure CLI):

```powershell
az group delete --name rg-brk301-lab --yes
az resource delete --ids /subscriptions/<subscription-id>/providers/Microsoft.CognitiveServices/locations/<location>/resourceGroups/rg-brk301-lab/deletedAccounts/<brk301-account-name>
```

The second command is Learn's purge for the soft-deleted Foundry account, so a rebuild in the same group can reuse its deterministic name[^170][^11]. If you created a Fabric capacity, pause or delete it and delete the workspace[^135]. Locally, delete `.state\`, `.env` and `config\environment.local.json`: they hold your environment bindings[^151].

**Portal check:** the resource group is gone; **Foundry > Manage deleted resources** shows nothing to purge[^170]; Cost Management shows no running Search or Fabric meters the next day[^35].

## Self-check

1. Why does the payroll ledger need an ETag on the whole snapshot rather than per-account updates?
   <details><summary>Answer</summary>Approval, balances, idempotency bindings, transactions and outbox must change atomically; the store replaces the entire snapshot only if the ETag still matches, otherwise the ledger retries on fresh state[^49].</details>
2. Which role may call `execute_transfer`, and where is that enforced?
   <details><summary>Answer</summary>Only `banking_operations` (Hotel Treasurer); enforced in `Ledger.execute_transfer` in code, not in a prompt[^48].</details>
3. What makes a human approval count?
   <details><summary>Answer</summary>An authenticated sender whose object ID is one of the two configured approvers in the configured tenant; the first eligible decision wins[^51][^55].</details>
4. What does `outputMode: answerSynthesis` add over extractive data, and what does it require?
   <details><summary>Answer</summary>A synthesised answer with citations instead of raw passages; it needs an LLM connection on the knowledge base[^23][^71].</details>
5. How is a guest's property kept from leaking into another property's policy answer?
   <details><summary>Answer</summary>Each source query carries a `filterAddOn` on `property_id` and validity dates, and cross-source questions need a Fabric-confirmed property ID[^150].</details>
6. Why does the guide treat Parts 6–7 as read-through?
   <details><summary>Answer</summary>The runtimes need Agent 365 blueprint and agent-user bindings, Work IQ endpoints and Teams; agent user accounts require the Frontier programme and Agent 365 is licensed per user[^30][^61][^78][^79].</details>
7. What is the difference between `three_iq` and `collaboration` modes?
   <details><summary>Answer</summary>`three_iq` requires successful Foundry, Fabric and Work IQ evidence plus projection checks before effect tools; `collaboration` requires Foundry IQ and a current ledger, and is selected explicitly for the shared-chat demo[^52][^60].</details>
8. Where do the agents' Azure RBAC roles go: blueprint or agent identity?
   <details><summary>Answer</summary>The agent identity; blueprints cannot hold Azure RBAC roles, which is why `deploy_agents.py` assigns roles to each instance principal[^78][^165].</details>
9. How do you stop paying for the S1 Search service between sessions?
   <details><summary>Answer</summary>You cannot pause a dedicated Search service; delete it[^35].</details>

## Explaining it to a customer

**Talk track**

- Agents fail on context, not models; Microsoft IQ packages context as Work IQ, Fabric IQ, Foundry IQ and Web IQ, each usable alone or together[^72][^70].
- Keep policies in a governed knowledge base with citations, validity dates and per-entity filters, so answers are traceable to a document version[^70][^150].
- Keep the book of record outside the model: the ledger decides, the agent only asks, and Fabric is analytics[^6][^60].
- Give each agent its own Entra identity and least privilege; the payroll agent cannot move money, the treasurer cannot move it without an authenticated human[^97][^48].
- Govern the fleet with Agent 365: registry, sponsors, Conditional Access per blueprint, Purview records and spend limits[^79][^78][^171].

**Likely objections from a bank**

- *"An LLM could approve its own transfer."* Approval is data, not text: the ledger accepts only configured approver object IDs, authenticated by the runtime; agent messages and quoted "Approved" are ignored[^48][^51][^10].
- *"Duplicate messages will double-pay."* Idempotency keys and ETag compare-and-swap give one transaction under concurrency; you ran it yourself in Part 4[^46][^49].
- *"Where does our data go when the agent is in Teams?"* Publishing puts agent metadata and responses under Microsoft 365 terms and residency commitments; review them before publishing, and keep Fabric data agents in same-region capacity[^80][^73].
- *"Who owns these agents in two years?"* Each identity and blueprint needs a sponsor; Entra lifecycle policies disable and delete inactive agents[^78][^172].
- *"Can we cap cost?"* Work IQ runs on Copilot Credits with admin controls, Agent 365 shows spend per agent with limits, and BRK302 showed monthly per-agent budgets[^76][^79][^105].

## Sessions to pair with this lab

- [BRK301](https://ignite.microsoft.com/en-US/sessions/BRK301) Building context-aware agents with Microsoft IQ (the source session)
  - [01:26] the hotel scenario and the four IQs behind one hosted agent
  - [08:14] building the Foundry IQ knowledge base in the portal
  - [19:47] delegating context to a standalone Fabric data agent
  - [34:59] ad hoc collaboration: the payroll agent asks the treasurer, a human approves
- [BRK305](https://ignite.microsoft.com/en-US/sessions/BRK305) Microsoft IQ: Build trusted AI agents that know your business
  - [12:22] the four pillars of business context
  - [13:27] business plugins curated across Work, Fabric, Foundry and Web IQ
  - [41:47] human oversight, audit and fleet governance as the "foundation"
- [BRK302](https://ignite.microsoft.com/en-US/sessions/BRK302) Build personalized AI experiences with Work IQ
  - [10:47] Work IQ respects each user's permissions
  - [33:34] Agent 365: per-agent identity, policy per call, monthly budgets
  - [34:41] tenant-level and agent-level guardrails
- [BRK344](https://ignite.microsoft.com/en-US/sessions/BRK344) Build, secure and govern agents across platforms with A365 and Entra
  - [02:18] sponsors and accountability for agent identities
  - [10:00] lifecycle policies for inactive agents
  - [29:42] segregation-of-duties findings and auto-remediation

## References

[^1]: Repo: [README.md#L1-L21](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/README.md#L1-L21)
[^2]: Repo: [docs/deploy.md#L16-L58](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/docs/deploy.md#L16-L58)
[^3]: Repo: [docs/setup.md#L5-L8](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/docs/setup.md#L5-L8)
[^6]: Repo: [docs/architecture.md#L48-L65](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/docs/architecture.md#L48-L65)
[^7]: Repo: [docs/deploy.md#L85-L93](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/docs/deploy.md#L85-L93)
[^8]: Repo: [docs/setup.md#L56-L64](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/docs/setup.md#L56-L64)
[^10]: Repo: [docs/demo-walkthrough.md#L11-L66](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/docs/demo-walkthrough.md#L11-L66)
[^11]: Repo: [infra/main.bicep#L1-L37](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/infra/main.bicep#L1-L37)
[^12]: Repo: [infra/main.bicep#L79-L112](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/infra/main.bicep#L79-L112)
[^13]: Repo: [infra/main.bicep#L114-L160](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/infra/main.bicep#L114-L160)
[^14]: Repo: [infra/main.bicep#L39-L195](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/infra/main.bicep#L39-L195)
[^15]: Repo: [infra/main.bicep#L197-L237](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/infra/main.bicep#L197-L237)
[^16]: Repo: [demos/customer-service-agent/infra/foundry-project.bicep#L19-L68](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/customer-service-agent/infra/foundry-project.bicep#L19-L68)
[^17]: Repo: [demos/customer-service-agent/infra/foundry-iq.bicep#L61-L184](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/customer-service-agent/infra/foundry-iq.bicep#L61-L184)
[^18]: Repo: [demos/hotel-payroll-treasurer-agents/infra/storage.bicep#L8-L91](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/hotel-payroll-treasurer-agents/infra/storage.bicep#L8-L91)
[^19]: Repo: [demos/hotel-payroll-treasurer-agents/infra/search.bicep#L6-L66](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/hotel-payroll-treasurer-agents/infra/search.bicep#L6-L66)
[^22]: Repo: [demos/customer-service-agent/scripts/setup_foundry_iq.py#L41-L52](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/customer-service-agent/scripts/setup_foundry_iq.py#L41-L52) and [#L157-L308](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/customer-service-agent/scripts/setup_foundry_iq.py#L157-L308)
[^23]: Repo: [demos/customer-service-agent/scripts/setup_foundry_iq.py#L310-L363](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/customer-service-agent/scripts/setup_foundry_iq.py#L310-L363)
[^24]: Repo: [demos/customer-service-agent/scripts/setup_foundry_iq.py#L104-L132](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/customer-service-agent/scripts/setup_foundry_iq.py#L104-L132)
[^25]: Repo: [demos/customer-service-agent/src/hotel-servicing-agent/hotel_servicing_agent/runtime.py#L26-L87](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/customer-service-agent/src/hotel-servicing-agent/hotel_servicing_agent/runtime.py#L26-L87)
[^27]: Repo: [demos/customer-service-agent/src/hotel-servicing-agent/hotel_servicing_agent/tools/fabric_data.py#L50-L151](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/customer-service-agent/src/hotel-servicing-agent/hotel_servicing_agent/tools/fabric_data.py#L50-L151)
[^29]: Repo: [demos/customer-service-agent/src/hotel-servicing-agent/hotel_servicing_agent/tools/work_iq.py#L17-L74](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/customer-service-agent/src/hotel-servicing-agent/hotel_servicing_agent/tools/work_iq.py#L17-L74) and [config/azd.env.example#L24-L29](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/customer-service-agent/config/azd.env.example#L24-L29)
[^30]: Repo: [demos/customer-service-agent/src/hotel-servicing-agent/hotel_servicing_agent/config.py#L35-L117](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/customer-service-agent/src/hotel-servicing-agent/hotel_servicing_agent/config.py#L35-L117)
[^32]: Repo: [demos/customer-service-agent/azure.yaml#L1-L96](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/customer-service-agent/azure.yaml#L1-L96)
[^33]: Repo: [demos/customer-service-agent/src/hotel-servicing-agent/agent-instructions.md#L34-L64](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/customer-service-agent/src/hotel-servicing-agent/agent-instructions.md#L34-L64)
[^34]: Repo: [demos/customer-service-agent/config/hotel_foundry_toolbox.json#L1-L61](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/customer-service-agent/config/hotel_foundry_toolbox.json#L1-L61) and [tools/toolbox.py#L13-L60](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/customer-service-agent/src/hotel-servicing-agent/hotel_servicing_agent/tools/toolbox.py#L13-L60)
[^35]: Learn: [Plan and manage costs of a Foundry IQ (Azure AI Search) service](https://learn.microsoft.com/en-us/azure/search/search-sku-manage-costs)
[^36]: Repo: [demos/customer-service-agent/fabric/README.md#L1-L12](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/customer-service-agent/fabric/README.md#L1-L12)
[^42]: Repo: [demos/hotel-payroll-treasurer-agents/docs/setup.md#L17-L22](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/hotel-payroll-treasurer-agents/docs/setup.md#L17-L22)
[^45]: Repo: [demos/hotel-payroll-treasurer-agents/scripts/provision_foundry_iq.py#L22-L110](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/hotel-payroll-treasurer-agents/scripts/provision_foundry_iq.py#L22-L110) and [policies/finance-policies.json#L1-L20](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/hotel-payroll-treasurer-agents/policies/finance-policies.json#L1-L20)
[^46]: Repo: [demos/hotel-payroll-treasurer-agents/scripts/validate_cloud_ledger.py#L25-L117](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/hotel-payroll-treasurer-agents/scripts/validate_cloud_ledger.py#L25-L117)
[^48]: Repo: [demos/hotel-payroll-treasurer-agents/src/hotel_payroll_treasurer_agents/ledger.py#L337-L508](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/hotel-payroll-treasurer-agents/src/hotel_payroll_treasurer_agents/ledger.py#L337-L508)
[^49]: Repo: [demos/hotel-payroll-treasurer-agents/src/hotel_payroll_treasurer_agents/blob_store.py#L52-L115](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/hotel-payroll-treasurer-agents/src/hotel_payroll_treasurer_agents/blob_store.py#L52-L115) and [ledger.py#L282-L296](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/hotel-payroll-treasurer-agents/src/hotel_payroll_treasurer_agents/ledger.py#L282-L296)
[^50]: Repo: [demos/hotel-payroll-treasurer-agents/src/hotel_payroll_treasurer_agents/runtime.py#L831-L840](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/hotel-payroll-treasurer-agents/src/hotel_payroll_treasurer_agents/runtime.py#L831-L840) and [#L942-L956](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/hotel-payroll-treasurer-agents/src/hotel_payroll_treasurer_agents/runtime.py#L942-L956)
[^51]: Repo: [demos/hotel-payroll-treasurer-agents/src/hotel_payroll_treasurer_agents/runtime.py#L698-L749](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/hotel-payroll-treasurer-agents/src/hotel_payroll_treasurer_agents/runtime.py#L698-L749)
[^52]: Repo: [demos/hotel-payroll-treasurer-agents/src/hotel_payroll_treasurer_agents/runtime.py#L1134-L1150](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/hotel-payroll-treasurer-agents/src/hotel_payroll_treasurer_agents/runtime.py#L1134-L1150) and [#L1652-L1679](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/hotel-payroll-treasurer-agents/src/hotel_payroll_treasurer_agents/runtime.py#L1652-L1679)
[^54]: Repo: [demos/hotel-payroll-treasurer-agents/scripts/publish_agents.py#L37-L85](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/hotel-payroll-treasurer-agents/scripts/publish_agents.py#L37-L85)
[^55]: Repo: [demos/hotel-payroll-treasurer-agents/src/hotel_payroll_treasurer_agents/ledger.py#L394-L432](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/hotel-payroll-treasurer-agents/src/hotel_payroll_treasurer_agents/ledger.py#L394-L432)
[^58]: Repo: [demos/hotel-payroll-treasurer-agents/src/hotel_payroll_treasurer_agents/host.py#L88-L101](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/hotel-payroll-treasurer-agents/src/hotel_payroll_treasurer_agents/host.py#L88-L101) and [scripts/deploy_agents.py#L111-L135](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/hotel-payroll-treasurer-agents/scripts/deploy_agents.py#L111-L135)
[^60]: Repo: [docs/architecture.md#L33-L57](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/docs/architecture.md#L33-L57)
[^61]: Repo: [demos/hotel-payroll-treasurer-agents/src/hotel_payroll_treasurer_agents/host.py#L27-L31](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/hotel-payroll-treasurer-agents/src/hotel_payroll_treasurer_agents/host.py#L27-L31) and [#L93-L104](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/hotel-payroll-treasurer-agents/src/hotel_payroll_treasurer_agents/host.py#L93-L104)
[^70]: Learn: [What is Foundry IQ?](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/what-is-foundry-iq)
[^71]: Learn: [Create a knowledge base in Foundry IQ (Azure AI Search)](https://learn.microsoft.com/en-us/azure/search/agentic-retrieval-how-to-create-knowledge-base) (prerequisites and "Supported models")
[^72]: Learn: [What is Fabric IQ?](https://learn.microsoft.com/en-us/fabric/iq/overview)
[^73]: Learn: [Fabric data agent concepts](https://learn.microsoft.com/en-us/fabric/data-science/concept-data-agent)
[^74]: Learn: [What are hosted agents?](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents) (architecture, protocols, pricing, region availability)
[^76]: Learn: [Work IQ overview](https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/work-iq/)
[^77]: Learn: [Understand MCP server options in Agent 365](https://learn.microsoft.com/en-us/microsoft-agent-365/tooling-servers-overview)
[^78]: Learn: [Agent 365 identity](https://learn.microsoft.com/en-us/microsoft-agent-365/developer/identity)
[^79]: Learn: [Overview of Microsoft Agent 365](https://learn.microsoft.com/en-us/microsoft-agent-365/overview)
[^80]: Learn: [Publish agents to Microsoft Copilot and Microsoft Teams in the Foundry portal](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/publish-copilot)
[^91]: Session: [BRK301](https://ignite.microsoft.com/en-US/sessions/BRK301) at [04:34], "we can use all four IQs here as MCP servers"
[^92]: Session: [BRK301](https://ignite.microsoft.com/en-US/sessions/BRK301) at [08:14], "choose completion model, which for us, we use GPT 5.4 mini"
[^93]: Session: [BRK301](https://ignite.microsoft.com/en-US/sessions/BRK301) at [19:47], "I delegate it to a separate standalone data agent"
[^94]: Session: [BRK301](https://ignite.microsoft.com/en-US/sessions/BRK301) at [20:52], "This is a microservice in agent form."
[^95]: Session: [BRK301](https://ignite.microsoft.com/en-US/sessions/BRK301) at [28:28], "An agent with an identity in this world has its whole own M365 subscription."
[^97]: Session: [BRK301](https://ignite.microsoft.com/en-US/sessions/BRK301) at [31:49], "You would do it for the principle of least privilege."
[^98]: Session: [BRK301](https://ignite.microsoft.com/en-US/sessions/BRK301) at [38:14], "we just gave Hotel Payroll the knowledge that it needed to contact the treasurer agent"
[^100]: Session: [BRK301](https://ignite.microsoft.com/en-US/sessions/BRK301) at [38:14], "They are using Teams and e-mail."
[^102]: Session: [BRK305](https://ignite.microsoft.com/en-US/sessions/BRK305) at [12:22], "complete understanding of the business from teams communications, the business data, the institution knowledge, and the public knowledge"
[^105]: Session: [BRK302](https://ignite.microsoft.com/en-US/sessions/BRK302) at [33:34], "You can set a budget on a monthly basis for an agent."
[^110]: News: [Introducing the new Microsoft IQ: Putting your organization's intelligence to work in every agent](https://azure.microsoft.com/en-us/blog/introducing-the-new-microsoft-iq-putting-your-organizations-intelligence-to-work-in-every-agent/)
[^120]: News: [Introducing Microsoft IQ, the platform for enterprise AI (Book of News)](https://news.microsoft.com/events/ignite/2026/book-of-news/#microsoft-iq-introducing-microsoft-iq-the-platform-for-enterprise-ai)
[^130]: Repo: [demos/customer-service-agent/src/hotel-servicing-agent/pyproject.toml#L5-L25](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/customer-service-agent/src/hotel-servicing-agent/pyproject.toml#L5-L25)
[^131]: Learn: [Install the Azure Developer CLI Foundry extensions](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/install-cli-foundry-extensions)
[^132]: Repo: [demos/customer-service-agent/infra/foundry-iq.bicep#L127-L172](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/customer-service-agent/infra/foundry-iq.bicep#L127-L172)
[^133]: Repo: [docs/deploy.md#L91-L93](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/docs/deploy.md#L91-L93)
[^134]: Repo: [demos/customer-service-agent/README.md#L8-L21](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/customer-service-agent/README.md#L8-L21)
[^135]: Learn: [Pause and resume your Fabric capacity](https://learn.microsoft.com/en-us/fabric/enterprise/pause-resume)
[^136]: Repo: [docs/deploy.md#L164-L173](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/docs/deploy.md#L164-L173) and [docs/setup.md#L10-L18](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/docs/setup.md#L10-L18)
[^137]: Repo: [.github/workflows/validate.yml#L12-L23](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/.github/workflows/validate.yml#L12-L23)
[^138]: Repo: [demos/customer-service-agent/README.md#L58-L64](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/customer-service-agent/README.md#L58-L64)
[^139]: Repo: [demos/customer-service-agent/scripts/setup_foundry_iq.py#L459-L577](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/customer-service-agent/scripts/setup_foundry_iq.py#L459-L577)
[^140]: Repo: [demos/customer-service-agent/scripts/fabric/README.md#L16-L68](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/customer-service-agent/scripts/fabric/README.md#L16-L68)
[^141]: Repo: [demos/hotel-payroll-treasurer-agents/README.md#L22-L47](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/hotel-payroll-treasurer-agents/README.md#L22-L47)
[^142]: Repo: [demos/hotel-payroll-treasurer-agents/tests/test_ledger.py#L325-L337](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/hotel-payroll-treasurer-agents/tests/test_ledger.py#L325-L337)
[^143]: Repo: [demos/hotel-payroll-treasurer-agents/infra/runtime.Dockerfile#L1-L17](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/hotel-payroll-treasurer-agents/infra/runtime.Dockerfile#L1-L17)
[^144]: Repo: [demos/hotel-payroll-treasurer-agents/scripts/provision_storage.py#L11-L84](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/hotel-payroll-treasurer-agents/scripts/provision_storage.py#L11-L84)
[^145]: Repo: [docs/deploy.md#L29-L41](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/docs/deploy.md#L29-L41)
[^146]: Repo: [docs/deploy.md#L42-L83](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/docs/deploy.md#L42-L83)
[^147]: Repo: [docs/deploy.md#L128-L156](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/docs/deploy.md#L128-L156)
[^148]: Repo: [docs/deploy.md#L102-L107](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/docs/deploy.md#L102-L107)
[^149]: Repo: [demos/customer-service-agent/scripts/verify_deployment.py#L42-L241](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/customer-service-agent/scripts/verify_deployment.py#L42-L241)
[^150]: Repo: [demos/customer-service-agent/src/hotel-servicing-agent/hotel_servicing_agent/tools/foundry_iq.py#L55-L132](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/customer-service-agent/src/hotel-servicing-agent/hotel_servicing_agent/tools/foundry_iq.py#L55-L132)
[^151]: Repo: [demos/hotel-payroll-treasurer-agents/config/environment.example.json#L1-L22](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/hotel-payroll-treasurer-agents/config/environment.example.json#L1-L22) and [README.md#L49-L54](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/hotel-payroll-treasurer-agents/README.md#L49-L54)
[^152]: Repo: [demos/hotel-payroll-treasurer-agents/src/hotel_payroll_treasurer_agents/ledger.py#L58-L66](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/hotel-payroll-treasurer-agents/src/hotel_payroll_treasurer_agents/ledger.py#L58-L66)
[^153]: Repo: [demos/customer-service-agent/fabric/capacity.bicep#L1-L44](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/customer-service-agent/fabric/capacity.bicep#L1-L44)
[^154]: Repo: [docs/deploy.md#L95-L126](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/docs/deploy.md#L95-L126)
[^155]: Repo: [demos/customer-service-agent/scripts/fabric/README.md#L120-L142](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/customer-service-agent/scripts/fabric/README.md#L120-L142)
[^156]: Repo: [demos/customer-service-agent/scripts/fabric/README.md#L82-L94](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/customer-service-agent/scripts/fabric/README.md#L82-L94)
[^157]: Repo: [demos/hotel-payroll-treasurer-agents/docs/setup.md#L23-L30](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/hotel-payroll-treasurer-agents/docs/setup.md#L23-L30)
[^158]: Repo: [demos/customer-service-agent/scripts/fabric/README.md#L106-L118](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/customer-service-agent/scripts/fabric/README.md#L106-L118)
[^159]: Repo: [demos/customer-service-agent/scripts/_placeholder.py#L1-L9](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/customer-service-agent/scripts/_placeholder.py#L1-L9) and [scripts/create_data_agent.py#L1-L4](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/customer-service-agent/scripts/create_data_agent.py#L1-L4)
[^160]: Repo: [demos/customer-service-agent/agent/README.md#L1-L19](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/customer-service-agent/agent/README.md#L1-L19)
[^161]: Repo: [demos/customer-service-agent/src/hotel-servicing-agent/hotel_servicing_agent/tools/work_iq.py#L102-L161](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/customer-service-agent/src/hotel-servicing-agent/hotel_servicing_agent/tools/work_iq.py#L102-L161)
[^162]: Repo: [demos/hotel-payroll-treasurer-agents/scripts/deploy_agents.py#L61-L110](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/hotel-payroll-treasurer-agents/scripts/deploy_agents.py#L61-L110)
[^163]: Repo: [demos/hotel-payroll-treasurer-agents/scripts/bind_instances.py#L150-L156](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/hotel-payroll-treasurer-agents/scripts/bind_instances.py#L150-L156)
[^164]: Repo: [demos/hotel-payroll-treasurer-agents/docs/setup.md#L31-L39](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/hotel-payroll-treasurer-agents/docs/setup.md#L31-L39)
[^165]: Repo: [demos/hotel-payroll-treasurer-agents/scripts/deploy_agents.py#L188-L200](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/hotel-payroll-treasurer-agents/scripts/deploy_agents.py#L188-L200)
[^166]: Repo: [demos/hotel-payroll-treasurer-agents/scripts/publish_agents.py#L68-L75](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/hotel-payroll-treasurer-agents/scripts/publish_agents.py#L68-L75)
[^167]: Repo: [demos/hotel-payroll-treasurer-agents/src/hotel_payroll_treasurer_agents/runtime.py#L403-L420](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/hotel-payroll-treasurer-agents/src/hotel_payroll_treasurer_agents/runtime.py#L403-L420)
[^168]: Repo: [demos/hotel-payroll-treasurer-agents/tests/test_ledger.py#L163-L176](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/hotel-payroll-treasurer-agents/tests/test_ledger.py#L163-L176)
[^169]: Repo: [demos/customer-service-agent/azure.yaml#L9-L20](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/customer-service-agent/azure.yaml#L9-L20)
[^170]: Learn: [Recover or purge deleted Microsoft Foundry resources](https://learn.microsoft.com/en-us/azure/ai-services/recover-purge-resources)
[^171]: Session: [BRK344](https://ignite.microsoft.com/en-US/sessions/BRK344) at [02:18], "they get sponsors and owners. These are basically the accountable representatives"
[^172]: Session: [BRK344](https://ignite.microsoft.com/en-US/sessions/BRK344) at [10:00], "manage inactive agent identities at scale so that those can be automatically disabled and deleted"
[^173]: Repo: [docs/deploy.md#L60-L67](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/docs/deploy.md#L60-L67)
[^174]: Repo: [demos/hotel-payroll-treasurer-agents/tests/test_blob_store.py#L72-L77](https://github.com/microsoft/ignite26-brk301/blob/6e196c5a51ea9081936b2681190f52e362d0dd89/demos/hotel-payroll-treasurer-agents/tests/test_blob_store.py#L72-L77)
