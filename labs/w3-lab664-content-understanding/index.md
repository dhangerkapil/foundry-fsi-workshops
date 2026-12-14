---
title: "LAB664: Build agentic document workflows with Content Understanding"
sidebar_label: "Guide"
sidebar_position: 1
---

:::info[At a glance]
**Week 3** in the learning path  
**Time:** Core path about 3 to 3.5 h (incl. 45-60 min provisioning, mostly waiting); full path with optional steps 9-10 about 4.5 to 5 h  
**Needs:** Azure subscription with Owner (or Contributor + User Access Administrator), GlobalStandard quota for six model deployments, browser for CU Studio; GitHub Copilot only for optional step 10  
**Repo:** [microsoft/ignite26-LAB664](https://github.com/microsoft/ignite26-LAB664) at commit `a08d3f3`

[One-page cheatsheet](./cheatsheet.md)
:::


You turn mixed insurance claim packets into typed, source-linked fields with Azure Content Understanding (CU): prebuilt and custom analyzers, a classifier that splits a 13-page packet and routes each document to an extractor, then fixed business rules that catch an extraction error you fix and re-verify[^1][^2][^6]. Optionally, a Python Agent Framework agent compares claim facts with policy PDFs indexed in Azure AI Search, and a coding agent improves an analyzer through the `azd ai cu` CLI[^6][^15][^16]. Swap "claim packet" for "loan file" or "KYC pack" and this is the document front end of most bank onboarding and credit workflows.

## At a glance

| | |
|---|---|
| **What you build** | Two custom CU analyzers (repair estimate, claimant statement), a classifier, a routing analyzer over seven categories, an improved v2 analyzer, and a local Insurance Workbench that validates results with fixed rules and an optional Search-grounded policy agent[^9][^10][^11][^12][^13][^14] |
| **Time** | In-room it was a 75-minute lab on a pre-provisioned VM. Self-paced: core path (steps 1-8) about 3 to 3.5 h including provisioning; optional steps 9-10 add about 1.5 h. |
| **Difficulty** | 200. Mostly CU Studio clicks plus PowerShell. The depth is in reading the code behind the workbench. |
| **Cost estimate** | Drivers only, no prices: (1) the Azure AI Search service (template default **basic**[^17]) bills for as long as it exists (general); (2) CU content extraction per 1,000 pages plus contextualization tokens, and your own model deployments' tokens for field extraction, segmentation and figure descriptions[^74][^71]; (3) six GlobalStandard model deployments billed per token used[^20][^82]; (4) storage and a short-lived ARM deployment script[^22]. Cached results cost nothing to view[^4]. Rates: see the [Content Understanding pricing page](https://azure.microsoft.com/pricing/details/content-understanding/) via the pricing explainer[^74]. |
| **Needs** | Own subscription and resource group, rights to create role assignments (the template assigns one)[^21][^66], model quota, Windows PowerShell, Python 3.10+, Azure CLI, Node 22.12+ (setup can fetch a portable Node 24)[^27][^28] |
| **Can run self-paced?** | **Yes, with adaptations.** The repo assumes a Skillable VM where resources and data-plane roles already exist[^7][^63]. In your sandbox you deploy the ARM template with `-DeployResources`, then grant five data-plane roles yourself before the policy index can be built[^32][^34]. Step 10 needs a GitHub Copilot client. |

**Core path for New Year week:** steps 1-8 (setup, prebuilt, two custom analyzers, classifier, router, workbench, business-rule fix). **Optional:** step 9 (Search-grounded policy agent), step 10 (Copilot + `azd ai cu`), and Go further. If you only have an hour, run setup and launch the workbench with no Azure at all: the bundled run and policy reviews load offline[^4].

## Why this matters

Banks run on packets: a mortgage or auto-loan file, a KYC or periodic-review pack, a trade-finance bundle. Each arrives as one PDF with IDs, statements, tax forms, pay stubs and letters in any order. The BRK245 team used exactly this framing: a car loan package as one consolidated PDF, and KYC and claims processing as the workflow-automation use cases[^86][^87].

What the lab teaches maps directly to regulated concerns:

- **Auditability.** Every extracted field can carry a confidence score and a source location (page plus polygon) so a reviewer or auditor can see where a value came from[^69][^59]; BRK245 frames confidence as the signal for whether to flag a field for review[^84]. The workbench logs CU request metadata and correlation IDs, never tokens or document payloads[^67].
- **Human approval where it matters.** The pattern is confidence-gated straight-through processing: auto-approve fields above a calibrated threshold and route the rest to review[^91]. The policy agent is explicitly instructed that it is a reviewer, not a coverage or payment decision maker, and its outcomes include `ReviewRequired`[^38][^36].
- **Model risk.** CU field extraction uses a generative model you bring and deploy[^95][^71]. The lab makes you separate **Extract** (printed values, must be groundable) from **Generate** (synthesis or arithmetic) and shows that arithmetic consistency does not prove correctness[^10][^14]. Built analyzers pin an API version you cannot change later[^9].
- **Deterministic controls around the model.** The subtotal and tax checks are plain code with a one-cent tolerance; an LLM may explain a failure but never changes the fixed check[^47][^49].
- **Data residency.** CU stores data at rest in the resource's region; the template's GlobalStandard deployments may process inference in any Azure region, so a bank would choose Data Zone or regional deployment types[^76][^82].
- **Cost control.** Charges split into content extraction, contextualization and your own model tokens; failed CU requests are not charged for extraction or contextualization[^74]. The lab avoids reanalysis by caching results and making reruns explicit and single-document[^14][^50].

## Concepts you need

**Content Understanding in Foundry Tools.** A Foundry Tool, deployed as part of a Microsoft Foundry (`AIServices`) resource, that turns documents, images, audio and video into Markdown or schema-shaped JSON with confidence and grounding[^69]. It is now presented as one platform with Document Intelligence: Document Intelligence gives deterministic extraction from structured documents, CU adds LLM-powered analyzers for complex and unstructured content[^78][^92]. Document Intelligence as a managed service is not being discontinued[^92]. Content Understanding Studio is the complementary web UI used for labeling and classifier building[^69].

**Analyzer.** The unit of configuration: content type, extraction options, field schema and models[^70]. Prebuilt analyzers (`prebuilt-invoice`, `prebuilt-idDocument.generic`, `prebuilt-tax.us.1099A`, `prebuilt-layout`) ship domain knowledge; custom analyzers inherit from a base such as `prebuilt-document` via `baseAnalyzerId`[^70][^54]. Analyzer IDs allow letters, digits, period and underscore only, up to 64 characters[^73], which is why the lab's Studio *project* is `custom-repair-extractor` but the built *analyzer* is `repair_extractor_analyzer`[^9].

**Layout versus fields.** Layout (content extraction) returns OCR text, tables, headings and figures as Markdown and JSON; field extraction returns named business values from a schema[^8][^69]. `AmountDue` picks one meaning instead of every number on the page[^8].

**Field methods: extract, generate, classify.** `extract` returns a value as printed and requires source and confidence for that field; `generate` produces a value from the content (summaries, derived totals); `classify` picks from a category list[^70][^69]. Names and descriptions act as mini-prompts: the lab's `vin` description says what to exclude and to leave the field unset if absent[^9][^56]. BRK245 makes the same point: most fields work zero-shot from a natural-language description[^90].

**Confidence and grounding.** `estimateFieldSourceAndConfidence` (analyzer level) or `estimateSourceAndConfidence` (field level, overrides the analyzer) returns a 0-1 confidence and a source region per value[^70][^69]. In the cached run you can see it: `vin` with `confidence: 0.915` and `source: "D(8, ...)"` (page 8 plus polygon)[^59]. A blank confidence in the workbench means the service omitted a score, not zero[^13].

**Classification and segmentation.** `contentCategories` plus `enableSegment: true` splits a file into logical documents and classifies each; setting `analyzerId` on a category routes that segment to an extractor, and omitting it classifies only[^72][^54]. Include an `other` category or every page is forced into a named one[^72]. Up to 200 categories and five levels of hierarchy for documents; the minimum unit is a page unless you opt into preview in-page segments (`allowInPageSegments`)[^72][^73]. The parent analyzer's model is used only for segmentation and classification; each routed analyzer uses its own[^70].

**Models and defaults.** Analyzers name *models* (for example `gpt-5.5`), not deployments. A resource-level `PATCH /contentunderstanding/defaults` maps model names and aliases (`prebuilt-analyzer-completion`, `-mini`, `-embedding`) to your deployments[^71]. The lab's ARM template does exactly this with a deployment script[^18][^22].

**API versions and workflows.** `2025-11-01` is GA; `2026-06-01-preview` adds agentic mode, in-page segmentation, signature detection and training improvements[^69]. The lab builds everything on the preview version[^9]. Analyzers resolve to a workflow family (`standard`, `advanced` when you add labeled data, `agentic` when requested) that sets the contextualization rate[^70][^74]. Agentic mode adds a reasoning loop with tools for hard documents[^89].

**Search-managed CU ingestion.** Azure AI Search's Content Understanding skill (`Microsoft.Skills.Util.ContentUnderstandingSkill`) extracts text, tables and location metadata, chunks semantically, and can inline AI figure descriptions when you set `modelName` plus `modelDeployment`[^77]. The lab uses it on policy PDFs with 1,200-token semantic chunks into an ordinary keyword index, with no vectors[^31][^33].

**Foundry IQ versus this lab.** Foundry IQ is Azure AI Search's knowledge-base, knowledge-source and agentic-retrieval layer[^80]. The lab's UI says "FoundryIQ" as an umbrella label, but the agent queries an ordinary Search index directly, not a knowledge base[^5][^64]. Keep that distinction straight when you talk to customers.

**Agent Framework policy reviewer.** A Python agent built with Microsoft Agent Framework (`Agent`, `OpenAIChatClient`, `@tool`) and structured Pydantic outputs[^39][^40][^83]. Initial reviews prefetch Search evidence and run three comparisons in parallel; follow-up chat gets three function tools[^37][^41].

**CU CLI.** `azd ai cu` is a preview Azure Developer CLI extension (`azure.ai.content-understanding`) for analyzing files and managing analyzers; it needs azd 1.37.0+, uses Entra ID only, and is designed so a coding agent can run analyze-check-refine loops[^75][^93][^99].

## Architecture

```mermaid
flowchart LR
  subgraph PC["Your Windows PC (repo working copy)"]
    Browser["Browser"]
    WB["Insurance Workbench<br/>Node/Express on 127.0.0.1:8791"]
    PY["Policy agent<br/>Python Agent Framework"]
    Data[("data/: packets, samples,<br/>cached CU run, policy demo")]
    CLI["azd ai cu + GitHub Copilot<br/>(optional step 10)"]
  end
  Studio["CU Studio<br/>contentunderstanding.ai.azure.com"]
  subgraph RG["Resource group from Lab664-arm-template.json"]
    CU["Foundry AIServices account<br/>Content Understanding + analyzers"]
    M["Model deployments (GlobalStandard)<br/>gpt-5.5, gpt-5.2, gpt-5.4-mini,<br/>gpt-6.1-sol, gpt-6-luna, text-embedding-3-large"]
    ST[("Storage: policy PDF container")]
    SR["Azure AI Search (basic)<br/>datasource, skillset, indexer, index"]
  end
  Browser --> Studio --> CU
  Browser --> WB
  WB --> Data
  WB -- "Rerun: analyzeBinary with Entra token" --> CU
  WB -- "spawn" --> PY
  PY -- "keyword search with state/policy filter" --> SR
  PY -- "/openai/v1 chat on gpt-5.2" --> M
  CU -- "defaults map models to deployments" --> M
  ST -- "indexer reads with managed identity" --> SR
  SR -- "CU skill: semantic chunks + figure descriptions (gpt-5.5)" --> CU
  CLI --> CU
```

Walk-through:

1. **Provisioning.** The template creates a Foundry `AIServices` account (S0, public network, local auth enabled) with a project, six GlobalStandard model deployments at capacity 500 each, a storage account and container, a basic Search service with a system-assigned identity, and one role assignment: Search identity gets Cognitive Services User on the Foundry account[^19][^20][^21]. A deployment script then calls `PATCH .../contentunderstanding/defaults` so CU knows which deployment serves each model and alias[^18][^22]. `deploy.ps1 -DeployResources` runs `what-if` without `-Apply` and `deployment group create` with it[^23].
2. **Authoring (steps 2-6).** Everything happens in CU Studio against that account; you build analyzers with API `2026-06-01-preview` and `gpt-5.5`[^9][^11]. The JSON you import (`statement-schema.json`, `router-config.json`) is the analyzer definition in miniature[^53][^54].
3. **Workbench (steps 7-8).** A local Express server, bound to `127.0.0.1` only, reads ten synthetic packets and a committed CU run from `data\`[^51][^29][^57]. Fixed rules in `policies.ts` check subtotal arithmetic and compare repair quotes[^47][^48]. **Rerun** posts one document to `:analyzeBinary` with an Azure CLI bearer token and polls `operation-location` every 1.5 s for up to 5 min[^50][^43][^44][^45].
4. **Policy ingestion (step 1, used in step 9).** `setup-policy-index.py` uploads policy PDFs to Blob and creates a datasource, a skillset with the CU skill (semantic chunks, `locationMetadata`, figure descriptions via the `gpt-5.5` deployment), an indexer and index projections; it activates the workbench configuration only after retrieval is verified[^31][^32][^33][^65].
5. **Policy agent (step 9).** The workbench spawns `infra/policy-framework-agent.py`, which prefetches scoped Search evidence, decides rental applicability once, then runs three checks in parallel on the `gpt-5.2` deployment and validates every citation against retrieved evidence[^52][^39][^41][^24].

## Before you start

**Tools.** Windows PowerShell, Python 3.10 or later with pip and venv (your 3.12 is fine), Azure CLI (setup installs it with winget if missing), Node 22.12+ with npm (otherwise setup downloads a checksum-verified portable Node 24 into `.tools\node`)[^27][^28]. Setup pins `agent-framework-core==1.21.0`, `agent-framework-openai==1.16.0`, `azure-ai-contentunderstanding==1.2.0b3` and Azure Search 11.6+[^30]. Optional step 10: Azure Developer CLI 1.37.0+[^16][^75]. Bash is not needed; everything is PowerShell.

**Work on your own clone.** Never touch `your reference clone`. Clone to a working folder and pin the commit. The repo is large (decks and videos), but only one `.pptx` uses Git LFS; the PDFs are normal Git files. Its `.gitattributes` pins CRLF/LF on files whose hashes the app verifies, so do not normalise line endings.

**Azure resources and models.** One resource group in a region the template allows: `australiaeast, canadacentral, eastus, eastus2, japaneast, southcentralus (default), southeastasia, swedencentral, uksouth, westeurope, westus, westus3`[^17]; all are CU regions[^76]. Quota for six GlobalStandard deployments at capacity 500: `gpt-5.4-mini`, `gpt-5.2`, `gpt-5.5`, `gpt-6.1-sol`, `gpt-6-luna`, `text-embedding-3-large`[^20]. Note a drift: Learn's CU supported-model table lists `gpt-5.5` version `2025-12-11` and `gpt-5.4-mini` `2025-12-11`, while the template pins `2026-04-24` and `2026-03-17`[^73][^20]. If the deployment fails on a model version, that is the likely reason (unverified). `gpt-6-luna` is deployed but no repo code calls it[^20].

**RBAC.** To run `-DeployResources` you need permission to create role assignments[^66][^62] (in practice Owner, or Contributor plus User Access Administrator; general). Index setup never assigns roles; it checks and reports these as `missingRoles`[^31][^34]:

| Principal | Scope | Role | Why |
|---|---|---|---|
| Search managed identity | Storage account | Storage Blob Data Reader | indexer reads policy PDFs[^32] |
| Search managed identity | Foundry account | Cognitive Services User | CU skill calls Foundry (the template assigns this)[^21] |
| You | Storage account | Storage Blob Data Contributor | upload policy PDFs[^32] |
| You | Search service | Search Service Contributor | create datasource, skillset, index, indexer[^32][^79] |
| You | Search service | Search Index Data Contributor (or Reader) | verify retrieval; the agent queries the index[^32][^79] |
| You | Foundry account | Cognitive Services User | CU Studio, `azd ai cu`, workbench rerun; Contributor alone gives no CU data-plane access[^75]. The agent's model calls also need invoke rights on this account; this role is the likely fit (unverified), see Troubleshooting[^62] |

**Subscription policy (general).** The template keeps local auth on for the Foundry and Search accounts and enables shared-key access on storage, and its deployment script reads an account key[^19][^22]. Sandboxes with policies that deny local auth or shared keys will block it; ask for an exemption on this resource group, or (beyond the repo) remove the script from your template copy and set CU defaults in Studio instead[^71].

**Keep cost down.** Do steps 2-8 in one or two sittings and delete the resource group the same day, because the Search service (basic by default[^17]) bills while it exists (general). Use the cached run in the workbench rather than "Run live" batches[^4]. Run Studio tests on single sample documents. If quota is tight, deploying fewer models means editing your copy of the template, which goes beyond the repo.

## Lab steps

### Part 0: Self-paced environment (replaces lab step 1)

The VM version runs `setup.ps1` then `deploy.ps1 -ResourceGroup 'ResourceGroup1' -Apply` against pre-provisioned resources[^7]. You provision first.

**Step 0.1 Clone and set up dependencies.**

```powershell
git clone https://github.com/microsoft/ignite26-LAB664.git C:\labs\ignite26-LAB664
Set-Location C:\labs\ignite26-LAB664
git checkout a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f
powershell -ExecutionPolicy Bypass -File .\infra\setup.ps1
```

You should see the Python environment created under `.tools\policy-venv`, `pip check` pass, `npm ci` complete and "Setup complete" with a reminder that the app has not been launched[^28].

:::note[Under the hood]
Setup installs Azure CLI only if `az.cmd` is missing, accepts any Node 22.12+ or fetches the latest Node 24 LTS zip and verifies its SHA-256, then creates the venv, installs the pinned requirements and test-imports `agent_framework`, `azure.search.documents` and `azure.ai.contentunderstanding` before running `npm ci`[^27][^28]. If `CU_ENDPOINT` is set, it also removes the `gpt-5.2` entry from the resource's CU defaults so Studio defaults custom analyzers to GPT-5.5[^26].
:::

**Step 0.2 Sign in and create the resource group.**

```powershell
az login
az account set --subscription "<your-sandbox-subscription-id>"
az group create --name rg-lab664 --location southcentralus   # general az command
```

**Step 0.3 Preview, then deploy.**

```powershell
powershell -ExecutionPolicy Bypass -File .\infra\deploy.ps1 -ResourceGroup rg-lab664 -DeployResources
powershell -ExecutionPolicy Bypass -File .\infra\deploy.ps1 -ResourceGroup rg-lab664 -DeployResources -Apply
```

The first prints the `what-if` result and "Preview only"[^23]. The second deploys ARM, then starts policy ingestion with timestamped progress on stderr and a JSON report on stdout[^66][^65]. On a fresh sandbox expect ingestion to stop with `missingRoles` because nothing has granted your data-plane roles yet[^34].

**Step 0.4 Grant the roles from the report.** Use the `principalId` and `scopeResourceId` values the report prints[^34], plus your own object ID:

```powershell
az ad signed-in-user show --query id -o tsv
az role assignment create --role "<role-name>" --assignee "<principal-id>" --scope "<resource-id>"
```

Repeat for each row in the RBAC table (both commands are from Learn's Search identity guide[^79]). Allow up to 10 minutes for propagation[^79].

**Step 0.5 Rerun ingestion against the deployed resources.**

```powershell
powershell -ExecutionPolicy Bypass -File .\infra\deploy.ps1 -ResourceGroup rg-lab664
powershell -ExecutionPolicy Bypass -File .\infra\deploy.ps1 -ResourceGroup rg-lab664 -Apply
```

Without `-Apply` this is a read-only preflight; check `missingRoles` is empty. With `-Apply` it waits for the indexer, verifies retrieval and ends with `Workbench configuration activated: .tools\policy-agent-framework.json`[^25][^63].

:::note[Under the hood]
The discovery path requires exactly one Search service, storage account and `AIServices` account in the group, picks the single ready `gpt-5.2` deployment for the policy agent and the single ready `gpt-5.5` deployment for the CU skill, and refuses to guess when there is ambiguity[^24][^65]. Generation-scoped names mean a changed corpus or model builds a new index instead of overwriting a working one[^65]. Require `"status": "verified"`, not only ARM success[^63].
:::

**Checkpoint:** `.tools\policy-agent-framework.json` exists, the report says `verified`, and the resource group shows Foundry, Search and Storage.

### Part 1: Understand the documents (lab steps 2-6)

**Step 2. Explore prebuilt analyzers in CU Studio.**

1. Open `https://contentunderstanding.ai.azure.com/discover`, sign in, choose **Layout**, then **Next** > **Save** to bind your subscription, resource group and Foundry resource[^8]. (Studio's **Settings** > **Add resource** does the same and can map default deployments[^71].)
2. Pick a built-in sample, then **Browse for files** > `data\samples\towing-invoice.pdf`. Review **Markdown**, **Tables** and **Result**[^8].
3. **Back**, open **Procurement** > **Invoice**, inspect **Fields** with confidence, hover `AmountDue.Amount` to see grounding, then upload the same towing invoice and compare with Layout[^8].
4. Optional: **Identity / Generic ID** with `demo-id.pdf` (a fictional membership card, not a government ID) and **US tax / 1099A** with `form-1099a.pdf` (under **More analyzers**)[^8].

What you should see: Layout returns every word and table; Invoice returns named fields with confidence and a highlight on the page[^8].

:::note[Under the hood]
Prebuilt analyzers reference model aliases such as `prebuilt-analyzer-completion`; the ARM script maps that alias to your `gpt-5.2` deployment and `-mini` to `gpt-5.4-mini`[^71][^18]. Content extraction alone (Layout) uses no LLM tokens[^74].
:::

**Checkpoint:** you can explain layout versus schema-based extraction[^8].

**Step 3. Build the custom repair-estimate analyzer.**

1. **Build** > **Create**, project `custom-repair-extractor`, API `2026-06-01 (Preview)`, workflow **Standard Extraction**, and in **Advanced settings** confirm **gpt-5.5**[^9].
2. Upload `data\samples\repair-estimate.pdf`, choose the **Invoice** template, **Save**[^9].
3. Add `vehicle`, `vin`, `odometer` either by **Import** of `repair-schema.json` (Schema tab toolbar, between **Suggest** and **Export**) or manually with the descriptions from the lab[^9][^56].
4. **Save**, **Run analysis**, check `vehicle = "2019 Toyota Corolla LE"`, `vin = "5YFEPMAE3KA513905"`, `odometer = 94360`; the proposal total is $1,310.13[^9].
5. **Build analyzer** as `repair_extractor_analyzer`, then confirm it in **Analyzer list** with API version `2026-06-01-preview`; you cannot change it later[^9].

:::note[Under the hood]
The imported schema keeps the Invoice template fields (many are object fields whose `Amount` is extracted and `CurrencyCode` generated) and appends three `extract` fields whose descriptions say what *not* to use: no VIN decoding, no plate numbers, no annual mileage[^56]. That is the "mini-prompt" idea in practice[^9].
:::

**Step 4. Build the statement analyzer with generated fields.**

1. New **Standard Extraction** project `custom-statement-extractor`, same API and model[^10].
2. Upload `packet-01-statement.pdf`, keep **Document Analysis**, turn off **AI-Powered field suggestions**, **Save**[^10].
3. Import `statement-schema.json` or enter the seven fields manually: five `extract`, two `generate`, with **Source & Confidence** on[^10][^53].
4. **Run analysis** on the handwritten statement: `claimant_name = "Danielle Ortiz"`, `incident_date = 2026-02-12` (not the letter's sent date). Turn off **Hide missing fields** to confirm absent facts stay unset[^10].
5. Repeat with `email-statement.pdf`, then **Build analyzer** as `statement_extractor_analyzer`[^10].

:::note[Under the hood]
Every field in `statement-schema.json` sets `estimateSourceAndConfidence: true`, which Learn says is mandatory for `extract` fields and overrides the analyzer-level setting[^53][^70]. `reported_damage` and `summary` are `generate` and their descriptions forbid inferring fault, coverage, liability or payment[^53]. Generated fields may not have a direct source box[^10].
:::

**Checkpoint:** both custom analyzers are built and you have recorded their IDs[^10].

**Step 5. Split a packet with a classifier.**

1. New **Classification** project `packet_classifier`, API `2026-06-01 (Preview)`, **gpt-5.5**[^11].
2. Upload `classification-packet.pdf` first (the routing-rule editor needs a file), then **Routing rules** > ⋮ > **Import** `classifier-config.json`, or enter the four categories manually with no analyzer IDs[^11].
3. Turn on **Enable segment**, **Save**, **Run analysis**. In **Test**, open each `input1/segment...`: expect `id_document` p1, `tax_1099a` p2, `repair_estimate` p3[^11].
4. Upload `packet-01.pdf` and compare against the authored groups (membership card p1, policy p2-4, claim p5-6, incident p7, repair estimate p8, statement p9, rental invoice p10-11, inspection p12, 1099-A p13). Continuation pages must stay together; adjacent `other` documents must stay separate[^11].
5. Repeat with `packet-03.pdf` (two separate estimates on p8 and p9), then **Build analyzer** as `packet_classifier` and **Stay in the project**[^11].

:::note[Under the hood]
`classifier-config.json` is a `prebuilt-document` analyzer with `enableSegment: true`, `segmentPerPage: false`, `allowInPageSegments: false`, four `contentCategories` and `models.completion: gpt-5.5`[^54]. The `other` description does the heavy lifting: it lists what belongs there and says "unrouted, not discarded"[^54]. Without an `other` category everything is forced into a named class[^72].
:::

**Checkpoint:** you can name categories and logical page ranges in a mixed packet[^11].

**Step 6. Route each segment to an extractor.**

1. In the same project, **Routing rules** > ⋮ > **Import** `router-config.json` (not the field-schema Import). Fix any red **Analyzer not found** labels if your IDs differ[^12].
2. Verify seven categories and six routes (`other` has none) with **Enable segment** on, **Save**[^12].
3. Run `classification-packet.pdf`, `packet-01.pdf` and `packet-03.pdf`. For each segment open **Fields**. On packet-03, the towing invoice amount should be the $237 charge on p11, not the $1,699.04 repair quote it mentions[^12].
4. **Build analyzer** as `router_analyzer` (do not overwrite the classifier), confirm **Ready**, and record ID and endpoint[^12].

:::note[Under the hood]
Routes point at `prebuilt-idDocument.generic`, `prebuilt-tax.us.1099A`, your two custom analyzers and `prebuilt-invoice` twice (towing and rental)[^54]. Each routed analyzer uses its own model configuration; the router's model only classifies and segments[^70]. Chaining costs the same as running those analyzers separately[^74]. The committed workbench run used a router like this, on API `2026-06-01-preview`[^59].
:::

**Checkpoint:** a ready router links every non-`other` category to extraction[^12].

### Part 2: Validate the data (lab steps 7-8)

**Step 7. Launch the Insurance Workbench and read the results.**

```powershell
powershell -ExecutionPolicy Bypass -File .\infra\launch-workbench.ps1
```

Open `http://127.0.0.1:8791/` (not `workbench.html`)[^13].

1. **Parse and extract** > **Classification** loads the cached run: ten customers, 118 pages, **Cached** badge[^13][^58].
2. Click a check or value to open the source PDF at that page; switch to **ID**, **1099-A**, **Repair Estimate**, **Statement**, **Towing Invoice**, **Rental Invoice**[^13].
3. Turn on **Confidence**. Blank means omitted, not zero. Expand line items with the table icon[^13].

:::note[Under the hood]
The launcher sets `WORKBENCH_CACHE_FOLDER` to `data\`, reads `cuEndpoint` from `.tools\policy-agent-framework.json`, defaults the CU API to `2026-06-01-preview` and writes request diagnostics to `.tools\logs\cu-requests.jsonl`[^29]. No analysis is submitted on launch[^29]. The underlying JSON is native CU output: open `data\results\3b87d91f-...\packet-01.cu.json` and search for `"vin"` to see `valueString`, `spans`, `confidence` and the `D(page, polygon)` source[^59].
:::

**Step 8. Find the business-rule failure.**

1. **Business rules validation** shows three fixed checks: total = subtotal + tax; line items sum to subtotal; multiple-estimates warning[^14].
2. Select the red **Error** for packet 8 under **Repair line items, SubTotal verification**: `USD 980.00 + 124.00 + 0.00 = 1104.00; Subtotal = 1600.00`[^14].

:::note[Under the hood]
`lineItemCheck` sums line-item `TotalAmount.Amount` in integer cents and passes only within one cent of `SubtotalAmount.Amount`; missing data is `not_checkable`, never a pass[^47]. If a row has no total, it falls back to `PartsAmount + LaborAmount`; a wrong returned total still fails[^46]. The multiple-estimates check returns `warn`, not `fail`, because different quotes are a review item, not an extraction error[^48]. The workbench can also ask an LLM for an advisory diagnosis of a failing check, constrained to `extraction_error` or `packet_error`; its instructions forbid weakening the check or changing values, and its error path reports "Fixed checks were not changed"[^49].
:::

**Checkpoint:** you can say why packet 8 fails: labor amounts were never extracted, so line totals are parts-only[^14].

### Part 3: Fix the issue (lab step 8, continued)

1. In CU Studio reopen `custom-repair-extractor` (not the router)[^14].
2. **Import** `repair-fixed-schema.json` from the main Schema toolbar, or edit **LineItems** manually: delete the object `TotalAmount`, add `PartsAmount` (Number, Extract), `LaborAmount` (Number, Extract), `TotalAmount` (Number, Generate). Leave the document-level `TotalAmount` alone[^14][^55].
3. **Save**, upload `packet-08-estimate.pdf`, **Run analysis**. A useful result: rows 1203.20, 186.00, 210.80; subtotal 1600.00[^14].
4. **Build analyzer** as `custom_repair_analyzer_v2`, wait for **Ready**[^14].
5. In the workbench, paste it into **Updated repair estimate analyzer name** and **Rerun**. This is one billable CU call with no confirmation dialog[^14]. Expect `USD 1203.20 + 186.00 + 210.80 = 1600.00 (Subtotal)` and **Pass**[^14].

:::note[Under the hood]
The rerun endpoint refuses to run while another analysis or chat is busy, finds the original document by `sourceId`, and calls `analyzeBinary` on just that PDF with your analyzer[^50][^45]. The preview lives only in the browser; refresh clears it and nothing is written to the cache[^14]. Treat a generated total as a calculation: verify the extracted parts and labor against the PDF[^14].
:::

**Checkpoint:** packet 8 shows the original failure and an updated **Pass** side by side.

### Optional A: Policy checks with Azure AI Search and Agent Framework (lab step 9)

1. Open **Check policies**: columns **Daily rate**, **Effective terms**, **Repair estimate**; **Policy documents** opens the indexed PDFs folder[^15].
2. Packet #1 **Daily rate**: compare 54 USD/day on the claim with the $75/day base cap; open the policy evidence and switch to the searchable tab to see CU's Markdown, tables and page references[^15]. The tab is called **Prebuilt Search** in the lab and **CU Search** in the README (doc drift)[^15][^4].
3. Packet #2 **Repair estimate**: the gross repair total versus the synthetic Washington routine-review threshold drawn from a diagram; compare the figure description with the original[^15].
4. **Ask agent**: `What is the routine repair-review threshold if this incident were in Arizona?`[^15]

:::note[Under the hood]
For saved reviews, nothing runs. For live work, the agent prefetches up to 200 scoped chunks with `search_text="*"` and a state, policy and VIN filter, and refuses to run on a truncated corpus[^39][^37]. The three checks are separate `Agent` calls with Pydantic response formats; outcomes are `Satisfied`, `ReviewRequired`, `NotApplicable` or `InProgress`, and citations must exactly match retrieved files and rule IDs[^36][^41][^24]. In chat, the agent gets `search_policy_rules` (with an explicit `hypothetical_state` that never changes saved claim facts), `get_claim_fields` and `get_claim_document_text`[^37][^35]. Typed CU fields are rendered for the model with the CU SDK's `to_llm_input`[^42]. Saved bundled reviews load without Azure, but chat needs live setup[^62].
:::

### Optional B: Improve an analyzer with GitHub Copilot and `azd ai cu` (lab step 10)

```powershell
azd ai cu
azd ai cu --help
azd auth login
```

The first command offers to install `azure.ai.content-understanding`[^16]. Learn's equivalent is `azd ext install azure.ai.content-understanding` then `azd ai cu config set CU_ENDPOINT "<endpoint>"` and `azd ai cu doctor`[^75]. Open a Copilot session in your repo folder, keep normal approvals (no allow-all), and give the lab's prompt asking for a copy of `repair_extractor_analyzer` with extracted `PartsAmount`/`LaborAmount` and a generated row `TotalAmount`, showing the change first and comparing before and after on `data\documents\packet-08\05-estimate.pdf`[^16]. The lab uses the GitHub Copilot app with **GPT 6.1 Sol**; Copilot CLI or VS Code agent mode should work from the same folder (unverified). Expect two approvals, a baseline copy, an improved analyzer named `copilot_repair_improved_<guid>`, line items reconciling, and the document total staying 1,691.08[^16].

:::note[Under the hood]
`.github/copilot-instructions.md` is the agent's playbook: only `azd ai cu` for CU (no REST, SDK or reading PDFs), show every exact command before running it, one CU command per tool call, never delete or overwrite analyzers, and explicit approval naming the number of billable analyses[^60]. Its verified command list is `version`, `doctor`, `analyzer show/copy/validate/create` and `analyze ... --on-existing error`, verified for extension `0.1.0-preview`[^61].
:::

**Checkpoint (optional parts):** you have asked one hypothetical follow-up and seen a Copilot-made baseline-versus-improved comparison.

## Go further

1. **Change the extraction model.** Build a copy of the repair analyzer with `gpt-5.4-mini` (already deployed) instead of `gpt-5.5` and compare fields and confidence on `packet-08-estimate.pdf`. Both are on Learn's supported list[^73][^20]. Watch token usage in the response's `usage` block[^71].
2. **Break the classifier on purpose.** Copy `packet_classifier`, delete `other`, run `packet-01.pdf` and see unrelated pages forced into named classes[^72]. Then turn off **Enable segment** and see the whole file classified as one document[^70].
3. **Add a confidence gate (beyond the repo, local only).** Write a short Python script over `data\results\...\packet-*.cu.json` that flags any field with `confidence` below a threshold you choose or with no `source`, and lists them per packet. That is the human-review queue BRK245 describes[^59][^91].
4. **Try agentic mode (preview, beyond the repo).** Create an analyzer with `"workflow": "agentic"` for the packet-08 estimate and compare with standard. It uses the advanced contextualization rate and supports one input file per request[^70][^74][^89].
5. **Rebuild it as a KYC pack (beyond the repo).** Make synthetic documents only: an ID card, a bank statement, a pay stub and a utility bill in one PDF; define four categories plus `other`, route ID to `prebuilt-idDocument.generic` and write a custom bank-statement schema with `extract` fields and a `classify` field for statement type[^72][^70]. Never use real customer data.
6. **Turn on live LLM triage.** The diagnosis calls deployment names `gpt-6.1-sol` then `gpt-5.5` unless `CU_POLICY_DEPLOYMENT` and `CU_POLICY_FALLBACK_DEPLOYMENT` are set; the template names them `gpt-6-1-sol-<suffix>` and `gpt-5-5-<suffix>`[^49][^18]. Set both before launching and observe a fresh diagnosis on a failing check.

## Troubleshooting

| Symptom | Likely cause | Fix | Source |
|---|---|---|---|
| ARM fails on `Microsoft.Authorization/roleAssignments/write` | Your identity cannot create role assignments | Use an identity with Owner or User Access Administrator, or provision without `-DeployResources` | [^62] |
| Ingestion stops with `missingRoles` | Data-plane roles not granted (none are assigned by setup) | Assign the roles in the report, wait for propagation, rerun with `-ResourceGroup` | [^34][^79] |
| Search returns 403 | Missing Search Index Data Reader/Contributor; propagation delay | Assign the data role; wait up to 10 minutes | [^62][^79] |
| CU or model returns 403/404 | Missing CU data-plane role or wrong deployment name | Cognitive Services User on the Foundry account; check deployment names | [^62][^75] |
| Model deployment fails with quota or version errors | Not enough GlobalStandard quota, or template version not offered in region | Request quota or pick another allowed region; versions differ from Learn's table (unverified) | general, [^20][^73] |
| ARM deployment script fails | Policy denies local auth or shared keys | Exempt the resource group or set CU defaults in Studio | general, [^22][^71] |
| Red **Analyzer not found** in router | Your built IDs differ from the imported JSON | Pick your actual analyzer IDs before saving | [^12] |
| Analyzer built on the wrong API version | API version is fixed at build | Rebuild with `2026-06-01-preview` | [^9] |
| Launcher says run setup first | `node_modules\tsx` or Node missing | Rerun `.\infra\setup.ps1` | [^29] |
| "Endpoint must be an HTTPS Azure CU resource root" | Studio or project URL passed | Use `https://<account>.services.ai.azure.com/` | [^29][^75] |
| Bundled reviews load but chat is unavailable | Expected for the read-only demo bundle | Complete live setup first | [^62] |
| Diagnosis fails with `DeploymentNotFound` | Code defaults to deployment names that the template doesn't use | Set `CU_POLICY_DEPLOYMENT` (and fallback) before launch | [^49][^18] |
| `azd ai cu` not found | azd older than 1.37.0 or extension missing | Upgrade azd, install the extension | [^75] |
| Indexer skill timeout on large PDFs | Search polls CU analysis for up to 8 minutes | Same region for Search and Foundry; split or simplify | general, [^77] |
| Docs disagree ("nine-step" guide has 10 steps; 30 vs 40 saved checks; 21 vs 42 policy PDFs) | Repo doc drift after the bundle was pruned | Trust `instructions/lab.md` for steps and the app for counts | [^3][^57][^64] |

## Clean up

The repo has no teardown script. From the repo root:

```powershell
# stop the workbench with Ctrl+C in its terminal
az group delete --name rg-lab664 --yes --no-wait        # general az command
az resource delete --ids /subscriptions/<sub-id>/providers/Microsoft.CognitiveServices/locations/<location>/resourceGroups/rg-lab664/deletedAccounts/<aifoundry-account-name>
azd ai cu config unset CU_ENDPOINT                       # only if you set it in step 10
Remove-Item -Recurse -Force .\.tools                     # local venv, Node, config, logs
```

Deleted Foundry accounts are soft-deleted: you cannot reuse the name for 48 hours unless you purge, and purge needs a role such as Cognitive Services Contributor or Contributor, with Contributor assigned at subscription scope[^81]. Analyzers (including Copilot's `copilot_repair_*` copies) live inside the account and go with it.

Portal check: the resource group is gone; **Foundry** > **Manage deleted resources** shows nothing left to purge[^81]; no stray Search service or storage account named with your suffix remains; your sandbox cost view shows Search billing stopped.

## Self-check

1. What is the difference between a Layout result and an Invoice field result for the same PDF?
<details><summary>Answer</summary>Layout returns the document's text, tables and structure as Markdown/JSON; a schema-based analyzer returns named values such as `AmountDue` with confidence and grounding.[^8][^69]</details>

2. Why does every `extract` field in `statement-schema.json` set `estimateSourceAndConfidence: true`?
<details><summary>Answer</summary>Learn says `extract` requires it for that field; the field-level setting overrides the analyzer-level `estimateFieldSourceAndConfidence`.[^70][^53]</details>

3. In the workbench a field shows no confidence. Is it zero?
<details><summary>Answer</summary>No. Blank means the service omitted a score.[^13]</details>

4. What happens if a classifier has no `other` category?
<details><summary>Answer</summary>Every file or segment is classified into one of the defined categories, so unrelated documents get forced into a named class.[^72]</details>

5. The router uses `gpt-5.5`. Which model extracts the statement fields?
<details><summary>Answer</summary>The routed analyzer's own model configuration; the parent's model is only for segmentation and classification.[^70]</details>

6. Why did packet 8 fail and why is the fix two `extract` fields plus one `generate` field?
<details><summary>Answer</summary>Row totals held parts only, so they summed to 1104.00 against a 1600.00 subtotal. Parts and labor are printed (extract); the row total is not printed and must be calculated (generate).[^14][^55]</details>

7. Can the LLM diagnosis turn a failing business rule into a pass?
<details><summary>Answer</summary>No. The fixed check is computed in code within one cent; the diagnosis is advisory and its instructions forbid changing values or weakening the check.[^47][^49]</details>

8. Is step 9 using a Foundry IQ knowledge base?
<details><summary>Answer</summary>No. It queries an ordinary Azure AI Search index directly; "FoundryIQ" is an umbrella label in the UI.[^5][^64]</details>

9. Where can inference data go with the template's GlobalStandard deployments, and what would you change for a bank?
<details><summary>Answer</summary>Global types may process in any Azure region; Data Zone keeps processing inside the US/EU/APAC zone; data at rest stays in the resource's geography.[^82][^76]</details>

10. Which roles does the Search managed identity need for the managed ingestion pipeline?
<details><summary>Answer</summary>Storage Blob Data Reader on the storage account and Cognitive Services User on the Foundry account.[^32][^21]</details>

## Explaining it to a customer

Talk track:

- "Your loan files and KYC packs arrive as one PDF. Content Understanding splits them into documents, classifies each, and routes it to the right extractor in one call."[^72][^88]
- "Every field comes back with a confidence score and the exact place on the page it came from, so you can auto-approve the confident ones and send the rest to a reviewer with the evidence highlighted."[^69][^91]
- "You define your own schema in plain language; prebuilt analyzers cover IDs, invoices and US tax forms out of the box."[^90][^8]
- "Deterministic checks sit around the model: arithmetic and cross-document rules are code, and an agent only explains or compares, citing your policy documents."[^47][^38]
- "It runs on your Foundry resource with your model deployments, so you choose the model, deployment type and region."[^71][^82]

Likely objections:

- **Risk: "We cannot have an AI make the credit or claims decision."** Nothing here decides. The policy agent's instructions say it is a reviewer, not a decision maker, and `Satisfied` does not authorize payment; outcomes include `ReviewRequired`[^38][^36]. Confidence thresholds route low-confidence fields to people[^91].
- **Architecture: "Where does our data go?"** CU keeps data at rest in the resource's region[^76]. Model inference follows the deployment type: Global may process anywhere, Data Zone stays in the US zone[^82]. The lab uses GlobalStandard for convenience; production would not[^20].
- **Security: "Keys and public endpoints?"** The lab template enables local auth and public network access[^19][^21]. The lab's own code authenticates with Entra tokens and never logs them[^43][^67]; the CLI supports Entra ID only[^75]. Production should disable local auth and add private networking; Foundry IQ's docs note that RBAC and managed identity control access, not network isolation[^80][^97].
- **Model risk: "How do you validate it and pin behavior?"** Analyzers pin an API version at build[^9]; preview features (`2026-06-01-preview`, the CLI) carry no SLA[^73][^75], with GA for several planned for Q1 2027[^98]. Extract versus Generate keeps printed facts separate from synthesis, and the lab shows reconciliation is not proof of accuracy[^14].
- **Cost: "Is this predictable?"** You pay CU for content extraction per page and contextualization, and Foundry for model tokens; failed requests are not charged for extraction or contextualization[^74]. BRK245's speakers said total cost is close to Document Intelligence for standard layouts, higher with agentic mode or premium models[^95].

## Sessions to pair with this lab

- [BRK245](https://ignite.microsoft.com/en-US/sessions/BRK245) Trusted agents need Document Intelligence & Content Understanding (the product session for this lab)
  - [03:23] parse, classify, extract as three stages with grounding and confidence[^85]
  - [13:32] to [14:43] loan-package demo: natural-language classes routed to prebuilt or custom analyzers[^88]
  - [20:27] to [22:31] agentic mode on a 48-line invoice, then auto-approve above threshold[^89][^91]
  - [33:57] to [36:26] DI and CU become one product, `azd ai cu` CLI, data zone processing, Q1 2027 GA plans[^92][^93][^94][^98]
- [BRK297](https://ignite.microsoft.com/en-US/sessions/BRK297) The shift from RAG to context: Grounding agents with Foundry IQ (pairs with optional step 9)
  - [06:49] why unstructured content needs content understanding before retrieval[^96]
  - [11:13] knowledge base bootstrap from files, to contrast with this lab's ordinary index
  - [40:39] enterprise questions: network isolation and ACL propagation[^97]

Screened out: BRK217 and BRK218 (SharePoint; "content understanding" used generically), BRK465 (media grading, not CU). [LAB664](https://ignite.microsoft.com/en-US/sessions/LAB664) and LAB664D have no transcript.

## References

[^1]: Repo: [README.md#L9-L12](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/README.md#L9-L12)
[^2]: Repo: [README.md#L148-L162](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/README.md#L148-L162)
[^3]: Repo: [README.md#L29-L33](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/README.md#L29-L33)
[^4]: Repo: [README.md#L54-L72](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/README.md#L54-L72)
[^5]: Repo: [README.md#L73-L74](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/README.md#L73-L74)
[^6]: Repo: [instructions/lab.md#L7-L15](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/instructions/lab.md#L7-L15)
[^7]: Repo: [instructions/lab.md#L19-L60](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/instructions/lab.md#L19-L60)
[^8]: Repo: [instructions/lab.md#L64-L122](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/instructions/lab.md#L64-L122)
[^9]: Repo: [instructions/lab.md#L126-L181](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/instructions/lab.md#L126-L181)
[^10]: Repo: [instructions/lab.md#L185-L248](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/instructions/lab.md#L185-L248)
[^11]: Repo: [instructions/lab.md#L252-L332](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/instructions/lab.md#L252-L332)
[^12]: Repo: [instructions/lab.md#L336-L401](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/instructions/lab.md#L336-L401)
[^13]: Repo: [instructions/lab.md#L405-L438](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/instructions/lab.md#L405-L438)
[^14]: Repo: [instructions/lab.md#L441-L517](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/instructions/lab.md#L441-L517)
[^15]: Repo: [instructions/lab.md#L521-L563](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/instructions/lab.md#L521-L563)
[^16]: Repo: [instructions/lab.md#L567-L665](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/instructions/lab.md#L567-L665)
[^17]: Repo: [infra/Lab664-arm-template.json#L5-L47](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/infra/Lab664-arm-template.json#L5-L47)
[^18]: Repo: [infra/Lab664-arm-template.json#L49-L74](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/infra/Lab664-arm-template.json#L49-L74)
[^19]: Repo: [infra/Lab664-arm-template.json#L76-L99](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/infra/Lab664-arm-template.json#L76-L99)
[^20]: Repo: [infra/Lab664-arm-template.json#L114-L244](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/infra/Lab664-arm-template.json#L114-L244)
[^21]: Repo: [infra/Lab664-arm-template.json#L319-L360](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/infra/Lab664-arm-template.json#L319-L360)
[^22]: Repo: [infra/Lab664-arm-template.json#L361-L393](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/infra/Lab664-arm-template.json#L361-L393)
[^23]: Repo: [infra/deploy.ps1#L73-L104](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/infra/deploy.ps1#L73-L104)
[^24]: Repo: [infra/deploy.ps1#L105-L153](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/infra/deploy.ps1#L105-L153)
[^25]: Repo: [infra/deploy.ps1#L214-L225](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/infra/deploy.ps1#L214-L225)
[^26]: Repo: [infra/setup.ps1#L20-L76](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/infra/setup.ps1#L20-L76)
[^27]: Repo: [infra/setup.ps1#L77-L135](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/infra/setup.ps1#L77-L135)
[^28]: Repo: [infra/setup.ps1#L137-L181](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/infra/setup.ps1#L137-L181)
[^29]: Repo: [infra/launch-workbench.ps1#L1-L71](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/infra/launch-workbench.ps1#L1-L71)
[^30]: Repo: [infra/requirements-policy-agent-framework.txt#L1-L6](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/infra/requirements-policy-agent-framework.txt#L1-L6)
[^31]: Repo: [infra/setup-policy-index.py#L1-L15](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/infra/setup-policy-index.py#L1-L15)
[^32]: Repo: [infra/setup-policy-index.py#L62-L93](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/infra/setup-policy-index.py#L62-L93)
[^33]: Repo: [infra/setup-policy-index.py#L452-L484](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/infra/setup-policy-index.py#L452-L484)
[^34]: Repo: [infra/setup-policy-index.py#L723-L785](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/infra/setup-policy-index.py#L723-L785)
[^35]: Repo: [infra/policy-framework-agent.py#L29-L56](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/infra/policy-framework-agent.py#L29-L56)
[^36]: Repo: [infra/policy-framework-agent.py#L58-L80](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/infra/policy-framework-agent.py#L58-L80)
[^37]: Repo: [infra/policy-framework-agent.py#L516-L585](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/infra/policy-framework-agent.py#L516-L585)
[^38]: Repo: [infra/policy-framework-agent.py#L587-L600](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/infra/policy-framework-agent.py#L587-L600)
[^39]: Repo: [infra/policy-framework-agent.py#L680-L708](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/infra/policy-framework-agent.py#L680-L708)
[^40]: Repo: [infra/policy-framework-agent.py#L750-L762](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/infra/policy-framework-agent.py#L750-L762)
[^41]: Repo: [infra/policy-framework-agent.py#L816-L850](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/infra/policy-framework-agent.py#L816-L850)
[^42]: Repo: [infra/policy_check_inputs.py#L114-L130](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/infra/policy_check_inputs.py#L114-L130)
[^43]: Repo: [src/workbench/src/cu.ts#L15-L27](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/src/workbench/src/cu.ts#L15-L27)
[^44]: Repo: [src/workbench/src/cu.ts#L125-L157](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/src/workbench/src/cu.ts#L125-L157)
[^45]: Repo: [src/workbench/src/cu.ts#L192-L203](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/src/workbench/src/cu.ts#L192-L203)
[^46]: Repo: [src/workbench/src/policies.ts#L182-L222](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/src/workbench/src/policies.ts#L182-L222)
[^47]: Repo: [src/workbench/src/policies.ts#L270-L320](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/src/workbench/src/policies.ts#L270-L320)
[^48]: Repo: [src/workbench/src/policies.ts#L433-L493](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/src/workbench/src/policies.ts#L433-L493)
[^49]: Repo: [src/workbench/src/triage.ts#L186-L246](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/src/workbench/src/triage.ts#L186-L246)
[^50]: Repo: [src/workbench/src/server.ts#L741-L786](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/src/workbench/src/server.ts#L741-L786)
[^51]: Repo: [src/workbench/src/server.ts#L963-L964](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/src/workbench/src/server.ts#L963-L964)
[^52]: Repo: [src/workbench/src/policy-service.ts#L157-L158](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/src/workbench/src/policy-service.ts#L157-L158)
[^53]: Repo: [data/samples/statement-schema.json#L1-L48](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/data/samples/statement-schema.json#L1-L48)
[^54]: Repo: [data/samples/router-config.json#L1-L42](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/data/samples/router-config.json#L1-L42) and [data/samples/classifier-config.json#L1-L27](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/data/samples/classifier-config.json#L1-L27)
[^55]: Repo: [data/samples/repair-fixed-schema.json#L157-L171](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/data/samples/repair-fixed-schema.json#L157-L171)
[^56]: Repo: [data/samples/repair-schema.json#L346-L360](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/data/samples/repair-schema.json#L346-L360)
[^57]: Repo: [data/README.md#L1-L23](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/data/README.md#L1-L23), [data/README.md#L29-L33](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/data/README.md#L29-L33) and [data/README.md#L71-L79](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/data/README.md#L71-L79)
[^58]: Repo: [data/packets.json#L1-L20](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/data/packets.json#L1-L20)
[^59]: Repo: [data/results/3b87d91f-c274-489f-a8d9-995e4a1e2f0c/packet-01.cu.json#L57280-L57291](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/data/results/3b87d91f-c274-489f-a8d9-995e4a1e2f0c/packet-01.cu.json#L57280-L57291) and [manifest.json#L1-L9](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/data/results/3b87d91f-c274-489f-a8d9-995e4a1e2f0c/manifest.json#L1-L9)
[^60]: Repo: [.github/copilot-instructions.md#L1-L21](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/.github/copilot-instructions.md#L1-L21)
[^61]: Repo: [.github/copilot-instructions.md#L42-L63](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/.github/copilot-instructions.md#L42-L63)
[^62]: Repo: [docs/policy-setup.md#L409-L426](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/docs/policy-setup.md#L409-L426)
[^63]: Repo: [docs/policy-setup.md#L237-L351](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/docs/policy-setup.md#L237-L351)
[^64]: Repo: [docs/policy-checks.md#L263-L301](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/docs/policy-checks.md#L263-L301)
[^65]: Repo: [infra/README.md#L162-L230](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/infra/README.md#L162-L230)
[^66]: Repo: [infra/README.md#L246-L272](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/infra/README.md#L246-L272)
[^67]: Repo: [infra/README.md#L305-L312](https://github.com/microsoft/ignite26-LAB664/blob/a08d3f377c1b7512d87a5a8709fd88c6d47a0f7f/infra/README.md#L305-L312)
[^69]: Learn: [What is Azure Content Understanding in Foundry Tools?](https://learn.microsoft.com/azure/ai-services/content-understanding/overview)
[^70]: Learn: [What is a Content Understanding analyzer?](https://learn.microsoft.com/azure/ai-services/content-understanding/concepts/analyzer-reference)
[^71]: Learn: [Model deployment options for Content Understanding analyzers](https://learn.microsoft.com/azure/ai-services/content-understanding/concepts/models-deployments)
[^72]: Learn: [Content Understanding classification/segmentation](https://learn.microsoft.com/azure/ai-services/content-understanding/concepts/classifier)
[^73]: Learn: [Azure Content Understanding in Foundry Tools service quotas and limits](https://learn.microsoft.com/azure/ai-services/content-understanding/service-limits)
[^74]: Learn: [Pricing for Azure Content Understanding in Foundry Tools](https://learn.microsoft.com/azure/ai-services/content-understanding/pricing-explainer)
[^75]: Learn: [Quickstart: Analyze a document with the Content Understanding CLI](https://learn.microsoft.com/azure/ai-services/content-understanding/quickstart/use-content-understanding-cli)
[^76]: Learn: [Azure Content Understanding in Foundry Tools region and language support](https://learn.microsoft.com/azure/ai-services/content-understanding/language-region-support)
[^77]: Learn: [Azure Content Understanding skill](https://learn.microsoft.com/azure/search/cognitive-search-skill-content-understanding)
[^78]: Learn: [What is Azure Document Intelligence in Foundry Tools?](https://learn.microsoft.com/azure/ai-services/document-intelligence/overview)
[^79]: Learn: [Connect your app to Foundry IQ (Azure AI Search) using identities](https://learn.microsoft.com/azure/search/search-security-rbac-client-code)
[^80]: Learn: [What is Foundry IQ?](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-foundry-iq)
[^81]: Learn: [Recover or purge deleted Microsoft Foundry resources](https://learn.microsoft.com/azure/ai-services/recover-purge-resources)
[^82]: Learn: [Deployment types for Microsoft Foundry Models](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/deployment-types)
[^83]: Learn: [Using function tools with an agent](https://learn.microsoft.com/agent-framework/agents/tools/function-tools)
[^84]: Session: [BRK245](https://ignite.microsoft.com/en-US/sessions/BRK245) at [02:12], "the system must provide a confidence code so that you can determine whether to flag that for further additional reviews"
[^85]: Session: [BRK245](https://ignite.microsoft.com/en-US/sessions/BRK245) at [03:23], "It's a knowledge extraction system which transforms unstructured content into a structured content with grounding as well as confidence code."
[^86]: Session: [BRK245](https://ignite.microsoft.com/en-US/sessions/BRK245) at [04:32], "A car loan package is a consolidated PDF which includes application like photo ID, proof of income and residency"
[^87]: Session: [BRK245](https://ignite.microsoft.com/en-US/sessions/BRK245) at [06:55], "The workflow automation use cases such as claims processing, KYC processing, need specific information which are extracted and generated from document."
[^88]: Session: [BRK245](https://ignite.microsoft.com/en-US/sessions/BRK245) at [13:32], "Azure Document Intelligence and Content Understanding offers classifiers that automatically split documents by section."
[^89]: Session: [BRK245](https://ignite.microsoft.com/en-US/sessions/BRK245) at [20:27], "Agentic mode adds a reasoning loop with tools, It navigates, inspects, calculates, and validates"
[^90]: Session: [BRK245](https://ignite.microsoft.com/en-US/sessions/BRK245) at [18:11], "Name each field and describe what it should contain in natural language. Most fields work with zero shot."
[^91]: Session: [BRK245](https://ignite.microsoft.com/en-US/sessions/BRK245) at [22:31], "you can auto-approve certain fields above threshold and send the rest for secondary review."
[^92]: Session: [BRK245](https://ignite.microsoft.com/en-US/sessions/BRK245) at [33:57], "we're excited to announce that Azure Document Intelligence and Content Understanding are becoming one product"; and at [41:02] on the Document Intelligence managed service, "No plan to discontinue."
[^93]: Session: [BRK245](https://ignite.microsoft.com/en-US/sessions/BRK245) at [35:20], "The content understanding CLI now in preview is part of the Azure Developer CLI AZD in the Foundry extension bundle."
[^94]: Session: [BRK245](https://ignite.microsoft.com/en-US/sessions/BRK245) at [36:26], "We added data zone and global processing for your work at scale"
[^95]: Session: [BRK245](https://ignite.microsoft.com/en-US/sessions/BRK245) at [38:38], "for the field extraction, we rely on LLM. So that's where we ask customers to bring their own LLM of their choice."; and at [39:47] on total cost being similar to Document Intelligence for standard layouts.
[^96]: Session: [BRK297](https://ignite.microsoft.com/en-US/sessions/BRK297) at [06:49], "A lot of unstructured content kind of processing for effectiveness involves content understanding, extracting layout information, extracting the text, interpreting images"
[^97]: Session: [BRK297](https://ignite.microsoft.com/en-US/sessions/BRK297) at [40:39], "do you have full network isolation so no one can interfere with your system? Do you propagate the access control information"
[^98]: Session: [BRK245](https://ignite.microsoft.com/en-US/sessions/BRK245) at [36:26], "In Q1 2027, we plan for a list of preview capabilities to become generally available"
[^99]: News: [[In preview] Public Preview: Azure Developer CLI extension for Azure Document Intelligence and Content Understanding in Foundry Tools](https://azure.microsoft.com/updates?id=581318)
