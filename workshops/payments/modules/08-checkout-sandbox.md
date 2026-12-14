---
title: "Module 8: Agent-initiated checkout with a card-network sandbox (coming soon)"
sidebar_label: "8. Checkout sandbox (coming soon)"
sidebar_position: 8
---

# Module 8: Agent-initiated checkout with a card-network sandbox (coming soon)

:::info[Coming soon]
This module will arrive with the Ignite 2026 update. The details below describe the planned shape; the sandbox, its APIs and its test credentials are still to be confirmed. Until then, use the repo's agentic checkout lane as the working example.
:::

## What it will teach

How to take the agentic checkout lane from synthetic events to a realistic flow: an AI shopping agent builds a cart for a shopper, the Trust Fabric decides whether the purchase matches what the shopper authorized, and only then does the flow request an authorization from **a card network's sandbox** (test environment, test credentials, no real money). You will see where the decision belongs in the flow, what the issuer receives, and how a later dispute about an agent purchase is handled.

## Why it matters

Agents now shop, pay and request refunds for people, and every such action needs a decision that is fast, consistent, cheap and auditable.[^readme-pattern] Testing that decision against a network's sandbox, rather than against a JSON file, exercises the parts that break in production: identities, credentials, timeouts, declines and step-up.

## What the repo already has

The agentic checkout lane takes the shopper's intent mandate (text plus a hard spending cap), the AI agent's identity (signature and registry status), the cart, and the agent's browsing trace. The Mandate Guardian asks whether the cart matches the mandate, whether there are out-of-scope items, whether a page manipulated the agent, and one question per cart line, alongside deterministic checks for the spending cap, blocked merchant categories and unverified agent signatures. Outcomes are approve, consumer step-up or risk review, and a manipulating merchant is referred for its own integrity case.[^arch-checkout] For agent-purchase disputes, the Agent Liability Arbiter asks whether the agent exceeded the mandate, whether the merchant steered it, and whether the consumer confirmed the purchase.[^arch-disputes]

## Planned flow

```mermaid
sequenceDiagram
    participant Shopper
    participant SA as Shopping agent
    participant TF as Trust Fabric (hosted agent)
    participant NS as Card network sandbox
    participant Iss as Issuer (fictional)
    Shopper->>SA: Intent and spending cap
    SA->>TF: Mandate, agent identity, cart, browsing trace
    TF->>TF: Mandate Guardian + deterministic checks
    alt Approve
        TF->>NS: Authorization request (test credential)
        NS->>Iss: Route to issuer
        Iss-->>NS: Approve or decline
        NS-->>SA: Result
    else Step-up
        TF-->>Shopper: One-screen confirmation request
    else Risk review
        TF-->>SA: Paused for review, case to risk desk
    end
```

## Planned content

- **Sandbox calls as governed tools.** Wrap the sandbox's authorization and status calls as tools that the hosted agent reaches through a Foundry toolbox, rather than code in the agent.[^learn-toolbox]
- **Outbound limits.** Allow the hosted agent to reach only the sandbox's domains with an egress policy (preview).[^upd-egress]
- **Decide before you authorize.** Keep Microsoft-Decision-1 and the policy code in front of the authorization call, so a manipulated cart never reaches the network.[^arch-checkout][^learn-decision]
- **Evidence for disputes.** Carry the decision record into the dispute flow, so a later agent-purchase dispute can be settled with the original mandate, answers and confirmation.[^arch-disputes]
- **Evaluate the flow.** Extend the golden set with sandbox scenarios (approvals, declines, step-ups, timeouts) and run the module 5 evaluators against them.

## FSI angle

**Woodgrove Bank** (fictional), acting as the issuer, pilots agent-initiated checkout with a fictional merchant, **Tailwind Traders**. In the card network's sandbox, a shopping agent tries to add a protection plan that a hidden page note claims the shopper pre-approved. The Mandate Guardian flags the manipulation, no authorization is sent, the shopper gets a confirmation request, and Tailwind Traders' page is referred for a merchant-integrity review, all before any test money moves.

## Check your understanding

1. Where in the flow should the decision about the cart happen: before or after the sandbox authorization?

<details><summary>Answer</summary>

Before. The Trust Fabric decides whether the cart matches the mandate, and only an approved cart becomes an authorization request.

</details>

2. Why route the sandbox calls through a toolbox and an egress policy rather than plain HTTP calls in the agent?

<details><summary>Answer</summary>

So the tools are governed and reusable across agents, and the agent can only reach approved destinations, which is the same control you will need in production.

</details>

[^readme-pattern]: Repo README, The pattern: [README.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/README.md#the-pattern)
[^arch-checkout]: Repo architecture guide, Agentic checkout: [docs/ARCHITECTURE.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/docs/ARCHITECTURE.md#agentic-checkout)
[^arch-disputes]: Repo architecture guide, Disputes and chargebacks: [docs/ARCHITECTURE.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/docs/ARCHITECTURE.md#disputes-and-chargebacks)
[^learn-toolbox]: Microsoft Learn, [Use a toolbox with a hosted agent](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent)
[^upd-egress]: Azure Updates, [Public Preview: Central governance of hosted-agent outbound domains in Foundry Agent Service](https://azure.microsoft.com/updates?id=581328)
[^learn-decision]: Microsoft Learn, [Deploy and use Microsoft-Decision-1.1 in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-microsoft-decision)
