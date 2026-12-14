---
title: "3. Identity and consent"
sidebar_label: "3. Identity and consent"
sidebar_position: 3
---

# 3. Identity and consent

:::info[Needs]
**A Microsoft 365 tenant** with Work IQ, a second licensed user, and admin access to the Work IQ tenant policy. Fabric consent needs a Fabric capacity. On the no-tenant path, follow this module as an instructor demo.
:::

## Learning objectives

- Trace which identity each call runs as: the signed-in user, the project's managed identity, an API key or the hosted agent's own Entra agent identity.
- Walk through one-time user consent for OAuth tool connections.
- Show how a tenant policy and an approval card together control the agent's only write.

## What you build

No new resources. You complete consent as two users, read the Work IQ tenant policy, run the policy probe, and approve one follow-up draft that lands in Outlook Drafts and is never sent.[^1]

## Files it uses

- [src/advisor_team/consent.py](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/src/advisor_team/consent.py): the consent check
- [src/advisor_team/drafts.py](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/src/advisor_team/drafts.py): the approval-gated draft tool
- [src/advisor_team/workiq_tools.py](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/src/advisor_team/workiq_tools.py): Work IQ tools and the policy probe
- [scripts/Set-WorkIqConnection.ps1](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/scripts/Set-WorkIqConnection.ps1) and [scripts/Set-FabricIqConnection.ps1](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/scripts/Set-FabricIqConnection.ps1): the OAuth connections

## How it works

**Four identities, one table.** Work IQ (MCP and A2A) and Fabric IQ run as the signed-in user through the toolbox's OAuth connection; Foundry IQ uses the project's managed identity; Web IQ uses an API key held in the connection; models, toolboxes and state stores use the hosted agent's Entra agent identity with the caller's context.[^2]

```mermaid
flowchart LR
    U["Advisor<br/>Entra sign-in"] --> APP["App back end"]
    APP -->|"on behalf of the user"| AG["Hosted agent<br/>Entra agent identity"]
    AG -->|"user OAuth"| WIQ["Work IQ"]
    AG -->|"user OAuth"| FAB["Fabric IQ"]
    AG -->|"managed identity"| KB["Foundry IQ"]
    AG -->|"API key"| WEB["Web IQ"]
```

**Consent once per user and per agent.** The first time a user's request reaches an OAuth connection, Foundry returns a consent link; the app shows it as an **Authorize** banner. With the consent check on, the lead agent connects a function-less copy of the Work IQ toolbox at the start of every turn so the banner appears before any work starts. Consent is stored per agent, so a candidate agent asks again.[^2][^3]

**The tenant decides what Work IQ may do.** Work IQ enforces fine-grained, context-aware policy through a Rego-based policy engine on top of a small set of broad permissions.[^4] The repo asks the admin to turn directory lookups off, allow create, and deny partial update, replace and delete, and never changes the policy itself. The policy probe tries a directory lookup and an update and a delete on an item that doesn't exist, so you can see the policy answer live.[^3][^5]

**One write, behind a person.** `draft_follow_up_email` is the only write and is marked `approval_mode="always_require"`: the app shows the exact text on an approval card, and only after approval does Work IQ `create_entity` save a draft, as the advisor. Nothing is sent.[^2][^6]

**Permission trimming is automatic.** A second user asking the same question gets only what that user can see. The repo's walkthrough uses the analyst account for this test.[^7]

## Steps

1. As the advisor, open the app, send any prompt, click each **Authorize** link once, then **Retry**. Fabric IQ and Work IQ Chat consent links can come back inside an answer instead of the banner: open, accept, ask again.[^3]
2. In the Microsoft 365 admin center, open **Agents** > **Tools** > **Work IQ MCP** > **Policies** > **Tenant Default** (view only).
3. Ask: *What is this agent allowed to do?* The lead agent runs `probe_workiq_policy`; read which actions the tenant allowed or denied.[^8]
4. Ask for a short follow-up email to the client. Read the approval card, approve it, and find the draft in Outlook Drafts.
5. In a second browser profile, sign in as the analyst, consent, and send the same brief request. Compare what each user's answer cites.
6. Afterwards, delete the draft from Outlook Drafts.[^9]

## FSI angle

At Fabrikam Insurance, claims handlers may read adjuster mail but must never send mail to policyholders from an AI tool. The pattern maps directly: Work IQ as the handler, a tenant policy that allows only draft creation, an approval card that shows the exact text, and an audit record under the handler's name. A supervisor's broader access never leaks into a handler's session, because every call runs as the person asking.

:::note[Coming in the Ignite 2026 update]
Work IQ is adding more granular policies and human-approval options (preview); the update will show them next to the repo's approval card.[^10] The demo client names will be replaced with original fictional names.
:::

## Check your understanding

1. Why does the lead agent connect a copy of the Work IQ toolbox with no functions at the start of each turn?
2. Which control stops the agent from deleting a mail item, the code or the tenant policy?
3. A colleague publishes a candidate version of the agent. Do users need to consent again?

<details><summary>Answer</summary>

1. To surface the Work IQ consent request as the app's Authorize banner before any work starts, instead of failing partway through a turn.
2. Both, in layers: the agent only holds `create_entity` for drafts in its drafts toolbox, and the tenant policy denies update and delete; the policy probe shows the denial.
3. Yes. Consent is stored per user and per agent, so a new agent such as `advisor-team-candidate` asks again.

</details>

[^1]: docs/DEMO-WALKTHROUGH.md, Segment 6: https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/DEMO-WALKTHROUGH.md#L637-L780
[^2]: docs/ARCHITECTURE.md, "Identity and security": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/ARCHITECTURE.md#L287-L337
[^3]: docs/DEPLOYMENT.md, "Step 3: the steps that need a person": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/DEPLOYMENT.md#L136-L164
[^4]: Microsoft Learn, Work IQ overview, "Security, authorization, and governance": https://learn.microsoft.com/microsoft-365/copilot/extensibility/work-iq/
[^5]: docs/ARCHITECTURE.md, "How the agents reach Work IQ": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/ARCHITECTURE.md#L98-L116
[^6]: src/advisor_team/drafts.py: https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/src/advisor_team/drafts.py#L60-L80
[^7]: docs/DEMO-WALKTHROUGH.md, "6.4 A second user": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/DEMO-WALKTHROUGH.md#L714-L737
[^8]: docs/DEMO-RUNBOOK.md, "Timing table" (step 6.2): https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/DEMO-RUNBOOK.md#L145-L191
[^9]: docs/DEMO-RUNBOOK.md, "After the demo": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/DEMO-RUNBOOK.md#L271-L283
[^10]: Book of News, "Work IQ expands context, actions and controls for Copilot and agents": https://news.microsoft.com/events/ignite/2026/book-of-news/#microsoft-iq-work-iq-expands-context-actions-and-controls-for-copilot-and-agents
