---
title: "4. Verify with citations"
sidebar_label: "4. Verify with citations"
sidebar_position: 4
---

# 4. Verify with citations

## Learning objectives

- Describe what the verifier sends to the model and the JSON it must return.
- List the guards the code applies after the model answers, and why each one exists.
- Explain where deterministic checks (values, yes/no answers, schedule tables) override model inference.
- Decide when to switch on the optional second-pass adjudicator.

## What you build

A live verification run over the 24 synthetic commitments using your Foundry chat deployment, with every flagged verdict carrying a checked citation and quote.[^e2e][^verifier]

**Files used**

- [scaffold/backend/app/agents/verifier_prompt.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/agents/verifier_prompt.md): verdict rules and output schema.
- [scaffold/backend/app/agents/verifier.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/agents/verifier.py#L577-L710): the model call and the guards.
- [scaffold/backend/app/rag/foundry_client.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/rag/foundry_client.py#L26-L145): client creation and the JSON-mode call.
- [scaffold/backend/app/checks/table_compare.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/checks/table_compare.py): deterministic schedule comparison.
- [scaffold/backend/app/agents/adjudicator.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/agents/adjudicator.py): optional second pass.

## How it works

**The prompt sets the burden of proof.** The verifier sees a requirement, the response type, the vendor's response and note, and the retrieved passages with their IDs. The prompt reminds it that it sees only a handful of passages from a long contract, so silence means "not shown", not "missing". `fail` needs a verbatim quote of conflicting words; everything partial or silent is `needs_review`. It must cite the operative clause, not a heading, and may list up to four affected locations with exactly one primary.[^prompt]

**A direct model call, not an agent.** The repo calls the chat deployment through `chat.completions` with `response_format={"type": "json_object"}` and an `api_version` setting, retrying without `temperature` for models that reject it. These are application-orchestrated model components, not Foundry Agent Service agents.[^client][^arch]

**Guards after the model answers.** The code, not the model, has the last word on grounding:[^verifier]

- Output that fails schema validation becomes `needs_review` with confidence 0, still anchored to the best passage.
- If the evidence quote appears in exactly one retrieved paragraph, the citation is re-bound to that paragraph.
- A `cited_paragraph_id` that was not retrieved is replaced and the verdict downgraded to `needs_review`.
- A `fail` without a quote, or with a quote that is not in the cited paragraph, becomes `needs_review`.
- For `value` and `yes_no` rows, a deterministic comparison of the committed figure with the cited text can confirm a `pass` or force a `fail`.

**Tables are compared in code.** Schedule rows are reconciled on item name and committed value, identifier columns are ignored, split tables are merged, and the verdict cites the `tbl-N` that holds the first discrepancy.[^table]

```mermaid
flowchart TD
  M[Model JSON] --> S{Valid schema?}
  S -- no --> NR[needs_review]
  S -- yes --> C{Citation was retrieved?}
  C -- no --> NR
  C -- yes --> F{fail with quote<br/>found in cited block?}
  F -- no --> NR
  F -- yes --> D{value or yes_no row?}
  D -- yes --> DET[Deterministic check<br/>can confirm or force fail]
  D -- no --> OK[Verdict kept]
```

**Optional adjudicator.** Off by default (`SECOND_PASS_ADJUDICATION=false`). When on, it reconsiders only `needs_review` results and can upgrade one to `pass` only with confidence of at least 0.9 and a quote that matches its cited paragraph.[^envexample][^adjudicator][^config]

## Steps

1. Read `verifier_prompt.md` and note the rule for each response type.[^prompt]
2. Run the verifier's guard tests from `scaffold\backend`:

   ```powershell
   .\.venv\Scripts\python.exe -m pytest -q app/agents
   ```

   The folder contains `test_verifier.py` and `test_adjudicator.py`.
3. Run the end-to-end script against your live Foundry and Search resources. Because the settings loader reads `.env` from the current directory, set the endpoint values in the shell first (see [prerequisites](../prerequisites.md)), then from the repository root:[^e2e][^config]

   ```powershell
   .\scaffold\backend\.venv\Scripts\python.exe .\scripts\run_local_e2e.py --live
   ```

   This makes model calls for every commitment and flagged location, so it uses tokens.
4. Compare the verdict counts with your offline run in module 2. Note which checks moved between `pass`, `fail` and `needs_review`.
5. In the UI, open two `fail` checks and confirm each evidence quote appears in the highlighted paragraph. Then open a `needs_review` check and decide whether the passages really were silent.
6. Optional: set `SECOND_PASS_ADJUDICATION=true`, re-run, and see how many `needs_review` results the adjudicator resolves.

## FSI angle

**Woodgrove Bank** (fictional) committed in its term sheet to a maximum total leverage ratio of 3.50:1.00, tested quarterly. The draft credit agreement says 3.75:1.00. Because this is a `value` row, the deterministic check compares the figures in the cited covenant and forces `fail` even if the model hedged, and the quote shows the credit officer the exact conflicting words. If the covenant section was not retrieved at all, the result is `needs_review`, prompting a human search instead of a false "missing covenant" finding.

:::note[Coming in the Ignite 2026 update]
The update will move the verifier and redline calls to the Azure OpenAI v1 API and the Responses API, which Learn recommends for Azure OpenAI models, and replace JSON mode with JSON-schema structured outputs so the model must follow the verdict schema.[^learn-v1][^learn-so] It will also add an option to make the `pass` / `fail` / `needs_review` decision with Microsoft-Decision-1.1, a generally available model built for structured decisions with calibrated confidence, so low-confidence results are forced to review.[^bon-decision]
:::

## Check your understanding

1. The model returns `fail` with a quote that does not appear in the cited paragraph. What does the code do?

   <details><summary>Answer</summary>It downgrades the verdict to <code>needs_review</code>, notes that the claimed conflict quote was not found, and replaces the quote with text from the cited paragraph.</details>

2. Why are schedule tables compared in code rather than by the model?

   <details><summary>Answer</summary>Item-and-value reconciliation is exact and repeatable in code, handles split and duplicate tables, and can cite the precise <code>tbl-N</code> with the first discrepancy. The prompt tells the model to return <code>needs_review</code> for table rows.</details>

3. What has to be true for the adjudicator to upgrade a result to `pass`?

   <details><summary>Answer</summary>The adjudicator must be enabled, the first verdict must be <code>needs_review</code>, the adjudicator must answer <code>pass</code> with confidence at or above the threshold (0.9 by default), and its quote must be found in the paragraph it cites.</details>

[^prompt]: Repo verifier prompt: [scaffold/backend/app/agents/verifier_prompt.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/agents/verifier_prompt.md)
[^verifier]: Repo verifier: [scaffold/backend/app/agents/verifier.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/agents/verifier.py#L577-L710)
[^client]: Repo model client: [scaffold/backend/app/rag/foundry_client.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/rag/foundry_client.py#L26-L145)
[^arch]: Repo architecture, "Model components": [docs/architecture.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/docs/architecture.md)
[^table]: Repo table comparator: [scaffold/backend/app/checks/table_compare.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/checks/table_compare.py#L1-L8)
[^adjudicator]: Repo adjudicator: [scaffold/backend/app/agents/adjudicator.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/agents/adjudicator.py)
[^envexample]: Repo backend settings template: [scaffold/backend/.env.example](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/.env.example)
[^config]: Repo settings: [scaffold/backend/app/config.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/config.py)
[^e2e]: Repo end-to-end script: [scripts/run_local_e2e.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scripts/run_local_e2e.py)
[^learn-v1]: Microsoft Learn, [Azure OpenAI in Microsoft Foundry Models v1 API](https://learn.microsoft.com/azure/foundry/openai/api-version-lifecycle)
[^learn-so]: Microsoft Learn, [Structured outputs](https://learn.microsoft.com/azure/foundry/openai/how-to/structured-outputs)
[^bon-decision]: Microsoft Ignite 2026 Book of News, [Microsoft-Decision-1.1 now generally available](https://news.microsoft.com/events/ignite/2026/book-of-news/#microsoft-foundry-microsoft-decision-1-1-now-generally-available)
