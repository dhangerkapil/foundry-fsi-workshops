---
title: "04 Memory and routines"
sidebar_label: "04 Memory and routines"
sidebar_position: 4
description: Give an agent long-term memory across conversations, and run an agent on a schedule with routines.
---

# 04 Memory and routines

**Day 1 · 45 minutes · hands-on**

## Learning objectives

- Create a **memory store** and attach it to an agent with the memory search tool, so it recalls facts across separate conversations.
- Write and search memories directly with the memory store APIs.
- Schedule an agent with a **routine** (cron), inspect its run history and disable it.
- Recognize the records-management questions that long-term memory raises in a regulated firm.

## What you build

A personalized banking assistant that remembers a customer's preferences between conversations, a wealth assistant that stores and recalls a client's risk profile, and a compliance-review agent that runs on a schedule.

| Notebook | Scenario in the repo |
|---|---|
| [`azure-ai-agents/9-agent-memory-search.ipynb`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/azure-ai-agents/9-agent-memory-search.ipynb) | Personalized banking assistant with memory search |
| [`azure-ai-agents/12-agent-memory.ipynb`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/azure-ai-agents/12-agent-memory.ipynb) | Remember and recall a customer's risk profile with the memory store APIs |
| [`azure-ai-agents/11-routines.ipynb`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/azure-ai-agents/11-routines.ipynb) | Scheduled daily compliance review |

All three use preview features, called through the SDK's `beta` surface.[^nb9][^nb11]

## How it works

**A memory store is a managed, searchable store of facts about a user.** Notebook 9 creates a store with a chat model (to extract memories) and an embedding model (to search them), then gives the agent `MemorySearchPreviewTool`. After a conversation, the service extracts durable facts such as "prefers email contact" in the background; the notebook waits for extraction, then opens a *new* conversation and shows the agent recalling them, and later updating them.[^nb9][^memory]

**Scope decides whose memories are whose.** Each scope keeps an isolated collection of memory items, so a customer-facing agent should give every customer their own scope.[^memory] Notebook 9 sets the scope to a fixed customer ID on the tool, and sets a short `update_delay` (5 seconds) so the demo doesn't wait; the notebook notes that production would use a longer delay.[^nb9] Notebook 12 uses the store APIs directly (`create_memory`, `search_memories`) so you can see exactly what is stored and retrieved.[^nb12]

**Routines run an agent without a user in the loop.** Notebook 11 creates a prompt agent, then `beta.routines.create_or_update(...)` with a cron schedule. You list routines, read their run history, then disable and delete the routine.[^nb11][^routines]

```mermaid
sequenceDiagram
  participant C as Customer
  participant A as Agent
  participant M as Memory store
  C->>A: Conversation 1: "Email me, not phone. I'm saving for a house."
  A-->>M: Facts extracted in the background
  C->>A: Conversation 2 (new session): "What should I do with my bonus?"
  A->>M: memory search (scoped to this customer)
  M-->>A: prefers email, saving for a home
  A-->>C: Answer that uses the remembered goals
```

## Steps

1. Run `9-agent-memory-search.ipynb`: create the memory store, configure the memory search tool, create the agent, and work through the four conversations (establish preferences, wait for extraction, recall, update, verify). Run the clean-up cell.
2. Run `12-agent-memory.ipynb`: create a store, write a risk-profile memory, search for it from a new session, then delete the store.
3. Run `11-routines.ipynb`: create the agent, schedule it, list routines and run history, then disable and delete the routine.

## FSI angle

**Contoso Wealth** wants its advisor assistant to remember each client's stated risk tolerance and goals between meetings. Memory is scoped per client, so one client's facts can never surface in another client's conversation. Because remembered facts can drive suitability decisions, Contoso treats the memory store as a record: retention rules apply, the client can ask for memories to be removed, and a nightly **routine** produces a suitability-exception report that compliance reviews each morning.

:::note[Coming in the Ignite 2026 update]
The update will merge notebooks 9 and 12 into one memory lab and replace the fixed scope with **per-user scoping resolved at request time**, as documented on Learn, so one agent serves many clients with isolated memories. It will also cover retention controls.[^memory] Routines are unchanged.
:::

## Check your understanding

1. Why does notebook 9 wait between the first and second conversations?

   <details><summary>Answer</summary>Memory extraction runs asynchronously after a conversation. The agent can only recall facts once the service has extracted and stored them.</details>

2. What goes wrong if every customer shares one memory scope?

   <details><summary>Answer</summary>Facts from one customer could be retrieved in another customer's conversation, which is a privacy and confidentiality breach. Each customer needs their own scope.</details>

3. What is a good first use of routines in a bank?

   <details><summary>Answer</summary>A recurring, read-only review that produces a report for people to act on, such as a nightly exception or compliance summary, rather than anything that takes action on accounts.</details>

[^nb9]: `azure-ai-agents/9-agent-memory-search.ipynb`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/azure-ai-agents/9-agent-memory-search.ipynb
[^nb12]: `azure-ai-agents/12-agent-memory.ipynb`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/azure-ai-agents/12-agent-memory.ipynb
[^nb11]: `azure-ai-agents/11-routines.ipynb`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/azure-ai-agents/11-routines.ipynb
[^memory]: Microsoft Learn, Create and use memory in Foundry Agent Service (preview): https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage
[^routines]: Microsoft Learn, Automate agents with routines: https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines
