---
title: Microsoft IQ for Financial Services
sidebar_label: Overview
sidebar_position: 1
---

<img class="workshop-banner" src="/foundry-fsi-workshops/img/ws-iq-fsi.svg" alt="" />

In one day you deploy and take apart an investment-advisor team of agents that runs as one Microsoft Foundry hosted agent: a Microsoft Agent Framework harness lead agent delegates to four specialist agents, one per Microsoft IQ (Work IQ, Fabric IQ, Foundry IQ and Web IQ), and durable workflows produce a maker-checker client brief and crash-resumable review packs.[^1] A second lab shows how to use Web IQ at batch scale for public-entity checks, the pattern behind a know-your-business (KYB) refresh.[^2] Every company, client, document and figure is fictional.

:::info[At a glance]
**Duration:** 1 day (half-day variant on the [agenda](./agenda.md))  
**Level:** 300  
**Audience:** architects and AI engineers in banking, wealth management and insurance; a governance track for CISO and compliance teams  
**Format:** instructor-led demos plus hands-on labs on a pre-deployed environment  
**Source repo:** [microsoft-iq-durable-harness-foundry](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry), with a lab from [batch-web-iq-search-optimization](https://github.com/dhangerkapil/batch-web-iq-search-optimization)
:::

## What you will build

- A **hosted multi-agent team** in Foundry: a harness lead agent with skills, to-dos and approvals, four IQ specialist agents that return typed reports, a writer agent, a compliance reviewer agent and a number check in code.[^3]
- **Seven Foundry toolboxes**, one purpose each, so every call to an IQ goes through a governed MCP endpoint: `team-workiq`, `team-workiq-chat`, `team-fabric`, `team-foundryiq`, `team-webiq`, `team-drafts` and `team-governance`.[^4]
- **Three workflows:** W1, the client brief with a maker-checker review; W2, a durable meeting pack; W3, multi-client review packs that a new process resumes after a crash, with checkpoints in the Foundry durable state store.[^4][^5]
- **Responsible-AI controls for regulated work:** as-the-user access to Microsoft 365 and Fabric, a boundary guard that keeps client data away from the public web, one approval-gated write, and optional Microsoft Purview DLP and a Defender audit trail.[^6]
- **A Web IQ batch pipeline** that plans searches in code, runs each unique search once, and submits a no-tools batch with its own evidence and a strict JSON schema.[^2]

## Who it is for

Architects and senior developers who design agent solutions for regulated businesses and want to see the four Microsoft IQs working together under real controls. You should be comfortable reading Python and PowerShell, and know the basics of Foundry projects and model deployments. A compliance or security lead gets most from the governance modules ([Identity and consent](./modules/03-identity-and-consent.md) and [Govern it](./modules/06-govern-it.md)).

**Which modules need what.** Microsoft IQ spans four products with different prerequisites, so plan the room before the day:

| Needs | Modules |
|---|---|
| Azure only (Foundry IQ, Web IQ) | [Set up safely](./modules/01-set-up-safely.md), the Foundry IQ and Web IQ parts of [One agent, four IQs](./modules/02-one-agent-four-iqs.md), [Web IQ at scale](./modules/08-web-iq-at-scale.md), [KYB entity verification](./modules/09-kyb-entity-verification.md) |
| Microsoft Fabric capacity (Fabric IQ) | The Fabric IQ part of module 2, the portfolio figures in the brief, the what-if analyst in [Add-ons](./modules/10-add-ons.md) |
| A Microsoft 365 tenant (Work IQ) | The Work IQ part of module 2, [Identity and consent](./modules/03-identity-and-consent.md), the Purview and Defender parts of [Govern it](./modules/06-govern-it.md), [Publish to Teams](./modules/11-publish-to-teams.md) |
| Runs with what you have, degraded where an IQ is missing | [The advisor team](./modules/04-the-advisor-team.md), [Durable by design](./modules/05-durable-by-design.md), [Make it better](./modules/07-make-it-better.md) |

**No Microsoft 365 tenant?** Follow the no-tenant path in [Prerequisites and setup](./prerequisites.md#choose-your-path): hands-on with Foundry IQ and Web IQ, the Work IQ steps as an instructor demo or read-through. The agents are built to say which IQ they could not check rather than guess.[^7]

## Financial-services scenarios

1. **Contoso Wealth, quarterly client reviews (the repo's story).** An advisor prepares for a client meeting: mail and the recorded review from Work IQ, positions against limits from Fabric IQ, the firm's concentration and wire rules from Foundry IQ, public news from Web IQ. The brief is cleared by a number check and a compliance reviewer before the advisor sees it.[^1]
2. **Woodgrove Bank Commercial Lending, credit-memo preparation.** The same shape with different specialists: relationship-manager mail and meetings (Work IQ), exposures and covenants (Fabric IQ), the credit policy (Foundry IQ), and a reviewer that fails any sentence that reads like a credit decision.
3. **Fabrikam Insurance, large-loss claim brief.** Adjuster notes (Work IQ), the claims ledger (Fabric IQ), coverage wordings (Foundry IQ), public weather and news (Web IQ), with a DLP block on policyholder identifiers.
4. **Woodgrove Bank KYB refresh.** Overnight verification of registered name, headquarters and parent company for commercial clients against public sources, with only public entity fields leaving the bank (the [Web IQ at scale](./modules/08-web-iq-at-scale.md) lab).

## Agenda at a glance

| Time | Module | Format |
|---|---|---|
| 30 min | Overview, architecture and the advisor's week (this page) | Talk |
| 45 min | [1. Set up safely](./modules/01-set-up-safely.md) | Demo and hands-on |
| 60 min | [2. One agent, four IQs](./modules/02-one-agent-four-iqs.md) | Hands-on |
| 30 min | [3. Identity and consent](./modules/03-identity-and-consent.md) | Demo |
| 60 min | [4. The advisor team](./modules/04-the-advisor-team.md) | Hands-on |
| 45 min | [5. Durable by design](./modules/05-durable-by-design.md) | Hands-on |
| 30 min | [6. Govern it](./modules/06-govern-it.md) | Demo |
| 30 min | [7. Make it better](./modules/07-make-it-better.md) | Demo |
| 60 min | [8. Lab: Web IQ at scale](./modules/08-web-iq-at-scale.md) | Hands-on |
| Take-home | [9. KYB entity verification (coming soon)](./modules/09-kyb-entity-verification.md), [10. Add-ons](./modules/10-add-ons.md), [11. Publish to Teams (coming soon)](./modules/11-publish-to-teams.md) | Self-paced |

The full timetable, breaks and a half-day variant are on the [agenda](./agenda.md) page.

## Ignite 2026 update

:::note[Update in progress]
Microsoft IQ became generally available at Ignite 2026, and the source repo already follows its model: four IQs as tools in Foundry toolboxes, harness agents, durable state and a quality loop.[^8] The update will:

- **Open with "one agent, four IQs"**: the repo's single-agent build becomes a guided first module, so you meet each IQ on its own before the team.
- **Add a supported no-tenant path**: Foundry IQ, Web IQ and a Fabric-free synthetic portfolio, with the Work IQ steps as a read-through.
- **Treat Web IQ as generally available** and add Web IQ Scopes, so the market agent can only ground on approved domains, next to the boundary guard in code.[^9]
- **Show new Foundry IQ options**: the SharePoint indexed knowledge source (GA), and knowledge graphs and Microsoft-Retriever-1 (both preview).[^10]
- **Add a KYB entity-verification lab** on fictional data, built on the search-then-batch pattern.
- **Add spending and network controls** (cost controls and central egress governance, both preview) and **model router** for the shared specialist deployment.[^11]
- **Publish the advisor team to Teams and Microsoft 365** through Agent 365.
- **Re-pin the morning-note add-on** to the generally available Durable Task extension for Agent Framework.[^12]
- **Replace the client names** in the story with original fictional names, and slice the long presenter documents into modules with checkpoints.
:::

## Related labs

- [BRK301: Building context-aware agents with Microsoft IQ](/labs/w2-brk301-microsoft-iq-agents): the same four-IQ idea in a hotel story, with an Agent 365 and Teams layer.
- [BRK300: Building agentic retrieval, from DIY to Foundry IQ](/labs/w2-brk300-agentic-retrieval): how the firm-policy specialist's knowledge base works underneath.
- [LAB673: Foundry IQ hands-on](/labs/w2-lab673-foundry-iq): knowledge bases, knowledge sources and knowledge graphs, Azure only.
- [LAB667: Building multi-agent systems](/labs/w5-lab667-multi-agent): agents as tools, A2A and harness agents, to compare with the team pattern here.

See also [Responsible AI in financial services](/docs/responsible-ai-fsi) and [Delivering a workshop](/docs/delivery-guide).

[^1]: Repo README, opening and "What it does": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/README.md#L1-L32
[^2]: Search then batch README: https://github.com/dhangerkapil/batch-web-iq-search-optimization/blob/71bd2027a2921901bdca7019645012212a32b2ca/README.md#L1-L40
[^3]: Repo README, "The agents": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/README.md#L43-L56
[^4]: Repo README, "Architecture": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/README.md#L58-L116
[^5]: Microsoft Learn, Durable state store for Microsoft Foundry hosted agents: https://learn.microsoft.com/azure/foundry/agents/concepts/agent-state-store
[^6]: Repo README, "Responsible AI and data": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/README.md#L198-L222
[^7]: docs/ARCHITECTURE.md, W1 ("A specialist agent that fails never stops the brief"): https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/ARCHITECTURE.md#L118-L162
[^8]: Microsoft Ignite 2026 Book of News, "Introducing Microsoft IQ, the platform for enterprise AI": https://news.microsoft.com/events/ignite/2026/book-of-news/#microsoft-iq-introducing-microsoft-iq-the-platform-for-enterprise-ai
[^9]: Book of News, "Web IQ now generally available to Azure customers": https://news.microsoft.com/events/ignite/2026/book-of-news/#microsoft-iq-web-iq-now-generally-available-to-azure-customers ; Microsoft Learn, Filter results with Scopes: https://learn.microsoft.com/web-iq/guides/create-scopes
[^10]: Book of News, "Foundry IQ brings unstructured data to applications and agents": https://news.microsoft.com/events/ignite/2026/book-of-news/#microsoft-iq-foundry-iq-brings-unstructured-data-to-applications-and-agents
[^11]: Azure Updates: cost controls (preview) https://azure.microsoft.com/updates?id=581323 ; central governance of hosted-agent outbound domains (preview) https://azure.microsoft.com/updates?id=581328 ; model router supports the Responses API (GA) https://azure.microsoft.com/updates?id=581393
[^12]: Azure Updates, Durable Task extension for Microsoft Agent Framework (GA): https://azure.microsoft.com/updates?id=578829
