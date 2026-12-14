---
title: "07 Context, sessions and middleware"
sidebar_label: "07 Context, sessions and middleware"
sidebar_position: 7
description: Inject customer context, persist and resume conversations, and enforce compliance rules around every agent call with Agent Framework middleware.
---

# 07 Context, sessions and middleware

**Day 2 · 60 minutes · hands-on**

## Learning objectives

- Write a **context provider** that captures facts during a conversation and adds them to every later model call.
- Store conversation history where you choose (in memory, a custom store, or Redis), and **suspend and resume** a session.
- Use **middleware** to block, log, rewrite or terminate agent runs and tool calls, at agent level or for a single run.
- Map these hooks to familiar controls: PII protection, high-value transaction checks, audit trails and disclaimers.

## What you build

A KYC agent that fills in a customer profile as it talks, a compliance officer whose conversations are written to an auditable store, a claims agent that can pause and resume, and a compliance agent wrapped in layers of middleware.

| Notebook | Focus | Scenario |
|---|---|---|
| [`context-providers/1-simple-context-provider`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/context-providers/1-simple-context-provider.ipynb) | Custom `ContextProvider` | KYC profile collection |
| [`threads/1-custom-chat-message-store-thread`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/threads/1-custom-chat-message-store-thread.ipynb) | Custom `HistoryProvider` | Compliance-ready conversation audit trail |
| [`threads/2-redis-chat-message-store-thread`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/threads/2-redis-chat-message-store-thread.ipynb) | `RedisHistoryProvider` (needs local Redis) | Distributed customer sessions |
| [`threads/3-suspend-resume-thread`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/threads/3-suspend-resume-thread.ipynb) | Serialize and resume an `AgentSession` | Insurance claim continuity |
| [`middleware/1-agent-and-run-level-middleware`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/middleware/1-agent-and-run-level-middleware.ipynb) | Agent-level vs run-level scope | Transaction compliance monitoring |
| [`middleware/2-function-based-middleware`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/middleware/2-function-based-middleware.ipynb) | Function form | Trade execution logging |
| [`middleware/3-class-based-middleware`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/middleware/3-class-based-middleware.ipynb) | Class form | Credit limit assessment with PII blocking |
| [`middleware/4-decorator-middleware`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/middleware/4-decorator-middleware.ipynb) | Decorator form | Portfolio rebalancing |
| [`middleware/5-chat-middleware`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/middleware/5-chat-middleware.ipynb) | Chat (model-call) middleware | Customer service message filtering |
| [`middleware/6-exception-handling-with-middleware`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/middleware/6-exception-handling-with-middleware.ipynb) | Recover from tool failures | Market data service recovery |
| [`middleware/7-middleware-termination`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/middleware/7-middleware-termination.ipynb) | Stop a run before or after the model | Transaction compliance screening |
| [`middleware/8-override-result-with-middleware`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/middleware/8-override-result-with-middleware.ipynb) | Rewrite the result | Adding compliance disclaimers |
| [`middleware/9-shared-state-middleware`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/middleware/9-shared-state-middleware.ipynb) | Middleware that shares state | Transaction audit trail |

Live in class: context provider 1, threads 1 and 3, middleware 1, 3, 7 and 9. The rest form a pattern gallery for self-paced study.

## How it works

**Context providers run around every model call.** A `ContextProvider` can add instructions or facts before the model is called and inspect the messages afterwards. Notebook 1 uses this to extract KYC fields (full name, account type, income bracket, employment status) from what the customer says and to keep asking for whatever is missing.[^ctx1][^learn-ctx]

**History providers decide where the conversation lives.** By default the history stays in memory. A custom `HistoryProvider` writes every message to a store you control (notebook 1 in `threads/`), and `RedisHistoryProvider` shares sessions across processes (notebook 2). An `AgentSession` can be serialized with `to_dict()` and restored with `AgentSession.from_dict(...)`, which is how notebook 3 suspends a claim conversation and picks it up later.[^threads][^learn-storage]

**Middleware intercepts at three levels.** *Agent* middleware wraps a whole run, *function* middleware wraps each tool call, and *chat* middleware wraps each call to the model. Middleware can be registered on the agent (applies to every run) or passed to one `run()` call. It can block a request, log it, change the result, or terminate the run.[^mw1][^learn-mw]

```mermaid
flowchart LR
  U[User request] --> AM[Agent middleware: PII check, audit]
  AM --> CP[Context provider: KYC profile]
  CP --> CM[Chat middleware: message filter]
  CM --> M[Model]
  M --> FM[Function middleware: high-value check]
  FM --> T[Tool]
  T --> R[Result]
  R --> AM2[Agent middleware: add disclaimer]
  AM2 --> U2[Response]
```

## Steps

1. Run `context-providers/1-simple-context-provider.ipynb` and watch the profile fill in across turns.
2. Run `threads/1-custom-chat-message-store-thread.ipynb`, then `threads/3-suspend-resume-thread.ipynb`.
3. Optional: start Redis (`docker run -d --name redis-workshop -p 6379:6379 redis:7-alpine`) and run `threads/2-redis-chat-message-store-thread.ipynb`.
4. Run `middleware/1`, `3`, `7` and `9`. In notebook 1, note which runs are blocked by agent-level middleware and which extra checks apply only to the high-value run.
5. Browse the remaining middleware notebooks as a reference.

## FSI angle

**Woodgrove Bank**'s payments assistant must never echo a full card number, must route any transfer above a threshold for extra checks, and must keep a complete record of every conversation for seven years. Agent middleware blocks prompts containing PII patterns; function middleware adds a second check on the transfer tool when the amount is high; a custom history provider writes every message to the bank's records store; and result middleware appends the required disclosure to anything that resembles advice. The controls are ordinary, testable Python, separate from the prompt.

:::note[Coming in the Ignite 2026 update]
The patterns stay. The update will move the notebooks to the current Agent Framework release and refresh the explanatory text to current class names. It will also show where platform **guardrails** (module 13) complement middleware: guardrails apply policy in the service at defined intervention points, while middleware enforces your own business rules in code.[^guardrails]
:::

## Check your understanding

1. You need to stop any request that mentions "offshore" before the model sees it. Which hook do you use?

   <details><summary>Answer</summary>Agent (or chat) middleware that terminates the run before the model is called, as in the pre-termination example in middleware notebook 7.</details>

2. What is the difference between registering middleware on the agent and passing it to `run()`?

   <details><summary>Answer</summary>Agent-level middleware applies to every run of that agent. Run-level middleware applies only to that one call, which suits checks such as a high-value transaction review.</details>

3. How does notebook 3 let a claims conversation continue the next day?

   <details><summary>Answer</summary>It serializes the <code>AgentSession</code> to a dictionary, stores it, and later restores it with <code>AgentSession.from_dict(...)</code>, so the agent has the earlier context.</details>

[^ctx1]: `agent-framework/context-providers/1-simple-context-provider.ipynb`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/context-providers/1-simple-context-provider.ipynb
[^learn-ctx]: Microsoft Learn (Agent Framework), Context Providers: https://learn.microsoft.com/agent-framework/concepts/agents/conversations/context-providers
[^threads]: `agent-framework/threads/README.md`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/threads/README.md
[^learn-storage]: Microsoft Learn (Agent Framework), Storage: https://learn.microsoft.com/agent-framework/concepts/agents/conversations/storage
[^mw1]: `agent-framework/middleware/README.md`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/middleware/README.md
[^learn-mw]: Microsoft Learn (Agent Framework), Agent Middleware: https://learn.microsoft.com/agent-framework/concepts/agents/middleware/
[^guardrails]: Microsoft Learn, Guardrails and controls overview in Microsoft Foundry: https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview
