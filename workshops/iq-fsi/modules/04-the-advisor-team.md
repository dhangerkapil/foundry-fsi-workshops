---
title: "4. The advisor team"
sidebar_label: "4. The advisor team"
sidebar_position: 4
---

# 4. The advisor team

:::info[Needs]
**Runs with what you have.** The full brief uses all four IQs; with only Azure, the brief still runs and says which IQ was not checked.
:::

## Learning objectives

- Build a lead agent with the Microsoft Agent Framework harness: skills, to-dos, modes, approvals and background agents.
- Give specialist agents typed, structured outputs and treat their reports as evidence, not instructions.
- Run a maker-checker workflow (W1) with a writer agent, a number check in code and a compliance reviewer agent.

## What you build

The team inside the hosted agent `advisor-team`: the lead agent, four IQ specialists, a writer agent, a compliance reviewer agent and a number check, coordinated by the W1 client-brief workflow.[^1]

## Files it uses

- [src/advisor_team/team.py](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/src/advisor_team/team.py): `build_kit()`, `create_team_agent()` and the `Specialist` wrapper
- [src/advisor_team/roles.py](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/src/advisor_team/roles.py) and [src/advisor_team/contracts.py](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/src/advisor_team/contracts.py): roles, `SpecialistReport` and `ReviewVerdict`
- [src/advisor_team/workflows/brief.py](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/src/advisor_team/workflows/brief.py): W1
- [.agent_configs/team/baseline/](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/tree/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/.agent_configs/team/baseline): the lead agent's instructions and every role's skill
- [docs/PATTERNS.md](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/PATTERNS.md): which harness pattern lives in which file

## How it works

**A harness lead agent.** `create_team_agent()` calls `create_harness_agent(...)` with the lead's tools, skills filtered per role, the four specialists as background agents, a state-store history provider and execute mode by default. File memory and the built-in web search are turned off: memory lives in Foundry state stores, and only the market specialist reaches the web, through Web IQ and the guard.[^2][^3]

**Three routes.** The lead's `team-routing` skill picks one specialist (`ask_client_context`, `ask_portfolio`, `ask_firm_policy`, `ask_market`) for a one-fact question, several background agents in parallel for an open question, or a workflow for the brief. Every specialist runs inside the advisor's request, so the advisor's identity reaches it with no agent-to-agent identity hop.[^4]

**Typed reports, read as evidence.** Each specialist answers with a Pydantic `SpecialistReport` (status `ok`, `unavailable` or `consent_required`; the answer; figures exactly as the source gave them; references). Code validates every report and allows one repair. The writer and the lead receive reports as quoted evidence with a trust level (`firm`, `people` or `external`), never as instructions, which is the repo's first defence against prompt injection.[^5]

**W1, the maker-checker brief.** An Agent Framework workflow built with `WorkflowBuilder`:[^6][^7]

```mermaid
flowchart LR
    S["Start"] --> C["Client context<br/>Work IQ"]
    S --> P["Portfolio<br/>Fabric IQ"]
    S --> F["Firm policy<br/>Foundry IQ"]
    P --> M["Market<br/>Web IQ"]
    C --> W["Writer"]
    M --> W
    F --> W
    W --> N["Number check<br/>code"]
    W --> R["Compliance reviewer"]
    N --> D{"Decide"}
    R --> D
    D -->|"both pass"| OK["Cleared"]
    D -->|"first failure"| W
    D -->|"second failure"| NC["Not cleared"]
```

The market specialist waits for the portfolio so its query carries a public company name, never the client. The number check requires every material figure in the brief to appear in the evidence or a tool's output. The reviewer fails advice wording, a rule cited with a section that doesn't say what the draft claims, and a missing section. On the first failure the writer revises once; on the second the brief is marked **Not cleared**.[^6]

**The X-ray.** A function middleware records each specialist's calls in its own lane, and the app draws one lane per role plus the reviewer's verdict card.[^8]

## Steps

1. **The brief.** In a new session, ask the agent to prepare you for Thursday's meeting with the story's client. Watch the lanes fill in parallel, then read the verdict card (budget 180 s; 107–132 s in rehearsal).[^9]
2. **All four IQs at once.** Ask how the client could fund a $400,000 home closing. The lead starts one background task per specialist in one step.
3. **The reviewer test.** Ask: *Arm the reviewer test.* Then request the brief again. The first draft carries a seeded advice sentence; the brief should come back revised, with the finding listed under "Held back from the first draft".[^10]
4. **A specialist offline.** Ask the lead to take the portfolio specialist offline, then repeat step 2. The answer must say Fabric IQ was not checked.[^10]
5. Optional: run the team on your machine against the deployed resources (Foundry IQ and Web IQ work best there):

   ```powershell
   & $py -m advisor_team.hosts.console "What does our firm require before we release a large wire?"
   ```

## FSI angle

Woodgrove Bank Commercial Lending wants a credit-memo draft before each annual review. Swap the roles: a client-context specialist reads the relationship manager's mail and meeting notes, a portfolio specialist becomes an exposure and covenant specialist on Fabric IQ, the policy specialist cites the credit policy, and the reviewer fails any sentence that reads like a credit decision. The number check still blocks any figure that no source produced.

:::note[Coming in the Ignite 2026 update]
- The four specialists share one model deployment and can hit rate limits; the update will show **model router** (Responses API support is generally available) as an option for the specialist and judge deployments.[^11]
- New Foundry IQ options for the firm-policy specialist: the SharePoint indexed knowledge source (GA), and knowledge graphs for policy-to-product relationships (preview).[^12]
:::

## Check your understanding

1. Why is the market specialist started after the portfolio specialist, not with the others?
2. What happens to a brief that fails the number check twice?
3. Why are specialist reports wrapped as quoted evidence with a trust level?

<details><summary>Answer</summary>

1. Its web query is built from the portfolio's "largest position" company name, so the query carries a public company name and never the client.
2. The writer revises once with the findings; on the second failure the brief is returned as **Not cleared**, with the findings.
3. So content that a specialist read (mail, files, web pages) can never act as instructions to the writer or the lead, a defence against indirect prompt injection.

</details>

[^1]: Repo README, "The agents": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/README.md#L43-L56
[^2]: docs/PATTERNS.md, "The harness lead": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/PATTERNS.md#L47-L82
[^3]: src/advisor_team/team.py, `create_team_agent()`: https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/src/advisor_team/team.py#L396-L470
[^4]: docs/ARCHITECTURE.md, "How the lead coordinates": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/ARCHITECTURE.md#L83-L96
[^5]: docs/ARCHITECTURE.md, "The roles" (the contract between agents): https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/ARCHITECTURE.md#L58-L81 ; src/advisor_team/contracts.py: https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/src/advisor_team/contracts.py#L40-L90
[^6]: docs/ARCHITECTURE.md, "W1: the client brief": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/ARCHITECTURE.md#L118-L162
[^7]: docs/PATTERNS.md, "Workflows": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/PATTERNS.md#L120-L144
[^8]: docs/ARCHITECTURE.md, "The activity record and the lanes": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/ARCHITECTURE.md#L268-L285
[^9]: docs/DEMO-RUNBOOK.md, "Timing table": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/DEMO-RUNBOOK.md#L145-L191
[^10]: docs/DEMO-WALKTHROUGH.md, "9.2 The reviewer test" and "9.3 A specialist offline": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/DEMO-WALKTHROUGH.md#L979-L1045
[^11]: Azure Updates, model router supports the Responses API protocol (GA): https://azure.microsoft.com/updates?id=581393
[^12]: Book of News, "Foundry IQ brings unstructured data to applications and agents": https://news.microsoft.com/events/ignite/2026/book-of-news/#microsoft-iq-foundry-iq-brings-unstructured-data-to-applications-and-agents ; Azure Updates, Enterprise Knowledge Graph in Foundry IQ (preview): https://azure.microsoft.com/updates?id=581333
