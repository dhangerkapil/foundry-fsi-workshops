---
title: "Lab 3D: Claims and submission intake (Track B)"
sidebar_label: "Lab 3D Claims and submissions"
sidebar_position: 11
---

# Lab 3D: Claims and submission intake (Track B)

**Format:** hands-on · **Duration:** 60 minutes (the other half of the Lab 3 slot, Day 2) · **Track:** B, banking and insurance[^lab03d]

## Learning objectives

- Run the Track B extractor and coder on two document types: a **first notice of loss (FNOL)** and a **commercial submission**.
- Explain why completeness checks are fixed code, and why missing facts stay UNKNOWN.
- Keep a prompted, untuned **appetite recommendation** separate from the steps you fine-tune.
- See how an invented value in an extraction can hide a missing fact from a fixed rule.
- Compare base and tuned steps while holding the advisory step's answers fixed.

## What you build

A pipeline that prepares a review ticket for each FNOL or submission: an extracted JSON record, completeness and source-evidence checks, a proposed peril or line-of-business code, and, for submissions, an advisory appetite recommendation. Every case goes to a person. Coverage, liability, pricing and payment decisions stay outside the lab.[^lab03d]

**Files used (workshop repository):** notebook `labs/lab03d_claims/lab03d.ipynb`; rules in `labs/lab03d_claims/rules.py` (`completeness()`, `source_references()`, `build_ticket()`); appetite step in `labs/lab03d_claims/appetite.py` (`reference()`, `evaluate()`, `apply()`) with `labs/lab03d_claims/appetite-guideline.md`; schemas `data/schemas/b-extract.fnol.schema.json` and `data/schemas/b-extract.submission.schema.json`; original taxonomies `data/taxonomies/perils.json` and `data/taxonomies/lines_of_business.json`; runner `labs/lab03_trackb/run.py` and `labs/lab03_trackb/compose.py`.

## How it works

**Why it matters.** Claims and underwriting teams receive loss reports and broker submissions in many layouts. Before a person can act, someone must find the key facts, spot what is missing and send the case to the right reviewer. That intake work is repetitive and error-prone. A model can prepare it; a person still makes every insurance decision.[^lab03d]

```mermaid
flowchart LR
  I[FNOL or submission] --> X[Extract, model: JSON record, UNKNOWN if missing]
  X --> R[Completeness and source checks, fixed code]
  I --> C[Code, model: peril or line of business]
  I --> A[Appetite, prompted untuned model, submissions only]
  R --> T[Review ticket: queue, flags, reasons]
  C --> T
  A --> T
  T --> H[Person decides coverage, liability, payment]
```

**Design choices.** Each choice names what it rejects.[^lab03d]

- **Completeness is fixed code.** `completeness()` lists missing required facts and contradictions and has unit tests. Asking the model whether a case is complete was rejected, because that answer cannot be tested against the required-field list.
- **Missing facts stay UNKNOWN.** The case metadata is the scoring reference, not evidence the model may see, so gaps are never filled from it.
- **The appetite step stays a fixed prompt on an untuned model.** Its guideline is an original teaching assumption, not an insurer's policy. Recommendations are limited to `request_information`, `refer` or `manual_review`; the answer can only add review reasons and can never clear a rule flag or approve a case.
- **The tuned comparison reuses the exact saved base appetite answers.** Fresh samples could change the ticket score and hide or invent an extractor or coder difference. The runner checks hashes before it imports them.
- **Source evidence uses literal spans only.** The FNOL schema has one `page_ref`; the submission schema has no model-produced page references, and derived totals have no literal span. So the lab does not prove field-by-field grounding for submissions.

**What the saved evidence shows.** The synthetic test split has 75 FNOLs and 75 submissions; the realistic split has 5 of each, written by an agent and not human gold. As in Lab 3C, the untuned baseline ran on Managed Compute and the tuned steps on serverless.[^lab03d] On the synthetic split:[^ev3d]

| Measure | Base | Tuned | Paired difference (95% interval) | Reading |
|---|---:|---:|---|---|
| All fields exact | 85/150 | 142/150 | +38.0 (+29.3 to +46.7) | improvement |
| Code accuracy | 138/150 | 145/150 | +4.7 (+0.7 to +8.7) | improvement |
| Ticket exact reference agreement | 73/150 | 129/150 | +37.3 (+28.7 to +46.0) | improvement |

On the 10 realistic stand-ins, ticket agreement stayed at 5/10, with an interval of -40.0 to +40.0: no significant difference. Extraction stayed at 5/10 and coding at 10/10.[^ev3d] A repeat of the untuned deployment moved synthetic ticket agreement by only +2.7 (-6.7 to +11.3), so the synthetic gain is larger than run-to-run noise.

**Fixed rules depend on their inputs.** In the saved base run, three submissions missed the `COMPLETENESS_REVIEW` flag: the extractor supplied a numeric `largest_single_loss` where the reference was UNKNOWN, so the rule never saw the gap. All three still reached a person, but not the intake-exception queue. Review-flag recall was 11 of 13 synthetic and 4 of 5 realistic for the base, and 12 of 13 and 5 of 5 for the tuned run, which also added two extra flags.[^lab03d][^ev3d]

**Straight-through and cost.** Straight-through at the 95% precision target was 0% on the synthetic split and could not be judged on the realistic split, which has fewer than 30 eligible cases. Both runs keep an assumed 10 review minutes per case. At an assumed 10,000 cases a day, the tuned extractor and coder cost about USD 0.95 and USD 0.83 per 1,000 cases, against USD 4.74 each for the base, while assumed review labour is USD 10,000 per 1,000 cases. The repository's priced decision keeps the untuned base for this PoC on both model steps, keeps the appetite step prompted, and never tunes it.[^dec3d][^cost]

## Steps

The participant steps read saved runs and make no model calls.

1. **Check the workflow offline:**

   ```powershell
   .\.venv\Scripts\python.exe -m pytest labs/lab03d_claims/tests -q
   .\.venv\Scripts\python.exe -m labs.lab03_trackb.run score --lab 3d --run oracle --oracle
   ```

2. **Ingest:** read one `fnol` item and submission `b-extract-test-0000` in `data/packs/b-extract/test.jsonl`, then the two schemas.
3. **Read the saved base pipeline and appetite answers** in `evidence/lab03d/base/`.
4. **Read completeness and source evidence:** find a complete case, one with UNKNOWN fields and one with inconsistent values.
5. **Evaluate coding and appetite:** read the peril and line-of-business prompts, the appetite guideline and `appetite.py`. Reject any output that contains an accept, deny, coverage or payment decision.
6. **Inspect the simulated queues,** including the three base cases that missed `COMPLETENESS_REVIEW`.
7. **Compare base and tuned:**

   ```powershell
   .\.venv\Scripts\python.exe -m labs.lab03_trackb.run compare --lab 3d --before base --after tuned
   ```

8. **Build the mixed runs, then price each step and decide:**

   ```powershell
   .\.venv\Scripts\python.exe -m labs.lab03_trackb.compose --lab 3d --base base --tuned tuned
   .\.venv\Scripts\python.exe -m labs.lab03_trackb.run compare --lab 3d --before base --after tuned-extract-only
   .\.venv\Scripts\python.exe -m labs.lab03_trackb.run compare --lab 3d --before base --after tuned-code-only
   ```

9. **Clean up and self-check.** These steps create no cloud resources.

## FSI angle

**Fabrikam Insurance's** claims desk receives FNOLs by email and web form, and its commercial underwriting team receives broker submissions with loss runs attached. The tuned extractor gets far more synthetic records fully right, but the realistic result is flat and one base failure shows how an invented number can hide a missing loss figure. Fabrikam treats any invented value as a defect, keeps completeness in code, keeps the appetite guideline prompted and human-reviewed, and asks for real, expert-labelled cases before funding the tuned steps.

:::note[Coming in the Ignite 2026 update]
The update will make the live workflow scoring runnable from participant paths without maintainer-only tooling.
:::

## Check your understanding

1. Is a complete FNOL an approved claim?

<details><summary>Answer</summary>

No. Completeness only prepares intake work. Coverage, liability and payment decisions stay with people and outside the lab.

</details>

2. Why does the tuned comparison reuse the base run's exact appetite answers?

<details><summary>Answer</summary>

So that fresh samples from the untuned advisory model cannot create or hide a difference that belongs to the extractor or coder. Only the tuned steps change.

</details>

3. A fixed completeness rule missed a missing loss figure. How can that happen?

<details><summary>Answer</summary>

The rule reads extracted fields. The extractor supplied a number where the document had none, so the rule saw no gap. Fixed rules are only as good as their inputs.

</details>

[^lab03d]: Workshop repository, [`docs/labs/lab03d.md`](https://github.com/dhangerkapil/foundry-compute-finetuning/blob/8f1e51dc1040f1b9138317bfd23341af7e8b332f/docs/labs/lab03d.md).
[^ev3d]: Workshop repository, [`evidence/lab03d/scorecard.md`](https://github.com/dhangerkapil/foundry-compute-finetuning/blob/8f1e51dc1040f1b9138317bfd23341af7e8b332f/evidence/lab03d/scorecard.md).
[^dec3d]: Workshop repository, [`evidence/lab03d/decision.md`](https://github.com/dhangerkapil/foundry-compute-finetuning/blob/8f1e51dc1040f1b9138317bfd23341af7e8b332f/evidence/lab03d/decision.md).
[^cost]: Microsoft Learn, Manage fine-tuning costs in Microsoft Foundry: https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management
