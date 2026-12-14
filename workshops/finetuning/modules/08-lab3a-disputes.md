---
title: "Lab 3A: Dispute intake workflow (Track A)"
sidebar_label: "Lab 3A Disputes"
sidebar_position: 8
---

# Lab 3A: Dispute intake workflow (Track A)

**Format:** hands-on · **Duration:** 60 minutes (half of the 120-minute Lab 3 slot, Day 2) · **Track:** A, payments and capital markets[^lab03a]

## Learning objectives

- Put the Lab 1 **extractor** and the Lab 2 **coder** into a card-dispute intake pipeline.
- Separate the steps a model does, the steps fixed rules do, and the decisions that always stay with a person.
- Read **straight-through rate at fixed precision** and why it can honestly be 0%.
- Use **mixed runs** (tuned extractor only, tuned coder only) to see which step caused a change.
- Price each step and decide whether tuning it is worth the money.

## What you build

A five-step pipeline that turns a dispute bundle into a review ticket with regulatory clocks, flags, an evidence checklist and an owner. Nothing in the pipeline credits an account, refunds money, files a chargeback or denies a claim.[^lab03a]

**Files used (workshop repository):** notebook `labs/lab03a_disputes/lab03a_dispute_intake.ipynb`; rules in `labs/lab03a_disputes/rules.py` (`clocks()`, `regulation_for()`, `build_ticket()`); runner and shared steps in `labs/lab03_common/run.py` and `workflow.py`.

## How it works

**Why it matters.** A card dispute can start a regulatory clock. Under Regulation E (debit) the consumer's notice must arrive within 60 days of the statement, and the bank investigates within 10 business days or provisionally credits and takes up to 45 days (90 days in some point-of-sale cases).[^rege] Under Regulation Z (credit) the creditor acknowledges within 30 days and resolves within two complete billing cycles and no more than 90 days.[^regz] The model prepares the file; deadlines and outcomes stay with code and people.

```mermaid
flowchart LR
  B[Dispute bundle] --> I[1 Ingest: statement date from bank systems]
  I --> X[2 Extract, model: 12 fields, UNKNOWN if missing]
  I --> C[4 Code, model: dispute category or UNKNOWN]
  X --> R[3 Rules, fixed code: Reg E or Reg Z clocks, evidence checklist]
  C --> R
  R --> Q[5 Review queue, people: clocks, flags, owner]
```

**Design choices.** Fixed code computes the clocks from extracted dates, card type and category, because a deadline must be reproducible and traceable to a regulation paragraph. Bank-system facts such as the statement date come from ingest, never from a model guess. An invalid record goes to manual intake, and an unknown input raises a flag such as `CLOCK_UNKNOWN` rather than clearing one. When the category or merchant is unknown, the shorter deadline is the safe default. The timelines are teaching simplifications, not legal advice.[^lab03a]

**Straight-through at fixed precision.** A case goes straight through only if the extraction is valid, clock inputs are known, the code fits, and no escalation flag is raised. The straight-through rate counts only if the gate meets a 95% precision target fixed in advance; with fewer than 30 straight-through cases, precision cannot be judged and every case goes to a person.[^lab03a]

**What the saved evidence shows.** On the synthetic test set, the tuned extractor improved all-fields exact match by 31.4 points (95% interval +19.6 to +43.1). Critical fields, code accuracy and ticket correctness showed no significant difference, every interval on the 7 realistic cases included zero, and straight-through stayed at 0%.[^lab03a] The base ran on Managed Compute and the tuned steps on serverless, so this compares the model you can run before and after fine-tuning.

## Steps

The notebook runs the same commands; its cloud cells stay off until you set `LIVE = True`.

1. **Check the lab offline** (rules unit tests and an oracle run with gold inputs):

   ```powershell
   .\.venv\Scripts\python.exe -m unittest labs.lab03a_disputes.tests.test_rules labs.lab03b_settlement.tests.test_rules
   .\.venv\Scripts\python.exe -m labs.lab03_common.run score --lab 3a --run oracle --oracle --status "offline rules check"
   ```

2. **Ingest:** look at one case bundle and the system-supplied statement date.
3. **Extract:** read the base extraction against the 12-field schema.
4. **Rules:** read `clocks()` and `build_ticket()` and find one Reg E ticket's deadlines and flags (`LATE_NOTICE`, `CLOCK_UNKNOWN`, `FRAUD_REVIEW`).
5. **Code:** read code accuracy and invalid-label rate in the base scorecard.
6. **Route:** read the review queue.
7. **Compare base and tuned, step by step.** Live mode scores the `tuned`, `tuned-extract-only` and `tuned-code-only` runs with `labs.lab03_common.run score --lab 3a ...`; review mode reads the saved runs.
8. **Price each step and decide**, including tuned hosting.
9. **Clean up and self-check.**

## FSI angle

**Contoso Payments** handles debit and credit card disputes. Its analysts spend most of their time reading letters to find dates and amounts before an investigator can start. With the tuned extractor, more records are complete, but the end-to-end ticket is still not reliably correct, so straight-through stays at 0% and every case still gets a person. Contoso's decision: tune the extractor for analyst productivity, keep the coder prompted, and keep every clock in code.

:::note[Coming in the Ignite 2026 update]
The update will make the live workflow scoring runnable from participant paths without maintainer-only tooling.
:::

## Check your understanding

1. Why does fixed code, not the model, compute the Reg E deadline?

<details><summary>Answer</summary>

A deadline must be reproducible and traceable to a regulation paragraph. The model only supplies inputs such as dates and card type.

</details>

2. The tuned pipeline shows a straight-through rate of 0%. Is the lab broken?

<details><summary>Answer</summary>

No. Straight-through counts only when the gate meets the precision target fixed in advance; if it does not, every case goes to a person. That is an honest result.

</details>

3. What do mixed runs tell you that a full base-versus-tuned comparison cannot?

<details><summary>Answer</summary>

Which model step (extraction or coding) caused a change, so you can decide to tune one step and not the other.

</details>

[^lab03a]: Workshop repository, [`docs/labs/lab03a.md`](https://github.com/dhangerkapil/foundry-compute-finetuning/blob/8f1e51dc1040f1b9138317bfd23341af7e8b332f/docs/labs/lab03a.md).
[^rege]: Consumer Financial Protection Bureau, Regulation E, 12 CFR 1005.11 (procedures for resolving errors): https://www.consumerfinance.gov/rules-policy/regulations/1005/11/
[^regz]: Consumer Financial Protection Bureau, Regulation Z, 12 CFR 1026.13 (billing error resolution): https://www.consumerfinance.gov/rules-policy/regulations/1026/13/
