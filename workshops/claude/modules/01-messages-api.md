---
title: "01 Messages API"
sidebar_label: "01 Messages API"
sidebar_position: 1
---

# 01 Messages API

**Duration:** 80 minutes · **Notebooks:** 01–05 · **SDK:** `anthropic` · **Runs:** your machine, against the Foundry inference endpoint[^1]

## Learning objectives

1. Prove which Claude hosting version you are on, and what it costs you in capabilities and capacity.
2. Make an Entra-authenticated Claude call and read every response field, not only the text.
3. Count tokens before you spend, and see how conversation history grows the input.
4. Tell four failures apart: an SDK `TypeError`, a platform `400`, a routing error, and an HTTP `200` that is unusable.
5. Turn a vague triage prompt into a reviewable contract and measure agreement with an analyst key.[^2]

## What you build

An architecture decision record for the hosting choice, and a complaint-triage call whose prompt, cost and failure handling you can defend.

## Notebooks and files

| Notebook | What it covers | Time |
| --- | --- | --- |
| [01-hosting-and-capacity-probe.ipynb](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/01-messages-api/01-hosting-and-capacity-probe.ipynb) | Which Claude am I running, and what does it cost me? No model call | 20 min |
| [02-first-call.ipynb](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/01-messages-api/02-first-call.ipynb) | First Entra-authenticated call, every field read | 10 min |
| [03-token-counting.ipynb](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/01-messages-api/03-token-counting.ipynb) | `count_tokens` before you spend | 15 min |
| [04-failure-modes.ipynb](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/01-messages-api/04-failure-modes.ipynb) | Failure modes that don't look alike | 15 min |
| [05-improving-the-prompt.ipynb](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/01-messages-api/05-improving-the-prompt.ipynb) | Improve the complaint-triage prompt | 20 min |

Concept background: [docs/01-models-and-hosting.md](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/docs/01-models-and-hosting.md) and [docs/02-messages-api.md](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/docs/02-messages-api.md). Shared helpers live in [src/fsi_workshop/clients.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/src/fsi_workshop/clients.py).

## How it works

**Two hosting versions.** Foundry offers Claude hosted on Azure (version 2, runs on Azure infrastructure end to end) and hosted on Anthropic infrastructure (version 1, runs outside Azure). Not every model or feature exists on both.[^3] Hosted on Azure supports the Messages and token-counting APIs; the Files and Skills APIs are Anthropic-hosted only.[^4] Notebook 01 derives the hosting version from which quota pool the deployment consumes, because no deployment property names it.[^5]

**The Messages API on Foundry.** You call `https://<resource>.services.ai.azure.com/anthropic/v1/messages` with the `anthropic` Python package; REST and JavaScript clients send `anthropic-version: 2023-06-01`.[^3] The repo wraps this in `AnthropicFoundry` with a refreshing Entra token provider.[^6]

**The response is a list of blocks.** With adaptive thinking the model decides per request whether to emit a `thinking` block before its answer, so `content[0].text` can return reasoning instead of the answer. Filter blocks by type. A truncated answer returns HTTP `200` with `stop_reason="max_tokens"`, so status-code monitoring misses it.[^7]

**Count, then spend.** `messages.count_tokens()` sizes the exact payload you plan to send. It's for prompt sizing, not a promise about the bill. Messages API calls are stateless, so every follow-up replays the history you include.[^8]

```mermaid
flowchart LR
    P["Prompt and history"] --> C["count_tokens"]
    C -->|"fits budget"| M["messages.create"]
    M --> R["content blocks<br/>stop_reason<br/>usage"]
    R -->|"stop_reason = max_tokens"| F["treat as failure"]
    R -->|"filter type = text"| A["answer"]
```

## Steps

1. Run `01-hosting-and-capacity-probe.ipynb`. Read the `match` line: `match`, `mismatch` or `unknown`. Change `CLASS_SIZE` to your room and write the decision record.
2. Run `02-first-call.ipynb`. Note there is no `temperature` or `top_k`. Run the content-block cell twice and compare block lists. Compare the model's category with the analyst key.
3. Run `03-token-counting.ipynb`. Compare counted and billed input tokens, then watch input grow as history is replayed.
4. Run `04-failure-modes.ipynb`: deprecated parameters fail in the SDK, the same parameters over raw HTTPS get a platform `400`, a bad deployment name fails routing, and a low `max_tokens` returns a `200` you must reject.
5. Run `05-improving-the-prompt.ipynb`. Replace the deliberately mediocre prompt with a contract (categories, severity, regulatory flags, human-review criteria, a tie-breaker) and measure agreement over the same ten complaints.[^2]

## FSI angle

Woodgrove Bank's complaint-remediation team routes complaints from a web form, a call-centre transcript and a regulator referral. The first complaint, a fee charged after written cancellation, is labelled `billing_dispute` by the analyst while the model often says `fee_transparency`. Both are defensible. The fix is a prompt specification with a tie-breaker and an explicit list of regulatory flags, not more re-runs. Notebook 05 calls the result **agreement, not accuracy**: one analyst's key is not adjudicated ground truth.[^9]

:::note[Coming in the Ignite 2026 update]
- Notebooks will run on Claude Sonnet 5.5 and Haiku 5.5. The lesson that `thinking.type: "enabled"` is rejected will become model-aware: Opus 5.5 rejects it, while Sonnet 5.5 and Haiku 5.5 accept it.[^10]
- The failure-mode notebook will be re-tested against current SDK versions before the update lifts the repo's `anthropic` version cap.
- A second scenario will classify chargeback reasons for Tailspin Payments.
:::

## Check your understanding

1. Your dashboard shows 0% errors, but analysts report empty triage results. What happened?

   <details><summary>Answer</summary>

   Responses are being truncated by a low `max_tokens`. They return HTTP `200` with `stop_reason="max_tokens"`. The application must check `stop_reason`, not only the status code.

   </details>

2. Why is "we chose Hosted on Azure" not a complete design decision?

   <details><summary>Answer</summary>

   The decision record must also list the capabilities that hosting choice gives up, for example Files API or Skills API support, which are Anthropic-hosted only. Notebook 01 lists them from the compatibility matrix.

   </details>

3. After the improved prompt, agreement with the analyst key rises. Is the prompt now more accurate?

   <details><summary>Answer</summary>

   Not necessarily. Higher agreement means the prompt better matches one analyst's recorded policy. Read the rows that still disagree and decide whether the rubric, the label or the output is wrong.

   </details>

[^1]: Repo [01-messages-api/README.md](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/01-messages-api/README.md).
[^2]: Repo notebook sources in [notebooks_src/01-messages-api/](https://github.com/dhangerkapil/foundry-claude-workshop/tree/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/01-messages-api) ("What you will learn" sections).
[^3]: Microsoft Learn, [Claude models in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/claude-models) (How Claude models are hosted and billed; API overview).
[^4]: Microsoft Learn, [Compare hosting options for Claude models in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/claude-models-hosting-comparison).
[^5]: Repo [notebooks_src/01-messages-api/01-hosting-and-capacity-probe.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/01-messages-api/01-hosting-and-capacity-probe.py) (section 2).
[^6]: Repo [src/fsi_workshop/clients.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/src/fsi_workshop/clients.py#L46-L68).
[^7]: Repo [notebooks_src/01-messages-api/02-first-call.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/01-messages-api/02-first-call.py) (sections 5–6).
[^8]: Repo [notebooks_src/01-messages-api/03-token-counting.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/01-messages-api/03-token-counting.py).
[^9]: Repo [notebooks_src/01-messages-api/05-improving-the-prompt.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/01-messages-api/05-improving-the-prompt.py).
[^10]: Microsoft Learn, [Claude models in Microsoft Foundry: Thinking and effort](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/claude-models#thinking-and-effort).
