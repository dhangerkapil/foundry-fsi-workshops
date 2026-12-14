---
title: "03 Structured outputs"
sidebar_label: "03 Structured outputs"
sidebar_position: 3
---

# 03 Structured outputs

**Duration:** 110 minutes · **Notebooks:** 10–13 · **SDK:** `anthropic` · **Runs:** your machine, against the Foundry inference endpoint[^1]

## Learning objectives

1. See how far a prompt-only JSON contract gets, and why JSON-shaped text isn't a contract.
2. Use one tool as the output contract, force it with `tool_choice`, and validate `tool_use.input` against a JSON Schema.
3. Make enums and required fields fail closed, and feed validator errors back exactly once.
4. Run a validated extractor across a dataset with a visible budget guard, and measure schema pass rate and cost per record.[^2]

## What you build

A KYC risk-record extractor whose output a downstream queue can accept, plus the batch metrics a proof of concept needs before anyone trusts it.

## Notebooks and files

| Notebook | What it covers | Time |
| --- | --- | --- |
| [10-json-from-prompt.ipynb](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/03-structured-outputs/10-json-from-prompt.ipynb) | Prompt-only JSON and label drift | 20 min |
| [11-tool-schema-enforcement.ipynb](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/03-structured-outputs/11-tool-schema-enforcement.ipynb) | One tool as the contract, forced with `tool_choice` | 25 min |
| [12-enums-and-validation.ipynb](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/03-structured-outputs/12-enums-and-validation.ipynb) | Enums, required fields and one validation retry | 30 min |
| [13-batch-extraction.ipynb](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/03-structured-outputs/13-batch-extraction.ipynb) | Batch extraction with a budget guard | 35 min |

Supporting files: [data/schemas/kyc_customer_risk.schema.json](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/data/schemas/kyc_customer_risk.schema.json), [src/fsi_workshop/budget.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/src/fsi_workshop/budget.py) and the concept page [docs/04-structured-outputs.md](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/docs/04-structured-outputs.md).

## How it works

**Prompt-only JSON drifts.** `json.loads` succeeding only proves the text is syntactically JSON. On the reference resource, identical inputs produced both `billing_disputes_queue` and `billing_disputes` as route labels across runs: an output-contract defect, not a parsing one.[^3]

**A tool as the contract.** Define one tool whose `input_schema` is the record you want, and force it with `tool_choice={"type": "tool", "name": "record_kyc_risk"}`. Claude returns a `tool_use` block; you validate its `input` against the schema that lives with the dataset, so the prompt never carries a stale copy.[^4]

**Fail closed, retry once.** Enums and required fields turn free-form labels into values a queue can accept. When validation fails, the validator's errors go back to the model once. Unbounded retries turn a bad prompt into a cost loop, and a schema-valid record can still be the wrong business judgement.[^5]

**Measure the batch.** Run the extractor across the dataset with a visible spend ceiling, then report schema pass rate and cost per record. Schema pass rate is necessary but not sufficient: a PoC still needs analyst-labelled evaluation, injection tests, drift monitoring and a human-review rule for high-risk cases.[^6]

```mermaid
flowchart LR
    N["KYC narrative<br/>(untrusted data)"] --> T["messages.create<br/>tool_choice = record_kyc_risk"]
    T --> V{"Schema valid?"}
    V -->|yes| Q["Analyst queue"]
    V -->|no, first time| R["Retry with validator errors"]
    R --> V
    V -->|no, second time| H["Fail closed<br/>(route to a person in production)"]
```

## Steps

1. Run `10-json-from-prompt.ipynb`: ask for JSON with no schema and inspect label stability.
2. Run `11-tool-schema-enforcement.ipynb`: define the tool from `kyc_customer_risk.schema.json`, force it, validate the result, then unit-test the validator with a deliberately bad object.
3. Run `12-enums-and-validation.ipynb`: add enums and required fields, and wire one retry with validator feedback.
4. Run `13-batch-extraction.ipynb`: run the batch under the budget guard and record pass rate and per-record cost.[^2]

## FSI angle

Woodgrove Bank's onboarding team wants KYC files triaged into a review queue that accepts only `low`, `medium` or `high` risk plus searchable flags. The extractor's output lands in the queue only when it validates; a second failure routes the case to an analyst. The team's go/no-go pack reports schema pass rate, cost per record and the open items before production: labelled evaluation, injection testing and queue-owner sign-off.

:::note[Coming in the Ignite 2026 update]
- Microsoft Learn documents native structured outputs for Claude on Foundry: JSON outputs with `output_config.format` and strict tool use with `strict: true`.[^7] The re-verified compatibility matrix will reflect what works on Azure-hosted deployments, and the module will show where native enforcement replaces hand-written validation.
- A second scenario will extract first-notice-of-loss claim forms for Fabrikam Insurance.
:::

## Check your understanding

1. Your prompt-only extractor always returns parseable JSON. Why isn't that enough for a downstream queue?

   <details><summary>Answer</summary>

   Parseable JSON doesn't guarantee stable labels, complete fields or enum values the queue accepts. Labels drifted between `billing_disputes_queue` and `billing_disputes` on identical inputs.

   </details>

2. Why does the repo allow exactly one validation retry?

   <details><summary>Answer</summary>

   Each retry spends tokens and adds latency, and a persistently bad prompt would otherwise become an unbounded cost loop. After one failed retry the record fails closed; in a production design it would go to a person.

   </details>

3. The batch reaches a 100% schema pass rate. What does the PoC still need?

   <details><summary>Answer</summary>

   Analyst-labelled evaluation of correctness, prompt-injection tests, drift monitoring, queue-owner sign-off and a human-review rule for high-risk or low-confidence cases.

   </details>

[^1]: Repo [03-structured-outputs/README.md](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/03-structured-outputs/README.md).
[^2]: Repo notebook sources in [notebooks_src/03-structured-outputs/](https://github.com/dhangerkapil/foundry-claude-workshop/tree/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/03-structured-outputs).
[^3]: Repo [notebooks_src/03-structured-outputs/10-json-from-prompt.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/03-structured-outputs/10-json-from-prompt.py).
[^4]: Repo [notebooks_src/03-structured-outputs/11-tool-schema-enforcement.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/03-structured-outputs/11-tool-schema-enforcement.py).
[^5]: Repo [notebooks_src/03-structured-outputs/12-enums-and-validation.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/03-structured-outputs/12-enums-and-validation.py).
[^6]: Repo [notebooks_src/03-structured-outputs/13-batch-extraction.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/03-structured-outputs/13-batch-extraction.py).
[^7]: Microsoft Learn, [Claude models in Microsoft Foundry: Model capabilities](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/claude-models#model-capabilities).
