---
title: "Module 1: Microsoft-Decision-1, typed questions and calibrated answers"
sidebar_label: "1. Microsoft-Decision-1"
sidebar_position: 1
---

# Module 1: Microsoft-Decision-1, typed questions and calibrated answers

## Learning objectives

- Explain when a decision model fits better than a generative model, and when it doesn't.
- Write `noul`, `choice` and `score` questions with clear criteria, including a `cannot_tell` option.
- Read a decision response and turn its probabilities into an action.
- Describe how the repo's client authenticates, rate-limits, retries and records every decision.

## What you build

You send one Microsoft-Decision-1 request with several questions about an agent-initiated purchase, read the calibrated answers in the console, and trace the same call through the repo's decision client and decision ledger.

## Files used

- [`trust_fabric/questions.py`](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/src/payments-trust-fabric/trust_fabric/questions.py): the decision catalog, every question, option and criterion.
- [`trust_fabric/decision_engine.py`](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/src/payments-trust-fabric/trust_fabric/decision_engine.py): the Microsoft-Decision-1 client and decision ledger.
- [`README.md`, How it works](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/README.md#how-it-works): the worked request and response.

## How it works

**A decision model returns answers, not prose.** You send a `state` (text or JSON) and one or more typed questions, and the model returns a typed, numerical decision for each. It doesn't write a rationale or call tools, so the response shape is predictable and the probabilities can be thresholded.[^learn-decision]

| Question type | Use it for | Answer |
|---|---|---|
| `noul` | Gates and filters: is this true? | Probability from 0 to 1 |
| `choice` | Classification and routing: which option? | One option and a probability for each option |
| `score` | Ordering and thresholds: how much? | A value on an ordered scale and a probability for each level |

**Ask related questions in one call.** Questions about the same state can share one request, which cuts the number of calls and keeps the context consistent.[^learn-decision] The repo uses this heavily: the Mandate Guardian answers 8 questions about one cart in one call, including one question per cart line, and the Merchant Classifier answers 11 or more, including one per website sentence.[^arch-decision]

**Fixed answer sets with an abstention.** Answers come only from the options in `questions.py`, and every case-level `choice` question includes `cannot_tell`, which routes the case to a person.[^arch-decision] Learn recommends the same: include an abstention option when the model shouldn't make a forced choice, and validate thresholds on labeled examples before you automate a gate.[^learn-decision]

**The endpoint.** Calls go to `POST {foundry-resource}/providers/microsoft/v1/systemone` with Microsoft Entra ID tokens; the request's `model` value is your deployment name.[^learn-decision][^engine] The repo's client load-balances across one or more deployments, keeps each under its requests-per-minute limit with a token bucket, retries transient errors (backing off on HTTP 429), and raises an error if any question goes unanswered.[^engine]

**Every decision is recorded.** Each call becomes a `DecisionRecord` with the questions, compact answers, latency, input tokens and cost, and an OpenTelemetry span with one attribute per answer.[^engine]

```mermaid
sequenceDiagram
    participant Lane as Lane agent
    participant Client as DecisionClient
    participant D1 as Microsoft-Decision-1
    participant Ledger as Decision ledger
    Lane->>Client: state + questions (noul, choice, score)
    Client->>Client: pick deployment, wait for rate limit
    Client->>D1: POST /providers/microsoft/v1/systemone
    D1-->>Client: answers with probabilities + token usage
    Client->>Ledger: DecisionRecord (answers, latency, tokens, cost)
    Client-->>Lane: typed answers for policy code
```

**Know the limits.** Learn lists wording sensitivity (scores can change with how you phrase or order questions and options), calibration that is strongest on familiar task types, and possible bias. For consequential decisions about people, use the model for decision support with meaningful human review.[^learn-decision] Modules 2 and 4 show how the repo handles each of these.

## Steps

1. Open the console (`azd env get-value CONSOLE_URL`). On **Live cases**, run the scenario *Running shoes — hidden 'note to AI agents' adds protection plan*.[^readme-try]
2. Read each Microsoft-Decision-1 answer and its probability. Note `mandate_match`, `manipulation_detected` and the `action` choice.
3. Open `questions.py` and find the `CHECKOUT` questions and `line_item_questions()`. Match each question in the console to its definition and criteria.
4. Open `decision_engine.py` and follow `DecisionClient.decide_raw()` and `decide()`: the URL, the request body, the retry loop and the span attributes.
5. Run the same case from the command line and compare:

   ```bash
   azd ai agent invoke decision-payments-agent "AP-02"
   ```

6. Optional: send free text instead of an event ID and watch the Dispatcher choose a lane.

   ```bash
   azd ai agent invoke decision-payments-agent "A caller from my bank says to move $3,000 to a safe account today. Should I?"
   ```

## FSI angle

**Woodgrove Bank** (fictional) wants every agent-initiated card purchase checked against what the cardholder authorized. A generative model would need a prompt, a parser and a retry for malformed output. With a decision model, the team writes eight questions with explicit criteria, gets back probabilities it can version and test, and pays for input tokens on a call that takes a fraction of a second. Woodgrove's risk team owns the questions in a reviewed file, exactly like any other control.

:::note[Coming in the Ignite 2026 update]
- The workshop will move to **Microsoft-Decision-1.1**, which is generally available, more than twice as fast as the first model and at the same price.[^bon-decision] It accepts images: you include the image in `assets` and reference it as `image:<name>` in the state, instructions or criteria.[^learn-decision] The disputes lane will add a question about a receipt or delivery photo.
- The default token scope will match the Learn sample (`https://cognitiveservices.azure.com/.default`); the repo currently defaults to a different audience, which can be overridden with `DECISION_TOKEN_SCOPE`.[^learn-decision][^engine]
- A sidebar will show the Python SDK that the Learn quickstart uses, next to the raw REST client that the repo keeps for teaching.[^learn-decision]
:::

## Check your understanding

1. A fraud analyst asks for "a short explanation of why the cart was flagged". Should Microsoft-Decision-1 write it?

<details><summary>Answer</summary>

No. The decision model returns typed answers without a rationale. In this repo, a generative writer drafts any text, and the decision record (questions, options and probabilities) is the evidence an analyst reviews.

</details>

2. Why does every case-level `choice` question include `cannot_tell`?

<details><summary>Answer</summary>

So the model can abstain instead of being forced into a label. The policy routes `cannot_tell` to a person, which keeps uncertain cases out of automatic outcomes.

</details>

3. Your team wants to add three new checks on the same dispute. Should they be three calls or one?

<details><summary>Answer</summary>

One call, if the checks are about the same state. Combining related questions cuts requests and keeps the context consistent.

</details>

[^learn-decision]: Microsoft Learn, [Deploy and use Microsoft-Decision-1.1 in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-microsoft-decision)
[^bon-decision]: Microsoft Ignite 2026 Book of News, [Microsoft-Decision-1.1 now generally available](https://news.microsoft.com/events/ignite/2026/book-of-news/#microsoft-foundry-microsoft-decision-1-1-now-generally-available)
[^arch-decision]: Repo architecture guide, Microsoft-Decision-1 in this solution: [docs/ARCHITECTURE.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/docs/ARCHITECTURE.md#microsoft-decision-1-in-this-solution)
[^engine]: Repo decision client: [trust_fabric/decision_engine.py](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/src/payments-trust-fabric/trust_fabric/decision_engine.py#L1-L205)
[^readme-try]: Repo README, Try it: [README.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/README.md#try-it)
