---
title: "Lab 2 variant: Learn from an exact-code reward (RFT)"
sidebar_label: "Lab 2 RFT variant"
sidebar_position: 7
---

# Lab 2 variant: Learn from an exact-code reward (RFT)

**Format:** demo, Engineer path · **Duration:** about 30 minutes, inside the Lab 2 slot · **Status:** preview model; offline exercise plus saved evidence[^preview]

## Learning objectives

- Explain **reinforcement fine-tuning (RFT)**, a **grader** and a **reward**.
- Write and test an exact-code Python grader offline.
- Read RFT training telemetry without mistaking it for a held-out result.
- Report an incomplete preview run honestly.

## What you build

Offline only: RFT-format training and validation files prepared from the Lab 2 Track A coding pack, a manifest, and a tested exact-code grader. The notebook does not upload files, submit jobs or deploy a model.

**Files used (workshop repository):** notebook `labs/lab02/lab02_preview_rft.ipynb`; `prepare()` and `grade()` in `labs/lab02/preview_rft.py`.

## How it works

**RFT in one paragraph.** In RFT the model generates responses, a grader scores them, and "training uses those scores to update the model." RFT fits when "multiple solutions are possible, and you can reliably score their quality."[^rft][^ft-overview] Learn's grader types are string comparison, text similarity, model grader, Python grader and multi-grader.[^rft]

**The grader here.** The reward is 1 for exactly the correct code in a valid JSON object and 0 otherwise. A deterministic Python check is used instead of a model judge, because the task has one right answer that code can check exactly. Malformed answers get zero, because the downstream system needs the exact JSON shape.[^preview]

**The model.** Learn lists `gpt-oss-120b` as a preview Managed Training model that supports SFT and RFT, trains on Global or Developer, and serves on Managed Compute only.[^ft-overview] The untuned `gpt-oss-120b` is the baseline; the SFT `gpt-oss-20b` from Lab 2 is a different model and cannot isolate the effect of RFT.[^preview]

**Billing.** RFT with Managed Training is billed by training time, with model-grader tokens billed separately; queue time and preprocessing are not billed, and when combined training and grading costs reach the service's per-job spending limit, training pauses with a deployable checkpoint.[^cost]

```mermaid
flowchart LR
  P[a-code pack: train and validation] --> R[prepare: prompt and reference rows]
  R --> F[RFT files, grader and manifest]
  G[grade: exact-code reward 1 or 0] --> J
  F --> J[RFT job in Microsoft Foundry]
  J --> A{Adapter produced?}
  A -- yes --> S[Serve on Managed Compute, score 300 test and 20 realistic]
  A -- no --> X[Report incomplete: no RFT result claimed]
```

**What the saved evidence shows.** The repository's pilot RFT job was **cancelled without a trained adapter**; the service had estimated about 15 hours for the run, well beyond the bounded window. An earlier attempt failed preprocessing because "System messages are not supported in 'reinforcement' examples", which the repository addresses with a training-only single-user message format. There is therefore **no completed RFT comparison**, and the lab says so.[^preview] The saved reward curve shows that training ran; it does not replace frozen-test scores.

## Steps

1. **Open the notebook and inspect the frozen data:**

   ```powershell
   .\.venv\Scripts\python.exe -m jupyterlab labs/lab02/lab02_preview_rft.ipynb
   ```

2. **Prepare the RFT files offline:**

   ```powershell
   .\.venv\Scripts\python.exe -m labs.lab02.preview_rft --output-dir outputs/lab02/preview/notebook/trackA
   .\.venv\Scripts\python.exe -m labs.lab02.preview_rft --output-dir outputs/lab02/preview/notebook/trackA-user-v2 --message-format single-user
   ```

3. **Try the exact-code grader** on correct, wrong and malformed answers.
4. **Read the baseline and calibration evidence** for the untuned `gpt-oss-120b`.
5. **Read the saved reward curve and the stopped job** (training telemetry only).
6. **Compare only after an adapter is served and scored** on all 300 frozen test rows and 20 realistic rows, with a paired 95% interval.
7. **Clean up and keep the receipts.**

## FSI angle

**Contoso Payments** codes merchant descriptors to one of 282 merchant category codes. Each case has exactly one correct code, which makes it a natural RFT target: an exact-match reward cannot be gamed by verbose or partially right answers. Contoso's engineering lead budgets for multi-hour preview runs on Developer capacity and agrees in advance that a cancelled run is reported as "incomplete", not as a failure of RFT.

:::note[Coming in the Ignite 2026 update]
The update will re-run the variant when preview capacity allows a completed adapter, and will show the served adapter's paired comparison if one becomes available.
:::

## Check your understanding

1. Why use a Python exact-match grader instead of a model grader here?

<details><summary>Answer</summary>

The task has one deterministic right answer that code can check exactly. A model grader adds cost and its own errors without adding information.

</details>

2. The reward curve rises during training. Can you claim an improvement?

<details><summary>Answer</summary>

No. Reward is training telemetry; Learn warns that rising reward doesn't establish better task performance if the model exploits the grader. Only a served adapter scored on the frozen test set establishes a result.

</details>

3. Why is the untuned `gpt-oss-120b`, not the tuned `gpt-oss-20b`, the baseline?

<details><summary>Answer</summary>

A comparison must use the same base model; a different model cannot isolate the effect of RFT.

</details>

[^preview]: Workshop repository, [`docs/labs/lab02-preview.md`](https://github.com/dhangerkapil/foundry-compute-finetuning/blob/8f1e51dc1040f1b9138317bfd23341af7e8b332f/docs/labs/lab02-preview.md).
[^rft]: Microsoft Learn, Fine-tune a model with reinforcement fine-tuning: https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning
[^ft-overview]: Microsoft Learn, Training in Microsoft Foundry: https://learn.microsoft.com/azure/foundry/fine-tuning/overview
[^cost]: Microsoft Learn, Manage fine-tuning costs in Microsoft Foundry: https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management
