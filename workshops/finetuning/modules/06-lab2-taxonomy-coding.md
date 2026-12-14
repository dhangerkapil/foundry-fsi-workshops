---
title: "Lab 2: Code against a closed label list"
sidebar_label: "Lab 2 Taxonomy coding"
sidebar_position: 6
---

# Lab 2: Code against a closed label list

**Format:** hands-on · **Duration:** 90 minutes including the RFT variant demo (Day 1) · **Tracks:** same track as Lab 1[^lab02]

## Learning objectives

- Explain a **taxonomy** and a **closed label set**, and why `UNKNOWN` is a valid answer.
- Measure a full-list baseline with top-1 accuracy, macro-F1, parent accuracy, invalid-label rate and lowest supported per-class recall.
- Train **one** coder on the full label set and run a **label-space sweep** at evaluation time.
- Measure auto-coding against a **99% precision target** chosen on validation, and report abstention honestly.

## What you build

A tuned **coder** that assigns one permitted code to each case, and an evidence pack that shows accuracy against label-space size.

| Track | Pack | Label families (full list sizes) |
|---|---|---|
| A | `a-code` | IRS-published merchant category codes (282), original dispute categories (36), original settlement break reasons (43) |
| B | `b-code` | CFPB product/issue pairs (121), a UK complaint slice from FCA PS25/19 (40), original peril (84) and line-of-business (16) lists |

Each pack has 1,000 training, 100 validation, 300 frozen test and 20 AI-written realistic items. Public sources supply **category definitions only**, not customer text.[^lab02][^irs][^cfpb][^fca]

**Files used (workshop repository):** notebook `labs/lab02/lab02_coding.ipynb`; the shared runner `labs/lab01/evaluate.py`; packs and frozen label subsets under `data/packs/a-code/` and `data/packs/b-code/`.

## How it works

**Why coding suits fine-tuning.** Listing every label in every prompt is long and costly, and prompted models drift outside the list as it grows. Training on examples that cover the whole taxonomy can teach the mapping and shorten prompts; Learn lists "reduce prompt overhead" and "improve accuracy and relevance" among the reasons to train.[^ft-overview]

```mermaid
flowchart LR
  T[Case text and allowed labels] --> M[Base or tuned coder]
  M --> V[Validate the proposed code]
  V --> H[Human review queue]
  V --> E[Paired accuracy and reliability evidence]
```

**Train once, sweep at evaluation.** The coder is trained once on the full label set; the sweep then evaluates base and tuned on frozen 100-item sets at smaller label counts (for example 10, 50, 150 and 282 merchant codes). Training a different model for each point would confound the comparison.[^lab02]

**Abstention and the 99% gate.** The gate accepts only schema-valid, non-`UNKNOWN` codes when that rule reaches at least 99% empirical precision on validation; otherwise it accepts none. The 99% figure is a selection target, not a guarantee. An empty accepted set is reported as zero coverage, not as 100% precision.[^lab02]

**What the saved evidence shows.** In the repository's later, scoped Track B round (one epoch, high reasoning, chosen on validation only), accuracy on 100 sealed items was 83% for the base and 92% for the tuned coder: +9 points, 95% interval [+2, +17]. On the 20 realistic items it was 90% versus 85%, -5 points [-15, 0], **no significant difference**. The sealed gain did not carry across to the small realistic set, and the cross-serving design does not isolate training from serving changes.[^lab02]

## Steps

1. **Select the track and inspect the taxonomy**, then validate the pack:

   ```powershell
   .\.venv\Scripts\python.exe -m jupyterlab labs/lab02/lab02_coding.ipynb
   .\.venv\Scripts\python.exe -m labs.lab01.live validate --pack a-code
   ```

   Use `--pack b-code` for Track B.
2. **Run the full-list baseline ladder** (review mode reads the saved base and comparator runs; live runs use the facilitator's base receipt).
3. **Train once on the full label set** (one epoch). The billable submission needs both `--execute` and `--approve-billable`:[^lab02]

   ```powershell
   .\.venv\Scripts\python.exe -m fsi_ft sft submit --training-file data/packs/a-code/train.jsonl --validation-file data/packs/a-code/val.jsonl --model gpt-oss-20b --training-type global --suffix fsi-lab02-a-code-team01 --owner-task LAB02-TEAM01 --journal-dir outputs/submissions/lab02-a-code-team01 --hyperparameters outputs/submissions/lab02-a-code-team01/hyperparameters.json --execute --approve-billable
   ```

4. **Score the tuned model and run the label-space sweep** (the notebook adds `--sweep` for `base` and `tuned`).
5. **Measure auto-coding at the 99% precision target**, reading validation and held-out precision and coverage.
6. **Read the paired evidence, decide and clean up.** The facilitator can rebuild the committed pack with `labs.lab01.evaluate render --pack a-code ...`.
7. **Rebuild and read the later-round scorecard** offline.
8. Optional, Engineer path: continue to the [RFT variant](./07-lab2-rft-variant.md).

## FSI angle

**Fabrikam Insurance** codes every complaint to a product and issue for regulatory reporting, and every first notice of loss to a peril. With 121 complaint codes, the prompted model sometimes invents a code that is not on the list. The tuned coder stays inside the list more often; anything it cannot code with confidence goes to a reviewer as `UNKNOWN`. Fabrikam only switches on auto-coding when the validation gate meets its precision target, and reports "zero auto-coded" honestly when it does not.

:::note[Coming in the Ignite 2026 update]
The update will make the live evaluation runner usable from participant paths without maintainer-only tooling.
:::

## Check your understanding

1. Why train one coder on the full label set rather than one per sweep point?

<details><summary>Answer</summary>

Training separate models would change the model and the label count at the same time, so the sweep could not show how label-space size alone affects accuracy.

</details>

2. The gate accepted no cases on validation. What do you report for test precision?

<details><summary>Answer</summary>

Undefined precision and zero coverage. Never report an empty accepted set as 100% precise, and never lower the target after seeing test results.

</details>

3. A small realistic set shows 100% accuracy but low macro-F1. Is that a bug?

<details><summary>Answer</summary>

No. Macro-F1 here averages over the whole taxonomy, including labels with no realistic items. Read the lowest supported per-class recall instead.

</details>

[^lab02]: Workshop repository, [`docs/labs/lab02.md`](https://github.com/dhangerkapil/foundry-compute-finetuning/blob/8f1e51dc1040f1b9138317bfd23341af7e8b332f/docs/labs/lab02.md) and [`data/packs/*-code/README.md`](https://github.com/dhangerkapil/foundry-compute-finetuning/tree/8f1e51dc1040f1b9138317bfd23341af7e8b332f/data/packs).
[^ft-overview]: Microsoft Learn, Training in Microsoft Foundry: https://learn.microsoft.com/azure/foundry/fine-tuning/overview
[^irs]: IRS, Internal Revenue Bulletin 2004-31 (merchant category code definitions): https://www.irs.gov/pub/irs-irbs/irb04-31.pdf
[^cfpb]: Consumer Financial Protection Bureau, Consumer Complaint Database: https://www.consumerfinance.gov/data-research/consumer-complaints/
[^fca]: Financial Conduct Authority, PS25/19: https://www.fca.org.uk/publication/policy/ps25-19.pdf
