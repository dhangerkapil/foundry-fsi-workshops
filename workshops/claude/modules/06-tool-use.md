---
title: "06 Tool use"
sidebar_label: "06 Tool use"
sidebar_position: 6
---

# 06 Tool use

**Duration:** 105 minutes · **Notebooks:** 22–25 · **SDK:** `anthropic` · **Runs:** your machine, against the Foundry inference endpoint[^1]

## Learning objectives

1. Read the raw `tool_use` and `tool_result` protocol and see that tools run in your client, not in the model.
2. Measure parallel tool calls and `tool_choice` behaviour on your own endpoint rather than assuming them.
3. Separate read-only tools from state-changing actions, and enforce maker-checker approval and idempotency outside the model.
4. Turn tool exceptions into `tool_result` blocks with `is_error`, and cap every loop with a turn ceiling.[^2]

## What you build

A card-fraud triage loop that reads alert, cardholder and transaction context freely, but can only *propose* a card block that a second person must approve.

## Notebooks and files

| Notebook | What it covers | Time |
| --- | --- | --- |
| [22-client-tools.ipynb](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/06-tool-use/22-client-tools.ipynb) | Client-side tools and the raw loop | 25 min |
| [23-parallel-and-tool-choice.ipynb](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/06-tool-use/23-parallel-and-tool-choice.ipynb) | Parallel tool use and `tool_choice` | 25 min |
| [24-approval-before-action.ipynb](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/06-tool-use/24-approval-before-action.ipynb) | Approval before action | 30 min |
| [25-tool-errors-and-limits.ipynb](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/06-tool-use/25-tool-errors-and-limits.ipynb) | Tool errors and turn ceilings | 25 min |

Supporting files: [src/fsi_workshop/approvals.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/src/fsi_workshop/approvals.py) (maker-checker helper), [src/fsi_workshop/budget.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/src/fsi_workshop/budget.py) (ceilings) and [docs/07-tool-use.md](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/docs/07-tool-use.md).

## How it works

**The model asks; your code acts.** Claude returns a `tool_use` block naming a tool and its input. Your code executes it and replies with a `tool_result`. The loop continues until `stop_reason` is no longer `tool_use`. Notebook 22 starts with the raw protocol instead of a framework so you can see every turn.[^3] Microsoft Learn distinguishes client-executed tools, which you implement, from server-side tools that the platform runs.[^4]

**Measure, don't assume.** Parallel tool calls and `tool_choice` (`auto`, `any` or a named tool) are measured on the endpoint. In the repo's reference run, forcing a specific tool still returned additional independent tool calls, so a named `tool_choice` was not an exclusivity guarantee there.[^5]

**Maker-checker outside the model.** A model that can block a customer's card without a human isn't deployable at a bank. Notebook 24 exposes no direct `block_card` tool. The model proposes an action, a different identity approves it, self-approval is rejected, and execution is idempotent, all in application code.[^6]

```mermaid
sequenceDiagram
    participant C as Claude
    participant App as Your app
    participant A as Analyst (checker)
    C->>App: tool_use (read-only lookups)
    App-->>C: tool_result (read-only data)
    C->>App: proposes card block
    App->>A: approval request
    A-->>App: approve (different identity)
    App->>App: execute once (idempotent)
```

**Errors are model-visible.** A failing downstream system should return a `tool_result` with `is_error`, so Claude can degrade safely rather than invent certainty. Empty, malformed and unknown-tool results need explicit handling, and a max-turn ceiling stops loops.[^7]

## Steps

1. Run `22-client-tools.ipynb`: define two read-only lookups over the synthetic fraud-alert dataset and print every turn of the loop.
2. Run `23-parallel-and-tool-choice.ipynb`: compare `auto`, `any` and a named tool, and count the tool calls actually returned.
3. Run `24-approval-before-action.ipynb`: watch self-approval fail, approval by a second identity succeed, and a repeated execution do nothing.
4. Run `25-tool-errors-and-limits.ipynb`: inject failures, return them as `is_error` results, and hit the turn ceiling.[^2]

## FSI angle

Woodgrove Bank's fraud desk triages card alerts. Claude can read alerts, cardholder context and recent transactions, and can recommend blocking a card, but only a human checker can approve the block and the system executes it once. The same pattern applies to Relecloud Wealth, where an agent may draft a portfolio rebalancing proposal but an advisor must approve it before any order is placed.

:::note[Coming in the Ignite 2026 update]
Claude on Foundry now documents tool search (both the BM25 and regex versions are supported hosted on Azure) and the MCP connector, which lets the Messages API call remote MCP servers directly.[^4] The update will add both to this module once the re-verified compatibility matrix confirms them on Azure-hosted deployments.
:::

## Check your understanding

1. Where does a client tool actually execute?

   <details><summary>Answer</summary>

   In your application. Claude only returns a `tool_use` request; your code runs the tool and returns a `tool_result`.

   </details>

2. Why is there no `block_card` tool in notebook 24?

   <details><summary>Answer</summary>

   A direct state-changing tool would let the model execute a customer-impacting action. The model may only propose; approval by a second identity and idempotent execution are enforced in application code.

   </details>

3. A downstream service times out. What should the loop send back to Claude?

   <details><summary>Answer</summary>

   A `tool_result` block with `is_error` set and a short error description, so the model can respond safely. The loop must also respect its turn ceiling.

   </details>

[^1]: Repo [06-tool-use/README.md](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/06-tool-use/README.md).
[^2]: Repo notebook sources in [notebooks_src/06-tool-use/](https://github.com/dhangerkapil/foundry-claude-workshop/tree/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/06-tool-use).
[^3]: Repo [notebooks_src/06-tool-use/22-client-tools.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/06-tool-use/22-client-tools.py).
[^4]: Microsoft Learn, [Claude models in Microsoft Foundry: Tools and Tool infrastructure](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/claude-models#tools).
[^5]: Repo [notebooks_src/06-tool-use/23-parallel-and-tool-choice.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/06-tool-use/23-parallel-and-tool-choice.py).
[^6]: Repo [notebooks_src/06-tool-use/24-approval-before-action.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/06-tool-use/24-approval-before-action.py).
[^7]: Repo [notebooks_src/06-tool-use/25-tool-errors-and-limits.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/06-tool-use/25-tool-errors-and-limits.py).
