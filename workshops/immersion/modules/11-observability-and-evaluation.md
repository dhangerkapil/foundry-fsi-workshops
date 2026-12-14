---
title: "11 Observability and evaluation"
sidebar_label: "11 Observability and evaluation"
sidebar_position: 11
description: Trace agents and workflows to Application Insights, score agents with built-in evaluators, measure tool-call accuracy, and red-team an agent in the cloud.
---

# 11 Observability and evaluation

**Day 2 · 60 minutes · hands-on**

## Learning objectives

- Send **traces** from Foundry agents and Agent Framework agents and workflows to Application Insights, with custom spans for business steps.
- Run **cloud evaluations** of an agent with built-in evaluators for safety, quality and task adherence.
- Evaluate an agent that uses **function tools**, and score **tool-call accuracy** from a dataset.
- Run an **AI red teaming** scan and read the attack success rate.

## What you build

A traced wealth-management advisory agent, an evaluated loan-advisory agent, an evaluated banking assistant with balance-lookup tools, a tool-call accuracy run over JSONL data, and a red-team scan.

| Notebook | Focus |
|---|---|
| [`observability-and-evaluations/1-telemetry.ipynb`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/observability-and-evaluations/1-telemetry.ipynb) | Azure Monitor tracing, content recording and custom spans for a wealth advisory agent |
| [`2-agent-evaluation.ipynb`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/observability-and-evaluations/2-agent-evaluation.ipynb) | Built-in evaluators (violence, fluency, task adherence) on a loan advisory agent |
| [`3-agent-evaluation-with-function-tools.ipynb`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/observability-and-evaluations/3-agent-evaluation-with-function-tools.ipynb) | Evaluating an agent with balance and transaction lookup tools |
| [`4-tool-call-accuracy-evaluation.ipynb`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/observability-and-evaluations/4-tool-call-accuracy-evaluation.ipynb) | `builtin.tool_call_accuracy` over a JSONL dataset |
| [`5-red-team-security-testing.ipynb`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/observability-and-evaluations/5-red-team-security-testing.ipynb) | Cloud AI red teaming with risk categories and attack strategies |
| [`agent-framework/observability/1-agent-with-foundry-tracing.ipynb`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/observability/1-agent-with-foundry-tracing.ipynb) | Agent Framework instrumentation exported to Azure Monitor (trade execution) |
| [`agent-framework/observability/2-azure-ai-agent-observability.ipynb`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/observability/2-azure-ai-agent-observability.ipynb) | Service-level monitoring of a customer service agent |
| [`agent-framework/observability/3-workflow-observability.ipynb`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/observability/3-workflow-observability.ipynb) | Spans for each executor in a loan-processing workflow |

## How it works

**Tracing is OpenTelemetry to Application Insights.** Notebook 1 calls `configure_azure_monitor(...)` with the project's Application Insights connection, turns on content recording, and adds custom spans around each advisory step, so you can follow a single request from the user's question through the model and tool calls.[^nb1][^trace] The Agent Framework notebooks do the same with `enable_instrumentation(...)` and add spans for every executor in a workflow.[^af-obs]

:::caution[Content recording]
The repo's `.env.example` turns on content recording (`AZURE_TRACING_GEN_AI_CONTENT_RECORDING_ENABLED=true`, `ENABLE_SENSITIVE_DATA=true`) and labels it for development and test only. Traces then contain prompts and responses. In a bank, keep this off in production or route traces to a store approved for customer data.[^env]
:::

**Cloud evaluations use the OpenAI Evals API on your project.** Notebook 2 creates an agent, defines a set of test queries, creates an evaluation with built-in evaluators (`builtin.violence`, `builtin.fluency`, `builtin.task_adherence`), runs it against the agent, and reads per-item results.[^nb2][^evaluate] Notebook 3 does the same for an agent whose answers depend on function-tool calls, and notebook 4 scores whether the right tools were called with the right arguments from a JSONL dataset.[^nb3][^nb4][^agent-evals]

**Red teaming attacks your agent on purpose.** Notebook 5 creates a red-team run with `RiskCategory` and `AttackStrategy` choices; the service generates adversarial prompts, sends them to the target, and reports the **attack success rate** per category.[^nb5][^redteam]

```mermaid
flowchart LR
  A[Agent] -->|OpenTelemetry| AI[Application Insights traces]
  D[Test queries / JSONL] --> E[Cloud evaluation run]
  A --> E
  E --> R[Scores: safety, quality, task adherence, tool-call accuracy]
  RT[Red team run] -->|adversarial prompts| A
  RT --> ASR[Attack success rate by risk category]
```

## Steps

1. Make sure an Application Insights resource is connected to the project, and that the project identity has the **Foundry User** role. Missing that role is the most common cause of `ProjectMIUnauthorized` in notebooks 2–4.[^roles]
2. Run `1-telemetry.ipynb` and open the traces in the Foundry portal or Application Insights.
3. Run `2-agent-evaluation.ipynb`, wait for the run to finish, and review the per-item scores.
4. Run `3-agent-evaluation-with-function-tools.ipynb` and `4-tool-call-accuracy-evaluation.ipynb`.
5. Run `5-red-team-security-testing.ipynb` and compare attack success rates across categories.
6. Optional: run the three `agent-framework/observability` notebooks to trace an Agent Framework agent and workflow.

## FSI angle

**Contoso Wealth** must show its model-risk function that its advisory agent is safe, on-task and uses its tools correctly before each release. The team keeps a fixed evaluation set of realistic client questions, runs safety, task-adherence and tool-call-accuracy evaluators on every new agent version, and runs a red-team scan before production. Traces give second-line reviewers the evidence for individual conversations, with content recording limited to non-production environments.

:::note[Coming in the Ignite 2026 update]
The update will add **rubric evaluators**, which score an agent against weighted criteria generated from its instructions and traces (for example "suitability-compliant advice"), and **multi-turn evaluation** of whole conversations, now in preview. It will also show **human annotation** of evaluation results, in preview, so subject-matter experts can label outputs alongside automated scores.[^rubric][^multiturn][^annotation] These feed straight into the new [improvement loop module](./12-improvement-loop.md). The red-teaming notebook will be checked against the current SDK.
:::

## Check your understanding

1. Notebook 2 fails with `ProjectMIUnauthorized`. What is the likely cause?

   <details><summary>Answer</summary>The project's managed identity lacks the Foundry User role on the Foundry account. Assign it (the set-up script does this) and wait for propagation.</details>

2. What does `builtin.tool_call_accuracy` measure that `builtin.task_adherence` does not?

   <details><summary>Answer</summary>Whether the agent called the right tools with correct arguments, rather than whether the final answer followed the task instructions.</details>

3. Why should content recording be off in production traces for a bank?

   <details><summary>Answer</summary>With it on, prompts and responses, which can contain customer personal and financial data, are written to the telemetry store. That store may not be approved for such data or have the right retention and access controls.</details>

[^nb1]: `observability-and-evaluations/1-telemetry.ipynb`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/observability-and-evaluations/1-telemetry.ipynb
[^trace]: Microsoft Learn, Set up tracing in Microsoft Foundry: https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup
[^af-obs]: Repo `agent-framework/observability/README.md`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/observability/README.md
[^env]: Repo `.env.example` (observability section): https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/.env.example
[^nb2]: `observability-and-evaluations/2-agent-evaluation.ipynb`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/observability-and-evaluations/2-agent-evaluation.ipynb
[^evaluate]: Microsoft Learn, Evaluate your AI agents: https://learn.microsoft.com/azure/foundry/observability/how-to/evaluate-agent
[^nb3]: `observability-and-evaluations/3-agent-evaluation-with-function-tools.ipynb`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/observability-and-evaluations/3-agent-evaluation-with-function-tools.ipynb
[^nb4]: `observability-and-evaluations/4-tool-call-accuracy-evaluation.ipynb`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/observability-and-evaluations/4-tool-call-accuracy-evaluation.ipynb
[^agent-evals]: Microsoft Learn, Agent evaluators: https://learn.microsoft.com/azure/foundry/concepts/evaluation-evaluators/agent-evaluators
[^nb5]: `observability-and-evaluations/5-red-team-security-testing.ipynb`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/observability-and-evaluations/5-red-team-security-testing.ipynb
[^redteam]: Microsoft Learn, Run AI Red Teaming Agent in the cloud: https://learn.microsoft.com/azure/foundry/how-to/develop/run-ai-red-teaming-cloud
[^roles]: Repo README, required roles: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/README.md#step-6-required-azure-rbac-roles--storage-access
[^rubric]: Microsoft Learn, Rubric evaluators: https://learn.microsoft.com/azure/foundry/concepts/evaluation-evaluators/rubric-evaluators
[^multiturn]: Azure Updates, "Public Preview: Multi-turn evaluation in Microsoft Foundry": https://azure.microsoft.com/updates?id=581746
[^annotation]: Azure Updates, "Public Preview: Human annotation for agent evaluations in Microsoft Foundry": https://azure.microsoft.com/updates?id=581358
