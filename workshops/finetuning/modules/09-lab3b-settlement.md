---
title: "Lab 3B: Settlement-exception intake workflow (Track A)"
sidebar_label: "Lab 3B Settlement exceptions"
sidebar_position: 9
---

# Lab 3B: Settlement-exception intake workflow (Track A)

**Format:** hands-on · **Duration:** 60 minutes (the other half of the Lab 3 slot, Day 2) · **Track:** A, payments and capital markets[^lab03b]

## Learning objectives

- Run the Lab 1 extractor and Lab 2 coder inside a securities settlement-exception pipeline.
- Explain why the firm's own trade and standing settlement instruction (SSI) records, not the model, define what should have settled.
- Check that a proposed **break reason** explains every observed difference before a ticket goes to a desk.
- Read step-by-step base versus tuned results, including schema validity on realistic messages.

## What you build

A pipeline that reads a custodian status message or email, compares it with the firm's expected instructions, proposes one of 43 original break reasons in eight families, and sends an **investigate-only** ticket to the desk that owns the break. Every ticket says `"action": "investigate only; no instruction or trade change"`. The pipeline never amends or cancels an instruction, changes a trade, or moves cash or securities.[^lab03b]

**Files used (workshop repository):** notebook `labs/lab03b_settlement/lab03b_settlement_intake.ipynb`; rules in `labs/lab03b_settlement/rules.py` (`system_data()`, `compare_fields()`); runner in `labs/lab03_common/run.py`; break reasons in `data/taxonomies/settlement_break_reasons.json`.

## How it works

**Why it matters.** A failed or pending settlement can cost fees and funding, and it needs a person on the right desk quickly. Operations staff read custodian messages, compare them with the firm's records and name the reason for the break.[^lab03b]

```mermaid
flowchart LR
  M[Status message or email] --> I[1 Ingest: expected instructions from firm records]
  I --> X[2 Extract, model: 13 fields, UNKNOWN if missing]
  I --> C[4 Code, model: break reason or UNKNOWN]
  X --> R[3 Rules, fixed code: compare PSET, counterparty BIC, quantity]
  C --> R
  R --> Q[5 Desk queue, people: investigate only]
```

**Design choices.** Expected place of settlement (PSET), counterparty BIC and quantity come from the firm's systems at ingest. Fixed code compares the fields exactly and repeatably. A break reason that does not explain every observed difference is not accepted, because it would send the ticket to the wrong desk. The message layouts imitate the *style* of SWIFT MT548 and ISO 20022 sese.024 status advice only; no standard's code-list text is copied.[^lab03b]

**Straight-through, gate precision and mixed runs** work as in [Lab 3A](./08-lab3a-disputes.md).

**What the saved evidence shows.** On the synthetic test set, the tuned pipeline improved critical-field extraction by 13.1 points (95% interval +2.0 to +24.2) and ticket correctness by 15.2 points (+4.0 to +27.3); code accuracy showed no significant difference. On the 7 realistic messages every interval included zero, and the tuned extractor gave a schema-valid answer for 4 of 7 (6 of 7 for the base). Straight-through stayed at 0%.[^lab03b] The realistic-set validity drop is exactly the kind of guard-metric warning [Reading the evidence](./03-reading-the-evidence.md) asks you to look for.

## Steps

1. **Check the lab offline:**

   ```powershell
   .\.venv\Scripts\python.exe -m unittest labs.lab03b_settlement.tests.test_rules
   .\.venv\Scripts\python.exe -m labs.lab03_common.run score --lab 3b --run oracle --oracle --status "offline rules check"
   ```

2. **Ingest:** look at one status message and the expected instructions.
3. **Extract:** turn the message into a 13-field record.
4. **Rules:** compare with the expected instructions using `compare_fields()`.
5. **Code:** propose the break reason and check it explains every difference.
6. **Route:** read the desk queues.
7. **Compare base and tuned, step by step** (saved `tuned`, `tuned-extract-only` and `tuned-code-only` runs).
8. **Price each step and decide.**
9. **Clean up and self-check.**

## FSI angle

**Contoso Payments'** custody operations team receives hundreds of pending-settlement messages a day. The tuned extractor gets more tickets to the right desk with the right differences on synthetic messages, but its schema validity drops on realistic custodian emails. Contoso keeps the base extractor as a fallback for invalid outputs and asks for a larger realistic sample before changing the desk process.

:::note[Coming in the Ignite 2026 update]
The update will make the live workflow scoring runnable from participant paths without maintainer-only tooling.
:::

## Check your understanding

1. Why doesn't the model decide what should have settled?

<details><summary>Answer</summary>

The firm's trade and SSI records are the source of truth. The model reads the custodian's message; fixed code compares it with the firm's records.

</details>

2. The tuned extractor improves synthetic ticket correctness but returns fewer schema-valid answers on realistic messages. What do you conclude?

<details><summary>Answer</summary>

The synthetic gain does not carry to realistic messages, and a guard metric got worse. Do not headline the synthetic result; collect more realistic items before deciding.

</details>

3. Why does every ticket say "investigate only"?

<details><summary>Answer</summary>

A wrong amendment or cancellation moves cash or securities. A person on the owning desk decides what to do.

</details>

[^lab03b]: Workshop repository, [`docs/labs/lab03b.md`](https://github.com/dhangerkapil/foundry-compute-finetuning/blob/8f1e51dc1040f1b9138317bfd23341af7e8b332f/docs/labs/lab03b.md).
