---
title: "2. Run the review locally"
sidebar_label: "2. Run locally"
sidebar_position: 2
---

# 2. Run the review locally

## Learning objectives

- Run the complete review workflow on your laptop with no Azure resources.
- Recognize which parts of a run are deterministic fallbacks and which would be model calls in the cloud.
- Read the end-to-end script's output: verdict counts, citations and the export bundle.

## What you build

A local instance of the FastAPI backend (SQLite) and the Next.js review workspace, a completed run over the synthetic agreement, and an exported JSON bundle.[^quickstart]

**Files used**

- [scripts/setup_local.ps1](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scripts/setup_local.ps1): one-step Windows set-up.
- [sample-data/generate_synthetic_data.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/sample-data/generate_synthetic_data.py): builds the synthetic agreement and a redlined copy.
- [scripts/run_local_e2e.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scripts/run_local_e2e.py): scripted ingest, run, review and export.
- [scaffold/backend/.env.example](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/.env.example): local defaults.

## How it works

**Same code, offline fallbacks.** With the Foundry and Search endpoints empty, the backend uses SQLite, a local development identity, lexical retrieval over chunks stored in the database, and deterministic model fallbacks.[^readme] The verifier falls back to a lexical heuristic that produces the same output schema, and the redline suggester falls back to templated variants anchored to the commitment, so every screen and every export field is exercised.[^verifier][^redline] The repo warns that local verdicts demonstrate behavior and contracts, not cloud-model quality.[^quickstart]

**The synthetic inputs.** The generator writes a deliberately imperfect managed-services agreement and a second copy with synthetic tracked changes, which module 6 uses as the "reviewer's answer key".[^generator] The obligation file has 25 rows across several worksheets; one planning-estimate row is marked `ignore`, so a run processes 24 commitments.[^e2e]

**The scripted run.** `run_local_e2e.py` drives the real FastAPI routes in-process: ingest the DOCX, load the obligations, run all checks synchronously, print flagged checks with their citations, record one reviewer decision, and export. It fails if any check is incomplete or if the service-catalog table row does not cite a contract table (`tbl-N`).[^e2e]

```mermaid
sequenceDiagram
  participant S as run_local_e2e.py
  participant API as FastAPI (in-process)
  participant DB as SQLite
  S->>API: POST /ingest (DOCX)
  API->>DB: blocks, chunks
  S->>API: POST /upload-rfp (JSON)
  S->>API: POST /run-checks (wait=true)
  API->>DB: verdicts, redlines, audit
  S->>API: PATCH /checks/{id}/decision
  S->>API: GET /export/{run_id}
```

## Steps

1. Complete the local set-up on the [prerequisites](../prerequisites.md) page (`.\scripts\setup_local.ps1` on Windows).
2. Run the scripted end-to-end check from the repository root:[^readme]

   ```powershell
   .\scaffold\backend\.venv\Scripts\python.exe .\scripts\run_local_e2e.py
   ```

   Expect `total=24`, a split of `pass`, `fail` and `needs_review`, several flagged checks with `cite=p-…`, at least one `tbl-…` citation, and `[PASS] END-TO-END OK`. The script writes `e2e-export.json` and `e2e.db` at the repository root.[^e2e]
3. Start the backend and the front end in two terminals (see [prerequisites](../prerequisites.md)), then open `http://localhost:3000`.
4. In the UI, upload `sample-data/sample-services-agreement.docx` as the contract and `sample-data/sample-obligations.json` as the obligation file, preview, and start the run.[^quickstart]
5. Open a check from the review queue, inspect the highlighted paragraph or table citation, and download the JSON export. Leave reviewer decisions for module 5.[^quickstart]
6. Open `http://localhost:8000/docs` and find the routes the script used: `/ingest`, `/upload-rfp`, `/run-checks`, `/checks`, `/export/{run_id}`.[^e2e]

## FSI angle

**Fabrikam Capital** (fictional) wants its vendor-risk team to try the tool before any cloud approval. The local mode lets the team walk through the full review on synthetic data on a locked-down laptop: no documents leave the machine, no model is called, and the export shows exactly what a downstream audit file would contain. It is a safe way to agree the reviewer workflow with risk and legal before anyone discusses model quality.

## Check your understanding

1. Why does a local run report 24 checks when the obligation file has 25 rows?

   <details><summary>Answer</summary>One planning-estimate row is marked <code>ignore: true</code>, so the runner skips it.</details>

2. Can you use local verdicts to estimate how accurate the cloud model will be?

   <details><summary>Answer</summary>No. Local mode uses deterministic heuristics so the workflow can be explored; the repo says not to use those verdicts to estimate model quality.</details>

3. Which check does the script use to prove table citations work?

   <details><summary>Answer</summary>It asserts that at least one exported item cites a <code>tbl-N</code> ID, from the service-catalog schedule row.</details>

[^readme]: Repo README: [README.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/README.md)
[^quickstart]: Repo quickstart, "Option A: Run locally": [QUICKSTART.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/QUICKSTART.md)
[^verifier]: Repo verifier: [scaffold/backend/app/agents/verifier.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/agents/verifier.py#L1-L11)
[^redline]: Repo redline suggester: [scaffold/backend/app/agents/redline_suggester.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/agents/redline_suggester.py#L1-L7)
[^generator]: Repo data generator: [sample-data/generate_synthetic_data.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/sample-data/generate_synthetic_data.py)
[^e2e]: Repo end-to-end script: [scripts/run_local_e2e.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scripts/run_local_e2e.py)
