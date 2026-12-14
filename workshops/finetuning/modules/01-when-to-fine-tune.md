---
title: "M1: When to fine-tune, and when not"
sidebar_label: "M1 When to fine-tune"
sidebar_position: 1
---

# M1: When to fine-tune, and when not

**Format:** talk and examples · **Duration:** 45 minutes (Day 1), also the pre-reading for Module 0 · **Level:** 100, no technical background needed[^m1]

## Learning objectives

- Explain fine-tuning in one sentence.
- Place a workflow step on the ladder: prompt, retrieval, Agent Optimizer, fine-tuning.
- Name the two triggers that justify training.
- Price a result with three FSI measures: cost per accepted record, review minutes and straight-through rate.
- Recognize when **not** to fine-tune.

## What you build

Nothing in the cloud. You read a real "negative control" result from Lab 0 and rework a worked cost example to see how much of the business case rests on review time rather than tokens.

**Files used:** `docs/concepts/01-when-to-fine-tune.md` and the saved Lab 0 scorecard (`evidence/lab00/run2/scorecard.md`) in the workshop repository.

## How it works

**What fine-tuning is.** Training in Microsoft Foundry "adapts a pretrained model to your task with task-specific data. It adjusts the model's weights rather than adding examples to each prompt."[^ft-overview] You never train from scratch. Learn is explicit that "benefits aren't guaranteed; held-out evaluation helps you compare the fine-tuned model with your baseline", and that training "doesn't replace retrieval for current information or application-level safety controls."[^ft-overview]

**The ladder.** Prompt engineering, retrieval and fine-tuning "are not mutually exclusive but are complementary methods", and prompt engineering "is the starting point."[^custom] The workshop adds Agent Optimizer as a rung: it "automatically improves prompt agents and hosted agents by evaluating their behavior and generating better configurations", including instructions, tool descriptions and model selection.[^optimizer] Start at the bottom, measure, and climb only when a measured gap remains.

```mermaid
flowchart LR
  P[1 Prompt engineering] -->|gap remains| R[2 Retrieval]
  R -->|gap remains| O[3 Agent Optimizer]
  O -->|gap remains| F[4 Fine-tuning]
  P -. meets the bar .-> S([Stop: keep it])
  R -. meets the bar .-> S
  O -. meets the bar .-> S
```

**The two triggers.** Train only when you can show one of these with numbers:[^m1]

1. **Quality.** Prompting and retrieval are done well, and the model still misses the bar: output formats drift, labels fall outside a large closed list, or the rules no longer fit in the prompt.
2. **Cost at scale.** A large model meets the bar but costs too much at your volume. A smaller tuned model with shorter prompts can cut token cost and latency. Agree the largest quality loss you will accept **before** the run, and accept the cheaper model only when the whole confidence interval stays above that limit.

Fine-tuning adds its own costs: a training charge and, for serverless tuned models, an hourly hosting fee while deployed.[^cost] Trigger 2 holds only if savings beat those costs at your volume.

**FSI value measures.** Accuracy alone does not fund an MVP. The workshop prices every result with **cost per accepted record** (model + hosting + review cost, divided by records accepted), **review minutes**, and **straight-through rate** at a precision agreed in advance (for example 99%).[^m1] In the module's illustrative example, a tuned small model wins mostly because it sends fewer records to human review, not because its tokens are cheaper.

**When not to fine-tune.** When prompting already meets the bar at acceptable cost; when the problem is missing or changing knowledge (use retrieval); when you lack good, representative examples; when you cannot maintain the model through data and base-model changes; when volume is too low to pay back fixed costs; when residency rules cannot be met by the available training tiers; and when the model would make the decision itself.[^m1][^ft-overview]

## Steps

1. Read the ladder and the two triggers in M1.
2. **Try it 1:** open the Lab 0 run 2 scorecard and find the `accuracy` row. Base 0.8300, tuned 0.8367, difference +0.0067 with a 95% interval of [-0.0267, +0.0400]: "no significant difference". Prompting was already close.[^lab00]
3. **Try it 2:** in the worked cost example, set the tuned model's straight-through rate equal to the prompted model's and recompute cost per accepted record. The saving shrinks to model and hosting cost alone.
4. Answer the self-check questions.

## FSI angle

**Contoso Payments** receives 40,000 card-dispute letters a month. A large prompted model meets accuracy targets, but every letter goes through a four-minute human check. The team does not ask "is the tuned model more accurate?" but "does it raise the straight-through rate at 99% precision enough to cut review minutes, after training and hosting?" If it does not, the right decision is to keep the prompt, and that is a valid outcome.

:::note[Coming in the Ignite 2026 update]
The update will connect the Agent Optimizer rung to **agent insights**, which analyze agent traces to surface recurring issues, so teams can try an optimizer fix before considering training.[^insights] See [From agent insights to training data](./17-agent-insights-to-training-data.md).
:::

## Check your understanding

1. A bank's prompted model meets accuracy targets but costs three times the budget at 2 million documents a month. Which trigger applies, and what must the evidence show?

<details><summary>Answer</summary>

Trigger 2 (cost at scale). Before the run, agree the largest acceptable quality loss against today's model. The evidence must show the whole confidence interval for the difference above that limit, on the realistic set too, and a lower full cost per accepted record including training and hosting.

</details>

2. A team wants to fine-tune so the model "knows" this quarter's fee changes. What would you suggest instead?

<details><summary>Answer</summary>

Retrieval. Changing knowledge belongs in a source the model looks up at answer time, not in its weights. Learn notes that training doesn't replace retrieval for current information.

</details>

3. Model A has higher accuracy; Model B has a higher straight-through rate at the same precision. Which measure do you lead with for an operations leader?

<details><summary>Answer</summary>

Straight-through rate and the review minutes it saves, priced as cost per accepted record.

</details>

[^m1]: Workshop repository, [`docs/concepts/01-when-to-fine-tune.md`](https://github.com/dhangerkapil/foundry-compute-finetuning/blob/8f1e51dc1040f1b9138317bfd23341af7e8b332f/docs/concepts/01-when-to-fine-tune.md).
[^lab00]: Workshop repository, Lab 0 run 2 scorecard as summarized in [`docs/concepts/01-when-to-fine-tune.md`](https://github.com/dhangerkapil/foundry-compute-finetuning/blob/8f1e51dc1040f1b9138317bfd23341af7e8b332f/docs/concepts/01-when-to-fine-tune.md) and [`docs/labs/lab00.md`](https://github.com/dhangerkapil/foundry-compute-finetuning/blob/8f1e51dc1040f1b9138317bfd23341af7e8b332f/docs/labs/lab00.md).
[^ft-overview]: Microsoft Learn, Training in Microsoft Foundry: https://learn.microsoft.com/azure/foundry/fine-tuning/overview
[^custom]: Microsoft Learn, Getting started with customizing a large language model (classic): https://learn.microsoft.com/azure/foundry-classic/openai/concepts/customizing-llms
[^optimizer]: Microsoft Learn, Agent optimizer in Foundry Agent Service overview: https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview
[^cost]: Microsoft Learn, Manage fine-tuning costs in Microsoft Foundry: https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management
[^insights]: Azure Updates, Generally Available: Agent insights in Microsoft Foundry: https://azure.microsoft.com/updates?id=581363
