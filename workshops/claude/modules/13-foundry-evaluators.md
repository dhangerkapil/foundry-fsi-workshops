---
title: "13 Evaluate and improve Claude agents with Foundry evaluators (coming soon)"
sidebar_label: "13 Foundry evaluators (coming soon)"
sidebar_position: 13
---

# 13 Evaluate and improve Claude agents with Foundry evaluators (coming soon)

:::info[Planned module]
This module is planned for the Ignite 2026 update and has no notebooks yet. This page describes what it will teach and why.
:::

## What it will teach

Module 07 scores grounding and citations with local, application-layer checks. This module adds Foundry's managed evaluation so results are stored, comparable across versions and tied to your agents. You will:

1. Build an FSI reasoning evaluation set before choosing a model, and use it to pick a Claude model and effort level.
2. Run an agent-targeted evaluation against a Claude prompt agent with a Rubric evaluator as the primary measure.
3. Layer built-in evaluators for agent behaviour, quality and safety on top of the rubric.
4. Review insights from evaluation results and traces, and try the agent optimizer to propose and test improved configurations.

## Why it matters

**Write the test before you pick the model.** Anthropic's advice at Ignite 2026 was to define an automated check of what "good" means first, start on the most capable model, and step down only once your own evaluation still passes.[^1] Model choice and effort level are cost decisions a risk committee will ask you to justify with evidence.

**Rubrics express domain policy.** A Rubric evaluator scores responses against weighted dimensions, using a model as the judge, and Microsoft Learn recommends it as the primary measure of domain-specific agent quality and policy adherence, paired with built-in evaluators for safety, groundedness and tool use.[^2] Agent evaluations can target a Foundry prompt agent or a hosted agent, with acceptance thresholds set before release.[^3]

**From findings to fixes.** The agent optimizer evaluates a baseline, generates candidate configurations such as rewritten instructions, improved tool descriptions or different model selections, tests them on the same dataset and ranks them.[^4] A preview flow can target specific insights and report how many of them a candidate improves.[^5]

Whether a Claude deployment can act as the **judge** model for Foundry evaluators is unverified and will be tested. A Claude agent as the **target** of evaluation is the planned pattern.

### The FSI reasoning evaluation set

The module will include a small set of synthetic financial-services reasoning tasks, each built from several related tables with deliberate distractors and a reference answer outline. Typical tasks combine a claim, a policy schedule and a payments ledger, or a loan file and a covenant table, where the right answer requires ignoring irrelevant data. The set is used three ways:

- to compare Claude models and effort levels on the same tasks before choosing one (extending [05 Model behaviour](./05-model-behaviour.md));
- as the dataset for Rubric evaluation and optimizer runs in this module;
- as a regression gate when prompts, models or tools change.

```mermaid
flowchart LR
    E["FSI reasoning<br/>evaluation set"] --> M["Pick model and effort"]
    M --> A["Claude prompt agent"]
    A --> R["Rubric evaluator<br/>plus built-in evaluators"]
    R --> I["Insights"]
    I --> O["Agent optimizer<br/>(preview)"]
    O -->|"best candidate, after review"| A
```

## FSI angle

Fabrikam Insurance builds a claims-adjudication assistant. The rubric weights correct coverage decisions, citation of policy wording, and escalation of anything above the adjuster's authority. Woodgrove Bank applies the same approach to Regulation E dispute responses, scoring whether each response meets the required elements and timelines. Both teams keep the evaluation reports as evidence for model risk management.

## Related

- Lab: [LAB663: Build smarter AI systems with model router and agent optimizer](/labs/w4-lab663-model-router-optimizer)
- Earlier modules: [07 Safety and evaluation](./07-safety-and-evaluation.md), [09 Foundry Agent Service](./09-foundry-agent-service.md)
- [Responsible AI in financial services](/docs/responsible-ai-fsi)

## Check your understanding

1. Why build the evaluation set before choosing a Claude model?

   <details><summary>Answer</summary>

   So the model and effort choice is justified by evidence on your own tasks. You start on a capable model and step down only while the evaluation still passes.

   </details>

2. What does a Rubric evaluator give you that a built-in groundedness evaluator doesn't?

   <details><summary>Answer</summary>

   Custom, weighted dimensions that express your domain policy, for example coverage correctness or required escalation, applied consistently by a judge model. Built-in evaluators cover general safety, groundedness and tool use.

   </details>

[^1]: Microsoft Ignite 2026, [THRSP1158: Model Frontiers: Ask more of Claude in Foundry](https://ignite.microsoft.com/en-US/sessions/THRSP1158).
[^2]: Microsoft Learn, [Rubric evaluators](https://learn.microsoft.com/azure/foundry/concepts/evaluation-evaluators/rubric-evaluators).
[^3]: Microsoft Learn, [Evaluate your AI agents](https://learn.microsoft.com/azure/foundry/observability/how-to/evaluate-agent).
[^4]: Microsoft Learn, [What is the agent optimizer?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview).
[^5]: Microsoft Learn, [Fix insights with agent optimizer (preview)](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agents-from-insights).
