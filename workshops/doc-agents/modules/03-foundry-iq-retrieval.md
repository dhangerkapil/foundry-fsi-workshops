---
title: "3. Ground retrieval with Foundry IQ"
sidebar_label: "3. Foundry IQ retrieval"
sidebar_position: 3
---

# 3. Ground retrieval with Foundry IQ

## Learning objectives

- Explain why paragraph-preserving chunks must carry their `paragraph_ids` into the search index and back out of every retrieval call.
- Provision a Foundry IQ knowledge source and knowledge base over an existing Azure AI Search index.
- Describe the three-tier retrieval fallback (Foundry IQ, then hybrid or semantic search, then lexical) and why answer synthesis is switched off.
- Choose a retrieval reasoning effort and know what changes between `minimal`, `low` and `medium`.

## What you build

A search index of contract chunks with citation metadata, a semantic configuration and vectorizer on that index, a knowledge source and a knowledge base named `contract-review-kb` with `low` reasoning effort, and a working retrieval call that returns passages tagged `foundry_iq`.[^provision][^retriever]

**Files used**

- [scaffold/backend/app/chunking/paragraph_chunker.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/chunking/paragraph_chunker.py): never splits a paragraph.
- [scaffold/backend/app/rag/indexer.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/rag/indexer.py): creates the index and uploads chunks.
- [scripts/provision_foundry_iq.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scripts/provision_foundry_iq.py): semantic configuration, vectorizer, knowledge source and knowledge base.
- [scaffold/backend/app/rag/retriever.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/rag/retriever.py#L191-L284): Foundry IQ call and fallback chain.
- [scaffold/backend/app/routers/retrieval.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/routers/retrieval.py): the `POST /query` diagnostics endpoint.

## How it works

**Chunks that remember where they came from.** The default chunker accumulates whole blocks up to about 512 tokens and always closes a chunk at a block boundary, so no paragraph is split.[^chunker] When a Search endpoint is configured, the indexer creates an index whose documents carry `paragraph_ids` for exact match-back and a 3,072-dimension vector field for `text-embedding-3-large`. Without Search, indexing is a no-op and retrieval uses the copies in the database.[^indexer]

**Foundry IQ in one paragraph.** Azure AI Search is now called Foundry IQ, and its knowledge retrieval APIs are what agents use. A *knowledge base* references one or more *knowledge sources* and sets retrieval behavior; *agentic retrieval* can use a language model to plan queries, run subqueries in parallel, rerank semantically and return extractive data with citations.[^learn-iq] The repo's provisioning script adds a semantic configuration and a vectorizer to the index (agentic retrieval needs the first and ignores vector fields without the second), wraps the index in a search-index knowledge source whose `source_data_fields` include `paragraph_ids`, and creates a knowledge base with a planner model and `low` reasoning effort.[^provision]

**Reasoning effort.** In the generally available `2026-10-01` REST API, `minimal` skips model-based planning, `low` runs one pass of model-based planning and source selection, and `medium` adds deeper retrieval with at most one extra iteration, in select regions. A setting in the retrieve request overrides the knowledge base default.[^learn-effort]

**References, not answers.** The repo sends one semantic intent per commitment, filters to the current contract, and asks for references with source data. It reads the `references` array instead of a synthesized answer, because each reference keeps its `paragraph_ids`; a summary would lose the exact citation the product depends on.[^retriever][^arch]

```mermaid
flowchart TD
  Q[Commitment text] --> IQ{Foundry IQ<br/>knowledge base}
  IQ -- citable references --> OUT[Passages with paragraph_ids]
  IQ -- none, uncitable or error --> HS{Search: semantic<br/>or hybrid}
  HS -- hits --> OUT
  HS -- none or error --> LX[Lexical scoring<br/>over stored chunks]
  LX --> OUT
```

**Fail visibly, never silently ungrounded.** Foundry IQ hits without `paragraph_ids` are dropped; if none are citable the retriever tries hybrid search, then lexical scoring. Every passage records its `retrieval_mode`, so you can see which tier answered.[^retriever]

## Steps

1. Configure `scaffold/backend/.env` with your Foundry and Search endpoints and deployments, and sign in with `az login` (see [prerequisites](../prerequisites.md)).
2. Start the backend from `scaffold\backend` and open `http://localhost:8000/docs`.
3. Call `POST /ingest` with `sample-data/sample-services-agreement.docx` and `contract_id` set to `contract-example-demo`. The response reports blocks, chunks and `indexed`; a non-zero `indexed` value means the index exists and holds the chunks.[^ingest][^indexer]
4. Provision Foundry IQ from the repository root (commands from the quickstart; replace the placeholders):[^quickstart]

   ```powershell
   $env:AZURE_SEARCH_ENDPOINT = "https://<search-service>.search.windows.net"
   $env:AZURE_OPENAI_ENDPOINT = "https://<foundry-account>.openai.azure.com/"
   $env:AZURE_SEARCH_INDEX = "contract-review-chunks"
   $env:FOUNDRY_IQ_PLANNER_DEPLOYMENT = "gpt-5.4"

   .\scaffold\backend\.venv\Scripts\python.exe .\scripts\provision_foundry_iq.py
   ```

   Expect `knowledge source 'contract-review-chunks-ks' ready` and `knowledge base 'contract-review-kb' ready (planner=…, effort=low)`.[^provision]
5. Call `POST /query` with a body such as `{"contract_id": "contract-example-demo", "query": "Supplier shall deliver each monthly operational report within five business days.", "top_k": 5}`. Check that passages show `retrieval_mode: foundry_iq` and non-empty `paragraph_ids`.[^retrievalapi]
6. Set `USE_FOUNDRY_IQ=false`, restart the backend and repeat the query. The same passages now come from the semantic tier. Compare ranks; module 6 measures this properly with the retrieval benchmark.[^config][^bench]

## FSI angle

**Contoso Insurance** (fictional) checks binders against policy wordings that run to hundreds of pages with near-duplicate endorsements. A commitment such as "flood sublimit of 5,000,000 per occurrence, excluding named storms" mixes a value and an exclusion. Model-based planning can split that into subqueries for the sublimit schedule and the exclusions section, while the `paragraph_ids` filter keeps each hit tied to the exact endorsement an underwriter must check.

:::note[Coming in the Ignite 2026 update]
The repo pins a beta search SDK (`azure-search-documents==12.1.0b1`).[^requirements] The update will move to the stable SDK and the generally available `2026-10-01` knowledge-base contract, show `minimal`, `low` and `medium` side by side, and connect the same knowledge base to an agent through its MCP endpoint.[^learn-retrieve][^learn-effort] It will also look at the generally available Files knowledge source, which indexes uploaded files without a storage account or scheduled indexer.[^upd-files]
:::

## Check your understanding

1. Why does the provisioning script list `paragraph_ids` in the knowledge source's `source_data_fields`?

   <details><summary>Answer</summary>Those fields are what come back in each reference's source data. Without <code>paragraph_ids</code>, a Foundry IQ hit cannot be tied to an exact contract block, and the retriever would discard it as uncitable.</details>

2. Why does the repo ignore Foundry IQ's synthesized answer?

   <details><summary>Answer</summary>The verifier needs raw passages with exact IDs and verbatim quotes. A synthesized answer would summarize across passages and lose the citation.</details>

3. Which reasoning effort needs no model, and what does it give up?

   <details><summary>Answer</summary><code>minimal</code>. It skips model-based query planning and searches all candidate knowledge sources, so you manage query decomposition yourself.</details>

[^chunker]: Repo paragraph chunker: [scaffold/backend/app/chunking/paragraph_chunker.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/chunking/paragraph_chunker.py#L1-L16)
[^indexer]: Repo indexer: [scaffold/backend/app/rag/indexer.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/rag/indexer.py#L1-L26)
[^provision]: Repo provisioning script: [scripts/provision_foundry_iq.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scripts/provision_foundry_iq.py#L28-L168)
[^retriever]: Repo retriever: [scaffold/backend/app/rag/retriever.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/rag/retriever.py#L191-L284)
[^arch]: Repo architecture, "Retrieval": [docs/architecture.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/docs/architecture.md)
[^ingest]: Repo ingest router: [scaffold/backend/app/routers/ingest.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/routers/ingest.py#L101-L113)
[^retrievalapi]: Repo retrieval router: [scaffold/backend/app/routers/retrieval.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/routers/retrieval.py)
[^config]: Repo settings: [scaffold/backend/app/config.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/config.py)
[^bench]: Repo retrieval benchmark: [scripts/retrieval_bench.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scripts/retrieval_bench.py)
[^quickstart]: Repo quickstart, "Provision Foundry IQ": [QUICKSTART.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/QUICKSTART.md)
[^requirements]: Repo backend dependencies: [scaffold/backend/requirements.txt](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/requirements.txt)
[^learn-iq]: Microsoft Learn, [What is Foundry IQ?](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-foundry-iq)
[^learn-effort]: Microsoft Learn, [Set the retrieval reasoning effort](https://learn.microsoft.com/azure/search/agentic-retrieval-how-to-set-retrieval-reasoning-effort)
[^learn-retrieve]: Microsoft Learn, [Query a knowledge base using the retrieve action or MCP endpoint](https://learn.microsoft.com/azure/search/agentic-retrieval-how-to-retrieve)
[^upd-files]: Azure Updates, [Generally Available: Files knowledge source for Foundry IQ](https://azure.microsoft.com/updates?id=581368)
