---
title: "Module 2: The Agent Framework workflow"
sidebar_label: "2. The workflow"
sidebar_position: 2
---

# Module 2: The Agent Framework workflow

## Learning objectives

- Read a Microsoft Agent Framework workflow graph: executors, fan-out and fan-in edges, and switch-case edge groups.
- Explain how decision answers, not an LLM, choose the next agent.
- Describe the four lanes and the cross-cutting decision agents (Shield, Dispatcher, Output Judge, Consistency Guard).
- Explain why writer agents return structured output and never choose outcomes.

## What you build

You trace a case from intake to finalizer through the workflow graph, run cases in each lane, and see where each Microsoft-Decision-1 answer changes the route.

## Files used

- [`trust_fabric/workflow.py`](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/src/payments-trust-fabric/trust_fabric/workflow.py): the graph.
- [`trust_fabric/executors_core.py`](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/src/payments-trust-fabric/trust_fabric/executors_core.py) and [`executors_lanes.py`](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/src/payments-trust-fabric/trust_fabric/executors_lanes.py): the executors.
- [`trust_fabric/stages.py`](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/src/payments-trust-fabric/trust_fabric/stages.py): decision stages shared by the agent, the console and the evaluation tools, including the Consistency Guard and fail-safe.
- [`trust_fabric/llm.py`](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/src/payments-trust-fabric/trust_fabric/llm.py): writer agents and their output schemas.
- [`docs/ARCHITECTURE.md`](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/docs/ARCHITECTURE.md): routes, lanes and outcomes.

## How it works

**The decision model never calls another agent.** It returns typed answers, and the workflow reads them on switch-case edges to choose the next executor.[^arch-routing] The graph starts at an intake executor; a screening hub fans out to the Shield and the Dispatcher, which run in parallel, and a gate fans them back in and routes to quarantine, human triage, one of four lane agents or a general assistant.[^workflow]

```mermaid
flowchart LR
    I[Intake] --> H[Screening hub]
    H --> S[Shield]
    H --> D[Dispatcher]
    S --> G{Gate}
    D --> G
    G -->|quarantined| F[Finalizer]
    G -->|low confidence| T[Human triage]
    G --> C[Mandate Guardian]
    G --> DA[Dispute Analyst]
    G --> M[Merchant Classifier]
    G --> SC[Scam and Sanctions Screen]
    C --> W[Writer]
    DA --> W
    M --> W
    SC --> W
    W --> J[Output Judge]
    J -->|revise| W
    J --> F
    T --> F
```

**Screen first.** The Shield quarantines an event when the prompt-injection probability is 0.70 or higher, or the data-exfiltration probability is 0.80 or higher, so quarantined events never reach an LLM. The Dispatcher picks a lane; confidence below 0.55 goes to human triage.[^arch-routing][^policy]

**Four lanes.** Each lane agent asks its questions in one call and hands the answers to policy code (module 4):[^arch-lanes]

| Lane | Lane agent | Outcomes |
|---|---|---|
| Agentic checkout | Mandate Guardian (plus deterministic checks for spending cap, blocked merchant categories and unverified agent signatures) | Approve, consumer step-up, risk review |
| Disputes and chargebacks | Dispute Analyst, then Agent Liability Arbiter for agent-purchase disputes | Credit, request information, analyst review |
| Merchant integrity | Merchant Classifier | Approve, approve with monitoring, underwriter review, compliance referral |
| Scams, sanctions and account protection | Scam and Sanctions Screen | Allow, warning, hold and call back, account security review, sanctions hold |

**Cross-lane hand-off.** When the Mandate Guardian finds that a web page manipulated the shopping agent (`manipulation_detected` at 0.70 or higher), Merchant Referral opens a linked merchant-integrity case.[^arch-routing][^workflow]

**Writers only write.** When a message is needed, a decision question (`model_tier`) picks the least expensive writer tier that can write it well: fast, standard or premium.[^questions-router] The writer is an Agent Framework agent with a Pydantic response format, for example a dispute letter with `customer_message` and `analyst_summary`.[^llm] The Output Judge then asks rubric `noul` questions and a quality score about the draft and sends it back for up to two revisions.[^arch-lanes][^policy]

**Stable decisions and fail-safe.** If a borderline automatic decision's confidence is below 0.70, the Consistency Guard re-asks the deciding question with the options reversed; if the answer changes, the outcome escalates to the next safer step. If Microsoft-Decision-1 can't be reached, the case fails safe to human triage.[^stages][^policy]

**One graph per request.** `build_agent()` builds a fresh workflow for every request, so runs never share state, while the decision client and LLM pool are shared for connection pooling and token caching.[^workflow]

## Steps

1. Open `workflow.py` and find `add_fan_out_edges`, `add_fan_in_edges` and the gate's `add_switch_case_edge_group`. Map each `Case` to a lane.
2. In the console, run one scenario per lane from **Live cases** and compare the agent trail with the graph.
3. Run a prompt-injection scenario and confirm it ends at the finalizer as quarantined, with no LLM call in the trail.
4. Open `stages.py` and read `consistency_guard()` and `fail_safe()`. Find a case in the console where the Consistency Guard ran.
5. Open `questions.py` and read the `ROUTER` question's criteria for the three tiers. Run a case with a draft and note which tier was chosen.
6. Optional: from `src/payments-trust-fabric`, run two hero scenarios in-process without the hosting server (this still calls your deployed models):[^runlocal]

   ```bash
   python -m tests.run_local AP-02 DP-01
   ```

## FSI angle

**Contoso Payments** (fictional), a merchant acquirer, reviews new merchants. Its Merchant Classifier asks one question per sentence of the merchant's website, so the underwriting memo can cite the exact sentences that suggest prohibited goods. If the same site also carries hidden instructions aimed at shopping agents, the checkout lane at an issuer can refer it back as a merchant-integrity case, linking the two workflows with a decision answer rather than an LLM's judgment.

:::note[Coming in the Ignite 2026 update]
- The workflow's internal "Model Router" step will be renamed so it isn't confused with the Foundry **model router**, a trained routing model that picks from more than 40 models for each request.[^learn-router] A side-by-side page will show when to use each: a decision question that picks one of your three writer deployments, or the Foundry model router.
- The Agent Framework packages will be refreshed to current releases.
:::

## Check your understanding

1. Which component decides that a case goes to the disputes lane?

<details><summary>Answer</summary>

The Dispatcher's Microsoft-Decision-1 `lane` choice, read by the gate's switch-case edge. If its confidence is below 0.55 or it answers `cannot_tell`, the case goes to human triage.

</details>

2. What happens if the Consistency Guard gets a different answer when the options are reversed?

<details><summary>Answer</summary>

The automatic outcome escalates to the next safer step, for example an automatic credit becomes an analyst review.

</details>

3. Why does a quarantined event never reach an LLM?

<details><summary>Answer</summary>

The Shield runs before any writer, and the gate routes quarantined events straight to the finalizer, so untrusted content can't steer a generative model.

</details>

[^arch-routing]: Repo architecture guide, Workflow and routing: [docs/ARCHITECTURE.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/docs/ARCHITECTURE.md#workflow-and-routing)
[^arch-lanes]: Repo architecture guide, The four lanes: [docs/ARCHITECTURE.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/docs/ARCHITECTURE.md#the-four-lanes)
[^workflow]: Repo workflow graph: [trust_fabric/workflow.py](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/src/payments-trust-fabric/trust_fabric/workflow.py#L28-L124)
[^policy]: Repo confidence policy: [trust_fabric/policy.py](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/src/payments-trust-fabric/trust_fabric/policy.py#L14-L32)
[^stages]: Repo decision stages: [trust_fabric/stages.py](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/src/payments-trust-fabric/trust_fabric/stages.py#L15-L61)
[^questions-router]: Repo decision catalog, `ROUTER`: [trust_fabric/questions.py](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/src/payments-trust-fabric/trust_fabric/questions.py#L337-L350)
[^llm]: Repo writer agents: [trust_fabric/llm.py](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/src/payments-trust-fabric/trust_fabric/llm.py#L21-L56)
[^runlocal]: Repo smoke script: [tests/run_local.py](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/src/payments-trust-fabric/tests/run_local.py#L1-L5)
[^learn-router]: Microsoft Learn, [What is model router?](https://learn.microsoft.com/azure/foundry/openai/concepts/model-router)
