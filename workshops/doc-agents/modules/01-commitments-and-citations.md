---
title: "1. Commitments, citations and human decisions"
sidebar_label: "1. Commitments and citations"
sidebar_position: 1
---

# 1. Commitments, citations and human decisions

## Learning objectives

- Explain the pattern "structured obligations plus governing document gives cited verification results plus human-approved remediation".[^readme]
- Define a **commitment** and the five response shapes the repo supports.
- Trace the citation chain from a verdict back to the exact paragraph in the Word document.
- Describe where the human reviewer sits and what the system never does on its own.

## What you build

Nothing yet: this module is a short talk and code tour that sets up the vocabulary for the rest of the workshop.

**Files used**

- [README.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/README.md): use case, commitment concept, UI overview.
- [docs/architecture.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/docs/architecture.md): components, citation chain, failure behavior.
- [docs/data-contracts.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/docs/data-contracts.md): the canonical commitment row.
- [sample-data/sample-obligations.json](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/sample-data/sample-obligations.json): the synthetic obligation set.

## How it works

**The commitment.** Promises are often captured outside the final agreement, in a proposal, term sheet, control checklist or pricing schedule. The repo turns each promise into one independently reviewable commitment with a stable ID, a human-readable requirement and the offered response the contract should reflect. One commitment can affect several contract locations, such as a definition and the operative clause that uses it.[^readme]

**Five response shapes.** The canonical row has a `response_type` of `agree`, `do_not_agree` (the stated exception must appear), `yes_no`, `value` (an exact number, price, frequency or term) or `table` (offered schedule rows). The schema still uses procurement-era names such as `RfpRow`; adapting a domain means mapping its records into this schema rather than changing the citation, orchestration, review or audit architecture.[^readme][^contracts]

**The citation chain.** Ingestion turns the DOCX into structured HTML, assigns `p-N` and `tbl-N` IDs to every citable block, creates paragraph-preserving chunks, stores a durable copy in the database and a retrieval copy in Azure AI Search. A verdict's `cited_paragraph_id` points to a chunk's `paragraph_ids`, then to the annotated HTML element the UI highlights, then to the parsed source block. Chunks are only retrieval containers; public citations always target exact source blocks.[^arch]

**Three verdicts.** `pass` means a passage supports the commitment, `fail` means a passage contradicts it and can be quoted, and `needs_review` covers silence, partial or ambiguous support. Silence is never `fail`.[^verifierprompt]

**Humans decide.** For each affected location a reviewer accepts a suggestion, edits it, rejects all wording or escalates. No action edits the Word document or changes the original AI verdict; the result is an audited JSON handoff for a separately governed drafting process.[^readme]

```mermaid
flowchart LR
  A[Obligation set<br/>one row per commitment] --> C[Check per commitment]
  B[Word agreement] --> I[Ingest: p-N / tbl-N blocks<br/>and chunks]
  I --> R[Retrieve cited passages]
  C --> R
  R --> V[Verify: pass / fail / needs_review<br/>with citation]
  V --> D[Redline variants<br/>per affected location]
  D --> H[Human reviewer:<br/>accept / edit / reject / escalate]
  H --> E[Audited JSON export]
```

**What the system is not.** The README is explicit: it is not legal advice, not an autonomous contract approver, not a generic parser for every spreadsheet, and not a production system without domain benchmarking and governance.[^readme]

## Steps

1. Open the README's "Use case at a glance" table and pick the row closest to your business (financial services: term sheet or control matrix against an executed agreement; insurance: binder against policy wording).[^readme]
2. Open `sample-data/sample-obligations.json` and find one row of each `response_type`. Note the `ignore` flag: rows marked `ignore: true` are skipped.[^obligations][^e2e]
3. Read the "Ingestion and citation chain" and "Failure behavior" sections of `docs/architecture.md`, and list what happens when retrieval returns nothing citable.[^arch]

## FSI angle

**Woodgrove Bank** (fictional) is closing a syndicated loan. The term sheet has a pricing grid, a leverage covenant of 3.5x, quarterly reporting within 45 days, and a negotiated carve-out from a mandatory prepayment clause. Each line becomes a commitment: the pricing grid is a `table` row, the covenant and the reporting deadline are `value` rows, and the carve-out is a `do_not_agree` row whose exception must appear in the credit agreement. The credit officer, not the model, decides every change.

:::note[Coming in the Ignite 2026 update]
The update will add synthetic financial-services documents and an adapter for term sheet against credit agreement and binder against policy, so you can run this scenario end to end instead of mapping it by hand.
:::

## Check your understanding

1. Why does the repo cite `p-N` blocks rather than chunk IDs?

   <details><summary>Answer</summary>Chunks are retrieval containers that can span several paragraphs. A reviewer needs the exact source block, so public citations always target a <code>p-N</code> or <code>tbl-N</code> block, and the UI highlights that element.</details>

2. A commitment has no matching language anywhere in the retrieved passages. What verdict should it get?

   <details><summary>Answer</summary><code>needs_review</code>. Silence is never <code>fail</code>; <code>fail</code> requires a quoted conflict.</details>

3. What does the system do to the Word document when a reviewer accepts a redline?

   <details><summary>Answer</summary>Nothing. Accepted or edited wording goes into the audited JSON export; final document generation stays in a separately controlled process.</details>

[^readme]: Repo README: [README.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/README.md)
[^contracts]: Repo data contracts: [docs/data-contracts.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/docs/data-contracts.md)
[^arch]: Repo architecture: [docs/architecture.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/docs/architecture.md)
[^verifierprompt]: Repo verifier prompt: [scaffold/backend/app/agents/verifier_prompt.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/agents/verifier_prompt.md)
[^obligations]: Repo sample obligations: [sample-data/sample-obligations.json](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/sample-data/sample-obligations.json)
[^e2e]: Repo end-to-end script: [scripts/run_local_e2e.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scripts/run_local_e2e.py)
