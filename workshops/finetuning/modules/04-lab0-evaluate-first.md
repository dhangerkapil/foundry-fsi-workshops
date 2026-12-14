---
title: "Lab 0: Evaluate first with banking intents"
sidebar_label: "Lab 0 Evaluate first"
sidebar_position: 4
---

# Lab 0: Evaluate first with banking intents

**Format:** hands-on · **Duration:** 70–75 minutes (Day 1) · **Tracks:** both[^lab00]

## Learning objectives

- Score the untuned **base model** before any training, on a frozen test set.
- Submit one supervised fine-tuning (SFT) job with service defaults, and read its status and telemetry.
- Score the tuned model on exactly the same contract and read a paired comparison.
- Inspect **empty and invalid outputs** before concluding that fine-tuning helped or hurt.
- Make and record a decision: keep prompting, test on a larger set, or investigate a regression.

## What you build

A before/after evidence pack for gpt-oss-20b classifying customer messages into the 77 intents of the public **Banking77** dataset, plus a decision sentence and a cleanup plan. This lab is a deliberate **negative control**: prompting may already be close, and "no significant difference" is an expected, valid outcome.

**Files used (workshop repository):** notebook `labs/lab00/lab00_evaluate_first.ipynb`; data preparation `labs/lab00/prepare_data.py`; frozen data under `data/lab00/` (including `prompt.txt` with all 77 labels); the shared `fsi_ft` harness for job submission and statistics.

## How it works

**The dataset.** Banking77 contains 13,083 online-banking customer queries labelled with 77 fine-grained intents, published by PolyAI with the paper "Efficient Intent Detection with Dual Sentence Encoders" and distributed under CC BY 4.0, so attribution is required.[^b77paper][^b77card] The lab selects 1,001 training examples (13 per label), 200 validation examples and 300 test examples from the upstream held-out split, and records SHA-256 hashes of every file.[^lab00]

**Evaluate first.** Learn notes that training benefits "aren't guaranteed; held-out evaluation helps you compare the fine-tuned model with your baseline."[^ft-overview] So the lab scores the base before training and never uploads the frozen test set.

```mermaid
flowchart LR
  D[Banking77 selection: train, validation, frozen test] --> V[Validate and hash]
  V --> B[Score untuned base on Managed Compute]
  V --> S[One SFT job: train and validation only]
  S --> T[Score tuned model on serverless]
  B --> P[Paired comparison: same 300 items, prompt and policy]
  T --> P
  P --> E[Evidence pack and decision]
```

**SFT with defaults.** The job uploads only the training and validation files, uses the Global training type, and leaves hyperparameters such as epochs and the learning-rate multiplier to the service.[^lab00] SFT is billed by training tokens times epochs; you aren't charged for queue time or failed jobs.[^cost]

**Where the base runs.** Learn lists the untuned gpt-oss-20b as available through Managed Compute and Foundry Local, and the tuned model serves on Global Standard.[^sold][^ft-overview] So this comparison is "the model you can run without fine-tuning versus the model you run after fine-tuning", recorded as cross-serving (see [Reading the evidence](./03-reading-the-evidence.md)).

**The teaching result.** In the repository's first run, the tuned model scored 214/300 against the base's 249/300, a regression of -11.67 points, but 44 of its answers were empty or invalid. A second run applied one bounded output-validation policy to *both* models (retry only empty or invalid final labels, never extract a label from reasoning text, never retry a valid wrong answer). Under that policy the base scored 249/300 (83.00%) and the tuned model 251/300 (83.67%): +0.67 points, 95% interval [-2.67, +4.00], **no significant difference**.[^lab00] The lesson is to inspect failure modes before reading a gain or a loss.

## Steps

The notebook starts in review mode (`RUN_LIVE = False`) and reads saved evidence. Builder mode makes paid calls.

1. **Open the notebook** in the workshop environment:

   ```powershell
   .\.venv\Scripts\python.exe -m jupyterlab labs/lab00/lab00_evaluate_first.ipynb
   ```

2. **Inspect and freeze the data** (notebook section 3). To rebuild from the pinned source:

   ```powershell
   .\.venv\Scripts\python.exe labs/lab00/prepare_data.py
   ```

3. **Use the base deployment route** (section 4). The facilitator provides a Managed Compute baseline; participants reuse its saved receipt.
4. **Score the base and inspect the prompted comparators** (sections 5–6): accuracy, macro-F1, invalid-label rate, latency and tokens. Comparator outputs are evaluation evidence only, never training labels.
5. **Submit one SFT job** (section 7) with your own team identifier. The harness refuses a billable submission unless both `--execute` and `--approve-billable` are set, so use them only after your facilitator approves the spend:[^lab00]

   ```powershell
   .\.venv\Scripts\python.exe -m fsi_ft sft submit --training-file data/lab00/train.jsonl --validation-file data/lab00/validation.jsonl --model gpt-oss-20b --training-type global --suffix fsi-lab00-intents-team01 --owner-task LAB00-TEAM01 --journal-dir outputs/submissions/lab00-team01 --execute --approve-billable
   ```

6. **Read status and telemetry** without waiting for the job (section 8):

   ```powershell
   .\.venv\Scripts\python.exe -m fsi_ft sft status '<your-job-id>'
   .\.venv\Scripts\python.exe -m fsi_ft sft events '<your-job-id>'
   .\.venv\Scripts\python.exe -m fsi_ft sft checkpoints '<your-job-id>'
   ```

   Continue with the facilitator's pre-trained tuned model. A falling validation loss does not establish improvement on the frozen test set.
7. **Score the tuned model on exactly the same contract** (section 10): same test set, label list, prompt and inference options.
8. **Build and read the evidence pack** (section 11) for both runs.
9. **Decide and preview cleanup** (section 12):

   ```powershell
   .\.venv\Scripts\python.exe -m fsi_ft cleanup --name '<your-tuned-deployment>'
   ```

   Add `--execute` only when your own deployment is no longer needed. To stop an unwanted job: `.\.venv\Scripts\python.exe -m fsi_ft sft cancel <job-id>`.

## FSI angle

**Woodgrove Bank's** contact center routes messages such as a lost card, a failed transfer or a fee question. A wrong intent sends the customer to the wrong team. Before funding a tuned router, Woodgrove scores its prompted model on a frozen set. When the tuned model's interval includes zero, the team records "keep prompting" and redirects the budget to the extraction workflow where Lab 1 shows a larger gap.

:::note[Coming in the Ignite 2026 update]
The update will make the live base-model scoring runnable from participant paths without maintainer-only tooling, and will state explicitly which comparator models each run uses.
:::

## Check your understanding

1. The tuned model scores 11 points lower, but 44 of its 300 answers are empty. What do you do before concluding it regressed?

<details><summary>Answer</summary>

Inspect the empty and invalid outputs, then apply one output-validation policy equally to both full evaluations. Never patch only the failed rows or read answers from reasoning text.

</details>

2. Why is the frozen test set never uploaded with the training data?

<details><summary>Answer</summary>

So the final comparison scores items neither model was trained on; otherwise the tuned score measures memorization.

</details>

3. Why is "no significant difference" a good outcome for this lab?

<details><summary>Answer</summary>

Lab 0 is a negative control. Showing that prompting is already close is the evaluate-first lesson, and it saves training and hosting costs.

</details>

[^lab00]: Workshop repository, [`docs/labs/lab00.md`](https://github.com/dhangerkapil/foundry-compute-finetuning/blob/8f1e51dc1040f1b9138317bfd23341af7e8b332f/docs/labs/lab00.md) and [`data/lab00/README.md`](https://github.com/dhangerkapil/foundry-compute-finetuning/blob/8f1e51dc1040f1b9138317bfd23341af7e8b332f/data/lab00/README.md).
[^b77paper]: Casanueva, Temčinas, Gerz, Henderson, Vulić, "Efficient Intent Detection with Dual Sentence Encoders", 2020: https://arxiv.org/abs/2003.04807
[^b77card]: PolyAI, BANKING77 dataset card: https://huggingface.co/datasets/PolyAI/banking77
[^ft-overview]: Microsoft Learn, Training in Microsoft Foundry: https://learn.microsoft.com/azure/foundry/fine-tuning/overview
[^cost]: Microsoft Learn, Manage fine-tuning costs in Microsoft Foundry: https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management
[^sold]: Microsoft Learn, Foundry Models sold by Azure, gpt-oss: https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure#gpt-oss
