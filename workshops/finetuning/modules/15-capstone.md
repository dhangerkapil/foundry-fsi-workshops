---
title: "Capstone: Priced decision record and 12-week MVP plan"
sidebar_label: "Capstone"
sidebar_position: 15
---

# Capstone: Priced decision record and 12-week MVP plan

**Format:** team work, then readouts · **Duration:** 75 minutes, plus 30 minutes of readouts (Day 2) · **Track:** both tracks, one workflow per team[^capstone]

## Learning objectives

- Turn your lab evidence into a **decision for each workflow step**: keep the prompt, add retrieval, tune the extractor, tune the coder, or stop.
- Quote every number with its evidence file, its paired 95% interval and the realistic result beside it.
- Price a step as **cost per accepted record**, with review labour and hosting in view.
- Record risks and owners from the governance clinic.
- Write a 12-week MVP plan with success thresholds agreed before any results.

## What you build

One filled-in decision record per team, for one workflow, built from your own evidence packs rather than memory. Write "not measured" rather than guess. "Prompting is enough" is a valid result.[^capstone]

**Files used (workshop repository):** template `docs/capstone/decision-record.md`; worked example `docs/capstone/worked-example.md`; your team's `scorecard.md`, `cost_latency.md`, `decision.md` and `manifest.json` from Labs 1 to 3; the [Lab 5](./13-lab5-serving.md) break-even calculator.

## How it works

**The record has nine sections.**[^capstone]

1. **The problem:** workflow, owner, volume, today's cost and review minutes, what a wrong answer costs, and decisions the model must never make.
2. **The steps:** which steps a model might do. Rules stay in code, and people make every outcome decision.
3. **The baseline ladder:** prompt only, a larger prompted model as a comparator, retrieval, Agent Optimizer for agents, then fine-tuning, all on the same frozen test set. Climb only when a measured gap remains.
4. **Tuned results with confidence intervals:** one row per tuned step, tuned minus base on the same items.
5. **Cost per accepted record:** tokens, hosting, training, straight-through rate, review minutes, break-even and latency.
6. **Risks and owners**, from [M3](./14-m3-governance.md).
7. **A decision for each step,** the evidence that decides it, and what would change it.
8. **A 12-week MVP plan** with thresholds agreed in advance.
9. **Sign-off** by role.

```mermaid
flowchart LR
  E[Evidence packs from Labs 1 to 3] --> L[Baseline ladder]
  L --> R[Tuned results with paired intervals]
  R --> C[Cost per accepted record]
  G[M3 risks and owners] --> D
  C --> D[Decision for each step]
  D --> M[12-week MVP plan with thresholds agreed in advance]
```

**Design choices.** Claim an improvement only when the paired interval excludes zero. Always put the realistic result beside the synthetic one, because synthetic scores overstate quality. Keep two definitions apart: *accepted automatically* means a record went straight through with no correction; *accepted after review* means a person checked and fixed it if needed. Workshop numbers are smoke tests; an MVP decision needs 500 to 1,000 items and a margin agreed in advance.[^capstone]

**What the worked example shows.** The repository fills in the record for card-dispute intake (Track A) from the real Lab 3A evidence.[^worked]

| Step | Metric | Paired difference (95% interval) | n | Verdict |
|---|---|---|---:|---|
| Extract, own Lab 1 test | Record exact match | +27.7 (+20.7 to +34.7) | 300 | improvement |
| Code, own Lab 2 test | Accuracy | +20.0 (+14.7 to +25.3) | 300 | improvement |
| Extract, in the workflow | All 12 fields exact | +31.4 (+19.6 to +43.1) | 102 | improvement |
| Extract, in the workflow | Critical fields exact | +4.9 (-3.9 to +13.7) | 102 | no significant difference |
| Code, in the workflow | Accuracy | +2.0 (-5.9 to +8.8) | 102 | no significant difference |
| End to end | Ticket correct | +8.8 (-1.0 to +18.6) | 102 | no significant difference |

Three lessons follow. A step-level gain does not always survive the workflow: the coder gained 20 points on its own test set and 2 points, not significant, on dispute cases. Check run-to-run movement: a second run of the same base model moved critical fields by -7.8 (-14.7 to -1.0). And look for losses as well as gains: one field rose from 67.6% to 97.1% while another fell from 99.0% to 90.2%, and 3 tuned answers came back empty.[^worked]

**The price.** Straight-through was 0% in both runs, so every case is accepted after review. With an assumed 8 review minutes at an assumed USD 1.00 a minute, cost per accepted case was USD 8.00 for both base and tuned; model cost is small next to review labour. One training epoch cost USD 3.97 for the extractor and USD 7.65 for the coder, from service billing telemetry. A tuned deployment that stays up adds about USD 216 a month, and pays for itself only if it moves about 36 cases a month from review to a 2-minute confirmation; the measured number today is 0.[^worked]

**The decisions.** Tune the extractor as a PoC candidate. Keep the coder prompted and add retrieval of label definitions. Keep rules and queues as code. Do not switch on straight-through, because gate precision was 88.1%, below the 95% target.[^worked]

## Steps

1. **Copy the template** to a team file and pick one workflow.
2. **Fill sections 1 and 2** from your lab's scope and the [Lab 3](./08-lab3a-disputes.md) pipeline you ran.
3. **Fill the ladder and results** (sections 3 and 4) from your scorecards, with each paired interval and the realistic result.
4. **Price the workflow** (section 5) from `cost_latency.md` and the Lab 5 calculator, labelling every assumed number.
5. **Add the three risks and owners** from the governance clinic (section 6).
6. **Decide each step** (section 7), naming what would change the decision.
7. **Write the MVP plan and thresholds** (section 8): weeks 1 to 2 data access and 500 to 1,000 expert-labelled items; weeks 3 to 4 the baseline ladder; weeks 5 to 7 train, deploy on a supported route and score; weeks 8 to 9 safety evaluation and sign-offs; weeks 10 to 12 a shadow run with people deciding.
8. **Read out** the decision table and the thresholds in the readout session.

## FSI angle

**Contoso Payments'** disputes team presents the worked example to its head of card disputes, a model-risk reviewer and its data-protection officer. The extractor goes forward as a PoC candidate; the coder does not, because hosting it would cost about USD 216 a month for no measured gain in the workflow. The thresholds are agreed before week 1: a critical-fields lower bound above zero, at most 1% empty or invalid answers, 100% escalation-flag recall, and gate precision of at least 95% on 300 or more cases before any straight-through.

## Check your understanding

1. The coder improved by 20 points on its own test set but by 2 points, not significant, in the workflow. Which result decides the coder step?

<details><summary>Answer</summary>

The workflow result, because that is where the coder would run. A step-level gain that does not survive the workflow does not justify hosting a tuned coder.

</details>

2. Cost per accepted case is USD 8.00 for both base and tuned. Why might you still tune the extractor?

<details><summary>Answer</summary>

Because the tuned extractor reduces corrections, which can save review time once real reviews are timed. Until that is measured, the record says the value is fewer corrections, not fewer minutes.

</details>

3. Why must the MVP thresholds be agreed before week 1?

<details><summary>Answer</summary>

So they cannot be moved after the results are seen. A threshold chosen after the fact is not a test.

</details>

[^capstone]: Workshop repository, [`docs/capstone/decision-record.md`](https://github.com/dhangerkapil/foundry-compute-finetuning/blob/8f1e51dc1040f1b9138317bfd23341af7e8b332f/docs/capstone/decision-record.md).
[^worked]: Workshop repository, [`docs/capstone/worked-example.md`](https://github.com/dhangerkapil/foundry-compute-finetuning/blob/8f1e51dc1040f1b9138317bfd23341af7e8b332f/docs/capstone/worked-example.md) and [`evidence/lab03a/README.md`](https://github.com/dhangerkapil/foundry-compute-finetuning/blob/8f1e51dc1040f1b9138317bfd23341af7e8b332f/evidence/lab03a/README.md).
