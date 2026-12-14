---
title: "LAB673: Foundry IQ: Hands-on with knowledge graphs and agentic retrieval"
sidebar_label: "Guide"
sidebar_position: 1
---

:::info[At a glance]
**Week 2** in the learning path  
**Time:** Core path about 2-2.5 h (setup + Parts 1-2); full lab about 3.5-4 h with optional Part 3 and extras  
**Needs:** Azure subscription with gpt-6-luna and text-embedding-3-large quota, serverless Search capacity in West Central US, and the November inline-ontology private preview on the Search service (Parts 2-3)  
**Repo:** [microsoft/ignite26-LAB673](https://github.com/microsoft/ignite26-LAB673) at commit `7c5b48f`

[One-page cheatsheet](./cheatsheet.md)
:::


You build Foundry IQ knowledge bases over a fictional chocolate maker's 55 generated PDFs[^32], follow the citations back to the source, and time standard agentic retrieval against the Search-hosted `microsoft-retriever-1`. Then you query an ontology-constrained entity graph with GQL and provenance, and use a topic graph to diversify retrieval for a cross-area complaint investigation.[^1][^33] Week 2 is Christmas week, so the guide separates a **core path** (setup, Part 1, Part 2; about 2 hours) from the **optional** Part 3 and the extension exercises.

## At a glance

| | |
| --- | --- |
| **What you build** | One Foundry IQ service (Azure AI Search, West Central US) restored from snapshots: six indexes plus two graph-enabled knowledge sources. A Foundry account with `gpt-6-luna` and `text-embedding-3-large`. Notebooks then create document, graph, topic and topic-aware knowledge sources and five knowledge bases.[^3][^6][^7] |
| **Time** | Core: about 2-2.5 h, including 15-30 min of provisioning (my estimate, unverified). Optional Part 3: about 45 min. Extension exercises: 1-2 h. |
| **Difficulty** | 200. It's mostly reading and running notebook cells. The new ideas (ontology, GQL, provenance, topic centroids) are the hard part. |
| **Cost estimate** | Drivers: a serverless Search service with the paid **Standard Knowledge Retrieval** plan (microsoft-retriever-1 has no free tier) and the standard semantic ranker[^10]. Pay-as-you-go `gpt-6-luna` tokens for planning and answer synthesis, plus embedding tokens for query vectorization[^4][^61]. Microsoft Retriever 1 bills input tokens only; output is free[^61]. Storage is a small LRS account[^11]. Restoring the indexes makes no model calls[^8]. I don't give numbers: check [Foundry IQ pricing](https://azure.microsoft.com/pricing/details/search) and [Azure OpenAI pricing](https://azure.microsoft.com/pricing/details/cognitive-services/openai-service/). |
| **Needs** | Azure subscription where you can deploy and assign RBAC. Model quota in `westus3` (or another Content Understanding region). Serverless Search capacity in West Central US. **Access to the November ontology private preview** on the Search service.[^2] Windows 11, PowerShell 7, Python, azd, Git, VS Code. |
| **Can run self-paced?** | **Partly.** Provisioning and Part 1 (knowledge bases, citations, microsoft-retriever-1) rely only on public-preview features. Parts 2 and 3 need the private-preview inline ontology and native GQL over the restored indexes. The template doesn't grant that access, and setup refuses to substitute text-only retrieval.[^2][^3] Without the preview, read Parts 2-3 and use the public-preview managed entity graph in *Go further* instead.[^66] |

## Why this matters

A bank's architecture review asks four questions of any retrieval-augmented agent. This lab shows where Foundry IQ answers each one, and where it doesn't yet.

- **Auditability.** Every retrieve call can return an **activity log** (the plan, each query sent to each source, token counts, timings) and a **references** array that links each citation to the search step that produced it.[^41][^65] The entity graph goes further: each returned row carries **provenance** (assertion IDs, source chunk IDs and an evidence count marked `exact` or `lowerBound`), and every stored assertion keeps verbatim evidence quotes.[^48][^28] For a model-risk team, that's the difference between "the model said so" and "here is the record and the sentence".
- **Model risk.** microsoft-retriever-1 only plans retrieval: it doesn't embed, rerank, pick sources or write answers.[^42] You can run fully extractive (no generated answer) and let a downstream, separately governed model or a human do the writing.[^63] Graph answers depend on how good the extracted relationships are. The lab warns that stored relationships can be incomplete, so check the source records.[^50]
- **Permissions and data residency.** Foundry IQ can sync ACLs, honour Purview sensitivity labels and run queries under the caller's Entra identity.[^60] The lab does none of this: it uses admin API keys. The managed entity-graph workflow doesn't yet support ACL or sensitivity-label ingestion.[^66] Region is also a real constraint. The lab pins Search to West Central US and Foundry to `westus3`[^10][^3], and Microsoft Retriever 1 runs only in a few regions.[^69]
- **Cost control.** Retrieval reasoning effort is the main cost lever. Speakers reported large token savings from microsoft-retriever-1 and from graph retrieval on multi-hop questions. Those are vendor-measured numbers to validate on your own corpus.[^76][^81]

## Concepts you need

**Foundry IQ.** Azure AI Search, renamed. It adds higher-level APIs for agents: knowledge bases, knowledge sources and agentic retrieval. Some features are GA and others preview, depending on the REST API version you call.[^60] Pablo Castro put it plainly: Foundry IQ is "the evolution of Azure AI Search".[^86] It is one of four IQ workloads, alongside Work IQ, Fabric IQ and Web IQ, that Microsoft groups as Microsoft IQ, the "enterprise context management" layer.[^91][^92] Web IQ went GA for Azure customers at Ignite.[^101]

**Knowledge source.** A top-level resource that defines content for retrieval. It is either *indexed* (backed by a search index; this lab uses the `searchIndex` kind to wrap existing indexes) or *remote* (fetched at query time, for example Web or remote SharePoint).[^62] It stores fields such as `searchIndexName`, `searchFields`, `sourceDataFields` and `semanticConfigurationName`. The new **File** knowledge source, which lets you upload files with no storage account or indexer, went GA after Ignite.[^62][^100]

**Knowledge base.** The orchestration resource. It lists its knowledge sources, the models it may use, a default **retrieval reasoning effort** and an **output mode** (`extractiveData` or `answerSynthesis`). Several agents can share one knowledge base.[^60][^39] BRK300 describes it as the thing that "runs the agentic retrieval engine behind the scenes".[^72] Agents reach it through its MCP endpoint, which exposes a `knowledge_base_retrieve` tool.[^68]

**Agentic retrieval.** A multi-query pipeline. An optional LLM plans subqueries and picks sources. The subqueries run in parallel, each result set is semantically reranked, and the results are merged into extractive data or a synthesized answer, with optional references and an activity log.[^61] Effort levels: `minimal` skips model planning and searches every source; `low` does one planning pass; `medium` adds one iterative retry. `auto` (preview) chooses per request.[^64] Note that `medium` isn't listed for West Central US, the lab's Search region.[^64]

**microsoft-retriever-1 (MR1).** A retrieval-planning model hosted inside Foundry IQ (public preview). It reads the question plus a limited set of ranked results, then either stops or proposes one follow-up query, and repeats.[^42][^63] A knowledge base that uses *only* MR1 supports Minimal effort and extractive output only. Your request needs exactly one semantic intent containing the whole question; with several intents, MR1 is skipped.[^63][^64] It needs the Standard Knowledge Retrieval plan and a supporting region (West US 3, West Central US, North Europe, Japan East).[^69] Separately, an **IQ Retriever Zero** preview was announced on 23 Nov 2026. It also iterates searches within a budget. My sources don't say how it relates to MR1 (unverified).[^99]

**Citations and references.** In a synthesized answer, citations look like `[ref_id:0]`. Each reference has an `id`, the `activitySource` that produced it, a reranker score and `sourceData`. Indexed references can also return a `citationUrl` that points to the backing index document, not the original file.[^41][^65]

**Ontology, entity graph and GQL.** An ontology is the graph's schema: entity types, object properties (relationships, each with a domain and a range) and datatype properties.[^45] An **entity graph** stores **assertions** (subject, predicate, object) with stable IDs, so facts from different PDFs meet at one node. Example: `Batch -madeFrom-> BeanLot <-contributedTo- Farm`.[^45] **GQL** (Graph Query Language) uses `MATCH`, `WHERE`, `RETURN` and `LIMIT` to traverse it.[^48] Learn documents the managed entity graph (public preview): a graph-enabled *blob* knowledge source extracts entities against a JSON-LD ontology, and you query it through a knowledge base or directly with GQL.[^66] The lab takes a different, **private-preview** route. It restores a pre-extracted edge-list index and attaches the OWL ontology inline (`graphOntology.kind: inline`) to an ordinary `searchIndex` knowledge source.[^27][^24] Learn wins for product facts; the repo wins for the lab steps.

**Topic graph.** Topic graphs (public preview) group related chunks ("communities") into a hierarchy so you can answer "what does this collection cover?". They also let vector search *diversify* results across topics.[^67] Each terminal topic stores a **centroid** vector, and titles and descriptions are generated from sample chunks. Topics show where to look; they aren't facts.[^51] BRK307 described topics as a "table of contents for your corpus" built with the Leiden clustering algorithm.[^82][^83]

## Architecture

```mermaid
flowchart LR
  subgraph PC["Your PC: VS Code + root .venv"]
    NB["Notebooks 01-03<br/>azure-search-documents 12.1.0a20261027002"]
    EX["Graph explorer<br/>localhost:8765"]
    ENV[".env: endpoints + admin keys"]
  end
  subgraph WCUS["West Central US"]
    subgraph SRCH["Foundry IQ service lab673-search-*<br/>serverless, semantic standard, Knowledge Retrieval standard"]
      KB["Knowledge bases<br/>standard, mr1, graph, topics, topic-aware"]
      KS["Knowledge sources<br/>3 document + graph + topics + topic-aware"]
      MR1["microsoft-retriever-1<br/>hosted planner"]
      DOC["cocoarynth-production / -sales / -policies"]
      CH["cocoarynth-chunks<br/>106 chunks, 3072-d vectors"]
      GR["cocoarynth-graph<br/>120 assertions, edgeList profile"]
      TP["cocoarynth-topics<br/>54 topic facts, 6 centroids"]
    end
  end
  subgraph LOC["AZURE_LOCATION, default westus3"]
    FDY["Foundry account + project lab673-foundry-*"]
    LLM["gpt-6-luna GlobalStandard 200"]
    EMB["text-embedding-3-large GlobalStandard 30"]
    STG["Storage lab673idx*: knowledge container, unused by the lab"]
  end
  NB -->|"1 retrieve(question)"| KB
  KB --> KS
  KB -->|"2a plan (low effort)"| LLM
  KB -->|"2b plan (minimal, single intent)"| MR1
  KS -->|"3 hybrid/vector + semantic rerank"| DOC
  KS -->|"3 graphSearch: NL to GQL"| GR
  KS --> TP
  GR -->|"provenance: chunk_id"| CH
  CH -.->|"topic graph profile"| TP
  DOC -->|"query vectorizer, Search managed identity"| EMB
  KB -->|"4 answer synthesis"| LLM
  EX --> GR
  EX --> CH
  EX --> TP
  ENV -.-> NB
  ENV -.-> EX
  LLM --- FDY
  EMB --- FDY
```

**Walk-through.** `main.bicep` creates the Search service in a hard-coded `westcentralus`. It uses the SKU from `searchSkuName` (default `serverless`), turns on semantic ranking, and sets `knowledgeRetrieval: 'standard'` because microsoft-retriever-1 has no free tier. Local auth stays enabled so the notebooks can use API keys.[^10] Foundry (an `AIServices` account plus a project) and Storage go to `location`. The two model deployments are Global Standard.[^12] Role assignments give you Search Service Contributor, Search Index Data Reader and Search Index Data Contributor on Search. They give Search's managed identity Cognitive Services OpenAI User, Foundry User and Cognitive Services User on the Foundry account, which it uses to call the embedding model. They give you Foundry User and Foundry Project Manager on the account and project.[^11][^13][^70][^71] The deprecated `Microsoft-Decision-1` isn't deployed and isn't needed for MR1.[^6]

After provisioning, the azd hook builds `.venv`, writes `.env` from the Bicep outputs[^14] and keys pulled from ARM, then runs `create-knowledge.py`. That script calls `restore-graph-indexes.py --ensure`.[^16][^17][^18][^21] The restorer splits the chunk snapshot by its `domain` field into the three Part 1 indexes. Production is origins plus quality (64 chunks), sales is logistics-retail (32) and policies is 10.[^24][^7] It converts each OWL file into constrained JSON-LD (at most 512 terms and 128 KB) and creates the two inline-ontology knowledge sources through raw REST on `2026-11-01-preview`.[^23][^24][^26]

**The three restored snapshot indexes:**

| Index | What it holds | How the lab uses it |
| --- | --- | --- |
| `cocoarynth-chunks` | All 106 chunks from the 55 PDFs, with frozen 3,072-dimension `text-embedding-3-large` vectors, citation fields and a `domain` field. The vectorizer points at your embedding deployment.[^27][^30] | Source for the three Part 1 document indexes. Provenance index for the business graph (`graphProfile.provenanceIndexName`). Target of topic-centroid vector searches and of Part 3's topic-aware knowledge source.[^29][^53] |
| `cocoarynth-graph` | 120 PDF-supported assertions (91 distinct facts) under `cocoarynth.owl` (13 classes, 19 properties). An `edgeList` graph profile maps each triple field. Confidence fields are left unset rather than invented.[^27][^28][^29] | Direct GQL and the graph knowledge base in Part 2. |
| `cocoarynth-topics` | 54 TopicGraph 2.3.0 edge-list facts: 8 topics (4 roots at level 0, 4 children at level 1), proportions, and 6 terminal centroids.[^27][^28] Coverage is 97 of 106 chunks.[^31] | Hierarchy GQL, the topics knowledge base, and the topic graph profile that enables diversified search in Part 3. |

## Before you start

**Tools.** The repo asks for azd, Git and Python.[^2] Use Python 3.11 or newer: the live-indexing tools require it, and Learn's graph examples need 3.10+.[^7][^66] Your 3.12 is fine. On Windows the azd hook runs `infra/hooks/postprovision.ps1` under `pwsh`, and that script calls `python` from PATH to create `.venv`, so make sure `python` resolves to 3.12.[^16][^17] No WSL or dev container is needed. Use Windows paths such as `.venv\Scripts\python.exe` and `src\explorer\app.py`.[^59]

**Python packages.** `infra/requirements.txt` replaces the package index with `packagefeedproxy.microsoft.io`. It pins an **alpha** `azure-search-documents` wheel (`12.1.0a20261027002`) from the Azure SDK dev feed, and the restorer refuses to run with any other version.[^20][^26] I couldn't verify whether that index is reachable off corpnet.

**Azure resources and quota.**
- Model quota in `AZURE_LOCATION`: `gpt-6-luna` version `2026-09-22`, Global Standard, capacity 200; `text-embedding-3-large` version `1`, capacity 30. Override with `LLM_MODEL_NAME`, `LLM_MODEL_VERSION`, `LLM_MODEL_CAPACITY` and `EMBEDDING_MODEL_CAPACITY`.[^4][^15]
- Serverless Search capacity in West Central US. The template never falls back to another region.[^6] West Central US supports agentic retrieval, MR1 and serverless.[^69]
- **The November ontology private preview** (inline-ontology knowledge sources and native GQL) on the Search service. Ask your Foundry IQ product contacts for access before the holiday; the template can't grant it.[^2][^3] BRK307 mentions a knowledge-graph private preview that ran with customers for a couple of months before Ignite.[^97]

**RBAC.** You need rights to deploy, create role assignments and list keys.[^2] The template assigns roles to `principalType: 'User'`, so sign in to azd as a user, not as a service principal.[^11][^13]

**Keep cost down.** Do the core path in one sitting and run `azd down` the same day. Leave `AZURE_SEARCH_SKU` at `serverless`; Learn lists serverless as pay-per-request.[^69] Rerun only the cells you need: the timing cell in notebook 01 makes eight extra retrievals.[^44] The restore itself makes no indexer or model calls.[^8]

**Offline pre-check (optional, no Azure).** After cloning you can validate the snapshot bundle with plain Python. It needs no SDK and no sign-in.[^8][^26]

```powershell
python .\infra\restore-graph-indexes.py --validate-only
```

## Lab steps

### Part 0: Provision your environment (core, about 30 min)

1. **Clone at the pinned commit.**
   ```powershell
   git clone https://github.com/microsoft/ignite26-LAB673.git
   cd ignite26-LAB673
   git checkout 7c5b48f53c5a653a17655c9ad148086f4386eb73
   ```
   The checkout pins you to the commit this guide was written against.

2. **Sign in, initialize and set the regions** (commands from the repo).[^3]
   ```powershell
   azd auth login
   azd init
   azd env set AZURE_LOCATION westus3
   azd env set AZURE_SEARCH_SKU serverless
   ```
   During `azd init`, choose a **new environment name** and use the existing project files. Don't pick a template.[^3]

3. **Provision.**
   ```powershell
   azd provision
   ```
   **What you should see:** azd asks for a subscription. Because `main.bicep` is resource-group scoped, it also asks for a resource group (general azd behaviour). Then it deploys and runs the post-provision hook: pip installs into `.venv`, the message "Created local .env with deployment outputs and API keys.", lines starting "Verified native graph query: …" and "Verified inline-ontology knowledge source: …", and finally "Lab resources and local environment are ready."[^17][^18][^25][^26]

   > [!note] Under the hood
   > `azure.yaml` wires the `postprovision` hook to `pwsh infra/hooks/postprovision.ps1`[^16]. That script runs `setup-venv.py` (creates `.venv` and installs `src/notebooks/requirements.txt`)[^19], then `setup-env.py`. `setup-env.py` uses your azd token to call ARM `listAdminKeys` on Search and `listKeys` on Foundry, then writes `.env`[^18]. Restoration creates and loads each index, then runs three known-answer GQL traversals with provenance checks. Examples: batch EC26-0811 → bean lot EC26-L07; complaint CASE-2609-14 → farms El Cedro and Las Brisas.[^22][^25] Only then does it POST the two knowledge sources. Existing resources are verified and reused, never overwritten.[^26][^8]

4. **Check `.env` and the portal.** Open `.env` and confirm `AZURE_SEARCH_SERVICE_ENDPOINT`, `AZURE_SEARCH_ADMIN_KEY`, `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_KEY`, `AZURE_OPENAI_CHATGPT_DEPLOYMENT` and `AZURE_OPENAI_CHATGPT_MODEL_NAME`.[^58] In the Azure portal, open the resource group and then the Search service whose name starts with `lab673-search-`.[^35] Never commit or share `.env`.[^3]

:::warning[If you don't have the private preview]
The hook fails. From my reading of the code (not tested on a live service), the six indexes and `.env` are created *before* the GQL verification and knowledge-source creation that fail[^17][^26]. So Part 1 should still work. Parts 2 and 3 will stop at their preview checks; notebook 02, for example, raises "The graph knowledge source needs the November inline-ontology private preview."[^46]
:::

**Checkpoint:** six indexes with non-zero document counts, two graph-enabled knowledge sources, `.env` present, and the `.venv` kernel available in VS Code.

### Part 1: Knowledge bases and microsoft-retriever-1 (core, about 35 min)

1. **Look at an index in the portal.** In the Search service, open **Search management > Indexes**. Open `cocoarynth-policies` in Search explorer, search for `organic seal`, and read `@search.answers`, `value`, `@search.rerankerScore` and `@search.captions`. On the **Fields** tab, find `chunk` and `text_vector`.[^35]
   **What you should see:** the top chunk comes from the label and marketing claims policy.[^35]

2. **Open `src\notebooks\01-knowledge-base-and-mr1.ipynb`** and select the `.venv` kernel. Run Step 1, which loads `.env` and sets `API_VERSION = "2026-11-01-preview"`.[^38] Then run Step 2, which counts chunks per index; expect 64, 32 and 10.[^7]

3. **Step 3: create the knowledge sources and the standard knowledge base.**
   **What you should see:** "Knowledge source 'cocoarynth-production-knowledge-source' created or updated." for each of the three groups, then the same for `cocoarynth-standard-knowledge-base`.[^39]

   > [!note] Under the hood
   > Each `SearchIndexKnowledgeSource` searches the `chunk` field through `semantic-configuration` and returns `chunk_id`, `title`, `chunk`, `blob_path` and page numbers as `sourceData`. Those are your citation fields. The knowledge base lists **two models**, `KnowledgeBaseMicrosoftRetriever1Model()` and an Azure OpenAI model with the API key. It uses Low effort, `ANSWER_SYNTHESIS`, and answer instructions that require citing reference IDs and flagging missing evidence.[^39] Learn: at `low`, the LLM plans queries and selects sources.[^64]

4. **Step 4: ask the organic-seal question**, then review the activity table and the references table.
   **What you should see:** a cited answer, then activity rows. Expect `modelQueryPlanning`, one `searchIndex` per query with the rewritten query text, `modelAnswerSynthesis` and `agenticReasoning`. The references table lists `id`, `activitySource`, reranker score (0-4), title and chunk.[^40][^41] Open `data\cocoarynth\documents\cocoarynth-policies\label-claims-policy.pdf`, section 4, and check the "pending renewal" part of the answer.[^41]

   > [!note] Under the hood
   > The request sets `include_activity=True`, and on each source sets `include_references=True` and `include_reference_source_data=True`. Without these you get an answer you can't audit.[^40] Search steps currently report `elapsedMs` as 0, so the notebook works out durations from `startedAt`/`completedAt`.[^41] Learn: `id` is the citation handle, not the document key; `docKey` holds the key.[^65]

5. **Step 5: create the MR1-only knowledge base** (`cocoarynth-mr1-knowledge-base`). It has only `KnowledgeBaseMicrosoftRetriever1Model()`, Minimal effort and `EXTRACTIVE_DATA`.[^42]

6. **Step 6: run the same question through MR1.** The request uses `intents=[KnowledgeRetrievalSemanticIntent(search=QUESTION)]`, lists all three sources and caps output at 8 documents.[^43]
   **What you should see:** a `searchIndex` step for **every** source, because MR1 doesn't choose sources, and possibly a follow-up query that MR1 proposed.[^42][^43]

   > [!note] Under the hood
   > MR1 sees only the top results that Search shows it, never the whole corpus. Its "finish" decision doesn't mean the evidence is complete.[^42] Learn confirms the single-intent rule, and that with multiple intents the request falls back to ordinary Minimal retrieval and returns `206` with a warning.[^63]

7. **Step 7: compare response times.** One warm-up request per knowledge base, then three timed trials each, reporting the median.[^44]
   **What you should see:** MR1 is usually faster. Treat it as a demonstration, not a benchmark, and compare the chunks returned as well as the times.[^44] BRK300 showed MR1 at Minimal effort answering a multi-hop question in under a second.[^75]

8. **Back in the portal:** open **Agentic retrieval > Knowledge sources**, then **Knowledge bases > cocoarynth-standard-knowledge-base**, and try a question in the playground. The playground can't query the MR1 knowledge base yet.[^35] Learn lists MR1 as unsupported in the Azure and Foundry portals.[^63] **Leave everything in place**, because Part 2 reuses it.[^39]

**Checkpoint:** you can explain why the MR1 knowledge base searches all three sources and returns chunks, not an answer. You can also trace one `[ref_id:n]` back to a PDF page.

### Part 2: Entity graph (core, about 45 min; needs the private preview)

1. **Start the graph explorer** in a new VS Code terminal with `.venv` activated.[^36]
   ```powershell
   python src\explorer\app.py
   ```
   It opens <http://localhost:8765>. Keep it running.[^36]

   > [!note] Under the hood
   > The explorer is a small `ThreadingHTTPServer`. It reads `.env`, uses the admin key with API `2026-11-01-preview`, and reads `cocoarynth.owl` from disk for the ontology tab. `EXPLORER_PORT` overrides the port.[^56] It exists because the portal doesn't show graphs yet.[^34]

2. **Graph ontology tab:** select **BeanLot**, then **Batch → madeFrom** and **Farm → contributedTo**.[^36]
3. **Graph entities tab:** start at batch **EC26-0811**, find `madeFrom` → **EC26-L07**, expand the bean lot, and find its two farms. Select a `contributedTo` arrow to see the assertion, the exact evidence excerpts and the source chunk, then open the PDF.[^36]
4. **Read `data\graph-data\cocoarynth.owl`:** `owl:Class` elements are entity types, `owl:ObjectProperty` elements are relationships (with `rdfs:domain` and `rdfs:range`), `owl:DatatypeProperty` elements are plain-value properties, and `rdfs:seeAlso` links each declaration to the chunk it was based on.[^36]
5. **Open `src\notebooks\02-entities-and-graphs.ipynb`** and run Steps 1-2.
   **What you should see:** document counts for `cocoarynth-graph` and `cocoarynth-chunks`, and "Inline ontology: cocoarynth".[^46]

   > [!note] Under the hood
   > Step 2 reads the knowledge source definition and checks `searchIndexParameters.graphOntology.kind == "inline"`. That check is the private-preview gate.[^46] The restorer built that inline value from the OWL file and accepts only flat named declarations; anything else, such as restrictions, is rejected.[^23]

6. **Steps 3-4: document versus assertion.** Run a filtered text search for `"EC26-0811"` over quality chunks. Then do a filtered lookup of the `madeFrom` assertion (`subject_id eq 'urn:cocoarynth:Batch:EC26-0811'`), check each `evidence_quote` against its source chunk, and print the graph profile's field mapping.[^47]
   **What you should see:** `Batch EC26-0811 --madeFrom--> EC26-L07` plus a `chunk_id`, exact excerpts, and roles such as `subjectField -> subject` and `sourceChunkIdField -> chunk_id`.[^47][^29]

7. **Steps 5-6: GQL.** Run the one-hop query, then the multi-hop:
   ```
   MATCH (b:`Batch`)-[:`madeFrom`]->(l:`BeanLot`)<-[:`contributedTo`]-(f:`Farm`)
   WHERE b.id = 'urn:cocoarynth:Batch:EC26-0811'
   RETURN DISTINCT b.id AS batch_id, b.name AS batch, l.id AS lot_id, l.name AS lot, f.id AS farm_id, f.name AS farm
   LIMIT 10
   ```
   **What you should see:** two farm rows and a statistics JSON.[^48] The restorer's known-answer test expects farms El Cedro and Las Brisas for complaint CASE-2609-14, which the graph links to this batch.[^22]

8. **Step 7: provenance.** For each row, read `provenance.evidence_count` (`exact` or `lowerBound`), then fetch each `edge_id` from the graph index and its `chunk_id` from the chunk index.[^48] Learn: `lowerBound` means evidence collection was capped, so more support may exist.[^66]

9. **Steps 8-9: the graph knowledge base versus the standard knowledge base.** Create `cocoarynth-graph-knowledge-base` with retrieval instructions that steer toward `graph_search` and the Batch→BeanLot←Farm path. Set `graphParameters: {"includeQuery": true}` and `always_query_source=True`, then compare with the Part 1 knowledge base on the same question.[^49][^50]
   **What you should see:** a `graphSearch` activity showing the natural-language request, the **generated GQL** and farm rows. If you don't see one, the planner chose text search: rerun the cell. At the end, three timings: handwritten GQL, graph knowledge base and standard knowledge base.[^49][^50]

   > [!note] Under the hood
   > The SDK has no keyword for `graphParameters` yet, so the notebook sets it as a raw dict key.[^49] The flow is: plan, then natural language to GQL, then answer synthesis. BRK297 demoed the same sequence.[^89] Learn calls the knowledge-base model "separate from the model used to extract the graph".[^66]

**Checkpoint:** you can explain why the graph gives an *inspectable* path (typed entities, stable IDs, explicit joins, per-link provenance) without guaranteeing a better or faster answer.[^50]

### Part 3: Topic graph (optional, about 45 min; Steps 4 and 9 need the private preview)

1. **Explorer, Topics tab:** compare "Assigned during the build" with "Not assigned" (97 of 106 chunks). Browse the 4 broad topics and 4 subtopics, then the centroid-nearest chunks.[^37]
2. **Read `data\graph-data\cocoarynth-sitemap.owl`:** classes `TopicGraph`, `Topic` and `Vector`; relationships `HasRootTopic`, `HasSubTopic` and `HasCentroidVector`.[^37]
3. **Open `src\notebooks\03-topics.ipynb`** and run Steps 1-4: coverage from `manifest.json`, then two GQL queries that print the topic tree with example PDFs per terminal topic.[^52]
4. **Steps 5-7:** start from the chunk that mentions bean lot `MG26-L02` and reuse its stored embedding, so no embedding call is made. Find its nearest chunks, then its three nearest topic centroids.[^53]
   **What you should see:** the top centroid scores are very close. A chunk can sit between topics.[^53]
5. **Step 8: non-diversified versus diversified search.** The cell **updates `cocoarynth-chunks`**: it adds a topic graph profile pointing at `cocoarynth-topics` (with `default_kind="none"`) and assigns it to `text_vector`. It then runs the same vector query with `NoneVectorQueryTopicGraph()` and with `DiverseVectorQueryTopicGraph(diversity_factor=0.5)`.[^53]
   **What you should see:** the diversified list covers more topics. Its scores aren't in descending order because results are picked round-robin across topics.[^53] Learn: `diversityFactor` ranges 0-1 and defaults to 0.2; `balanced` uses a fixed 0.2.[^67]
6. **Step 9: topics knowledge base.** Ask "What kinds of records do our documents cover…?" against `cocoarynth-topics-knowledge-source`. The answer comes from topic titles and descriptions only.[^54]
7. **Step 10: topic-aware knowledge source.** Create `cocoarynth-topic-aware-knowledge-source` over `cocoarynth-chunks` with `topic_graph=DiverseVectorQueryTopicGraph()` and `search_fields` that include `text_vector`. Ask the Larkspur / batch GH26-0706 complaint question.[^55]
   **What you should see:** a cited answer whose references span quality samples, delivery records and the customer credit.[^55]

   > [!note] Under the hood
   > Learn: during preview, a knowledge base won't infer that a query needs diversity, so you set `topicGraph.kind` explicitly. The content index's vector field must be linked to a topic index prepared by the Foundry IQ skills plugin.[^67] The lab's topic index is an adaptation of a captured hierarchy rather than a new native build, and exact per-chunk membership isn't stored.[^31]

**Checkpoint:** match each need to a starting point: a direct question → standard knowledge base; fast chunks → MR1; relationships → entity graph; coverage → topic graph; evidence across areas → topic-aware source.[^37][^55]

## Go further

1. **Medium and Auto effort (partly beyond the repo).** Change the standard knowledge base to `KnowledgeRetrievalMediumReasoningEffort()` and rerun Part 1 Step 4. Learn doesn't list West Central US for Medium, so expect a rejection and note the error.[^64] Then set Auto on a knowledge base with MR1 plus `gpt-6-luna`, use one semantic intent, and look for two `modelQueryPlanning` records (MR1, then escalation).[^63]
2. **Break MR1 on purpose.** In `mr1_request()`, split the question into two intents. Expect MR1 planning to be skipped and a `206` with an `agenticReasoning` warning.[^63][^43]
3. **Write your own GQL.** Using the restorer's test cases as a model, trace complaint `CASE-2607-18` → shipment → depot stop → storage site.[^22] Then check provenance with `max_evidence_per_row` set to 1 and watch for `lowerBound`.[^48][^66]
4. **Connect a Foundry agent to a knowledge base (beyond the repo).** Create a `RemoteTool` project connection that targets `{search}/knowledgebases/cocoarynth-standard-knowledge-base/mcp?api-version=2026-11-01-preview`. Add an `MCPTool` with `allowed_tools=["knowledge_base_retrieve"]` and follow Learn's RBAC steps. The project's managed identity needs Search Index Data Reader.[^68] BRK300 and BRK297 both demo this pattern.[^77][^87]
5. **Managed entity graph without the private preview (beyond the repo).** Follow Learn's public-preview walkthrough: build a graph-enabled blob knowledge source with a small JSON-LD ontology, then query it through a new knowledge base. Learn recommends `gpt-5.6-luna` at Low effort, and the graph feature itself has no extra charge during preview.[^66] The newly announced Enterprise Knowledge Graph preview describes the same flow: ontology-guided extraction during indexing.[^98]
6. **Diversity sweep.** Rerun Part 3 Step 8 with `diversity_factor` set to 0, 0.2 and 1.0, and count the distinct topics each time.[^53][^67]

## Troubleshooting

| Symptom | Likely cause | Fix | Source |
| --- | --- | --- | --- |
| Hook fails at GQL verification or knowledge-source creation | No November inline-ontology private preview on the Search service | Request access; run Part 1 meanwhile; rerun `azd provision`, since `--ensure` reuses what exists | [^3][^26] |
| Notebook 02/03 raises "needs the November inline-ontology private preview" | Same as above | Same as above | [^46] |
| "Use azure-search-documents==12.1.0a20261027002…" | Wrong SDK in the environment | Rerun `python .\infra\setup-venv.py` and use the root `.venv` kernel | [^26][^7] |
| "Destination already exists; use --ensure…" | Rerunning the restorer by hand without a flag | Add `--ensure` (verify and reuse) or `--verify-only` | [^26][^8] |
| Provisioning fails on Search | No serverless capacity in West Central US; the template won't change region | Try later or another subscription; or `azd env set AZURE_SEARCH_SKU standard` | [^6] |
| Model deployment fails (quota or version) | No `gpt-6-luna` 2026-09-22 Global Standard quota in `AZURE_LOCATION` | Lower `LLM_MODEL_CAPACITY` or pick a supported model/region; then expect throttling | [^4] |
| Retrieve returns `502 All retrieval tasks failed` | Query model returned 429 | Raise TPM capacity or slow down (general) | [^66] |
| Role assignment errors during provision | Signed in as a service principal; template uses `principalType: 'User'` | `azd auth login` as a user (general) | [^11] |
| `graphSearch` step missing in Part 2/3 | Planner chose text search | Rerun the cell; the retrieval instructions encourage but don't force graph search | [^49][^54] |
| Notebook cells hang | Kernel or VS Code state | Restart the kernel, then Reload Window, then restart VS Code | [^38] |
| Portal playground errors on the MR1 knowledge base | Not supported in portals yet | Use the SDK | [^35][^63] |
| Name conflict when you redeploy | Foundry account soft-deleted | Purge it, or set `foundryDeploymentSuffix` / a new env name | [^5][^12] |

## Clean up

From the repo root:

```powershell
azd down
```

Confirm resource-group deletion when prompted. Foundry accounts can stay soft-deleted and keep their names or quota.[^5] If you need the names or quota back straight away, the repo's scoped purge script deletes and purges only `<prefix>-foundry-*` accounts in a named resource group. It uses the Az PowerShell modules, so run it **before** `azd down` while the group still exists:[^9][^57]

```powershell
.\infra\lifecycle_teardown_cogservices.ps1 -ResourceGroupName <your-rg> -ResourcePrefix lab673
```

(`azd down --purge` is a general azd option for soft-deleted resources; check `azd down --help`.) **Portal check:** the resource group is gone, and no `lab673-foundry-*` remains under Microsoft Foundry's deleted resources. Delete the local `.env`, which holds admin keys.[^3]

## Self-check

1. Why does the MR1 knowledge base search all three sources while the standard one may search only some?
<details><summary>Answer</summary>MR1 doesn't choose sources. At `low`, the external LLM plans queries and selects sources.[^42][^64]</details>

2. What two request settings do you need for an auditable answer with source text?
<details><summary>Answer</summary>`include_activity=True` on the request, plus `include_references` and `include_reference_source_data` on each knowledge source.[^40]</details>

3. Can an MR1-only knowledge base synthesize an answer?
<details><summary>Answer</summary>No. It supports Minimal effort and extractive output only; answer synthesis needs an external model.[^62][^64]</details>

4. What happens if you send MR1 two semantic intents?
<details><summary>Answer</summary>MR1 planning is skipped, ordinary Minimal retrieval runs per intent, and the response is `206` with a warning.[^63]</details>

5. In `Batch → BeanLot ← Farm`, why does the farm arrow point *at* the bean lot?
<details><summary>Answer</summary>The bean lot is the object of both triples (`madeFrom`, `contributedTo`), and a shared stable ID joins them at one node.[^45]</details>

6. What does an evidence count with relation `lowerBound` tell you?
<details><summary>Answer</summary>Evidence collection was capped, so more supporting evidence may exist.[^48][^66]</details>

7. Which index does the business graph use for provenance, and where is that configured?
<details><summary>Answer</summary>`cocoarynth-chunks`, through `graphProfile.provenanceIndexName` in the graph index definition.[^29]</details>

8. Why do diversified results show out-of-order scores?
<details><summary>Answer</summary>Results are picked from topics in rounds but keep their original similarity scores.[^53]</details>

9. What is the difference between the lab's graph knowledge source and Learn's managed entity graph?
<details><summary>Answer</summary>The lab attaches an inline OWL-derived ontology to a `searchIndex` source over a pre-built edge-list index (private preview). Learn's managed entity graph is a graph-enabled blob source that extracts entities at indexing time (public preview).[^24][^66]</details>

10. Which region constraint would stop you running Medium effort on this lab's Search service?
<details><summary>Answer</summary>West Central US isn't in Learn's list of regions that support Medium.[^64]</details>

## Explaining it to a customer

**Talk track**
- "Foundry IQ is Azure AI Search with an agent-facing layer. You define knowledge sources once, combine them in a knowledge base, and any agent can call it over MCP."[^60][^68][^87]
- "Each answer comes with an activity log and references, so your auditors can replay which queries ran against which sources and which chunk backs each citation."[^41][^65]
- "For speed and cost, a Microsoft-hosted retriever plans the searches and is billed on input tokens only. You decide whether a model writes the final answer."[^61][^63]
- "For relationship questions, such as which upstream suppliers affect this product, an ontology-driven graph gives explicit joins with evidence for every link, with no separate graph database to run."[^45][^78][^102]
- "Topic graphs tell you what a collection covers and keep one dominant theme from crowding out the evidence."[^51][^67]

**Likely objections from a bank**

- *"Will it respect our entitlements?"* For supported sources, Foundry IQ syncs ACLs and Purview labels and enforces them at query time under the user's Entra identity. Azure Storage permission support went GA after Ignite.[^60][^90] Caveat: the managed entity-graph workflow doesn't support ACL or label ingestion yet. Speakers named permission carry-over into the graph as an open hard problem.[^66][^80]
- *"Where does our data go?"* Search, the knowledge-base models and the embedding model can be in different regions; the lab itself splits West Central US and `westus3`.[^10][^12] MR1 runs only in a few regions.[^69] A private connection to Foundry IQ doesn't automatically secure its outbound calls to models or sources.[^60] Serverless doesn't support private indexer execution.[^62] Global Standard deployments may process data outside the resource's region (general Azure OpenAI behaviour; confirm the right deployment type with the account team).
- *"Is this production-ready?"* The GA contract is REST `2026-10-01` (minimal, low and medium effort, answer synthesis, citations).[^61] MR1, topic graphs and the managed entity graph are public preview.[^63][^66][^67] The lab's inline-ontology path is private preview.[^2] Speakers said Foundry IQ serverless would reach GA in December 2026.[^88]
- *"How do we govern hallucination?"* Use extractive mode, or answer instructions that require citations and say when evidence is missing. Graph provenance gives sentence-level evidence. Relationship extraction can be incomplete, so a human or a rule must verify critical joins.[^39][^28][^50]
- *"Who else runs it?"* In THR870, a telco described using Foundry IQ knowledge bases for semantic layers over call-transcript analytics in production, and said it was considering knowledge graphs next.[^93][^94]

## Sessions to pair with this lab

- [BRK300](https://ignite.microsoft.com/en-US/sessions/BRK300): Building agentic retrieval: From DIY to Foundry IQ (Pamela Fox, Matt Gotteiner)
  - [08:47] adding a query-planning step to a DIY pipeline; [13:06] reflection pushes retrieval to 12 seconds[^73]
  - [19:41] Microsoft Retriever One announced in public preview[^74]; [20:45] retrieval reasoning effort[^75]
  - [29:23] "about 70% less tokens" with Auto plus MR1[^76]; [31:28] connecting a knowledge base to an agent over MCP[^77]
- [BRK307](https://ignite.microsoft.com/en-US/sessions/BRK307): Foundry IQ: Knowledge graphs for better enterprise context (Matt Gotteiner, Lewis Liu)
  - [04:37] no separate graph database[^78]; [10:07] three ways to bring an ontology[^79]
  - [13:38] natural language to GQL demo; [17:09] up to 64.3% token savings on multi-hop[^81]
  - [22:06] topics as a table of contents[^82]; [31:12] "balanced" as the default diversity mode[^84]; [33:57] the Foundry IQ plugin playground[^85]
- [BRK297](https://ignite.microsoft.com/en-US/sessions/BRK297): The shift from RAG to context: Grounding agents with Foundry IQ (Pablo Castro)
  - [11:13] the knowledge base is an MCP server[^87]; [21:50] graph query then answer synthesis[^89]
  - [35:03] Microsoft Retriever One and Ranker 3 rollout[^96]; [43:03] SharePoint ACL propagation[^90]
- [BRK305](https://ignite.microsoft.com/en-US/sessions/BRK305): Microsoft IQ: Build trusted AI agents that know your business
  - [09:02] Microsoft IQ as enterprise context management[^91]; [13:27] the four IQs[^92]; [23:12] where Foundry IQ fits
- [THR870](https://ignite.microsoft.com/en-US/sessions/THR870): AT&T's enterprise-scale transcript intelligence with Foundry IQ
  - [06:52] architecture and knowledge base use[^93]; [14:32] next step, knowledge graph[^94]; [17:40] the path from AI Search to Foundry IQ[^95]

## References

[^1]: Repo: [README.md#L24-L41](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/README.md#L24-L41)
[^2]: Repo: [deploy_yourself.md#L5-L10](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/deploy_yourself.md#L5-L10)
[^3]: Repo: [deploy_yourself.md#L12-L32](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/deploy_yourself.md#L12-L32)
[^4]: Repo: [deploy_yourself.md#L34-L43](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/deploy_yourself.md#L34-L43)
[^5]: Repo: [deploy_yourself.md#L51-L57](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/deploy_yourself.md#L51-L57)
[^6]: Repo: [infra/README.md#L5-L24](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/infra/README.md#L5-L24)
[^7]: Repo: [infra/README.md#L26-L75](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/infra/README.md#L26-L75)
[^8]: Repo: [infra/README.md#L123-L168](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/infra/README.md#L123-L168)
[^9]: Repo: [infra/README.md#L170-L174](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/infra/README.md#L170-L174)
[^10]: Repo: [infra/main.bicep#L60-L89](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/infra/main.bicep#L60-L89)
[^11]: Repo: [infra/main.bicep#L91-L180](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/infra/main.bicep#L91-L180)
[^12]: Repo: [infra/main.bicep#L182-L251](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/infra/main.bicep#L182-L251) (see also `foundryDeploymentSuffix`, [L25-L26](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/infra/main.bicep#L25-L26))
[^13]: Repo: [infra/main.bicep#L253-L312](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/infra/main.bicep#L253-L312)
[^14]: Repo: [infra/main.bicep#L314-L327](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/infra/main.bicep#L314-L327)
[^15]: Repo: [infra/main.parameters.json#L1-L14](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/infra/main.parameters.json#L1-L14)
[^16]: Repo: [azure.yaml#L1-L13](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/azure.yaml#L1-L13)
[^17]: Repo: [infra/hooks/postprovision.ps1#L1-L18](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/infra/hooks/postprovision.ps1#L1-L18)
[^18]: Repo: [infra/setup-env.py#L29-L68](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/infra/setup-env.py#L29-L68)
[^19]: Repo: [infra/setup-venv.py#L1-L22](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/infra/setup-venv.py#L1-L22)
[^20]: Repo: [infra/requirements.txt#L1-L7](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/infra/requirements.txt#L1-L7)
[^21]: Repo: [infra/create-knowledge.py#L11-L23](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/infra/create-knowledge.py#L11-L23)
[^22]: Repo: [infra/restore-graph-indexes.py#L34-L68](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/infra/restore-graph-indexes.py#L34-L68)
[^23]: Repo: [infra/restore-graph-indexes.py#L142-L207](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/infra/restore-graph-indexes.py#L142-L207)
[^24]: Repo: [infra/restore-graph-indexes.py#L412-L458](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/infra/restore-graph-indexes.py#L412-L458)
[^25]: Repo: [infra/restore-graph-indexes.py#L529-L568](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/infra/restore-graph-indexes.py#L529-L568)
[^26]: Repo: [infra/restore-graph-indexes.py#L606-L735](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/infra/restore-graph-indexes.py#L606-L735)
[^27]: Repo: [data/graph-data/README.md#L1-L28](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/data/graph-data/README.md#L1-L28)
[^28]: Repo: [data/graph-data/README.md#L30-L69](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/data/graph-data/README.md#L30-L69)
[^29]: Repo: [data/graph-data/cocoarynth-graph-index.json#L205-L233](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/data/graph-data/cocoarynth-graph-index.json#L205-L233)
[^30]: Repo: [data/graph-data/cocoarynth-chunks-index.json#L43-L117](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/data/graph-data/cocoarynth-chunks-index.json#L43-L117)
[^31]: Repo: [data/graph-data/manifest.json#L75-L97](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/data/graph-data/manifest.json#L75-L97)
[^32]: Repo: [data/README.md#L1-L16](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/data/README.md#L1-L16) (the corpus is fully generated; no real company or record)
[^33]: Repo: [src/README.md#L1-L24](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/src/README.md#L1-L24)
[^34]: Repo: [src/README.md#L26-L60](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/src/README.md#L26-L60)
[^35]: Repo: [instructions/skillable.md#L93-L131](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/instructions/skillable.md#L93-L131)
[^36]: Repo: [instructions/skillable.md#L135-L191](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/instructions/skillable.md#L135-L191)
[^37]: Repo: [instructions/skillable.md#L195-L248](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/instructions/skillable.md#L195-L248)
[^38]: Repo: [src/notebooks/01-knowledge-base-and-mr1.ipynb#L29-L74](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/src/notebooks/01-knowledge-base-and-mr1.ipynb?plain=1#L29-L74)
[^39]: Repo: [src/notebooks/01-knowledge-base-and-mr1.ipynb#L113-L201](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/src/notebooks/01-knowledge-base-and-mr1.ipynb?plain=1#L113-L201) (and "leave them in place", [L516-L556](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/src/notebooks/01-knowledge-base-and-mr1.ipynb?plain=1#L516-L556))
[^40]: Repo: [src/notebooks/01-knowledge-base-and-mr1.ipynb#L202-L253](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/src/notebooks/01-knowledge-base-and-mr1.ipynb?plain=1#L202-L253)
[^41]: Repo: [src/notebooks/01-knowledge-base-and-mr1.ipynb#L254-L342](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/src/notebooks/01-knowledge-base-and-mr1.ipynb?plain=1#L254-L342)
[^42]: Repo: [src/notebooks/01-knowledge-base-and-mr1.ipynb#L343-L402](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/src/notebooks/01-knowledge-base-and-mr1.ipynb?plain=1#L343-L402)
[^43]: Repo: [src/notebooks/01-knowledge-base-and-mr1.ipynb#L403-L475](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/src/notebooks/01-knowledge-base-and-mr1.ipynb?plain=1#L403-L475)
[^44]: Repo: [src/notebooks/01-knowledge-base-and-mr1.ipynb#L476-L515](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/src/notebooks/01-knowledge-base-and-mr1.ipynb?plain=1#L476-L515)
[^45]: Repo: [src/notebooks/02-entities-and-graphs.ipynb#L4-L49](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/src/notebooks/02-entities-and-graphs.ipynb?plain=1#L4-L49)
[^46]: Repo: [src/notebooks/02-entities-and-graphs.ipynb#L96-L148](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/src/notebooks/02-entities-and-graphs.ipynb?plain=1#L96-L148)
[^47]: Repo: [src/notebooks/02-entities-and-graphs.ipynb#L149-L258](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/src/notebooks/02-entities-and-graphs.ipynb?plain=1#L149-L258)
[^48]: Repo: [src/notebooks/02-entities-and-graphs.ipynb#L259-L377](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/src/notebooks/02-entities-and-graphs.ipynb?plain=1#L259-L377)
[^49]: Repo: [src/notebooks/02-entities-and-graphs.ipynb#L378-L530](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/src/notebooks/02-entities-and-graphs.ipynb?plain=1#L378-L530)
[^50]: Repo: [src/notebooks/02-entities-and-graphs.ipynb#L531-L624](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/src/notebooks/02-entities-and-graphs.ipynb?plain=1#L531-L624)
[^51]: Repo: [src/notebooks/03-topics.ipynb#L4-L48](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/src/notebooks/03-topics.ipynb?plain=1#L4-L48)
[^52]: Repo: [src/notebooks/03-topics.ipynb#L138-L238](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/src/notebooks/03-topics.ipynb?plain=1#L138-L238)
[^53]: Repo: [src/notebooks/03-topics.ipynb#L239-L459](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/src/notebooks/03-topics.ipynb?plain=1#L239-L459)
[^54]: Repo: [src/notebooks/03-topics.ipynb#L460-L570](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/src/notebooks/03-topics.ipynb?plain=1#L460-L570)
[^55]: Repo: [src/notebooks/03-topics.ipynb#L571-L687](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/src/notebooks/03-topics.ipynb?plain=1#L571-L687)
[^56]: Repo: [src/explorer/app.py#L1-L45](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/src/explorer/app.py#L1-L45)
[^57]: Repo: [infra/lifecycle_teardown_cogservices.ps1#L1-L39](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/infra/lifecycle_teardown_cogservices.ps1#L1-L39)
[^58]: Repo: [.env.sample#L1-L16](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/.env.sample#L1-L16) (placeholder names only)
[^59]: Repo: [AGENTS.md#L11](https://github.com/microsoft/ignite26-LAB673/blob/7c5b48f53c5a653a17655c9ad148086f4386eb73/AGENTS.md#L11)
[^60]: Learn: [What is Foundry IQ?](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-foundry-iq)
[^61]: Learn: [Agentic retrieval in Foundry IQ (Azure AI Search)](https://learn.microsoft.com/azure/search/agentic-retrieval-overview)
[^62]: Learn: [What is a knowledge source?](https://learn.microsoft.com/azure/search/agentic-knowledge-source-overview)
[^63]: Learn: [Use Microsoft Retriever 1 in Foundry IQ (Azure AI Search)](https://learn.microsoft.com/azure/search/agentic-retrieval-how-to-use-microsoft-retriever)
[^64]: Learn: [Set the retrieval reasoning effort](https://learn.microsoft.com/azure/search/agentic-retrieval-how-to-set-retrieval-reasoning-effort)
[^65]: Learn: [Query a knowledge base using the retrieve action or MCP endpoint](https://learn.microsoft.com/azure/search/agentic-retrieval-how-to-retrieve)
[^66]: Learn: [Create and query an entity graph](https://learn.microsoft.com/azure/search/agentic-knowledge-source-how-to-entity-graph)
[^67]: Learn: [Configure topic graph retrieval in Foundry IQ (Azure AI Search)](https://learn.microsoft.com/azure/search/agentic-knowledge-source-how-to-topic-graph)
[^68]: Learn: [Connect a Foundry IQ (Azure AI Search) knowledge base to Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/foundry-iq-connect)
[^69]: Learn: [Supported regions for Foundry IQ (Azure AI Search)](https://learn.microsoft.com/azure/search/search-region-support)
[^70]: Learn: [Connect to Foundry IQ (Azure AI Search) using roles](https://learn.microsoft.com/azure/search/search-security-rbac)
[^71]: Learn: [Azure built-in roles for AI + machine learning](https://learn.microsoft.com/azure/role-based-access-control/built-in-roles/ai-machine-learning)
[^72]: Session: [BRK300](https://ignite.microsoft.com/en-US/sessions/BRK300) at [00:00], "And FoundryIQ accomplishes this by creating what's called a knowledge base, which kind of runs the agentic retrieval engine behind the scenes."
[^73]: Session: [BRK300](https://ignite.microsoft.com/en-US/sessions/BRK300) at [13:06], "we're up to 12 seconds total for retrieval time. I don't think my boss will approve of that"
[^74]: Session: [BRK300](https://ignite.microsoft.com/en-US/sessions/BRK300) at [19:41], "It's called Microsoft Retriever One, now in public preview."
[^75]: Session: [BRK300](https://ignite.microsoft.com/en-US/sessions/BRK300) at [20:45], "FoundryIQ has a concept called retrieval reasoning effort, which tells you how much time and effort you want to spend on a query."
[^76]: Session: [BRK300](https://ignite.microsoft.com/en-US/sessions/BRK300) at [29:23], "We are using significantly about 70% less tokens."
[^77]: Session: [BRK300](https://ignite.microsoft.com/en-US/sessions/BRK300) at [31:28], "all I need to do is hook up a knowledge base which supports MCP to my agent."
[^78]: Session: [BRK307](https://ignite.microsoft.com/en-US/sessions/BRK307) at [04:37], "there's no separate graph database for you to stand up, to secure, or to operate."
[^79]: Session: [BRK307](https://ignite.microsoft.com/en-US/sessions/BRK307) at [10:07], "There are three ways you can upload an ontology into Foundry IQ."
[^80]: Session: [BRK307](https://ignite.microsoft.com/en-US/sessions/BRK307) at [11:14], "how can you build something that respect the source permission so that all the permission control can carry over right into the graph"
[^81]: Session: [BRK307](https://ignite.microsoft.com/en-US/sessions/BRK307) at [17:09], "for these multi-hub queries, we are seeing dramatic up to 64.3% token saving."
[^82]: Session: [BRK307](https://ignite.microsoft.com/en-US/sessions/BRK307) at [22:06], "topics, the way I like to think about topics is kind of like building a table of contents for your corpus"
[^83]: Session: [BRK307](https://ignite.microsoft.com/en-US/sessions/BRK307) at [26:26], "we use an algorithm called Leiden, inspired by the Microsoft research paper on Graph Rag."
[^84]: Session: [BRK307](https://ignite.microsoft.com/en-US/sessions/BRK307) at [31:12], "We do recommend you go with balanced as a kind of good default."
[^85]: Session: [BRK307](https://ignite.microsoft.com/en-US/sessions/BRK307) at [33:57], "I can go to the Azure Skills Marketplace, I can install the Foundry IQ plugin"
[^86]: Session: [BRK297](https://ignite.microsoft.com/en-US/sessions/BRK297) at [08:01], "think of FoundryIQ as this is the evolution of Azure AI Search. It's the same thing."
[^87]: Session: [BRK297](https://ignite.microsoft.com/en-US/sessions/BRK297) at [11:13], "the knowledge base itself is an MCP server, so you can point any hardness of any framework that you have"
[^88]: Session: [BRK297](https://ignite.microsoft.com/en-US/sessions/BRK297) at [12:17], "coming in December, FoundryIQ serverless will be GA."
[^89]: Session: [BRK297](https://ignite.microsoft.com/en-US/sessions/BRK297) at [21:50], "then it produced a graph query, run the graph query, and then run answer synthesis over the whole thing."
[^90]: Session: [BRK297](https://ignite.microsoft.com/en-US/sessions/BRK297) at [43:03], "this supports full propagation of the entra-based access control policy". See also News: [Generally Available: Use Azure Storage permissions in Azure AI Search and Foundry IQ](https://azure.microsoft.com/updates?id=581303)
[^91]: Session: [BRK305](https://ignite.microsoft.com/en-US/sessions/BRK305) at [09:02], "Microsoft IQ is the enterprise context management."
[^92]: Session: [BRK305](https://ignite.microsoft.com/en-US/sessions/BRK305) at [13:27], "It's your information curated by your experts across all of the IQs that we have underneath. Work IQ, Fabric IQ, Foundry IQ, Web IQ."
[^93]: Session: [THR870](https://ignite.microsoft.com/en-US/sessions/THR870) at [06:52], "we have been using Foundry IQ and previously known as AI service and use that to store semantic layers into the knowledge base"
[^94]: Session: [THR870](https://ignite.microsoft.com/en-US/sessions/THR870) at [14:32], "right now we are considering adopting knowledge graph"
[^95]: Session: [THR870](https://ignite.microsoft.com/en-US/sessions/THR870) at [17:40], "we evolved from AI search to Foundry IQ, which supports a reusable knowledge base with multiple sources"
[^96]: Session: [BRK297](https://ignite.microsoft.com/en-US/sessions/BRK297) at [35:03], "we're rolling out two new models today, Microsoft Retriever One and Microsoft Ranker 3."
[^97]: Session: [BRK307](https://ignite.microsoft.com/en-US/sessions/BRK307) at [37:25], "we run the knowledge graph private preview. for a couple of months with customers from different industries."
[^98]: News: [Public Preview: Enterprise Knowledge Graph in Foundry IQ](https://azure.microsoft.com/updates?id=581333)
[^99]: News: [Public Preview: IQ Retriever Zero in Foundry IQ](https://azure.microsoft.com/updates?id=581343)
[^100]: News: [Generally Available: Files knowledge source for Foundry IQ](https://azure.microsoft.com/updates?id=581368)
[^101]: News: [Web IQ now generally available to Azure customers](https://news.microsoft.com/events/ignite/2026/book-of-news/#microsoft-iq-web-iq-now-generally-available-to-azure-customers)
[^102]: News: [Foundry IQ brings unstructured data to applications and agents](https://news.microsoft.com/events/ignite/2026/book-of-news/#microsoft-iq-foundry-iq-brings-unstructured-data-to-applications-and-agents)
