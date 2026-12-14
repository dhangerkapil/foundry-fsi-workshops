---
title: "11 Claude with the Toolbox in production (coming soon)"
sidebar_label: "11 Toolbox in production (coming soon)"
sidebar_position: 11
---

# 11 Claude with the Toolbox in production (coming soon)

:::info[Planned module]
This module is planned for the Ignite 2026 update and has no notebooks yet. This page describes what it will teach and why.
:::

## What it will teach

Module 09 shows that a Claude agent can use a Foundry Toolbox, and is honest that the lab's authentication shortcut isn't production-ready. This module takes the same toolbox to a production shape. You will:

1. Register the toolbox behind a project connection and reference it with `project_connection_id`, so the service holds and refreshes the credential instead of a token stored in the agent definition.
2. Version the toolbox deliberately: create a version, test it, then promote it to the default version that consumers resolve.
3. Add tool search to a toolbox large enough to need it, and test the no-match path before shipping.
4. Attach versioned skills and verify that the deployed agent's own identity can read them.
5. Apply governance at the toolbox level so every agent that uses it inherits the same controls.

## Why it matters

**One endpoint, central governance.** Microsoft Learn describes the Toolbox lifecycle as Build, Discover, Consume and Govern: publish reusable tools and skills once with centrally configured authentication, let agents find tools at runtime with tool search, consume everything through one MCP-compatible endpoint, and apply authentication, authorization, guardrails, observability and version management at the toolbox level.[^1]

**The lab shortcut doesn't survive production.** The repo's working MCP auth form captures a bearer token that expires in about an hour and sits in a definition other project members can read. The repo names `project_connection_id` as the right pattern but doesn't build it.[^2]

**Defects need re-testing.** In August 2026 the repo recorded Skills creation returning `500` and a zero-result tool search ending the whole run with a `400`.[^2] Both will be re-tested against the current service before this module is published.

**Skills are resources, and identity matters.** Skills attached to a toolbox appear to MCP clients as resources at `skill://{name}`. Discovering a skill doesn't prove that a hosted agent's runtime identity can read `SKILL.md`, so Learn recommends verifying reads through the deployed client.[^3]

```mermaid
flowchart LR
    subgraph TB["Toolbox (versioned, default promoted)"]
      T1["MCC lookup (OpenAPI)"]
      T2["Velocity check (MCP)"]
      T3["Foundry IQ knowledge base"]
      SK["Skill: merchant-risk procedure"]
      TS["Tool search"]
    end
    C["Claude agent"] -->|"project_connection_id"| TB
    G["GPT agent"] -->|"project_connection_id"| TB
```

## FSI angle

Tailspin Payments builds a merchant-risk toolbox with a merchant category code lookup and a velocity check. Both a Claude agent and a GPT agent use the same toolbox, so risk changes a tool once, promotes the new version after testing, and every agent picks it up under the same authentication and governance.

## Related

- Lab: [LTG1185: Build an AI customer support agent](/labs/w1-ltg1185-support-agent) (Toolbox, tool search and tool governance)
- Earlier module: [09 Foundry Agent Service](./09-foundry-agent-service.md)

## Check your understanding

1. You publish toolbox version 4, but agents still behave like version 3. Why?

   <details><summary>Answer</summary>

   Creating a toolbox version doesn't promote it. Consumers resolve the default version, so promote version 4 after testing.

   </details>

2. When is tool search worth adding?

   <details><summary>Answer</summary>

   When a toolbox has enough tools to flood the model's context. With one or two tools it adds little, and you must test the no-match path first.

   </details>

[^1]: Microsoft Learn, [What is Toolbox in Foundry?](https://learn.microsoft.com/azure/foundry/agents/concepts/toolbox-overview).
[^2]: Repo [notebooks_src/09-foundry-agent-service/35-toolbox-and-skills.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/09-foundry-agent-service/35-toolbox-and-skills.py).
[^3]: Microsoft Learn, [Create and manage a toolbox in Foundry: Attach skills to a toolbox](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox#attach-skills-to-a-toolbox).
