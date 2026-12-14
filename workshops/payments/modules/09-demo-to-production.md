---
title: "Module 9: From demo to production"
sidebar_label: "9. Demo to production"
sidebar_position: 9
---

# Module 9: From demo to production

## Learning objectives

- List the changes the repo says a real deployment needs, and who owns each.
- Explain how the agent fits next to existing payment systems, fraud models and case management.
- Adapt the decision pattern to another domain in four steps.

## What you build

A one-page production plan for one lane at your organization, and a sketch of the same pattern in a second domain.

## Files used

- [`README.md`, From demo to production](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/README.md#from-demo-to-production).
- [`docs/ARCHITECTURE.md`, Adapt the pattern to another domain](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/docs/ARCHITECTURE.md#adapt-the-pattern-to-another-domain).
- [`trust_fabric/case.py`](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/src/payments-trust-fabric/trust_fabric/case.py): where the demo's reference-data lookups live.

## How it works

**The production shape.** In production, issuer, network, acquirer or wallet systems send events to the hosted agent's endpoint and act on what it returns: the outcome, reasons, any draft message and the decision trace. Adverse or uncertain cases go to people. In the demo, a synthetic dataset and the console stand in for those systems.[^readme-arch]

**What a real deployment needs.** The README lists, at minimum:[^readme-prod]

| Change | What it means | Typical owner |
|---|---|---|
| Connect your payment systems | Replace the lookups in `data/reference.json` (`case.py`) with calls to systems of record | Payments engineering |
| Keep actions with your systems and people | The agent decides and explains; payment systems hold, credit or decline, and people approve adverse actions | Operations |
| Route people's work to case management | Replace the in-memory review queue with the queues teams already use | Operations and platform |
| Secure it | Authentication for every caller, private networking, reviewed role assignments | Security |
| Calibrate on your data | Re-tune `policy.py` on a few hundred labeled historical cases and keep evaluations running | Risk and data science |
| Govern it | Take questions, thresholds and evaluation results through model risk, compliance and sanctions processes | Model risk and compliance |

**Keep your fraud models.** Microsoft-Decision-1 adds judgments over text and context and routes work between agents and people; it doesn't replace existing fraud models.[^readme-rai] Learn's guidance for consequential decisions about people is the same: use the model for decision support with meaningful human review, monitor outcomes for errors and unfair disparities, and tell affected users when AI contributes to a decision.[^learn-decision]

**The pattern travels.** To adapt it to another domain: write the questions (with `cannot_tell`), write the policy (automatic outcomes only where an error is cheap and reversible), add the stage and executor and connect them in the workflow, then label and calibrate with the people who own the risk.[^arch-adapt]

```mermaid
flowchart LR
    Q["1. Write the questions"] --> P["2. Write the policy"]
    P --> S["3. Add stage, executor and edge"]
    S --> L["4. Label and calibrate with risk owners"]
```

## Steps

1. In small groups, pick one lane and fill in the table above for your organization: what replaces each demo component, and who owns it.
2. Find the lookups in `case.py` and list the systems of record that would replace each one.
3. Sketch the pattern for a second domain, for example insurance claims triage or commercial-banking service requests: three questions, the outcomes that may be automatic, and the human queues.
4. Review the site's [Responsible AI in financial services](/docs/responsible-ai-fsi) page and note which items apply to your lane.
5. Clean up when you are done:

   ```bash
   azd down --purge
   ```

## FSI angle

**Contoso Payments** (fictional) plans a pilot of the merchant-integrity lane. Its plan replaces the reference file with calls to the onboarding system, sends underwriter-review cases to its existing case-management queue, puts the agent behind private networking, re-tunes the merchant thresholds on 400 historical onboarding decisions, and books a model risk review with the calibration and evaluation reports attached. Automatic approvals stay limited to low-risk merchants, where an error is cheap and reversible.

:::note[Coming in the Ignite 2026 update]
The update will connect this module to the new governance module and add a checklist that maps each production change to the Foundry feature that supports it.
:::

## Check your understanding

1. In production, who places a hold on a payment: the agent or the payment system?

<details><summary>Answer</summary>

The payment system, after people approve the adverse action. The agent decides and explains.

</details>

2. When adapting the pattern, where should automatic outcomes be allowed?

<details><summary>Answer</summary>

Only where an error is cheap and reversible, and in the customer's favor; everything else goes to a person.

</details>

[^readme-arch]: Repo README, Architecture: [README.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/README.md#architecture)
[^readme-prod]: Repo README, From demo to production: [README.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/README.md#from-demo-to-production)
[^readme-rai]: Repo README, Responsible AI: [README.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/README.md#responsible-ai)
[^arch-adapt]: Repo architecture guide, Adapt the pattern to another domain: [docs/ARCHITECTURE.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/docs/ARCHITECTURE.md#adapt-the-pattern-to-another-domain)
[^learn-decision]: Microsoft Learn, [Deploy and use Microsoft-Decision-1.1 in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-microsoft-decision)
