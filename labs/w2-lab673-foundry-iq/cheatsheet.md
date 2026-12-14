---
title: "LAB673 cheatsheet"
sidebar_label: "Cheatsheet"
sidebar_position: 2
---


Repo: <https://github.com/microsoft/ignite26-LAB673> @ `7c5b48f53c5a653a17655c9ad148086f4386eb73` · Full guide: [the guide](./index.md)

**Blocker to check first:** Parts 2-3 need the **November inline-ontology private preview** (inline-ontology knowledge sources and native GQL) on the Search service. Part 1 uses public-preview features only.

## Commands in order (PowerShell 7, repo root)

```powershell
git clone https://github.com/microsoft/ignite26-LAB673.git
cd ignite26-LAB673
git checkout 7c5b48f53c5a653a17655c9ad148086f4386eb73
python .\infra\restore-graph-indexes.py --validate-only   # offline bundle check, no Azure
azd auth login
azd init                                                  # new env name, use existing project files
azd env set AZURE_LOCATION westus3
azd env set AZURE_SEARCH_SKU serverless
# optional overrides: LLM_MODEL_NAME, LLM_MODEL_VERSION, LLM_MODEL_CAPACITY, EMBEDDING_MODEL_CAPACITY
azd provision                                             # hook: .venv, .env, restore, 2 graph knowledge sources
```

Then, in VS Code with the `.venv` kernel:
1. `src\notebooks\01-knowledge-base-and-mr1.ipynb` (core)
2. `python src\explorer\app.py`, then open <http://localhost:8765> (core)
3. `src\notebooks\02-entities-and-graphs.ipynb` (core, needs the preview)
4. `src\notebooks\03-topics.ipynb` (optional)

Other useful commands:
- Repair the environment: `python .\infra\setup-venv.py`
- Re-restore by hand: `python .\infra\restore-graph-indexes.py --endpoint "https://<search>.search.windows.net" --ensure`. Use `--verify-only` to check without writing. Needs `AZURE_SEARCH_ADMIN_KEY` and `AZURE_OPENAI_ENDPOINT` set in the shell.

## Key resource names

| Thing | Name |
| --- | --- |
| Search (Foundry IQ), West Central US, serverless + Standard Knowledge Retrieval | `lab673-search-<suffix>` |
| Foundry account / project (`AZURE_LOCATION`) | `lab673-foundry-<suffix>` / `lab673-project-<suffix>` |
| Storage (not used by the lab) | `lab673idx<suffix>`, container `knowledge` |
| Models | `gpt-6-luna` 2026-09-22 GS 200; `text-embedding-3-large` 1 GS 30 |
| Indexes | `cocoarynth-production`, `-sales`, `-policies`, `-chunks`, `-graph`, `-topics` |
| Knowledge sources created by setup | `cocoarynth-graph-knowledge-source`, `cocoarynth-topics-knowledge-source` |
| Knowledge sources created by the notebooks | `cocoarynth-{production,sales,policies}-knowledge-source`, `cocoarynth-topic-aware-knowledge-source` |
| Knowledge bases | `cocoarynth-standard-`, `-mr1-`, `-graph-`, `-topics-`, `-topic-aware-knowledge-base` |
| API version / SDK | `2026-11-01-preview` / `azure-search-documents 12.1.0a20261027002` |
| Test entities | Batch `EC26-0811` → bean lot `EC26-L07` ← farms El Cedro, Las Brisas; complaint batch `GH26-0706` |

## Concepts in one line

- **Knowledge source**: what to search (indexed or remote). This lab wraps existing indexes with the `searchIndex` kind.
- **Knowledge base**: which sources, which models, default effort, output mode (`extractiveData` or `answerSynthesis`). Exposes MCP `knowledge_base_retrieve`.
- **Reasoning effort**: `minimal` has no LLM planning and searches every source; `low` does one LLM plan and picks sources; `medium` adds one retry (not in West Central US); `auto` (preview) escalates.
- **microsoft-retriever-1**: Search-hosted planner (preview). Minimal effort only, one semantic intent, extractive only when used alone. Bills input tokens only.
- **References / activity**: `ref_id` → `activitySource` → the search step. Your audit trail.
- **Ontology (OWL → inline JSON-LD)**: entity types, relationships (domain → range), datatype properties.
- **Assertion**: subject-predicate-object plus `chunk_id` and verbatim `evidence_quotes`. `fact_id` groups repeats of the same fact.
- **GQL**: `MATCH (b:Batch)-[:madeFrom]->(l:BeanLot)<-[:contributedTo]-(f:Farm) WHERE b.id=… RETURN …`.
- **Provenance**: `edge_id`, `chunk_id`, and an `evidence_count` marked `exact` or `lowerBound`.
- **Topic graph**: 4 roots plus 4 subtopics, 6 terminal centroids, covering 97 of 106 chunks. Topics show where to look; they aren't facts.
- **Diversified search**: `topicGraph.kind = diverse`, `diversityFactor` 0-1 (default 0.2). `balanced` uses a fixed 0.2.

## Teardown

```powershell
# optional, before azd down, needs Az PowerShell: purge the Foundry account to free its name and quota
.\infra\lifecycle_teardown_cogservices.ps1 -ResourceGroupName <your-rg> -ResourcePrefix lab673
azd down
```

Portal check: the resource group is gone and no `lab673-foundry-*` is left in deleted resources. Delete the local `.env`.
