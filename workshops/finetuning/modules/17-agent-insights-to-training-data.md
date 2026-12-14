---
title: "From agent insights to training data (coming soon)"
sidebar_label: "Agent insights to training data (coming soon)"
sidebar_position: 17
---

# From agent insights to training data (coming soon)

:::info[Coming soon]
This module will arrive with the Ignite 2026 update. The workshop repository does not contain it yet at commit 8f1e51d, so the details below describe the planned shape only. Nothing on this page has been run.
:::

## What it will teach

How to turn what you learn from a running agent into evidence and, only when it is justified, into supervised fine-tuning (SFT) or reinforcement fine-tuning (RFT) training data. The module sits on the workshop's ladder: try prompting, retrieval and Agent Optimizer first, and train only when a measured gap remains.[^m1]

## Why it matters

Agent insights are now generally available in Microsoft Foundry.[^insights] Learn describes how insights surface recurring failures, hallucinations and token spikes from production traces. Each insight can include representative traces, affected agent versions, a likely cause and a recommended next action.[^learn-insights] That turns "this agent sometimes codes complaints wrongly" into a named, evidenced pattern that a team can test.

## Planned flow

```mermaid
flowchart LR
  T[Production traces] --> I[Agent insights: recurring issue with evidence]
  I --> E[Add evaluation coverage: evaluator or dataset]
  E --> O[Try Agent Optimizer fix]
  O --> G{Measured gap remains?}
  G -- no --> K[Keep the fix]
  G -- yes --> D[Curate SFT examples or RFT tasks with a grader]
  D --> F[Fine-tune and compare with the untuned base on a frozen set]
```

## Planned content

- **Confirm before you act.** Learn's guidance is to route a confirmed insight to a next action: investigate traces, add evaluation coverage by creating or updating an evaluator or dataset, review a proposed fix, or send it to Agent Optimizer (preview).[^learn-insights][^optimizer]
- **Evaluation first.** The insight's cases become explicit evaluation targets, scored with Foundry evaluations before and after any change.[^eval]
- **From cases to training data.** Only if a gap remains after the optimizer rung, the module will show how to turn confirmed cases into SFT examples or RFT tasks with a grader. This conversion is the workshop's planned design, not a Foundry feature described on Learn.
- **The same evidence standard.** A frozen test set kept apart from training, the untuned base on the same items, a paired 95% interval and the realistic set beside the synthetic one, as in [Reading the evidence](./03-reading-the-evidence.md).
- **The same data rule.** Labels come from code or subject-matter experts. Proprietary model outputs stay evaluation comparators, never training data, until Legal confirms otherwise.[^m3]

## FSI angle

**Fabrikam Insurance** runs a complaint-triage agent. Insights show a recurring pattern: complaints that mention a regulator are routed without the review flag. Fabrikam adds those cases to its evaluation set and tries an optimizer fix to the agent's instructions first. Only if the measured gap remains would it curate corrected examples, with expert labels, for a tuned coder.

## Check your understanding

1. An insight shows a recurring failure. What is the first step before any training?

<details><summary>Answer</summary>

Confirm it from the traces and add it to evaluation coverage, so the behavior can be measured before and after any change. Then try the cheaper rungs, such as Agent Optimizer.

</details>

2. Can production traces go straight into a training file?

<details><summary>Answer</summary>

Not in this workshop. Cases need checked labels from code or experts, a frozen test set kept apart, and a comparison with the untuned base before any gain is claimed.

</details>

3. Is turning insights into training data a built-in Foundry feature?

<details><summary>Answer</summary>

Not according to Learn's insights guidance, which routes insights to traces, evaluations, proposed fixes and Agent Optimizer. The conversion is the planned workshop design.

</details>

[^m1]: Workshop repository, [`docs/concepts/01-when-to-fine-tune.md`](https://github.com/dhangerkapil/foundry-compute-finetuning/blob/8f1e51dc1040f1b9138317bfd23341af7e8b332f/docs/concepts/01-when-to-fine-tune.md).
[^m3]: Workshop repository, [`docs/concepts/03-governance-and-risk.md`](https://github.com/dhangerkapil/foundry-compute-finetuning/blob/8f1e51dc1040f1b9138317bfd23341af7e8b332f/docs/concepts/03-governance-and-risk.md).
[^insights]: Azure Updates, Generally Available: Agent insights in Microsoft Foundry: https://azure.microsoft.com/updates?id=581363
[^learn-insights]: Microsoft Learn, Find recurring issues with insights: https://learn.microsoft.com/azure/foundry/observability/how-to/agent-insights
[^optimizer]: Microsoft Learn, Fix insights with agent optimizer (preview): https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agents-from-insights
[^eval]: Microsoft Learn, Evaluation in Microsoft Foundry: https://learn.microsoft.com/azure/foundry/concepts/evaluation-overview
