---
title: "6. Evaluate detection, language and retrieval"
sidebar_label: "6. Evaluate"
sidebar_position: 6
---

# 6. Evaluate detection, language and retrieval

## Learning objectives

- Score a run against a redlined contract: did the system flag the clauses a reviewer actually changed, and how close was its suggested wording?
- Isolate retrieval quality with a known-item benchmark that compares Foundry IQ, hybrid and semantic search.
- Explain why a domain-expert benchmark, not prompt tuning, is the basis for go-live decisions.

## What you build

An `eval-report.json` with detection and language scores for your run, and a retrieval table with recall at 1, 3, 5, 10 and 20 and mean reciprocal rank (MRR) for each retrieval mode.[^evalrun][^bench]

**Files used**

- [scripts/evaluate_run.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scripts/evaluate_run.py): run scoring.
- [scaffold/backend/app/eval/scorer.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/eval/scorer.py): detection and language metrics.
- [scaffold/backend/app/eval/similarity.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/eval/similarity.py): language similarity with optional Foundry evaluators.
- [scaffold/backend/app/eval/tracked_changes.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/eval/tracked_changes.py) and [anchoring.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/eval/anchoring.py): read tracked changes and map them to `p-N` IDs.
- [scripts/retrieval_bench.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scripts/retrieval_bench.py): retrieval-only benchmark.

## How it works

**The answer key is a redlined contract.** The data generator writes `sample-services-agreement-redlined.docx` with synthetic tracked changes.[^generator] The evaluator extracts those changes, anchors each edited paragraph to a `p-N` ID in the original, and compares them with the paragraphs your run flagged.[^evalrun]

**Two questions, scored separately.** Detection asks whether every edited paragraph was caught by a `fail` or `needs_review`; the scorer treats a miss as far more costly than a false positive, because a missed commitment reaches the client while a false positive costs a reviewer seconds. Language asks how close the best of the suggested variants was to the wording the reviewer adopted.[^scorer] The report adds section-level, fail-only, in-scope (only paragraphs retrieval showed the verifier) and table-block views, and lists paragraphs that were never retrieved.[^evalrun]

**Foundry evaluators are optional.** Language similarity prefers the `azure-ai-evaluation` F1 score and AI-assisted similarity evaluators, and falls back to local token F1 and a sequence ratio when the package or model is not available, so local runs never need credentials.[^similarity]

**Retrieval on its own.** The benchmark uses each edited paragraph's final text as a query and checks whether the original paragraph comes back, and at what rank. This takes seconds instead of a full verifier run. The script notes the proxy caveat: real queries are commitments, not redline text, so absolute numbers are optimistic and the differences between configurations are what matter.[^bench]

```mermaid
flowchart LR
  R[Redlined DOCX] --> T[Tracked changes<br/>anchored to p-N]
  X[Run export] --> D[Detection:<br/>recall, precision, F1]
  T --> D
  T --> L[Language:<br/>best-variant similarity]
  X --> L
  T --> B[Retrieval bench:<br/>R@k and MRR per mode]
```

**Humans define "good".** The README's adaptation guide asks domain experts to label representative commitments, verdicts, citations and affected locations, and to agree recall targets, forced-review rules and escalation paths before live documents are processed. Labels evaluate the system; they are not production inputs.[^readme]

## Steps

1. After an offline (module 2) or live (module 4) end-to-end run, score it from the repository root. The command is the offline example from the script's usage notes, with Windows paths:[^evalrun]

   ```powershell
   .\scaffold\backend\.venv\Scripts\python.exe .\scripts\evaluate_run.py `
     --export e2e-export.json --db e2e.db `
     --initial sample-data\sample-services-agreement.docx `
     --redlined sample-data\sample-services-agreement-redlined.docx
   ```

2. Read the DETECTION block. Focus on `MISSED (FN)` and the missed IDs, then on the in-scope recall: a miss that retrieval never showed the verifier is a retrieval problem, not a verifier problem.
3. Read the LANGUAGE block and note which variant (`v1`, `v2` or `v3`) was closest most often.
4. With live Search configured in your shell and the contract ingested as `contract-example-demo` (module 3), run the retrieval benchmark:[^bench]

   ```powershell
   .\scaffold\backend\.venv\Scripts\python.exe .\scripts\retrieval_bench.py `
     --initial sample-data\sample-services-agreement.docx `
     --redlined sample-data\sample-services-agreement-redlined.docx `
     --contract-id contract-example-demo
   ```

5. Compare `foundry_iq`, `hybrid` and `semantic` rows. Discuss whether the deeper planning is worth its latency and token cost for this document.

## FSI angle

**Contoso Insurance** (fictional) wants to know whether the tool would have caught last quarter's binder-to-policy mismatches. Its underwriting team builds a golden set from twenty synthetic or approved test policy pairs with the corrected wording as tracked changes. The team sets a detection recall target for limits and exclusions, accepts more false positives in return, and uses the retrieval benchmark to decide whether `low` or `medium` reasoning effort is needed for long endorsement schedules.

:::note[Coming in the Ignite 2026 update]
The update will add Foundry cloud evaluations alongside the local harness: a rubric evaluator generated from the golden set, multi-turn evaluation (now generally available), and human annotation (preview) of reviewer decisions.[^bon-improve][^learn-rubric][^upd-annotation]
:::

## Check your understanding

1. Why does the scorer care more about misses than false positives?

   <details><summary>Answer</summary>A missed commitment can reach the client in the signed agreement, while a false positive only costs the reviewer a few seconds to dismiss.</details>

2. Recall is low, but in-scope recall is high. Where should you look first?

   <details><summary>Answer</summary>Retrieval. The verifier caught most of what it was shown; the misses were paragraphs retrieval never returned, so tune chunking, synonyms, reranking or reasoning effort.</details>

3. Why are the retrieval benchmark's absolute numbers optimistic?

   <details><summary>Answer</summary>It queries with the final redline text, which closely matches the original clause. Real queries are commitment rows phrased differently, so compare configurations rather than trusting the absolute scores.</details>

[^evalrun]: Repo evaluation script: [scripts/evaluate_run.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scripts/evaluate_run.py)
[^scorer]: Repo scorer: [scaffold/backend/app/eval/scorer.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/eval/scorer.py#L1-L11)
[^similarity]: Repo similarity scorer: [scaffold/backend/app/eval/similarity.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/eval/similarity.py#L1-L11)
[^bench]: Repo retrieval benchmark: [scripts/retrieval_bench.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scripts/retrieval_bench.py)
[^generator]: Repo data generator: [sample-data/generate_synthetic_data.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/sample-data/generate_synthetic_data.py)
[^readme]: Repo README, "Generalizing the solution": [README.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/README.md)
[^bon-improve]: Microsoft Ignite 2026 Book of News, [Turning production experience into better agents](https://news.microsoft.com/events/ignite/2026/book-of-news/#microsoft-foundry-turning-production-experience-into-better-agents)
[^learn-rubric]: Microsoft Learn, [Rubric evaluators](https://learn.microsoft.com/azure/foundry/concepts/evaluation-evaluators/rubric-evaluators)
[^upd-annotation]: Azure Updates, [Public Preview: Human annotation for agent evaluations in Microsoft Foundry](https://azure.microsoft.com/updates?id=581358)
