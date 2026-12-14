---
title: "Module 6: Improve with Insights and the Agent Optimizer"
sidebar_label: "6. Improve"
sidebar_position: 6
---

# Module 6: Improve with Insights and the Agent Optimizer

## Learning objectives

- Generate production-style traffic and score it with deterministic evaluators.
- Use Foundry Insights to find recurring issues in the agent's traces, and validate them before acting.
- Run the Agent Optimizer on the writer prompts, and decide which candidate changes to accept.
- Explain which parts of the system are optimizer targets and which are not.

## What you build

An improvement loop for the writer agents: traffic, Insights, an optimizer run over the writer skills defined in `eval.yaml`, a reviewed change to the baseline prompts, and a re-evaluation.

## Files used

- [`tools/foundry/drive_traffic.py`](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/tools/foundry/drive_traffic.py), [`score_traffic.py`](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/tools/foundry/score_traffic.py), [`insights.py`](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/tools/foundry/insights.py) and [`optimizer_status.py`](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/tools/foundry/optimizer_status.py).
- [`eval.yaml`](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/eval.yaml): the optimizer configuration.
- [`.agent_configs/baseline/`](https://github.com/dhangerkapil/decision-model-multi-agent-payments/tree/b8c1dda6dac7ea3b06a0df4b693531282555a88b/src/payments-trust-fabric/.agent_configs/baseline): the shared communications policy (`instructions.md`), one skill per writer (`skills/*/SKILL.md`) and a `CHANGELOG.md`.

## How it works

**Insights turn traces into issues.** Foundry analyzes production traces and surfaces recurring failures, hallucinations and token spikes. Each insight can include representative traces, affected agent versions, a likely cause and a recommended next action.[^learn-insights] The repo's `insights.py scan` creates or reuses the agent's Insights monitor, analyzes recent traces and lists the findings with evidence, and the guide asks you to validate each insight against the labels and the case record before you act on it.[^eval-insights]

**The optimizer tunes what LLMs do, not what the decision model decides.** The Agent Optimizer can improve a hosted agent's instructions, skills, tools and model selection, and is configured through an `eval.yaml` file that ties together the dataset, evaluators and run options.[^learn-optimize] In this repo, the targets are the writer prompts only. The questions, thresholds and policy code are deliberately not optimizer targets, because they are deterministic and tested, and model selection is off.[^eval-optimizer][^evalyaml]

**The repo's configuration.** `eval.yaml` points at the deployed `decision-payments-agent`, uses the 18 optimizer tasks, scores with `builtin.task_adherence` and the `ptf_case_quality` rubric, and sets an evaluation model, an optimization model and up to four candidates.[^evalyaml]

**People accept changes.** Review each changed file before you accept it, and reject any change that lets a writer choose outcomes. Copy accepted files into `baseline/`, add a line to `CHANGELOG.md`, remove any `OPTIMIZATION_*` variables that `optimize apply` added to `azure.yaml`, deploy, and re-evaluate the whole suite before you keep the change.[^eval-optimizer] Each draft records the prompt set that produced it, so you can trace outputs back to a prompt version.[^arch-obs]

```mermaid
flowchart LR
    T["drive_traffic.py: traces"] --> I["Insights: recurring issues"]
    I --> V["Validate against labels and case records"]
    V --> O["azd ai agent optimize: candidate writer prompts"]
    O --> R["People review each changed file"]
    R --> D["Deploy new agent version"]
    D --> E["Re-run the full evaluation suite"]
    E --> T
```

## Steps

1. Send the golden events to the deployed agent, save the responses, and score them:[^eval-insights]

   ```bash
   python tools/foundry/drive_traffic.py --limit 20
   python tools/foundry/score_traffic.py
   ```

2. Scan recent traces for insights, then open the **Insights** page in the Foundry portal:

   ```bash
   python tools/foundry/insights.py scan --lookback-hours 6
   ```

3. Pick one insight and check it against the labeled event and the case record. Decide whether it is real.
4. Set `agent.version` in `eval.yaml` to the deployed version (`azd env get-value AGENT_DECISION_PAYMENTS_AGENT_VERSION`), then run the optimizer:[^eval-optimizer]

   ```bash
   azd ai agent optimize --config eval.yaml
   python tools/foundry/optimizer_status.py <job-id> --watch
   ```

5. Review the candidate's changed skill files. Apply only a candidate you accept:

   ```bash
   azd ai agent optimize apply --candidate <candidate-id>
   ```

6. Copy the accepted files into `baseline/`, add a `CHANGELOG.md` line, remove any `OPTIMIZATION_*` variables from `azure.yaml`, run `azd deploy decision-payments-agent`, and re-run the module 5 evaluation.

## FSI angle

**Fabrikam Wealth** (fictional) sees an insight that customer-protection warnings run long and get cut off in its mobile app. The team confirms it on ten traces, runs the optimizer on the `protection-writer` skill only, and rejects one candidate that softened the instruction never to ask for one-time codes. The accepted change ships as a new agent version with a changelog entry that the compliance team can audit.

:::note[Coming in the Ignite 2026 update]
- **Agent Insights is generally available.** The repo calls Insights through preview SDK surfaces; the update will move to the generally available ones.[^upd-insights]
- The update will replace the repo's hand-rolled optimizer status poll with the status that `azd` and the SDK provide.[^learn-optimize]
- **Optimize from insights** is in public preview, starting from an insight in a prompt-agent trace.[^upd-optimize-insights] The update will show the full loop (Insights, optimizer, re-evaluate) and note where the portal flow applies.
:::

## Check your understanding

1. The optimizer proposes a writer skill that says "If the evidence is strong, tell the customer the credit is approved." Accept it?

<details><summary>Answer</summary>

No. It lets a writer state an outcome. Microsoft-Decision-1 and policy code decide; writers only write what was decided.

</details>

2. Why aren't the decision questions and thresholds optimizer targets?

<details><summary>Answer</summary>

They are deterministic controls that the risk team owns, tests and versions. They change through calibration on labeled data and a reviewed code change, not through prompt optimization.

</details>

3. An insight says "hallucinated refund amounts" in 3% of traces. What do you do first?

<details><summary>Answer</summary>

Validate it against the labeled events and the case records before acting, then fix the root cause and re-evaluate the whole suite.

</details>

[^learn-insights]: Microsoft Learn, [Find recurring issues with insights](https://learn.microsoft.com/azure/foundry/observability/how-to/agent-insights)
[^learn-optimize]: Microsoft Learn, [Optimize agent instructions, skills, tools, and models](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
[^upd-insights]: Azure Updates, [Generally Available: Agent insights in Microsoft Foundry](https://azure.microsoft.com/updates?id=581363)
[^upd-optimize-insights]: Azure Updates, [Public Preview: Optimize agents from insights in Foundry Agent Service](https://azure.microsoft.com/updates?id=581483)
[^eval-insights]: Repo evaluation guide, Insights and traffic: [docs/EVALUATION.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/docs/EVALUATION.md#insights-and-traffic)
[^eval-optimizer]: Repo evaluation guide, Agent Optimizer: [docs/EVALUATION.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/docs/EVALUATION.md#agent-optimizer)
[^evalyaml]: Repo optimizer configuration: [eval.yaml](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/eval.yaml#L1-L22)
[^arch-obs]: Repo architecture guide, Observability and audit: [docs/ARCHITECTURE.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/docs/ARCHITECTURE.md#observability-and-audit)
