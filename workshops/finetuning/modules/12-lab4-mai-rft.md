---
title: "Lab 4: MAI reinforcement fine-tuning for finance code repair"
sidebar_label: "Lab 4 MAI RFT"
sidebar_position: 12
---

# Lab 4: MAI reinforcement fine-tuning for finance code repair

**Format:** hands-on and demo · **Duration:** 60 minutes (Day 2) · **Track:** both tracks[^lab04]

## Learning objectives

- Explain **reinforcement fine-tuning (RFT)** with an executable **Python grader** that runs hidden tests.
- Calibrate a grader on correct, buggy, empty and malformed answers before any training.
- Keep three kinds of evidence apart: training **validation reward**, the tuned model's **pass@1** on frozen tasks, and a **frontier reference** that is a different model.
- Report honestly when the untuned base model cannot be deployed.
- Price an RFT run by **billed job-hours**, not by tokens or rows.

## What you build

A read-through of a bounded RFT experiment on Microsoft AI's `MAI-Code-1.1-Flash`, a preview model that Learn lists with RFT on the Global or Developer training tier and Global Standard serverless serving.[^ft-overview] You inspect the frozen repair tasks, test the grader, read the training receipts and the deployed scores, and price the run. Review mode reads saved evidence at no cost; training was done before the workshop.[^lab04]

**Files used (workshop repository):** notebook `labs/lab04/lab04_mai_code_repair.ipynb`; grader `grade()` and `evaluate()` in `labs/lab04/grader.py`; data pack built by `build()` in `labs/lab04/prepare_data.py` into `data/packs/mai-code-repair/`; bounded run `submit()` and `guard_once()` in `labs/lab04/run_t75.py`; report `build()` in `labs/lab04/report_t75.py`; cost lines `estimate_cost()` in `labs/lab04/evidence_pack.py`; model choice in `labs/lab04/model-config.json`.

## How it works

**Why it matters.** Finance teams maintain many small calculation functions for interest, fees and day counts. A repair that compiles but changes the result is worse than no repair. RFT with an executable grader rewards only repairs that pass hidden tests.[^lab04]

```mermaid
flowchart LR
  D[Frozen pack: 40 train, 10 validation, 20 test] --> G[Calibrate Python grader]
  G --> J[Bounded Developer RFT job]
  J --> V[Validation reward: training feedback only]
  J --> T[Tuned deployment, Global Standard]
  T --> S[Score 20 frozen tasks: pass@1, Wilson interval]
  F[Frontier reference, different model] --> S
  B[Untuned base deployment] -.->|not admitted| S
```

**The data and the grader.** The pack has 40 training, 10 validation and 20 untouched test tasks (10 ordinary, 10 realistic-style), all original workshop examples. The grader adds a small penalty for unnecessary edits; pass@1 records whether the first answer passes every hidden test. Returned code runs only in the lab's constrained evaluator.[^lab04]

**Design choices.** A Python grader that executes the hidden tests, rather than a model-graded code review. The Developer training tier, because its dated rate was USD 40 per job-hour against USD 80 for Global; the trade-off is that Developer jobs can be pre-empted and have no SLA. A wall-clock limit with an independent cancellation check, because queue time also uses the window. And the frontier model only as a reference, because a different model cannot show a fine-tuning gain.[^lab04][^cost]

**What the saved evidence shows.**[^lab04][^ev04]

- **No deployed base.** Both tested base-serving routes were refused: Global Standard for a feature gate, and Developer because that SKU is unsupported for this model. There is no untuned pass@1 score.
- **The first training attempt failed.** The service required an explicit Python-grader `pass_threshold`, returned no rewards or model, and reported 0.000 billed training hours.
- **One authorized corrective retry succeeded.** It added only `pass_threshold: 0.5`. The service reported 1.250 billed hours, a USD 50.00 estimate at the dated Developer rate (the invoice is unverified), and 21,308 trained tokens.
- **Validation reward fell,** from 0.8961 at step 0 to 0.7986 at step 5. These are means on 10 tasks with no paired test, so they show neither gain nor loss in quality.
- **Ceiling effect.** The tuned deployment passed 20 of 20 frozen tasks (Wilson 95% interval 83.9% to 100.0%), and so did the frontier reference. With both at 100% and no base score, the lab shows **no fine-tuning gain**.

**Round 2 is in progress.** A harder pack was tuned on a separate calibration split until the base model solved 11 of 20 tasks (0.549, inside a 0.3 to 0.6 target), then frozen. The harder tasks use about 15 times as many reasoning tokens, so the first training run, started on 13 December 2026, had its limit raised to 26 job-hours, about USD 1,040 at the Developer rate. Near its end the run failed with no error detail and the service retried it by itself; the time limit was extended to 52 hours after submission, before any test result existed, and when the retry logged no training step for 10 hours it was cancelled under a stall rule set in advance. It left no model. The identical recipe, with the same seed, was resubmitted on the Global training tier and started on 14 December; that is the run that will be evaluated. Results are not yet available, and whether a service retry resumes from a checkpoint is unverified.[^lab04][^cm04]

**Cost.** RFT is billed by job-hour, not trained tokens; a model grader would add inference charges, but this lab's Python grader does not. Tuned Global Standard hosting was USD 0.36 an hour and continues until the deployment is deleted.[^cm04][^cost]

## Steps

1. **Open the notebook in review mode** and read the evidence status:

   ```powershell
   .\.venv\Scripts\python.exe -m jupyterlab labs/lab04/lab04_mai_code_repair.ipynb
   ```

2. **Inspect the frozen tasks and the grader** (section 2). Keep `hidden_tests` and `reference_code` out of the messages sent to the model, and run known-correct, unchanged-buggy, empty and malformed candidates through the grader.
3. **Read the missing-base evidence** (section 3). Do not insert zero for the base or call the first validation reward an untuned score.
4. **Read the earlier compatibility probe** (section 4): a short Developer job with the Python grader was accepted and cancelled at once.
5. **Inspect the bounded Developer run** (section 5): tier, grader revision, 40 training rows, 10 validation rows and unchanged test hashes.
6. **Read validation feedback and the deployed after result** (section 6), ordinary and realistic cohorts beside the total.
7. **Price the experiment** (section 7), keeping training, grading, inference and hosting as separate lines. Use the service's billed hours, not elapsed time, and keep unknown values UNVERIFIED.
8. **Clean up and explain the result** (section 8). Confirm the job is terminal and any deployment you created is deleted.

## FSI angle

**Woodgrove Bank's** treasury engineering team keeps hundreds of small fee and interest functions and wants repairs a reviewer can trust, so it rewards only repairs that pass hidden tests. Round 1 taught it two things: build a test set hard enough that the untuned model fails some tasks, and confirm the base model can be served before paying for training.

:::note[Coming in the Ignite 2026 update]
The update will add a project **cost control** (preview) next to the lab's own spend limits. A cost control tracks spending or token usage of projects, deployments and agents and can alert or block new requests.[^costctl] Learn does not say that training jobs are counted, so whether a cost control can cap RFT spend is **unverified** until the update tests it. Round 2 results will be added beside round 1 when they are approved.
:::

## Check your understanding

1. Why is the first validation reward not an untuned base score?

<details><summary>Answer</summary>

Validation runs during training, after the model has started to update, and it is a mean reward on 10 validation tasks, not pass@1 on the frozen test set.

</details>

2. The tuned model and the frontier reference both pass 20 of 20 tasks. What can you claim?

<details><summary>Answer</summary>

Only that both pass these tasks. There is no base score, the frontier is a different model, and a 100% ceiling leaves no room to show a difference, so there is no fine-tuning gain to report.

</details>

3. Which costs continue after you close the notebook, and what stops them?

<details><summary>Answer</summary>

Hosting for a tuned deployment, and any unfinished training job. Delete the deployment and cancel the job by its saved ID; closing the notebook stops neither.

</details>

[^lab04]: Workshop repository, [`docs/labs/lab04.md`](https://github.com/dhangerkapil/foundry-compute-finetuning/blob/8f1e51dc1040f1b9138317bfd23341af7e8b332f/docs/labs/lab04.md).
[^ev04]: Workshop repository, [`evidence/lab04/scorecard.md`](https://github.com/dhangerkapil/foundry-compute-finetuning/blob/8f1e51dc1040f1b9138317bfd23341af7e8b332f/evidence/lab04/scorecard.md).
[^cm04]: Workshop repository, [`docs/labs/lab04-cost-model.md`](https://github.com/dhangerkapil/foundry-compute-finetuning/blob/8f1e51dc1040f1b9138317bfd23341af7e8b332f/docs/labs/lab04-cost-model.md).
[^ft-overview]: Microsoft Learn, Training in Microsoft Foundry (supported models): https://learn.microsoft.com/azure/foundry/fine-tuning/overview
[^cost]: Microsoft Learn, Manage fine-tuning costs in Microsoft Foundry: https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management
[^costctl]: Microsoft Learn, Cost controls overview (preview): https://learn.microsoft.com/azure/foundry/concepts/cost-controls
