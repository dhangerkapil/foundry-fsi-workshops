---
title: "2. One agent, four IQs"
sidebar_label: "2. One agent, four IQs"
sidebar_position: 2
---

# 2. One agent, four IQs

:::info[Needs]
**Foundry IQ and Web IQ: Azure only.** **Fabric IQ: a Fabric capacity.** **Work IQ: a Microsoft 365 tenant** with Work IQ API billing and user consent. On the no-tenant path, run the Foundry IQ and Web IQ steps and follow the others as a demo.
:::

## Learning objectives

- Explain what each Microsoft IQ knows, how an agent reaches it and **as whom** it runs.
- Call each IQ through a Foundry toolbox and read the result in the app's X-ray.
- Decide which IQ answers a given financial-services question.

## What you build

Nothing new: you use the deployed agent and ask one question per IQ. The repo also contains a **single-agent build** (`TEAM_MODE=solo`) with every tool in one agent, which this module uses to introduce the IQs before the team.[^1]

## Files it uses

- [src/advisor_team/solo.py](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/src/advisor_team/solo.py): the single agent with every tool
- [src/advisor_team/hosts/hosted.py](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/src/advisor_team/hosts/hosted.py): one image, two modes
- IQ connectors: [workiq.py](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/src/advisor_team/workiq.py), [portfolio.py](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/src/advisor_team/portfolio.py), [knowledge.py](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/src/advisor_team/knowledge.py), [webiq.py](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/src/advisor_team/webiq.py)
- Toolbox setup: [scripts/Set-AdvisorToolbox.ps1](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/scripts/Set-AdvisorToolbox.ps1), [scripts/Set-FoundryIqKnowledge.ps1](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/scripts/Set-FoundryIqKnowledge.ps1), [scripts/Set-WebIqConnection.ps1](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/scripts/Set-WebIqConnection.ps1)
- Fictional data: [data/fabric/](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/tree/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/data/fabric) (the portfolio lakehouse and data agent)

## How it works

**Four kinds of knowledge.** Microsoft IQ, generally available since Ignite 2026, connects agents to how people work (Work IQ), business data (Fabric IQ), unstructured content (Foundry IQ) and real-world information (Web IQ).[^2] In the advisor story:[^3]

| IQ | What it knows | Reached through | Runs as |
|---|---|---|---|
| **Work IQ** | The advisor's mail, calendar, meetings and transcripts, Teams chats, files and Copilot agents | Work IQ MCP tools (`fetch`, `retrieve`, `ask`, `list_agents`) and Work IQ Chat over A2A | The signed-in advisor, under the tenant's Work IQ policy |
| **Fabric IQ** | The portfolio system of record: positions, weights against limits, cash, history | The Fabric data agent "Team Portfolio Analyst" | The signed-in advisor, with their Fabric permissions |
| **Foundry IQ** | Six fictional firm policies, procedures, approved products and the house view | A knowledge base on Azure AI Search | The project's managed identity |
| **Web IQ** | Public news, pages and prices | Web IQ, behind a boundary guard | An API key, outside the Microsoft 365 and Azure boundary |

**Every IQ is a toolbox.** A Foundry toolbox wraps a project connection and its credential and exposes it as one MCP endpoint, so the agent code never holds a key or an OAuth flow.[^4][^5] The repo creates one toolbox per purpose (`team-workiq`, `team-fabric`, `team-foundryiq`, `team-webiq` and three more for chat, drafts and governance).

**Work IQ reasons, not only searches.** `fetch` reads exact items through Microsoft Graph, `retrieve` searches by meaning with citations, and `ask` brings Copilot reasoning, even over a chart inside a PDF. Requests run in the context of the signed-in user, and Microsoft 365 permissions and sensitivity labels apply.[^6][^7]

**Foundry IQ is agentic retrieval.** A knowledge base sits over one or more knowledge sources and plans and iterates retrieval for complex questions; here it covers the firm library index `team-firm-library-index`.[^8][^9]

**Web IQ is outside the boundary.** Web IQ is not covered by the Microsoft Data Protection Addendum or the EU Data Boundary, so the repo's guard blocks client and staff names, email addresses, amounts and account-like numbers before a query leaves.[^10][^11]

```mermaid
flowchart LR
    A["Advisor agent<br/>solo mode"] --> T1["team-workiq"]
    A --> T2["team-fabric"]
    A --> T3["team-foundryiq"]
    A --> G["Boundary guard"]
    G --> T4["team-webiq"]
    T1 --> W["Work IQ<br/>as the user"]
    T2 --> F["Fabric data agent<br/>as the user"]
    T3 --> K[("Knowledge base<br/>managed identity")]
    T4 --> P["Web IQ<br/>API key"]
```

**Solo and team.** The same image runs either build. `team` (the default) is the lead agent with four specialists; `solo` is one agent with every tool, not deployed by default. The multi-agent build keeps every capability and adds parallel lanes, one IQ per role, the maker-checker brief and durable review packs.[^1][^12]

## Steps

1. Open the app as the advisor (Path A) or use the console host (Path B, Foundry IQ and Web IQ only):

   ```powershell
   & $py -m advisor_team.hosts.console "What does our firm require before we release a large wire?"
   ```

2. **Foundry IQ.** Ask: *What does our firm require when a client's single stock goes above its limit, and before we release a large wire?* In the X-ray, find the `team-foundryiq` call and the cited policy sections.[^13]
3. **Web IQ.** Ask: *What's moving NVIDIA this week?* Then ask the web to look up a client's position and watch the guard decline with `WEB_QUERY_BLOCKED` or `WEB_TASK_BLOCKED`.[^14]
4. **Fabric IQ** (with a capacity). Ask how the fictional client's NVIDIA position has moved; note it is the slowest IQ (about 93–122 s in rehearsal).[^15]
5. **Work IQ** (with a tenant). Ask to be brought up to speed on the client; open the cited mail and meeting from the source chips.
6. Optional: release the single-agent build next to the team, as the repo's runbook describes (marked "not rehearsed for this build"):[^12]

   ```powershell
   .\scripts\Publish-CandidateAgent.ps1 -AgentName advisor-team-solo -Environment @{ TEAM_MODE = 'solo'; OPTIMIZATION_LOCAL_DIR = '/app/.agent_configs/solo' }
   .\scripts\Publish-UiInstance.ps1 -AgentName advisor-team-solo
   ```

## FSI angle

A Contoso Wealth advisor asks one question that crosses all four boundaries: "Can my client fund a $400,000 home closing without breaking the firm's concentration rule?" Mail says when the money is due (Work IQ), Fabric says what the client holds and how much cash there is (Fabric IQ), policy says what must happen before a large wire (Foundry IQ), and the public web says what the market is doing (Web IQ). The client's name and the amount never reach Web IQ.

:::note[Coming in the Ignite 2026 update]
- This module becomes a guided, hands-on opening built on the single-agent build, with checkpoints for each IQ.
- Web IQ is described as generally available, and the market tools gain **Web IQ Scopes**, so grounding is limited to approved domains.[^16]
- The Fabric IQ connection will be aligned with Foundry's **Fabric IQ tool** (preview), which Microsoft Learn now recommends for Foundry agents that use Fabric data agents.[^17]
- A Fabric-free synthetic portfolio for the no-tenant path.
:::

## Check your understanding

1. Which two IQs run as the signed-in user, and what does that mean for what the agent can see?
2. Why does only one tool path reach Web IQ, and what checks run before it does?
3. When would you keep the single-agent build instead of the team?

<details><summary>Answer</summary>

1. Work IQ and Fabric IQ. The agent sees only what that user can see in Microsoft 365 or Fabric, after the user's one-time consent.
2. Web IQ is outside the Microsoft 365 and Azure compliance boundary. The boundary guard checks the task at the hand-off and the query at the tool, and blocks client and staff names, email addresses, amounts and account-like numbers.
3. As a simpler fallback or a teaching step: one agent with every tool is easier to reason about, but you lose parallel lanes, one-IQ-per-role least privilege, the maker-checker brief and the durable review packs.

</details>

[^1]: docs/ARCHITECTURE.md, "One image, two modes": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/ARCHITECTURE.md#L45-L56
[^2]: Book of News, "Introducing Microsoft IQ, the platform for enterprise AI": https://news.microsoft.com/events/ignite/2026/book-of-news/#microsoft-iq-introducing-microsoft-iq-the-platform-for-enterprise-ai
[^3]: Repo README, "The four Microsoft IQs": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/README.md#L34-L41
[^4]: Microsoft Learn, Create and manage a toolbox in Foundry: https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox
[^5]: Repo README, "Every tool call goes through a Foundry toolbox": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/README.md#L102-L108
[^6]: docs/ARCHITECTURE.md, "How the agents reach Work IQ": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/ARCHITECTURE.md#L98-L116
[^7]: Microsoft Learn, Work IQ API overview, "Authentication and security": https://learn.microsoft.com/microsoft-365/copilot/extensibility/work-iq/api-overview
[^8]: Microsoft Learn, What is Foundry IQ?: https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-foundry-iq
[^9]: docs/ARCHITECTURE.md, "Components": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/ARCHITECTURE.md#L17-L43
[^10]: Microsoft Learn, Microsoft Web IQ FAQ: https://learn.microsoft.com/web-iq/resources/faq
[^11]: src/advisor_team/webiq.py, the boundary guard: https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/src/advisor_team/webiq.py#L46-L100
[^12]: docs/PATTERNS.md, "What the multi-agent solution adds over the single agent": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/PATTERNS.md#L209-L214 ; docs/DEMO-RUNBOOK.md, single-agent fallback: https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/DEMO-RUNBOOK.md#L250-L259
[^13]: docs/DEPLOYMENT.md, "Verify": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/DEPLOYMENT.md#L194-L208
[^14]: docs/DEPLOYMENT.md, "Troubleshooting" (`WEB_QUERY_BLOCKED`, `WEB_TASK_BLOCKED`): https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/DEPLOYMENT.md#L275-L294
[^15]: docs/DEMO-RUNBOOK.md, "Timing table": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/DEMO-RUNBOOK.md#L145-L191
[^16]: Book of News, "Web IQ now generally available to Azure customers": https://news.microsoft.com/events/ignite/2026/book-of-news/#microsoft-iq-web-iq-now-generally-available-to-azure-customers ; Microsoft Learn, Filter results with Scopes: https://learn.microsoft.com/web-iq/guides/create-scopes
[^17]: Microsoft Learn, Connect agents to Microsoft Fabric with Fabric IQ (preview): https://learn.microsoft.com/azure/foundry/agents/how-to/tools/fabric-iq
