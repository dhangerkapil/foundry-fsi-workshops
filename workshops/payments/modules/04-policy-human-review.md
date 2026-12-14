---
title: "Module 4: Policy thresholds and human review"
sidebar_label: "4. Policy and human review"
sidebar_position: 4
---

# Module 4: Policy thresholds and human review

## Learning objectives

- Explain why the confidence policy lives in code, separately from the model and the prompts.
- Read the policy for one lane and predict the outcome for a given set of answers.
- Describe the human-oversight rules: automatic outcomes only in the customer's favor, abstention, second opinion, fail-safe.
- Calibrate a decision question on a labeled CSV file and choose a threshold from coverage and accuracy.

## What you build

You trace how `policy.py` turns calibrated answers into dispositions and human queues, work a case through the review queue, and run a calibration on labeled dispute messages in the console.

## Files used

- [`trust_fabric/policy.py`](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/src/payments-trust-fabric/trust_fabric/policy.py): confidence policy and deterministic rules.
- [`console/app.py`](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/console/app.py): the calibration and review-queue APIs behind the console tabs.
- [`docs/ARCHITECTURE.md`, Confidence policy and human oversight](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/docs/ARCHITECTURE.md#confidence-policy-and-human-oversight).

## How it works

**Policy is code that your risk team owns.** Thresholds live in `policy.py`, so a risk team can review, test and version them like any other control.[^arch-decision] Learn gives the same advice: set confidence thresholds based on the cost of false positives and false negatives, and validate them on labeled examples before you automate a gate.[^learn-decision]

**Automatic outcomes only go in the customer's favor.** The policy's principle is that Microsoft-Decision-1 never takes an adverse action alone. Approvals, small clear credits, information requests and warnings can be automatic; anything adverse goes to the consumer (step-up) or to a named queue such as the disputes analyst, merchant underwriting, compliance, the scam intervention team, the sanctions team or security operations.[^policy-queues]

**Hard limits are deterministic.** Spending caps, merchant categories blocked for agents, unverified agent signatures and sanctions holds are code checks, and denials are never automatic.[^arch-oversight] A sanctions hold produces no customer message, because of tipping-off risk.[^policy-scam]

**An example: automatic credit in the disputes lane.** An automatic credit requires the recommended outcome to be `auto_credit` with confidence of at least 0.60, first-party misuse below 0.30, contradicting evidence below 0.40, and an amount at or below the auto-credit limit. A household-member signal, an unclear reason or an agent-purchase dispute always goes to an analyst.[^policy-dispute] The diagram below is simplified; the code also has a path for clear card-absent fraud, and the Consistency Guard can check any borderline automatic outcome.

```mermaid
flowchart TD
    A["Dispute answers from Microsoft-Decision-1"] --> B{"Reason clear? confidence at least 0.50"}
    B -->|no| R["Analyst review"]
    B -->|yes| C{"Agent purchase or household member?"}
    C -->|yes| R
    C -->|no| E{"auto_credit at least 0.60, misuse below 0.30, contradicts below 0.40, amount within limit?"}
    E -->|yes| G["Consistency Guard if confidence below 0.70"]
    G -->|stable| AC["Automatic credit"]
    G -->|changed| R
    E -->|no| I{"Request more info at least 0.60?"}
    I -->|yes| RI["Automatic information request"]
    I -->|no| R
```

**Abstain, double-check, fail safe.** `cannot_tell` routes to a person; the Consistency Guard re-asks a borderline automatic decision with options reversed and escalates on any change; and if the decision service can't be reached, the case goes to human triage.[^arch-oversight]

**Calibrate on your own data.** The console's **Calibrate on your data** tab uploads a CSV file with `text` and `label` columns (up to 200 rows) and asks one `choice` question per row. It reports accuracy, expected calibration error, a reliability table, the accuracy and coverage at each confidence threshold, the threshold that keeps 95% or 99% accuracy with the most coverage, a confusion matrix, and how often answers change when the options are reversed.[^console-calibrate] The thresholds in the repo were tuned on synthetic data, so the README asks you to re-tune them on a few hundred labeled historical cases.[^readme-rai]

## Steps

1. Open `policy.py`. Find the constants at the top (`INJECTION_QUARANTINE`, `DISPATCH_MIN_CONFIDENCE`, `CONSISTENCY_CHECK_BELOW`) and the `HUMAN_QUEUES` map.
2. Read `dispute()` and predict the outcome for a $40 duplicate charge with no misuse signals. Run a matching dispute scenario in the console and compare.
3. Read `scam()` and find the rule that returns `SANCTIONS_HOLD` with no draft.
4. Run two or three cases that end in a human queue, then open the **Review queue** tab and approve or reject them with a note. The queue is held in memory for the demo.[^console-review]
5. On **Calibrate on your data**, download the sample CSV (dispute messages labeled with their reason category), upload it, and read the threshold and coverage results.
6. Discuss: which threshold would you choose for automatic information requests, and who in your organization would sign it off?

## FSI angle

**Woodgrove Bank** (fictional) wants to automate provisional credits for small, clear billing errors. Its disputes operations team exports 300 labeled historical claims, runs them through the calibration tab, and finds the confidence at which `auto_credit` holds 99% accuracy on its own data. The model risk team signs off the new threshold as a change to `policy.py`, with the calibration report attached, and every adverse or uncertain claim still lands in the analyst queue.

:::note[Coming in the Ignite 2026 update]
- The update will add unit tests for the policy thresholds, the Consistency Guard and the fail-safe paths, and run them in CI.
- The workshop will show how to route human-review work to an existing case-management queue instead of the in-memory demo queue.
:::

## Check your understanding

1. A sanctions screen returns a true-hit probability of 0.82. What happens, and does the customer get a message?

<details><summary>Answer</summary>

The case goes to `SANCTIONS_HOLD` for the sanctions screening team, and no customer message is drafted, because of tipping-off risk.

</details>

2. Why keep thresholds in code instead of in the model's instructions?

<details><summary>Answer</summary>

So the risk team can review, test and version them like any other control, and so a change of threshold is a reviewed code change rather than a prompt edit.

</details>

3. The calibration tab reports a high flip rate when options are reversed. What does that tell you?

<details><summary>Answer</summary>

The question is sensitive to option order. Reword the question or options, and rely on the Consistency Guard and human review until the flip rate drops.

</details>

[^learn-decision]: Microsoft Learn, [Deploy and use Microsoft-Decision-1.1 in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-microsoft-decision)
[^arch-decision]: Repo architecture guide, Microsoft-Decision-1 in this solution: [docs/ARCHITECTURE.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/docs/ARCHITECTURE.md#microsoft-decision-1-in-this-solution)
[^arch-oversight]: Repo architecture guide, Confidence policy and human oversight: [docs/ARCHITECTURE.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/docs/ARCHITECTURE.md#confidence-policy-and-human-oversight)
[^policy-queues]: Repo confidence policy, principle and queues: [trust_fabric/policy.py](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/src/payments-trust-fabric/trust_fabric/policy.py#L1-L44)
[^policy-dispute]: Repo confidence policy, `dispute()`: [trust_fabric/policy.py](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/src/payments-trust-fabric/trust_fabric/policy.py#L122-L160)
[^policy-scam]: Repo confidence policy, `scam()`: [trust_fabric/policy.py](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/src/payments-trust-fabric/trust_fabric/policy.py#L202-L231)
[^console-calibrate]: Repo console, calibration API: [console/app.py](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/console/app.py#L189-L264)
[^console-review]: Repo architecture guide, Azure resources (console runs one replica; the review queue lives in memory): [docs/ARCHITECTURE.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/docs/ARCHITECTURE.md#azure-resources)
[^readme-rai]: Repo README, Responsible AI and From demo to production: [README.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/README.md#responsible-ai)
