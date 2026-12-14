---
title: "11. Publish to Teams (coming soon)"
sidebar_label: "11. Publish to Teams (coming soon)"
sidebar_position: 11
---

# 11. Publish to Teams and Microsoft 365 (coming soon)

:::info[Needs]
**A Microsoft 365 tenant** where you can publish agents to Microsoft Copilot and Teams, and Agent 365 for governance.
:::

:::caution[Not in the repo yet]
Today the advisor team is reached through its own web app on Azure Container Apps.[^1] Publishing it to Teams and Microsoft 365 is planned for the Ignite 2026 update.
:::

## What it will teach

- How to publish the hosted advisor team from Foundry to Microsoft Copilot and Teams, so advisors ask it where they already work.
- What changes on the wire: the publish flow builds a Teams app package, submits it to the Copilot and Teams agent catalogs, and enables the Activity protocol on the agent.[^2][^3]
- How the agent's Entra agent identity, the Work IQ tenant policy and Agent 365 keep governing it once it lives in Teams, as in the [BRK301 lab guide](/labs/w2-brk301-microsoft-iq-agents)'s Teams scenario.[^4]
- Optionally, how to expose the team to other agents over A2A with native A2A passthrough for hosted agents (preview).[^5]

## Why it matters

An advisor-facing agent that lives in a separate web app competes for attention; one in Teams and Microsoft 365 Copilot meets advisors in their flow of work. For a regulated firm, publishing must not weaken anything from modules 3 and 6: calls still run as the signed-in user, approvals still gate the only write, and the same audit records still reach Defender. Microsoft positions Agent 365 as the governance layer alongside Microsoft IQ.[^6]

## How it will work

```mermaid
flowchart LR
    A["Advisor in Teams<br/>or Microsoft 365 Copilot"] -->|"Activity protocol"| H["Hosted agent<br/>advisor-team"]
    H --> T["Toolboxes<br/>four IQs, as the user"]
    H --> G["Agent 365<br/>governance and audit"]
```

The repo's own app adds an X-ray, approval cards and the review-packs panel; the module will cover which of these carry over to Teams and which stay in the web app (to be confirmed when the module is written).

## FSI angle

Contoso Wealth's advisors live in Teams between client calls. Publishing the team there lets an advisor ask for Thursday's brief from the meeting chat, while the compliance team keeps one place, Agent 365, to see, govern and audit the agent.

## Check your understanding

1. What does publishing turn on for the agent, besides a Teams app package?

<details><summary>Answer</summary>

1. The Activity protocol, which Microsoft 365 and Teams use to talk to the agent. The agent can still be called over the Responses API.

</details>

[^1]: docs/ARCHITECTURE.md, "Components": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/ARCHITECTURE.md#L17-L43
[^2]: Microsoft Learn, Publish agents to Microsoft Copilot and Microsoft Teams by using the REST API ("What happens when you publish?"): https://learn.microsoft.com/azure/foundry/agents/how-to/publish-copilot-virtual-network
[^3]: Microsoft Learn, Publish agents to Microsoft Copilot and Microsoft Teams in the Foundry portal: https://learn.microsoft.com/azure/foundry/agents/how-to/publish-copilot ; Publish your agent as an Agent Application: https://learn.microsoft.com/azure/foundry/agents/how-to/agent-applications
[^4]: Ignite 2026 session BRK301, Building context-aware agents with Microsoft IQ: https://ignite.microsoft.com/en-US/sessions/BRK301
[^5]: Azure Updates, Native A2A passthrough for hosted agents in Foundry Agent Service (preview): https://azure.microsoft.com/updates?id=581313
[^6]: Book of News, "Introducing Microsoft IQ, the platform for enterprise AI": https://news.microsoft.com/events/ignite/2026/book-of-news/#microsoft-iq-introducing-microsoft-iq-the-platform-for-enterprise-ai
