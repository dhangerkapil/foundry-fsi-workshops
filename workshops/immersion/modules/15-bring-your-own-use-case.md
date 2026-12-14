---
title: "15 Bring your own use case"
sidebar_label: "15 Bring your own use case"
sidebar_position: 15
description: Describe your own agent idea in a short spec, then use GitHub Copilot to plan and build a working MVP that follows the workshop's patterns.
---

# 15 Bring your own use case

**Optional lab · 60–90 minutes · hands-on with GitHub Copilot**

## Learning objectives

- Describe an agent use case precisely enough that someone else (or an AI assistant) could build it: inputs, steps, outputs, rules, domain terms and test data.
- Use GitHub Copilot **Plan** mode to turn the spec into an implementation plan, and **Agent** mode to implement it.
- Review generated code against the patterns from earlier modules: Entra-only authentication, the shared `.env`, tools and evaluation.

## What you build

A minimum viable agent for your own scenario, scaffolded into the workshop repo and using the same project, models and `.env` as the other modules.

| File | What it is |
|---|---|
| [`byouc/README.md`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/byouc/README.md) | How the three steps work, prerequisites, troubleshooting |
| [`byouc/Agentic_UseCase_Spec.md`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/byouc/Agentic_UseCase_Spec.md) | The spec template, a worked Loan Application Risk Reviewer example, and the Plan and Implement prompts |
| [`byouc/Agentic_UseCase_Spec.docx`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/byouc/Agentic_UseCase_Spec.docx) | The same template in Word |
| [`USE-CASES.md`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/USE-CASES.md) | A catalog of banking, insurance and investment use cases mapped to the notebooks, for inspiration |

## How it works

**Spec first.** The template has eight sections: use case summary, input, agent steps (which tools, in which order), output, behavior rules (MUST and MUST NOT), domain context and persona, preferences (notebook or web app) and synthetic data requirements. Filling it in takes about ten minutes.[^byouc][^spec]

**Plan, then build.** You paste the completed spec into Copilot **Plan** mode with the provided prompt; Copilot proposes a folder layout, modules, agent definitions and workflow design. You review the plan, then paste it into **Agent** mode, which implements the code, tests and documentation in the repo's style.[^byouc]

**Same environment.** The generated agent reads the repo-root `.env` and signs in with `az login`, like every other module, so no new keys or resources are needed.[^byouc]

```mermaid
flowchart LR
  S[Fill the spec] --> P[Copilot Plan mode]
  P --> R{Review plan}
  R -->|edit| P
  R -->|accept| A[Copilot Agent mode]
  A --> C[Code, tests, docs]
  C --> T[Run and evaluate]
```

## Steps

1. Finish the workshop set-up: repo-root `.venv`, `pip install -r requirements.txt`, `az login`, `.env` filled in.
2. Read the worked example in `byouc/Agentic_UseCase_Spec.md`.
3. Fill in sections 1–8 for your own idea, using synthetic data only.
4. Run step 9 of the spec (Plan) in Copilot Plan mode and review the plan with a partner.
5. Run step 10 (Implement and test end to end) in Copilot Agent mode.
6. Run the generated agent, then add one evaluation from [module 11](./11-observability-and-evaluation.md).

## FSI angle

A team at **Proseware Credit Union** writes a spec for a "member hardship triage" agent: input is a member's message and recent account summary (synthetic), steps are classify the hardship type, check the relevant policy with File Search, and draft options for a human case worker; MUST NOT rules include "never promise a fee waiver" and "never decide eligibility". By the end of the session they have a running prototype and a concrete list of what they would need from risk and compliance before a pilot.

:::note[Coming in the Ignite 2026 update]
The template stays. The update will add optional spec sections for guardrails, evaluation criteria (a rubric) and the hosting choice (prompt agent or hosted agent), so the generated MVP starts closer to production.
:::

## Check your understanding

1. Why write MUST NOT rules in the spec?

   <details><summary>Answer</summary>They become explicit instructions and test cases for the generated agent, and they make the boundaries reviewable by risk and compliance before anything is built.</details>

2. What should you check in Copilot's plan before moving to Agent mode?

   <details><summary>Answer</summary>That it reuses the repo patterns (shared <code>.env</code>, Entra authentication, no API keys), uses synthetic data only, and that the steps, tools and outputs match the spec.</details>

[^byouc]: Repo `byouc/README.md`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/byouc/README.md
[^spec]: Repo `byouc/Agentic_UseCase_Spec.md`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/byouc/Agentic_UseCase_Spec.md
