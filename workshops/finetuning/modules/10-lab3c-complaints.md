---
title: "Lab 3C: Complaint and regulatory-notice intake (Track B)"
sidebar_label: "Lab 3C Complaints"
sidebar_position: 10
---

# Lab 3C: Complaint and regulatory-notice intake (Track B)

**Format:** hands-on · **Duration:** 60 minutes (half of the 120-minute Lab 3 slot, Day 2) · **Track:** B, banking and insurance[^lab03c]

## Learning objectives

- Put the Track B **extractor** from Lab 1 and **coder** from Lab 2 into a complaint intake pipeline.
- Explain why possible regulatory notices are found by fixed rules on the original text, and why a model answer can never clear a flag.
- Read escalation-flag **recall and precision for each flag**, not only as one total.
- Keep a synthetic workflow gain apart from a realistic-case gain.
- Use **mixed runs** to see which step caused a change, then price each step.

## What you build

A pipeline that turns a complaint and its jurisdiction into a proposed review ticket: an extracted JSON record, a product and issue code, possible-notice flags, response clocks or `CLOCK_UNKNOWN`, and a simulated human queue. A person owns the investigation and any reply to the customer. The pipeline can prepare a fixed acknowledgement draft for review, but it never sends it and never promises an outcome or an unverified deadline.[^lab03c]

**Files used (workshop repository):** notebook `labs/lab03c_complaints/lab03c.ipynb`; rules in `labs/lab03c_complaints/rules.py` (`detect_notices()`, `response_clocks()`, `build_ticket()`); simulated receipt envelope from `labs/lab03_trackb/ingress.py` and `data/workflow/complaint-ingress.json`; runner in `labs/lab03_trackb/run.py`; mixed variants in `labs/lab03_trackb/compose.py`; coding prompts `data/prompts/b-code.complaint_us.system.txt` and `data/prompts/b-code.complaint_uk.system.txt`.

## How it works

**Why it matters.** A complaint can also be a formal notice of error that starts a legal clock. Under Regulation X, for example, a mortgage servicer acknowledges a notice of error within five days and generally responds within 30, with a possible 15-day extension; those days exclude legal public holidays, Saturdays and Sundays.[^regx][^m3] If intake misses the notice, the firm can miss the response. A model can read the letter and propose codes. The notice and clock checks must be repeatable and must never be cleared by a model answer.[^lab03c]

```mermaid
flowchart LR
  C[Complaint text and jurisdiction] --> N[Notice rules on original text, fixed code]
  E[Simulated receipt envelope] --> K[Response clocks or CLOCK_UNKNOWN]
  N --> K
  C --> X[Extract, model: JSON record, UNKNOWN if missing]
  C --> P[Code, model: product and issue or UNKNOWN]
  X --> T[Review ticket: flags only added, never cleared]
  P --> T
  K --> T
  T --> H[Person investigates and replies]
```

**Design choices.** Each choice names what it rejects.[^lab03c]

- **Notice flags come from fixed rules on the original text,** not from the model, so a model error cannot clear an escalation. Escalation only adds flags.
- **The receipt date comes from a separate frozen envelope** that imitates a mailroom record. A missing date gives UNKNOWN and `CLOCK_UNKNOWN`, never a date inferred from the letter.
- **The acknowledgement is a fixed draft for review,** because a model-written reply could promise an outcome or an unverified deadline.
- **UK clock applicability stays UNVERIFIED.** The UK coding lane uses selected categories from FCA PS25/19, which do not set one deadline for every UK complaint, so a UK complaint carries `fca_complaint_review`.[^fca]
- **Recall and precision are reported for each flag,** because one total can hide a missed rare flag, and flagging everything would score perfect recall.

**What the saved evidence shows.** The workflow uses 90 synthetic test complaints and 6 realistic stand-ins written by an agent, which are not human gold. The untuned `gpt-oss-20b` baseline ran on Managed Compute because its serverless base route was unsupported, and the tuned steps ran on serverless, so this compares the model you can run before and after fine-tuning.[^lab03c][^sold] On the synthetic split:[^ev3c]

| Measure | Base | Tuned | Paired difference (95% interval) | Reading |
|---|---:|---:|---|---|
| All fields exact | 0.0% | 82.2% | +82.2 (+73.3 to +90.0) | improvement |
| Critical fields exact | 0.0% | 84.4% | +84.4 (+76.7 to +91.1) | improvement |
| Code accuracy | 61.1% | 67.8% | +6.7 (-3.3 to +16.7) | no significant difference |
| Ticket exact reference agreement | 0/90 | 55/90 | +61.1 (+51.1 to +71.1) | improvement |

On the 6 realistic stand-ins, every interval includes zero: all-fields exact fell from 1/6 to 0/6 (-16.7, interval -50.0 to 0.0) and ticket agreement stayed at 0/6. Notice recall was 86/86 synthetic and 7/7 realistic flags in both runs; tuned flag precision was 90.5% and 63.6%. The mixed runs show where the ticket gain came from: the tuned extractor alone gave +55.6 (+45.6 to +65.6), the tuned coder alone gave no change.[^ev3c]

The ticket measure is exact reference agreement, not a human judgement, and the notice rules were developed while holdout text was visible, so their perfect recall is a diagnostic, not proof on untouched complaints.[^ev3c]

**Straight-through and cost.** The straight-through gate could not be judged (it needs at least 30 eligible cases), so every case stays in review at an assumed 8 minutes. The tuned extractor costs about USD 0.94 per 1,000 cases against USD 4.74 for the base, but assumed review labour is USD 8,000 per 1,000 cases. The repository's priced decision keeps the untuned base for this PoC on both model steps, because the realistic evidence does not show a gain.[^dec3c][^cost]

## Steps

The participant steps read saved runs and make no model calls.

1. **Check the workflow offline** (rule tests, then an oracle run with reference answers):

   ```powershell
   .\.venv\Scripts\python.exe -m pytest labs/lab03c_complaints/tests -q
   .\.venv\Scripts\python.exe -m labs.lab03_trackb.run score --lab 3c --run oracle --oracle
   ```

2. **Ingest:** read complaint `b-extract-realistic-0000` and its ingress entry. Metadata flags are for scoring only.
3. **Read the saved base run** in `evidence/lab03c/base/`.
4. **Inspect flags and clocks:** find `reg_e_error_notice`, `reg_z_billing_error_notice`, `reg_x_notice_of_error`, `fca_complaint_review` and `CLOCK_UNKNOWN`, and check that a failed extraction keeps its flags.
5. **Read coding and routing** in the `queue` and `reasons` fields.
6. **Compare base and tuned** from the saved answers:

   ```powershell
   .\.venv\Scripts\python.exe -m labs.lab03_trackb.run compare --lab 3c --before base --after tuned
   ```

7. **Build the mixed runs, then price each step and decide:**

   ```powershell
   .\.venv\Scripts\python.exe -m labs.lab03_trackb.compose --lab 3c --base base --tuned tuned
   .\.venv\Scripts\python.exe -m labs.lab03_trackb.run compare --lab 3c --before base --after tuned-extract-only
   .\.venv\Scripts\python.exe -m labs.lab03_trackb.run compare --lab 3c --before base --after tuned-code-only
   ```

8. **Clean up and self-check.** These steps create no cloud resources.

## FSI angle

**Fabrikam Insurance** runs one customer-relations team for its US and UK banking and insurance products. Some complaints are also notices of error under Reg E, Reg Z or Reg X, and a missed notice is a regulatory finding. Fabrikam keeps notice detection and clocks in code, reports recall and precision for every flag, and reads the tuned extractor's large synthetic gain beside its flat realistic result. Its decision: no tuning investment yet; first collect subject-matter-expert gold complaints and time real reviews.

:::note[Coming in the Ignite 2026 update]
The update will make the live workflow scoring runnable from participant paths without maintainer-only tooling.
:::

## Check your understanding

1. Can the coder clear a notice flag?

<details><summary>Answer</summary>

No. Fixed rules on the original text raise the flags, and escalation only adds flags. A model's code or extraction can never remove one.

</details>

2. The complaint letter mentions the date it was posted. Can that replace the receipt envelope?

<details><summary>Answer</summary>

No. The clock starts from a known system receipt date. If that date is missing, the ticket shows UNKNOWN and `CLOCK_UNKNOWN`, and a person reviews it.

</details>

3. Ticket agreement rose by 61 points on synthetic complaints and not at all on realistic ones. What do you report?

<details><summary>Answer</summary>

An improvement on the synthetic split and no significant difference on the realistic split, side by side. The synthetic gain is not evidence of a realistic-case gain.

</details>

[^lab03c]: Workshop repository, [`docs/labs/lab03c.md`](https://github.com/dhangerkapil/foundry-compute-finetuning/blob/8f1e51dc1040f1b9138317bfd23341af7e8b332f/docs/labs/lab03c.md).
[^ev3c]: Workshop repository, [`evidence/lab03c/scorecard.md`](https://github.com/dhangerkapil/foundry-compute-finetuning/blob/8f1e51dc1040f1b9138317bfd23341af7e8b332f/evidence/lab03c/scorecard.md).
[^dec3c]: Workshop repository, [`evidence/lab03c/decision.md`](https://github.com/dhangerkapil/foundry-compute-finetuning/blob/8f1e51dc1040f1b9138317bfd23341af7e8b332f/evidence/lab03c/decision.md).
[^m3]: Workshop repository, [`docs/concepts/03-governance-and-risk.md`](https://github.com/dhangerkapil/foundry-compute-finetuning/blob/8f1e51dc1040f1b9138317bfd23341af7e8b332f/docs/concepts/03-governance-and-risk.md).
[^regx]: Consumer Financial Protection Bureau, Regulation X, 12 CFR 1024.35 (error resolution procedures): https://www.consumerfinance.gov/rules-policy/regulations/1024/35/
[^fca]: Financial Conduct Authority, PS25/19: https://www.fca.org.uk/publication/policy/ps25-19.pdf
[^sold]: Microsoft Learn, Foundry Models sold by Azure, gpt-oss: https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure#gpt-oss
[^cost]: Microsoft Learn, Manage fine-tuning costs in Microsoft Foundry: https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management
