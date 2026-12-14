---
title: "08 Multi-agent and workflows"
sidebar_label: "08 Multi-agent and workflows"
sidebar_position: 8
description: Orchestrate several agents, first with a declarative workflow in Foundry Agent Service, then with Agent Framework's sequential, human-in-the-loop, Magentic and reflection patterns.
---

# 08 Multi-agent and workflows

**Part A: Day 1, 45 minutes · Part B: Day 2, 75 minutes · hands-on**

## Learning objectives

- Decide when a task needs one agent, a fixed workflow, or a planner that chooses steps dynamically.
- Build a **declarative workflow** in Foundry Agent Service that calls several specialist agents in order and streams progress.
- Build Agent Framework workflows: **streaming graphs**, **sequential** pipelines, **custom executors**, **human-in-the-loop** approval, **workflow-as-agent**, **Magentic** orchestration with plan review, and **reflection**.

## What you build

An insurance claims-triage workflow on Foundry Agent Service, then a series of lending, payments and investment workflows in Agent Framework.

**Part A: Foundry Agent Service**

| Notebook | Scenario |
|---|---|
| [`azure-ai-agents/6-multi-agent-solution-with-workflows.ipynb`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/azure-ai-agents/6-multi-agent-solution-with-workflows.ipynb) | Insurance claims: validity check, department assignment, payout estimate, orchestrator summary |

**Part B: Agent Framework workflows** (`agent-framework/workflows/`)

| Notebook | Pattern | Scenario |
|---|---|---|
| [`1-azure-ai-agents-streaming`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/workflows/1-azure-ai-agents-streaming.ipynb) | Streaming graph | Credit card application: analyst then underwriter |
| [`2-azure-chat-agents-streaming`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/workflows/2-azure-chat-agents-streaming.ipynb) | Streaming graph | Portfolio analyst then risk advisor |
| [`3-sequential-agents-loan-application`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/workflows/3-sequential-agents-loan-application.ipynb) | Sequential | Loan analyst then risk reviewer |
| [`4-sequential-custom-executors-compliance`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/workflows/4-sequential-custom-executors-compliance.ipynb) | Sequential with a code executor | Loan recommendations with a compliance step that adds disclosures |
| [`5-credit-limit-with-human-input`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/workflows/5-credit-limit-with-human-input.ipynb) | Human-in-the-loop | Credit limit increase approved by a manager |
| [`6-workflow-as-agent-human-in-the-loop-transaction-review`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/workflows/6-workflow-as-agent-human-in-the-loop-transaction-review.ipynb) | Workflow as agent + escalation | Wire transfer authorization |
| [`7-magentic-compliance-review-with-human-input`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/workflows/7-magentic-compliance-review-with-human-input.ipynb) | Magentic with plan review | Investment research with a compliance-reviewed plan |
| [`8-magentic-investment-research`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/workflows/8-magentic-investment-research.ipynb) | Magentic | Investment research report |
| [`9-workflow-as-agent-reflection-pattern`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/workflows/9-workflow-as-agent-reflection-pattern.ipynb) | Reflection | Customer communication quality review |

Live in Part B: 3, 5, 6, 8 and 9. Notebooks 1, 2, 4 and 7 are self-paced.

## How it works

**Declarative workflows in Foundry.** Notebook 6 creates four prompt agents, then a fifth *workflow agent* from a YAML definition (`kind: workflow`) whose actions call each specialist in turn with `InvokeAzureAgent` and pass results through variables. You call the workflow agent like any other agent and stream its events. The workflow surface is in preview, so the notebook opens the client with `allow_preview=True`.[^nb6][^foundry-wf]

**Workflows in code.** Agent Framework workflows are graphs of *executors* (agents or plain Python) joined by edges. `WorkflowBuilder` gives full control; `SequentialBuilder` wires participants in order; `MagenticBuilder` adds a manager that writes a plan, assigns steps to specialist agents and revises the plan as results come in.[^af-wf][^orchestrations]

**People in the loop.** An executor can pause the workflow with `ctx.request_info(...)` and wait for a person's decision, as the credit-limit notebook does for manager approval; the Magentic compliance notebook pauses for a human to approve or edit the research *plan* before any work starts.[^nb5][^nb7]

**Workflows can be agents.** `.as_agent()` wraps a whole workflow so callers see a single agent. Notebook 6 uses this for wire-transfer escalation and notebook 9 for a reflection loop where a reviewer sends drafts back until they meet the bar.[^nb-wf6][^nb9][^as-agent]

```mermaid
flowchart LR
  subgraph CL["Credit limit review (notebook 5)"]
    R[Customer request] --> AN[Analyst agent proposes limit]
    AN --> CM[CreditManager executor]
    CM -->|request_info| H[Human manager]
    H -->|approve or reject| CM
    CM --> D[Decision]
  end
```

## Steps

**Part A**

1. Run `6-multi-agent-solution-with-workflows.ipynb`: create the four specialist agents, define the workflow YAML, create the workflow agent, and stream the sample claims through it.
2. Run the clean-up cell (several delete calls are commented out; uncomment them to remove the agents).

**Part B**

1. Run `3-sequential-agents-loan-application.ipynb` and compare the output of each participant.
2. Run `5-credit-limit-with-human-input.ipynb`. When prompted, type one of the valid responses shown in the notebook to approve or reject.
3. Run `6-workflow-as-agent-human-in-the-loop-transaction-review.ipynb` and see how the escalation surfaces to the caller as a function call.
4. Run `8-magentic-investment-research.ipynb`. It can take several minutes; the manager plans, delegates and re-plans.
5. Run `9-workflow-as-agent-reflection-pattern.ipynb` and count how many review rounds a draft needs.

## FSI angle

**Fabrikam Insurance** handles first notice of loss with a fixed sequence: validate the claim, route it to a department, estimate the payout, summarize for the adjuster. That is a workflow, not a free-form agent, so each step is predictable and auditable. **Woodgrove Bank**'s credit-limit increases follow the same idea but add a pause: the agent proposes, a credit manager approves or rejects, and the workflow records both. For open-ended research, **Litware Capital Markets** uses a Magentic manager, but a compliance officer approves the plan before any agent starts work.

:::note[Coming in the Ignite 2026 update]
The declarative workflow and the Agent Framework patterns stay. The update will move the notebooks to current package versions and connect this module to the new [agent-to-agent module](./09-a2a-tool.md), where a lending workflow calls a separately hosted credit-risk agent over the A2A protocol. More orchestration practice is in the [LAB667 multi-agent lab](/labs/w5-lab667-multi-agent).
:::

## Check your understanding

1. When would you choose a fixed sequential workflow over a Magentic orchestration?

   <details><summary>Answer</summary>When the steps are known in advance and must happen in the same order every time, such as claims intake or loan processing. Magentic suits open-ended tasks where the steps depend on what earlier steps find.</details>

2. How does a workflow wait for a person?

   <details><summary>Answer</summary>An executor calls <code>ctx.request_info(...)</code>, which emits a request event and pauses the workflow until the application sends back the person's response.</details>

3. What does `.as_agent()` give you?

   <details><summary>Answer</summary>A single agent interface over a whole workflow, so other code (or other agents) can call it without knowing its internal steps.</details>

[^nb6]: `azure-ai-agents/6-multi-agent-solution-with-workflows.ipynb`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/azure-ai-agents/6-multi-agent-solution-with-workflows.ipynb
[^foundry-wf]: Microsoft Learn, Build a workflow in Microsoft Foundry (preview): https://learn.microsoft.com/azure/foundry/agents/concepts/workflow
[^af-wf]: Repo `agent-framework/workflows/README.md`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/workflows/README.md
[^orchestrations]: Microsoft Learn (Agent Framework), Workflow orchestrations: https://learn.microsoft.com/agent-framework/workflows/orchestrations/
[^nb5]: `agent-framework/workflows/5-credit-limit-with-human-input.ipynb`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/workflows/5-credit-limit-with-human-input.ipynb
[^nb7]: `agent-framework/workflows/7-magentic-compliance-review-with-human-input.ipynb`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/workflows/7-magentic-compliance-review-with-human-input.ipynb
[^nb-wf6]: `agent-framework/workflows/6-workflow-as-agent-human-in-the-loop-transaction-review.ipynb`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/workflows/6-workflow-as-agent-human-in-the-loop-transaction-review.ipynb
[^nb9]: `agent-framework/workflows/9-workflow-as-agent-reflection-pattern.ipynb`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/workflows/9-workflow-as-agent-reflection-pattern.ipynb
[^as-agent]: Microsoft Learn (Agent Framework), Using workflows as agents: https://learn.microsoft.com/agent-framework/workflows/as-agents
