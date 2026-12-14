---
title: "05 Model behaviour and cost"
sidebar_label: "05 Model behaviour and cost"
sidebar_position: 5
---

# 05 Model behaviour and cost

**Duration:** 115 minutes · **Notebooks:** 18–21 · **SDK:** `anthropic` · **Runs:** your machine, against the Foundry inference endpoint[^1]

## Learning objectives

1. Use adaptive thinking with an effort level, and recognise why the legacy extended-thinking syntax fails on current models.
2. Stream responses and know which checks can only run after the stream completes.
3. Create an explicit cache breakpoint, read cache write and read fields, and see a one-character change invalidate the read.
4. Count tokens before sending and size a shared deployment against RPM, input-token and output-token limits.[^2]

## What you build

Measured evidence of how effort, streaming and caching change latency, tokens and estimated cost for one fraud and credit-risk workload, plus the capacity arithmetic for a class or a team.

## Notebooks and files

| Notebook | What it covers | Time |
| --- | --- | --- |
| [18-thinking-and-effort.ipynb](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/05-model-behaviour/18-thinking-and-effort.ipynb) | Adaptive thinking and effort | 35 min |
| [19-streaming.ipynb](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/05-model-behaviour/19-streaming.ipynb) | Server-sent event streaming | 20 min |
| [20-prompt-caching-measured.ipynb](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/05-model-behaviour/20-prompt-caching-measured.ipynb) | Cache write, read and invalidation | 35 min |
| [21-token-counting-and-limits.ipynb](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/05-model-behaviour/21-token-counting-and-limits.ipynb) | `count_tokens`, shared limits and safe 429 handling | 25 min |

Concept background: [docs/06-model-behaviour.md](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/docs/06-model-behaviour.md). Cost assumptions: [docs/delivery/cost-model.md](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/docs/delivery/cost-model.md).

## How it works

**Adaptive thinking and effort.** Adaptive thinking lets Claude decide when and how much to think, and the `effort` parameter steers depth against token use. Allowed `thinking` and `effort` values differ by model: for example, Opus 5.5 accepts `adaptive`, rejects `enabled`, and allows `disabled` only at effort `high` or below, while Sonnet 5.5 and Haiku 5.5 accept all three. `xhigh` produces the same result as `max`.[^3] The repo's notebook, written for Claude 5, teaches that `thinking.type="enabled"` returns `400`, and compares output tokens, latency and estimated cost across effort levels without overselling a single run.[^4]

**Streaming is a user-experience choice, not a discount.** `client.messages.stream` shows progress sooner, but schema validation, policy checks and final usage accounting happen only after the stream completes.[^5]

**Caching, measured.** An explicit breakpoint writes the prefix once; later calls read it at a lower rate. A one-character change in the cached prefix turns the next read into a new write. Prompts below the minimum cacheable length silently get no cache read, so the notebook claims savings only from the returned usage fields.[^6] The repo estimates cost from Anthropic's published per-model rates, which Foundry converts before Claude Consumption Unit billing; customer discounts, currency and tax are excluded.[^6]

**Three independent limits.** Claude deployments are limited by requests per minute (RPM), uncached input tokens per minute (ITPM) and output tokens per minute (OTPM).[^7] The reference Sonnet deployment reported 20 RPM and 20,000 ITPM, and the notebook uses arithmetic rather than a load test to show which limit binds first. It also warns that newer tokenizers can produce more tokens for the same text, so a same-price-per-token comparison can understate cost.[^8]

```mermaid
flowchart LR
    W["Workload profile"] --> RPM["Requests per minute"]
    W --> ITPM["Uncached input tokens per minute"]
    W --> OTPM["Output tokens per minute"]
    RPM --> B{"Which binds first?"}
    ITPM --> B
    OTPM --> B
    B --> S["Stagger, move heavy labs,<br/>or request quota at T-14"]
```

## Steps

1. Run `18-thinking-and-effort.ipynb`: send the legacy `enabled` shape and read the `400`, then compare adaptive thinking at several effort levels for output tokens, latency and estimated cost.
2. Run `19-streaming.ipynb`: stream a fraud explanation and list the event types that arrive before the final message.
3. Run `20-prompt-caching-measured.ipynb`: write a cache over a synthetic 10-K excerpt, read it, then change one character and watch the read disappear.
4. Run `21-token-counting-and-limits.ipynb`: count tokens, project class or team load against RPM and ITPM, and capture request ID and retry-after metadata if a single `429` occurs. Don't deliberately load-test a shared resource.[^2]

## FSI angle

Tailspin Payments' fraud-operations team wants clearer escalation explanations, but its shared deployment has strict RPM, token and cost ceilings. The team compares low and high effort on the same alerts and reports cost per alert and latency, not a feeling that the answer is better. For a credit-policy manual that every analyst query reuses, caching the manual as a stable prefix cuts repeated input cost, provided it stays above the minimum cacheable length.

:::note[Coming in the Ignite 2026 update]
- Thinking and effort notebooks will become model-aware for Opus 5.5, Sonnet 5.5 and Haiku 5.5, using the per-model tables on Microsoft Learn.[^3]
- New context-management content: automatic prompt caching, the 1-hour cache, message threads (beta) and task budgets (beta) are documented for Claude in Foundry.[^9] At Ignite 2026 Anthropic said compaction is in beta on Foundry, while effort and the memory tool are generally available hosted on Azure.[^10]
- The cost model will be recalculated for the 5.5 generation.
:::

## Check your understanding

1. A request with `thinking={"type": "enabled", "budget_tokens": 4000}` returns `400` on one Claude deployment but works on another. Why?

   <details><summary>Answer</summary>

   Allowed thinking types vary by model. For example, Opus 5.5 rejects `enabled`, while Sonnet 5.5 and Haiku 5.5 accept it. Check the per-model thinking table and prefer `adaptive` plus `effort`.

   </details>

2. Does streaming reduce the cost of a response?

   <details><summary>Answer</summary>

   No. It changes perceived latency, not token cost. Validation and final usage accounting still happen after the stream completes.

   </details>

3. Twelve learners each send a 2,000-token uncached request in the same minute to a deployment with 20 RPM and 20,000 ITPM. Which limit binds?

   <details><summary>Answer</summary>

   Input tokens: demand is 12 RPM but about 24,000 ITPM, which exceeds 20,000. Long outputs would also need an OTPM check.

   </details>

[^1]: Repo [05-model-behaviour/README.md](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/05-model-behaviour/README.md).
[^2]: Repo notebook sources in [notebooks_src/05-model-behaviour/](https://github.com/dhangerkapil/foundry-claude-workshop/tree/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/05-model-behaviour).
[^3]: Microsoft Learn, [Claude models in Microsoft Foundry: Thinking and effort](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/claude-models#thinking-and-effort).
[^4]: Repo [notebooks_src/05-model-behaviour/18-thinking-and-effort.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/05-model-behaviour/18-thinking-and-effort.py).
[^5]: Repo [notebooks_src/05-model-behaviour/19-streaming.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/05-model-behaviour/19-streaming.py).
[^6]: Repo [notebooks_src/05-model-behaviour/20-prompt-caching-measured.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/05-model-behaviour/20-prompt-caching-measured.py).
[^7]: Microsoft Learn, [Claude models in Microsoft Foundry: Quotas and rate limits](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/claude-models#quotas-and-rate-limits).
[^8]: Repo [notebooks_src/05-model-behaviour/21-token-counting-and-limits.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/05-model-behaviour/21-token-counting-and-limits.py) and [README.md](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/README.md) (The capacity problem, stated plainly).
[^9]: Microsoft Learn, [Claude models in Microsoft Foundry: Context management](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/claude-models#context-management) and Available Claude models (token budgets marked beta).
[^10]: Microsoft Ignite 2026, [THRSP1158: Model Frontiers: Ask more of Claude in Foundry](https://ignite.microsoft.com/en-US/sessions/THRSP1158).
