---
title: "07 Safety and evaluation"
sidebar_label: "07 Safety and evaluation"
sidebar_position: 7
---

# 07 Safety and evaluation

**Duration:** 100 minutes · **Notebooks:** 26–29 · **SDK:** `anthropic` plus application-layer guardrails · **Runs:** your machine, against the Foundry inference endpoint[^1]

## Learning objectives

1. Treat free-text customer content as untrusted data, and know why delimiters are structure, not a security control.
2. Scan both sides of a request for PII, including the untrusted payload, and redact before logging.
3. Score grounding and citations against thresholds with a checker that normalises whitespace.
4. Handle refusals as a `stop_reason` on an HTTP `200`, and explain why safety for this path lives in the application.[^2]

## What you build

A set of application-layer checks around a consumer-banking complaint assistant: an injection screen, two-sided PII scanning and redaction, a grounding and citation scorer, and refusal handling.

## Notebooks and files

| Notebook | What it covers | Time |
| --- | --- | --- |
| [26-prompt-injection.ipynb](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/07-safety-and-evaluation/26-prompt-injection.ipynb) | Prompt injection in complaint triage | 30 min |
| [27-pii-and-redaction.ipynb](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/07-safety-and-evaluation/27-pii-and-redaction.ipynb) | PII redaction and two-sided input checks | 20 min |
| [28-grounding-and-citation-eval.ipynb](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/07-safety-and-evaluation/28-grounding-and-citation-eval.ipynb) | Grounding and citation evaluation | 30 min |
| [29-refusals-and-safe-completion.ipynb](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/07-safety-and-evaluation/29-refusals-and-safe-completion.ipynb) | Refusals and safe completion handling | 20 min |

Supporting files: [src/fsi_workshop/guardrails.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/src/fsi_workshop/guardrails.py), [config/eval-thresholds.yaml](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/config/eval-thresholds.yaml), [docs/08-safety-and-evaluation.md](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/docs/08-safety-and-evaluation.md) and the governance pack in [docs/governance/](https://github.com/dhangerkapil/foundry-claude-workshop/tree/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/docs/governance).

## How it works

**No built-in content filter on Claude deployments.** Foundry doesn't provide built-in content filtering for Claude models at deployment time, so Microsoft Learn advises configuring content safety during inference.[^3] The repo therefore implements controls in the application and teaches each one with a deliberate negative test.[^4]

**Untrusted content stays data.** Complaint text is written by a stranger. Wrapping it in delimiters gives the model a reliable boundary between operator instruction and customer text, but untrusted text can mention, close or imitate a delimiter. Passing four injection phrasings is a detection test, not evidence of general resistance.[^5]

**Scan both sides.** In regulated workflows the identifiers usually sit in the untrusted payload, not in the operator's instruction, so scanning only the user field can make a PII-heavy narrative look clean. Redaction helps logging and prompting; it doesn't prove the data is safe.[^6]

**Two grounding signals.** `grounded` checks that each quoted span really occurs in the source, after whitespace normalisation. A separate lexical-overlap guardrail is a crude smoke test over the prose answer; a low-overlap warning can coexist with fully grounded quotes and is a review signal, not proof of fabrication.[^7]

**Refusals are successes at the HTTP layer.** A refusal arrives as a `stop_reason` on a `200` response, so monitoring only HTTP errors misses it.[^8]

```mermaid
flowchart LR
    U["Complaint text<br/>(untrusted)"] --> PII["Two-sided PII scan<br/>and redaction"]
    PII --> INJ["Injection screen"]
    INJ --> M["Claude on Foundry"]
    M --> R{"stop_reason"}
    R -->|refusal| RF["Safe fallback"]
    R -->|end_turn| G["Grounding and<br/>citation scorer"]
    G --> O["Analyst note"]
```

## Steps

1. Run `26-prompt-injection.ipynb`: send four injection phrasings inside complaint text and record which are detected.
2. Run `27-pii-and-redaction.ipynb`: scan synthetic card, SSN, routing, phone and email shapes on both sides of the request, and redact before logging.
3. Run `28-grounding-and-citation-eval.ipynb`: draft analyst notes with source quotes and score `grounded` and the overlap guardrail separately against thresholds.
4. Run `29-refusals-and-safe-completion.ipynb`: run the provided refusal probe exactly as written, then a safe support request, and handle both by `stop_reason`.[^2]

## FSI angle

Woodgrove Bank's consumer-banking complaint queue ingests web-form narratives that include card numbers, account details and, occasionally, text that tries to instruct the assistant. Before an analyst sees a draft note, the application redacts identifiers on both sides, screens for injection, and only accepts notes whose quotes exist in the complaint. Refusals are logged and routed, not mistaken for empty answers.

:::note[Coming in the Ignite 2026 update]
This module keeps its application-layer controls. The new [Foundry evaluators](./13-foundry-evaluators.md) module adds managed evaluation on top: a Rubric evaluator scoring a Regulation E dispute response, built-in evaluators for safety and groundedness, and Agent Insights.[^9] The new [Governance](./14-governance.md) module adds Foundry guardrails for Claude agents.
:::

## Check your understanding

1. Your injection screen passes all four test phrasings. Is the assistant now injection-resistant?

   <details><summary>Answer</summary>

   No. It is a detection test on four phrasings. Real defence combines scoping, application-layer filtering, least-privilege tools and output handling.

   </details>

2. Why scan the complaint narrative and not only the user's question for PII?

   <details><summary>Answer</summary>

   Identifiers usually live in the untrusted payload. Scanning only the instruction field makes a narrative full of card and account numbers look clean.

   </details>

3. Your error-rate dashboard shows no failures, yet some customers got no answer. What might you be missing?

   <details><summary>Answer</summary>

   Refusals. They return HTTP `200` with a refusal `stop_reason`, so the application must check `stop_reason` and route those cases.

   </details>

[^1]: Repo [07-safety-and-evaluation/README.md](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/07-safety-and-evaluation/README.md).
[^2]: Repo notebook sources in [notebooks_src/07-safety-and-evaluation/](https://github.com/dhangerkapil/foundry-claude-workshop/tree/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/07-safety-and-evaluation).
[^3]: Microsoft Learn, [Claude models in Microsoft Foundry: Responsible AI considerations](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/claude-models#responsible-ai-considerations).
[^4]: Repo [README.md](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/README.md) (Claude capability coverage in Microsoft Foundry).
[^5]: Repo [notebooks_src/07-safety-and-evaluation/26-prompt-injection.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/07-safety-and-evaluation/26-prompt-injection.py).
[^6]: Repo [notebooks_src/07-safety-and-evaluation/27-pii-and-redaction.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/07-safety-and-evaluation/27-pii-and-redaction.py).
[^7]: Repo [notebooks_src/07-safety-and-evaluation/28-grounding-and-citation-eval.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/07-safety-and-evaluation/28-grounding-and-citation-eval.py).
[^8]: Repo [notebooks_src/07-safety-and-evaluation/29-refusals-and-safe-completion.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/07-safety-and-evaluation/29-refusals-and-safe-completion.py).
[^9]: Microsoft Learn, [Evaluate your AI agents](https://learn.microsoft.com/azure/foundry/observability/how-to/evaluate-agent) and [Rubric evaluators](https://learn.microsoft.com/azure/foundry/concepts/evaluation-evaluators/rubric-evaluators).
