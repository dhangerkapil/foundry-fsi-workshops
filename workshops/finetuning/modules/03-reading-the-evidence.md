---
title: Reading the evidence
sidebar_label: Reading the evidence
sidebar_position: 3
---

# Reading the evidence: before/after scorecards

**Format:** short talk, then the Day 1 results wall · **Duration:** 30 minutes (results wall), plus reading before the first readout · **Level:** 100–200[^evidence]

## Learning objectives

- Name the one comparison every lab makes, and why.
- Read a scorecard top to bottom: header, reality check, metrics, charts, cost.
- Explain a paired difference and a bootstrap 95% confidence interval in plain words.
- Choose the right verdict: improvement, regression, or no significant difference.

## What you build

You read the offline **fixture** evidence pack you built in Module 0, then your team's real Lab 0–2 packs, and post one before/after result on the results wall.

**Files used:** `docs/concepts/04-reading-the-evidence.md`, `evidence/fixture/scorecard.md`, and the harness statistics module `harness/fsi_ft/stats.py` in the workshop repository.

## How it works

**The one comparison that matters.** Every tuned model is compared with **the same base model with no fine-tuning**, on **the same frozen test set**, with **the same prompt**. The scorecard prints the SHA-256 hashes of the test set and prompt so anyone can check both models saw the same items.[^evidence] Larger or newer models appear only as **comparators** for context.

**Cross-serving caveat.** The untuned gpt-oss-20b is listed by Learn as available through Managed Compute and Foundry Local, while the tuned model serves on serverless Global Standard.[^sold][^ft-overview] When base and tuned run on different serving options, the harness labels the pairing "cross-serving": part of any difference can come from the runtime rather than training.[^evidence]

**What is in the pack.** `scorecard.md`/`.html` (metrics, paired differences, hashes), `charts/` (per-class or per-field deltas, confusion matrices), `examples.md` (wins and at least two regressions or unchanged cases), `training.png` (loss or reward, as supporting telemetry only), `cost_latency.md` and `manifest.json` (data hashes, job IDs, versions, hyperparameters).[^evidence] Learn makes the same point about telemetry: a rising reward "doesn't establish better task performance if the model exploits the grader."[^ft-overview]

**Paired differences and the bootstrap.** For each test item, record whether each model was right. The paired difference is tuned minus base on the same items, which removes noise from item difficulty. The harness resamples the items with replacement 2,000 times (fixed seed), recomputes the difference each time, and takes the 2.5th and 97.5th percentiles as the 95% interval.[^evidence]

```mermaid
flowchart LR
  T[Same frozen test set and prompt] --> B[Base, no fine-tuning]
  T --> F[Tuned model]
  B --> P[Per-item paired difference]
  F --> P
  P --> CI[Bootstrap 95% interval]
  CI --> V{Interval vs zero}
  V -->|entirely above| I[Improvement]
  V -->|entirely below| R[Regression]
  V -->|includes zero| N[No significant difference]
```

**Three cautions.** Width matters (300 items is a smoke test, not an MVP decision); synthetic items built from shared templates are correlated, so the real uncertainty can be larger; and secondary metrics are not adjusted for multiple comparisons, so choose the primary metric before looking.[^evidence]

**Synthetic scores overstate.** The workshop rule is **never headline a synthetic score without the realistic-set result beside it.** In the fixture pack, the tuned model looks much better on the synthetic set but the realistic-set interval touches zero, so the correct verdict there is "no significant difference".[^evidence]

## Steps

1. Open `evidence/fixture/scorecard.md` (built in Module 0). Check the header: date, n, dataset type, hashes.
2. Read the reality-check table (synthetic beside realistic) first.
3. Read the metrics table: the **primary metric** chosen in advance, the **guard metrics** that must not get worse (invalid-label rate, invented fields, JSON validity, lowest per-class recall, flag recall), and the **operations metrics** (straight-through rate at fixed precision, review minutes, cost per accepted record).
4. Look at the charts and `examples.md`, including regressions.
5. Read `cost_latency.md` last.
6. Post your team's primary result on the results wall with its interval and verdict.

## FSI angle

**Woodgrove Bank's** model-risk reviewer asks, "Where is the outcomes analysis?" The team shows `scorecard.md` with the paired interval and realistic set beside synthetic, the per-class charts, and `examples.md` with the regressions. The reviewer accepts "no significant difference" as a finding, and asks for 500 to 1,000 human-labelled items and a margin agreed in advance before any MVP decision.

## Check your understanding

1. The tuned model's lowest per-class recall rose by 0.50, with an interval of [-0.10, 1.00]. What do you report?

<details><summary>Answer</summary>

"No significant difference." The interval includes zero, so a large point estimate with a wide interval is not evidence of improvement.

</details>

2. Why does the scorecard print the test-set and prompt hashes?

<details><summary>Answer</summary>

So anyone can verify both models answered exactly the same items with exactly the same prompt; a better prompt or easier items alone can move scores.

</details>

3. Why is the training loss or reward curve not the result?

<details><summary>Answer</summary>

It is training telemetry on data the model has seen or on the grader's reward. Only scores on the untouched frozen test set (and the realistic set) of a served model establish task quality.

</details>

[^evidence]: Workshop repository, [`docs/concepts/04-reading-the-evidence.md`](https://github.com/dhangerkapil/foundry-compute-finetuning/blob/8f1e51dc1040f1b9138317bfd23341af7e8b332f/docs/concepts/04-reading-the-evidence.md) and [`harness/fsi_ft/stats.py`](https://github.com/dhangerkapil/foundry-compute-finetuning/blob/8f1e51dc1040f1b9138317bfd23341af7e8b332f/harness/fsi_ft/stats.py).
[^ft-overview]: Microsoft Learn, Training in Microsoft Foundry: https://learn.microsoft.com/azure/foundry/fine-tuning/overview
[^sold]: Microsoft Learn, Foundry Models sold by Azure, gpt-oss: https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure#gpt-oss
