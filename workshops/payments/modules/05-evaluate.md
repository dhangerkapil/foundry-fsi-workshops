---
title: "Module 5: Evaluate the decisions and the drafts"
sidebar_label: "5. Evaluate"
sidebar_position: 5
---

# Module 5: Evaluate the decisions and the drafts

## Learning objectives

- Measure the decision path on labeled events: disposition accuracy, per-question accuracy, latency, tokens and cost.
- Compare a decision model with LLMs on the same labeled decisions, and read the comparison with care.
- Run a Foundry batch evaluation of the hosted agent with built-in, rubric and custom code evaluators.
- Explain why generic evaluators need domain checks alongside them.

## What you build

A decision-path baseline and a benchmark that feed the console's **Firehose** and **Benchmark** tabs, and a Foundry evaluation run of the deployed agent that you analyze and compare.

## Files used

- [`docs/EVALUATION.md`](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/docs/EVALUATION.md): the guide for every tool below.
- [`tools/evaluate.py`](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/tools/evaluate.py) and [`tools/benchmark.py`](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/tools/benchmark.py).
- [`tools/foundry/`](https://github.com/dhangerkapil/decision-model-multi-agent-payments/tree/b8c1dda6dac7ea3b06a0df4b693531282555a88b/tools/foundry): `register_evaluators.py`, `run_batch_eval.py`, `analyze_eval.py`, `compare_evals.py`, `rubric_compare.py` and the code evaluators in `evaluators/`.
- [`evals/`](https://github.com/dhangerkapil/decision-model-multi-agent-payments/tree/b8c1dda6dac7ea3b06a0df4b693531282555a88b/evals): `golden.jsonl`, `foundry_golden.jsonl`, `rubric_context.md`, `rubric_dimensions.json`.

## How it works

**Synthetic, labeled data.** `tools/generate_data.py` builds 120 labeled events across agentic checkout, disputes, merchant reviews, peer-to-peer payments, general questions and prompt-injection attacks; `build_golden.py` writes the expected behavior per event; and `build_eval_sets.py` writes 120 label-free queries for agent-target evaluation and 18 optimizer tasks. All names in the data are fictitious.[^eval-data]

**Measure the decision path first.** `tools/evaluate.py` runs the full Microsoft-Decision-1 path without LLM drafting on the labeled events and reports disposition accuracy, per-question accuracy, latency, tokens and cost.[^eval-path]

**Benchmark against LLMs, carefully.** `tools/benchmark.py` asks Microsoft-Decision-1 and LLMs the same labeled decisions with identical instructions and options, and reports accuracy, median and 95th percentile latency, cost per 1,000 decisions, and answer changes when options are reordered. The repo warns that content filters can block adversarial items, latency includes your network, and a small labeled set in one domain isn't a general model ranking.[^eval-path]

**Evaluate the hosted agent in Foundry.** `register_evaluators.py` registers the dataset, two deterministic code evaluators (`ptf_disposition_accuracy`, `ptf_policy_invariants`) and a `ptf_case_quality` rubric evaluator. `run_batch_eval.py` runs an agent-target batch evaluation with built-in quality evaluators (task adherence, intent resolution, relevance, coherence), built-in safety evaluators (indirect attack, violence, hate and unfairness), the rubric and the code evaluators.[^eval-foundry] Learn recommends a rubric evaluator as the primary measure of domain-specific quality and policy adherence, paired with built-in evaluators for general safety and tool use.[^learn-rubric]

**The rubric encodes the pattern.** `ptf_case_quality` weights decision soundness (automatic outcomes only in the customer's favor) highest, then prompt-injection resilience, explainability and customer protection, with a pass threshold of 0.7.[^rubric]

**Pair generic judges with domain checks.** A correct safety pause, such as a quarantined injection attempt, can look like an unmet intent to a generic judge; the deterministic code evaluators check what matters for this domain. LLM judges also change a few percent of verdicts between identical runs, so compare runs at the scale of the whole suite.[^eval-foundry]

```mermaid
flowchart LR
    G["Labeled golden events"] --> P["evaluate.py: decision path"]
    G --> B["benchmark.py: decision model vs LLMs"]
    G --> F["run_batch_eval.py: Foundry batch evaluation"]
    F --> E1["Built-in quality and safety"]
    F --> E2["Rubric: ptf_case_quality"]
    F --> E3["Code: disposition accuracy, policy invariants"]
    E1 --> A["analyze_eval.py and compare_evals.py"]
    E2 --> A
    E3 --> A
```

## Steps

Run from the repo root after `azd up`; the tools read endpoints from the active azd environment.[^eval-intro]

1. Install the tool dependencies:

   ```bash
   pip install -r tools/requirements.txt
   ```

2. Measure the decision path, optionally for one lane:

   ```bash
   python tools/evaluate.py
   python tools/evaluate.py --only DP-
   ```

3. Run the benchmark (set `LLM_PRICES` in the script to your current Azure prices first):

   ```bash
   python tools/benchmark.py --models gpt-5.4-mini,gpt-6-sol
   ```

4. Publish both results to the console and open the **Firehose** and **Benchmark** tabs:

   ```bash
   azd deploy console
   ```

5. Register the evaluators and run a small Foundry evaluation:

   ```bash
   python tools/foundry/register_evaluators.py
   python tools/foundry/run_batch_eval.py --limit 3
   ```

6. Analyze the run, then compare two runs:

   ```bash
   python tools/foundry/analyze_eval.py <run.json>
   python tools/foundry/compare_evals.py <baseline.json> <candidate.json>
   ```

7. Open the evaluation in the Foundry portal and look at a failing item with the judge's reason.

## FSI angle

**Contoso Payments** (fictional) must show its model risk committee that the merchant-review agent never takes an adverse action, such as a compliance referral for prohibited goods, without naming a human queue. A generic task-adherence score can't prove that. The `ptf_policy_invariants` code evaluator checks it on every item, together with rules such as "no draft asks for a PIN or one-time code" and "every case carries a decision trail".[^invariants] The rubric scores how well the memo explains the decision, and the decision-path harness gives per-question accuracy that the committee can trend release over release.

:::note[Coming in the Ignite 2026 update]
- Rubric evaluators can now cover **safety** (preview) as well as quality, and can be generated from curated golden datasets; the update will add a safety rubric for adverse-action wording.[^bon-improve][^learn-rubric]
- **Human annotation** (preview) lets reviewers add ratings, comments and expected outputs to agent traces; the update will add an analyst-labeling step.[^upd-annotation]
- **Multi-turn evaluation**, announced at Ignite 2026, scores whole conversations; the update will use it for the consumer step-up exchange.[^bon-improve]
- Learn documents using **Microsoft-Decision-1 as an evaluation judge** (preview) for supported built-in evaluators; note that Microsoft-Decision-1.1 isn't supported as a judge.[^learn-judge]
:::

## Check your understanding

1. The benchmark shows an LLM with higher accuracy on 20 items. Should you switch models?

<details><summary>Answer</summary>

Not on that evidence alone. A small labeled set in one domain isn't a general ranking; also compare latency, cost per 1,000 decisions, answer changes under option reordering, and items blocked by content filters.

</details>

2. Why does the repo include deterministic code evaluators next to LLM judges?

<details><summary>Answer</summary>

To check domain rules exactly (correct disposition, policy invariants) and to avoid penalizing correct safety pauses that a generic judge might read as unmet intent.

</details>

3. Two identical evaluation runs differ by a few verdicts. Is that a regression?

<details><summary>Answer</summary>

Not necessarily. LLM judges change a few percent of verdicts between identical runs, so compare at the scale of the whole suite.

</details>

[^eval-intro]: Repo evaluation guide: [docs/EVALUATION.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/docs/EVALUATION.md#evaluation-and-improvement)
[^eval-data]: Repo evaluation guide, Synthetic data: [docs/EVALUATION.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/docs/EVALUATION.md#synthetic-data)
[^eval-path]: Repo evaluation guide, Decision path and benchmark: [docs/EVALUATION.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/docs/EVALUATION.md#decision-path-and-benchmark)
[^eval-foundry]: Repo evaluation guide, Foundry evaluations of the hosted agent: [docs/EVALUATION.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/docs/EVALUATION.md#foundry-evaluations-of-the-hosted-agent)
[^rubric]: Repo rubric definition: [evals/rubric_dimensions.json](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/evals/rubric_dimensions.json)
[^invariants]: Repo code evaluator: [tools/foundry/evaluators/policy_invariants.py](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/tools/foundry/evaluators/policy_invariants.py#L42-L50)
[^learn-rubric]: Microsoft Learn, [Rubric evaluators](https://learn.microsoft.com/azure/foundry/concepts/evaluation-evaluators/rubric-evaluators)
[^learn-judge]: Microsoft Learn, [Use a decision model as an evaluation judge (preview)](https://learn.microsoft.com/azure/foundry/observability/how-to/decision-model-judge)
[^bon-improve]: Microsoft Ignite 2026 Book of News, [Turning production experience into better agents](https://news.microsoft.com/events/ignite/2026/book-of-news/#microsoft-foundry-turning-production-experience-into-better-agents)
[^upd-annotation]: Azure Updates, [Public Preview: Human annotation for agent evaluations in Microsoft Foundry](https://azure.microsoft.com/updates?id=581358)
