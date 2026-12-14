---
title: "7. Make it better"
sidebar_label: "7. Make it better"
sidebar_position: 7
---

# 7. Make it better

:::info[Needs]
**Azure** (the Foundry project and the `team-judge` deployment). The golden questions and the hosted-agent optimizer call the agents as you, so their Work IQ answers need a Microsoft 365 tenant and consent; the optimizer run on the brief-writer prompt agent has no side effects and needs only Azure.
:::

## Learning objectives

- Use traces, evaluations, Insights and the agent optimizer as one loop.
- Prove a change on a candidate agent with its own state before it reaches users.
- Recognise what each judge can and cannot measure on a multi-agent system.

## What you build

A rubric evaluator, a recurring production-trace evaluation, an Insights scan, an optimizer run, and a candidate agent `advisor-team-candidate` with its own memory and checkpoint stores.[^1]

## Files it uses

- [evals/Invoke-FoundryQuality.ps1](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/evals/Invoke-FoundryQuality.ps1) and [evals/Invoke-QualityLoop.ps1](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/evals/Invoke-QualityLoop.ps1)
- [evals/hosted-optimizer-cases.json](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/evals/hosted-optimizer-cases.json): the golden questions
- [scripts/Publish-CandidateAgent.ps1](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/scripts/Publish-CandidateAgent.ps1) and [scripts/rehearse.py](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/scripts/rehearse.py)
- [demo/expectations.yaml](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/demo/expectations.yaml): every prompt with its budget, lanes, calls and facts
- [docs/QUALITY-LOOP.md](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/QUALITY-LOOP.md)

## How it works

**The loop.** Traces from every turn feed Insights (recurring problems), evaluations (golden questions, saved turns, a rubric and safety judges) and an hourly prompt-injection check. The agent optimizer proposes instructions, role skills and a model; the best candidate is applied, reviewed as a git diff, released next to the live agent and compared before promotion.[^1]

```mermaid
flowchart LR
    T["Traces"] --> I["Insights"]
    T --> E["Evaluations"]
    I --> O["Optimizer"]
    E --> O
    O --> A["Apply, with leakage guard"]
    A --> C["Candidate agent<br/>own state stores"]
    C --> V{"Better?"}
    V -->|"yes"| P["Promote"]
    V -->|"no"| O
```

**Optimizer-ready by design.** The agents' instructions, skills and model are data in `.agent_configs/team/baseline`, and each role's own instructions are a skill, so the optimizer can tune a specialist the same way as the lead. At start-up the agent loads the baseline, or the candidate the optimizer supplies, so the same image runs every candidate.[^2]

**A leakage guard.** A candidate can win by memorising the test cases. Before applying, the repo refuses a candidate that states an absolute date, contains a figure from a case's expected answer, names the advisor, or quotes eight words of a test question.[^3]

**Judges have blind spots.** Foundry turns a hosted agent's traces into one item per agent step, so whole-answer judges misread production traces; the repo runs only the prompt-injection judge there, measures answer quality on golden questions and saved turns, and runs every judge on `team-judge` so judging never uses up the agents' quota.[^4]

## Steps

Run these outside working hours: the golden questions and the optimizer call the agents themselves.[^4]

```powershell
# 1. Release a candidate next to the live team (same code, its own state stores).
.\scripts\Publish-CandidateAgent.ps1
# 2. Measure: rehearse, score and scan the candidate.
.\evals\Invoke-QualityLoop.ps1 -Stage Evaluate, Insights -Label before
# 3. Improve: the optimizer proposes instructions, skills and model.
.\evals\Invoke-QualityLoop.ps1 -Stage Optimize
.\evals\Invoke-QualityLoop.ps1 -Stage Status
# 4. Apply the best candidate, review the diff, release it as the candidate agent.
.\evals\Invoke-QualityLoop.ps1 -Stage Apply
git diff -- .agent_configs
.\scripts\Publish-CandidateAgent.ps1
# 5. Verify against step 2.
.\evals\Invoke-QualityLoop.ps1 -Stage Evaluate, Compare -Label after -Before before
# 6. Promote when it wins.
.\scripts\Publish-AgentImage.ps1
```

This is the repo's sequence, shortened: it also seeds the candidate's memory after step 1 and runs the rehearsal runner against the candidate in step 5. Consent is stored per agent, so the candidate asks for Work IQ consent once.[^5]

The production monitor on its own:[^4]

```powershell
.\evals\Invoke-FoundryQuality.ps1 schedule -EveryHours 1 -Limit 10 -Safety
```

In a classroom, show a finished loop: the evaluation tab, an Insights finding with its evidence traces, and the optimizer's candidates and scores.

## FSI angle

Woodgrove Bank's model risk team will not accept "the new prompt looks better". With the loop, a change to the credit-memo writer arrives as a git diff with before-and-after scores, a leakage check, a green rehearsal on a candidate with its own state, and a promotion that keeps the same agent identity, policies and logs. That is an artefact a validator can review. See [Responsible AI in financial services](/docs/responsible-ai-fsi).

:::note[Coming in the Ignite 2026 update]
The update will add **multi-turn evaluation** (preview) for brief-then-follow-up conversations, and use the optimizer's model comparison with newer model versions where the account offers them.[^6]
:::

## Check your understanding

1. Why does the candidate agent get its own state stores?
2. What does the leakage guard prevent?
3. Why do all judges run on `team-judge`?

<details><summary>Answer</summary>

1. So evaluating or optimizing a candidate never reads or changes the live agent's users' memory, history or checkpoints.
2. A candidate that wins by memorising the test cases: hard-coded dates, figures from expected answers, the advisor's name, or test questions quoted word for word.
3. So scoring long traces never uses up the agents' own rate limits and makes their answers fail.

</details>

[^1]: docs/QUALITY-LOOP.md, introduction and "The parts": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/QUALITY-LOOP.md#L1-L43
[^2]: docs/QUALITY-LOOP.md, "Why the agents are optimizer-ready": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/QUALITY-LOOP.md#L94-L107
[^3]: docs/QUALITY-LOOP.md, "The leakage guard": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/QUALITY-LOOP.md#L109-L123
[^4]: docs/QUALITY-LOOP.md, "Evaluate in production": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/QUALITY-LOOP.md#L45-L92
[^5]: docs/QUALITY-LOOP.md, "Run the loop": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/QUALITY-LOOP.md#L125-L158
[^6]: Azure Updates, Multi-turn evaluation in Microsoft Foundry (preview): https://azure.microsoft.com/updates?id=581746
