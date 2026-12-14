---
title: "Capstone: Woodgrove dispute desk (coming soon)"
sidebar_label: "Capstone: dispute desk (coming soon)"
sidebar_position: 16
---

# Capstone: Woodgrove dispute desk (coming soon)

:::info[Planned capstone]
The capstone is planned for the Ignite 2026 update and has no notebooks yet. This page describes what it will ask you to build and why.
:::

## What you will build

A card-dispute desk for Woodgrove Bank, a fictional bank, with two Claude agents in a maker-checker arrangement and a human analyst in between:

1. **Case agent (maker).** Reads the dispute case file and transaction history, drafts a recommendation and customer letter, and has its own Entra identity that can read case files and write drafts but has **no access to the credits ledger**.
2. **Analyst (human).** Reviews the draft and approves or rejects it.
3. **Ledger agent (checker).** Issues the provisional credit after approval. Its identity can write to the ledger but **can't read case files**.
4. **Platform controls.** Guardrails on input, tool calls, tool responses and output; traces for every step; a per-run budget; and an evaluation run that gates any change to prompts or models.

The capstone deliberately has the case agent try to issue the credit itself. The platform blocks the write because its identity isn't authorised, and the blocked attempt appears in the trace. The ledger agent then completes the approved action.

## Why this design

The scenario follows a demo from an Ignite 2026 session on Claude in Foundry: a card dispute at a fictional bank, a first-pass agent on Claude Opus 5.5 hosted on Azure with its own Entra identity, a blocked attempt to write to a credits ledger, a second agent on Claude Sonnet 5.5 that can write to the ledger but can't see the case files, and every step visible in Foundry observability and Azure Monitor.[^1] It brings together patterns from earlier modules:

| Pattern | Module |
| --- | --- |
| Maker-checker approval and idempotent execution | [06 Tool use](./06-tool-use.md) |
| Versioned agents, Toolbox and hosted agents with managed identity | [09 Foundry Agent Service](./09-foundry-agent-service.md) |
| Cited answers from dispute policy | [10 Foundry IQ](./10-foundry-iq.md) |
| Rubric evaluation of dispute responses | [13 Foundry evaluators](./13-foundry-evaluators.md) |
| Guardrails, per-agent identity, tracing and budgets | [14 Governance](./14-governance.md) |

```mermaid
sequenceDiagram
    participant C as Case agent (Opus)
    participant H as Analyst
    participant L as Ledger agent (Sonnet)
    participant P as Platform (Entra and RBAC)
    C->>C: Read case file, draft recommendation
    C->>H: Draft for review
    H-->>C: Approve, issue credit
    C->>P: Write to credits ledger
    P-->>C: Denied (identity not authorised)
    H->>L: Approved credit instruction
    L->>P: Write to credits ledger
    P-->>L: Allowed
    Note over C,L: Every step traced to Foundry observability and Azure Monitor
```

## Acceptance criteria (planned)

- The case agent's attempt to write to the ledger is denied by the platform, not by a prompt instruction.
- No customer-impacting action happens without analyst approval, and repeating an approved action has no further effect.
- Each recommendation cites the dispute policy it relies on.
- A Rubric evaluation over a synthetic dispute set passes agreed thresholds before the agents are promoted.
- Traces show every model call, tool call and denial.

## Related

- Lab: [THR1001: Many domain agents, one governance model](/labs/w5-thr1001-domain-agents-governance)
- Lab: [LTG1185: Build an AI customer support agent](/labs/w1-ltg1185-support-agent)
- [Responsible AI in financial services](/docs/responsible-ai-fsi)

## Check your understanding

1. Why use two agents with different identities instead of one agent with a "don't issue credits without approval" instruction?

   <details><summary>Answer</summary>

   Separation of duties is enforced by the platform: the agent that reads the case can't move money, and the agent that moves money can't be steered by case-file content. An instruction can be ignored or injected around; a missing permission can't.

   </details>

2. Which evidence would you show an auditor that the control works?

   <details><summary>Answer</summary>

   The trace of the denied ledger write by the case agent, the analyst's approval record, the ledger agent's single successful write, and the evaluation report that gated the release.

   </details>

[^1]: Microsoft Ignite 2026, [BRKSP606: Frontier intelligence you can trust: Claude in Microsoft Foundry](https://ignite.microsoft.com/en-US/sessions/BRKSP606).
