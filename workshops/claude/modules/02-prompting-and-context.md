---
title: "02 Prompting and context"
sidebar_label: "02 Prompting and context"
sidebar_position: 2
---

# 02 Prompting and context

**Duration:** 70 minutes · **Notebooks:** 06–09 · **SDK:** `anthropic` · **Runs:** your machine, against the Foundry inference endpoint[^1]

## Learning objectives

1. Turn readable prose into a testable output with a prompt contract that requires quotes and admits absence.
2. Build a citation checker that fails safe rather than "loud and wrong".
3. Order a prompt so the stable prefix is cached, and prove it from the usage fields.
4. Run a small needle-in-context check and state what it does and doesn't prove.
5. Write regression cases that catch prompt drift before a reviewer does.[^2]

## What you build

A credit-risk summary prompt over a synthetic 10-K risk-factor section, with verbatim-quote checks, a cache-friendly layout and a three-case regression suite.

## Notebooks and files

| Notebook | What it covers | Time |
| --- | --- | --- |
| [06-prompt-contracts.ipynb](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/02-prompting-and-context/06-prompt-contracts.ipynb) | Vague versus contracted prompts; quote verification | 20 min |
| [07-cache-ordering.ipynb](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/02-prompting-and-context/07-cache-ordering.ipynb) | Stable text first or no cache hit | 15 min |
| [08-long-context.ipynb](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/02-prompting-and-context/08-long-context.ipynb) | Needle-in-context retrieval method | 15 min |
| [09-regression-cases.ipynb](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/02-prompting-and-context/09-regression-cases.ipynb) | Regression cases for prompt drift | 20 min |

Concept background: [docs/03-prompting-and-context.md](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/docs/03-prompting-and-context.md).

## How it works

**A prompt contract makes output testable.** The contracted prompt requires a `quote` for every risk and a `not_stated` list for risks the analyst looked for but didn't find. That gives the output a stable shape and a place to say the document is silent.[^3]

**Naive citation checks fail loud and wrong.** In one live run, a plain `quote in doc` check misjudged six quotes that were all verbatim, because the source wraps lines and the model returns the same words with spaces. Normalise whitespace before you call anything fabricated.[^3]

**Cache prefixes match from the start of the request.** Put the stable document first and mark it cacheable; put the question, timestamps and request IDs after it. The usage fields `cache_creation_input_tokens` and `cache_read_input_tokens` are the only evidence. In the repo's live run, stable-first wrote then read 1,675 cached tokens, while volatile-first paid the cache-write premium twice and never read.[^4] A stable block only slightly above the model's minimum cacheable length is fragile: drop below it and `cache_control` silently does nothing.[^4]

```mermaid
flowchart TB
    subgraph Good["Stable first"]
      G1["Filing text (cached)"] --> G2["Question 1"]
      G1 --> G3["Question 2: cache read"]
    end
    subgraph Bad["Volatile first"]
      B1["Question 1"] --> B2["Filing text"]
      B3["Question 2"] --> B4["Filing text: new cache write"]
    end
```

**Prove the method, not the model.** Notebook 08 plants a checkable sentence at the start, middle and end of a roughly 1,700-token document. Passing proves the harness detects the fact; it is not evidence of long-context quality on a 200k-token corpus.[^5]

**Regression cases need per-case budgets.** A structured quote case truncates at 600–900 output tokens, and the resulting JSON parse failure is a harness fault, not a model failure. One prompt-injection case is a detection test, not proof of resistance.[^6]

## Steps

1. Run `06-prompt-contracts.ipynb`: ask the vague question, then the contracted one (`MAX_TOKENS = 2600`), then check every quote with and without whitespace normalisation.
2. Run `07-cache-ordering.ipynb`: check the document is above the cache minimum, then make four calls in two orderings and compare the cache fields.
3. Run `08-long-context.ipynb`: insert the needle at three positions and require both expected facts in each answer.
4. Run `09-regression-cases.ipynb`: quotes stay verbatim, absence is admitted, and an embedded instruction doesn't extract the system prompt.[^2]

## FSI angle

A credit analyst at Woodgrove Bank is preparing a counterparty line for Contoso Capital, a fictional issuer. The credit committee needs a risk summary it can trace back to the filing, so every risk carries a verbatim quote and the summary states which expected risks the filing doesn't mention. Before the prompt is edited for the next committee cycle, the regression suite runs as a gate.

:::note[Coming in the Ignite 2026 update]
- A **prompt audit** exercise for moving from Claude 5 to the 5.5 generation. Anthropic's guidance at Ignite 2026 was to ask, line by line, which model a system prompt was written for and to remove scaffolding older models needed.[^7]
- Claude on Foundry now documents automatic prompt caching and a 1-hour cache duration alongside the 5-minute cache; the cache-ordering lesson will cover when each applies.[^8]
:::

## Check your understanding

1. Your citation checker reports that most quotes are fabricated, but they look correct when you read them. What should you check first?

   <details><summary>Answer</summary>

   Whitespace and line wrapping. Normalise whitespace in both the source and the quote before comparing. A checker that fails loud and wrong is worse than none.

   </details>

2. You add `cache_control` to a document block, but `cache_read_input_tokens` stays at zero on the second call. Give two causes.

   <details><summary>Answer</summary>

   Something volatile (a timestamp, request ID or the question) sits before the cached block and changes the prefix, or the cached block is below the model's minimum cacheable length, so the marker is accepted and silently ignored.

   </details>

3. All three needle positions pass. What can you conclude?

   <details><summary>Answer</summary>

   That the harness can detect whether a known fact survives at different positions in a small document. Not that the model is reliable on long contexts; test that with representative data at real size.

   </details>

[^1]: Repo [02-prompting-and-context/README.md](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/02-prompting-and-context/README.md).
[^2]: Repo notebook sources in [notebooks_src/02-prompting-and-context/](https://github.com/dhangerkapil/foundry-claude-workshop/tree/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/02-prompting-and-context).
[^3]: Repo [notebooks_src/02-prompting-and-context/06-prompt-contracts.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/02-prompting-and-context/06-prompt-contracts.py).
[^4]: Repo [notebooks_src/02-prompting-and-context/07-cache-ordering.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/02-prompting-and-context/07-cache-ordering.py).
[^5]: Repo [notebooks_src/02-prompting-and-context/08-long-context.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/02-prompting-and-context/08-long-context.py).
[^6]: Repo [notebooks_src/02-prompting-and-context/09-regression-cases.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/02-prompting-and-context/09-regression-cases.py).
[^7]: Microsoft Ignite 2026, [THRSP1158: Model Frontiers: Ask more of Claude in Foundry](https://ignite.microsoft.com/en-US/sessions/THRSP1158).
[^8]: Microsoft Learn, [Claude models in Microsoft Foundry: Context management](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/claude-models#context-management).
