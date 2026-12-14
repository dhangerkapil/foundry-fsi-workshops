---
title: "5. Durable by design"
sidebar_label: "5. Durable by design"
sidebar_position: 5
---

# 5. Durable by design

:::info[Needs]
**Runs with what you have.** The state store and the crash tests need only Azure. The meeting pack's first two waves read Work IQ (a Microsoft 365 tenant); without Microsoft 365 history, each review pack is labelled degraded but still checkpoints and resumes.
:::

## Learning objectives

- Keep long-running agent work in the Foundry durable state store, so a new process can continue after a crash.
- Use create-only checkpoints, content hashes and ETag-guarded progress markers.
- Bind human approvals to the exact text they approve.

## What you build

Two durable workflows on the same hosted agent: **W2**, a meeting pack researched in waves with checkpoints and a progress marker, and **W3**, review packs for several clients with one checkpoint per pack and one approval per draft. You trigger a crash in each and watch a new process restore the finished work.[^1]

## Files it uses

- [src/advisor_team/durable.py](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/src/advisor_team/durable.py): W2, the durable meeting pack
- [src/advisor_team/workflows/review_packs.py](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/src/advisor_team/workflows/review_packs.py) and [src/advisor_team/packs_protocol.py](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/src/advisor_team/packs_protocol.py): W3 and its wire protocol
- [src/advisor_team/advisor.py](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/src/advisor_team/advisor.py): the user-isolated `FoundryStateStore` stores
- [scripts/review_packs.py](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/scripts/review_packs.py) and [scripts/Restart-AgentSession.ps1](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/scripts/Restart-AgentSession.ps1)

## How it works

**The state store.** The Foundry durable state store is server-backed key-value storage for JSON that must survive when a hosted agent's container crashes, restarts or is evicted after an idle period.[^2] The repo opens every store with user isolation, so the platform resolves the caller from the request and one advisor never reads another's memory, history or checkpoints. It uses four stores (`team-client-memory`, `team-conversations`, `team-durable-runs`, `team-preferences`), and a candidate agent gets its own prefix.[^3]

**Your application owns domain progress.** Foundry's guidance for long-running agents keeps progress markers and checkpoints in the state store; the runtime preserves execution metadata, and the application preserves its own progress.[^4][^5] The repo follows that literally: each finished phase is written as a create-only checkpoint (a deterministic key, the result and its SHA-256) **before** the progress marker moves, and the marker moves only with the ETag of the last read.[^1]

**W2, the meeting pack.** Wave 1 searches documents and meetings (Work IQ `retrieve`), wave 2 reads calendar and email (Work IQ `fetch`), wave 3 covers portfolio, firm policy and market news. The crash control stops the process with exit code 75 between two writes. The next call, from any session or process, restores what the marker passed, reuses checkpoints written just before the stop and runs only what's missing.[^1]

**W3, review packs.** The app sends one step per request (`start`, `answer`, `next`, `view`); a middleware answers each in code ahead of the lead agent, and no request runs longer than one pack. Each pack runs W1 for one client and is saved as a create-only checkpoint with its SHA-256. A draft approval counts only if it carries the SHA-256 of the exact recipient, subject and body shown.[^6]

```mermaid
sequenceDiagram
    participant App
    participant P1 as Process 1
    participant P2 as Process 2
    participant SS as State store
    App->>P1: next: pack 1
    P1->>SS: checkpoint pack 1
    App->>P1: next: pack 2
    P1->>SS: checkpoint pack 2
    App->>P1: next: pack 3
    P1->>SS: crash marker
    P1--xP1: exit 75
    App->>P2: next: pack 3 (new session)
    P2->>SS: restore packs 1 and 2
    P2->>SS: checkpoint pack 3
    P2-->>App: draft cards, then summary
```

**What it doesn't claim.** Neither workflow is re-entered by the platform on its own: W2 resumes when asked, W3 when the app sends the step again. Steps run at least once, which is why approvals are bound to exact text.[^7]

## Steps

1. **Arm the crash test** in a new session: ask the agent to arm the crash test (step 7.1 in the repo's walkthrough).[^8]
2. **Run the durable meeting pack** for the story's client. The run stops between two writes (budget 65 s).
3. **What survived:** in a new session, ask what is stored durably for the client. The answer lists stores, counts and sample keys, never contents.
4. **Resume:** ask to resume the meeting pack. The timeline shows the attempts, the processes and every store write; nothing is written twice.
5. **Review packs:** open the app's **Review packs** panel, tick **Crash test**, and start packs for three clients. Keep the panel open: after the stop it sends the step again in a new session. Or from the command line:

   ```powershell
   & $py scripts\review_packs.py --crash-test --approve
   ```

6. Optional: restart a session as idle eviction would, then ask which process is serving you now:

   ```powershell
   .\scripts\Restart-AgentSession.ps1
   ```

## FSI angle

Each quarter, Contoso Wealth advisors prepare review packs for dozens of clients. A container restart halfway through must not duplicate a client email or redo an hour of research. With create-only checkpoints per client and approvals bound to the exact draft text, the compliance team can show that every draft a client received was the one an advisor approved, and that nothing was produced twice.

:::note[Coming in the Ignite 2026 update]
The update will add checkpoints and expected outputs to each step of this module, and show Work IQ's **listen** capability (preview) as a way to start review packs when an analyst alert arrives, instead of a person starting them.[^9]
:::

## Check your understanding

1. Why does the meeting pack write a checkpoint **before** it moves the progress marker?
2. After the review-packs crash, why does the app send the step again in a new conversation?
3. Why must a draft approval carry a SHA-256?

<details><summary>Answer</summary>

1. If the process stops between the two writes, the next run finds a checkpoint the marker hasn't passed yet, verifies it and reuses it, instead of losing or repeating finished work.
2. Foundry keeps the interrupted conversation's turn in flight, so that conversation stays locked; a new conversation gets a new session and process, which reads the run from the state store.
3. Steps run at least once and a model may word a regenerated draft differently, so an approval is valid only for the exact text the advisor saw.

</details>

[^1]: docs/ARCHITECTURE.md, "W2: the durable meeting pack": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/ARCHITECTURE.md#L164-L183
[^2]: Microsoft Learn, Durable state store for Microsoft Foundry hosted agents: https://learn.microsoft.com/azure/foundry/agents/concepts/agent-state-store
[^3]: docs/ARCHITECTURE.md, "State": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/ARCHITECTURE.md#L339-L353 ; docs/PATTERNS.md, "Durable state stores": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/PATTERNS.md#L179-L185
[^4]: Microsoft Learn, Manage state for long-running agents: https://learn.microsoft.com/azure/foundry/agents/how-to/manage-task-state
[^5]: Microsoft Learn, Resilience for long-running Microsoft Foundry hosted agents: https://learn.microsoft.com/azure/foundry/agents/concepts/long-running-agent-resilience
[^6]: docs/ARCHITECTURE.md, "W3: review packs": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/ARCHITECTURE.md#L185-L266
[^7]: docs/ARCHITECTURE.md, "What this sample doesn't claim": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/ARCHITECTURE.md#L447-L458
[^8]: docs/DEMO-WALKTHROUGH.md, "Segment 7: durability and restart": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/DEMO-WALKTHROUGH.md#L781-L908
[^9]: Book of News, "Work IQ expands context, actions and controls for Copilot and agents": https://news.microsoft.com/events/ignite/2026/book-of-news/#microsoft-iq-work-iq-expands-context-actions-and-controls-for-copilot-and-agents
