---
title: Agentic AI Immersion
sidebar_label: Overview
sidebar_position: 1
description: The flagship hands-on workshop for building, grounding, hosting, evaluating and operating agents on Microsoft Foundry, with financial-services scenarios throughout.
---

<img class="workshop-banner" src="/foundry-fsi-workshops/img/ws-immersion.svg" alt="" />

Agentic AI Immersion is the flagship workshop on this site. Over two days you build agents with Foundry Agent Service and Microsoft Agent Framework, give them tools, knowledge and memory, orchestrate several agents into workflows, deploy them as hosted agents, and then trace, evaluate and ship them through a GitOps pipeline.[^readme] Almost every exercise uses a banking, lending, wealth or insurance scenario on synthetic data (the hosted-agent and AgentOps samples currently use an employee-benefits domain), and every notebook signs in with Microsoft Entra ID rather than API keys.[^readme-setup]

:::info[At a glance]
**Duration:** 2 days of core modules, plus optional labs (the full notebook set is about 3 days of guided time)  
**Level:** 200–300  
**Audience:** Developers, AI engineers and solution architects in banking, insurance and wealth management  
**Format:** Instructor-led or self-paced. Jupyter notebooks in a Dev Container, then `azd`-deployed hosted agents and a GitHub Actions pipeline  
**Source repo:** [dhangerkapil/agentic-ai-immersion](https://github.com/dhangerkapil/agentic-ai-immersion) (pages pinned to commit `6901eb9`)
:::

## What you will build

- A financial-services advisor **prompt agent** on Foundry Agent Service, then the same agent with Code Interpreter, File Search and Web Search tools.[^nb-a]
- Agents that reach tools through **MCP** (the Foundry MCP Server and the public Microsoft Learn MCP server), including an approval step before a tool call runs.[^nb-a][^nb-af]
- A **Foundry IQ** fraud-investigation agent that retrieves across several knowledge sources through a knowledge base.[^nb-a]
- A personalized banking assistant with **long-term memory**, and an agent that runs on a **schedule** with routines.[^nb-a]
- Agents and workflows in **Microsoft Agent Framework**: function tools, skills, context providers, compliance middleware, sequential, human-in-the-loop, Magentic and reflection workflows.[^nb-af]
- Two **hosted agents** (one per hosting protocol) and a skills-based hosted agent, deployed with the Azure Developer CLI.[^hosted]
- **Tracing, evaluations and AI red teaming** for your agents, and an **AgentOps** pipeline that validates, deploys and rolls back an agent from Git.[^nb-c][^agentops]

## Who it is for

Developers and AI engineers who will build agents, and solution architects who need to understand the moving parts well enough to design for a regulated environment. You should be comfortable reading Python and running notebooks. No prior Foundry experience is needed; the first module starts from a single prompt agent.

## Financial-services scenarios

All companies and data are fictional.

| Module | Scenario |
|---|---|
| Foundry Agent Service | **Woodgrove Bank** retail advisor answering product and fee questions from policy documents, with mortgage affordability math in Code Interpreter |
| Tools and MCP | A **Woodgrove Bank** compliance analyst looking up current guidance through an MCP server |
| Grounding and Foundry IQ | A **Fabrikam Insurance** claims-fraud investigator searching policy, adjuster and investigation records |
| Memory and routines | A **Contoso Wealth** advisor that remembers each client's risk profile, and a nightly suitability-exception review |
| Multi-agent and workflows | **Fabrikam Insurance** claims triage, credit-limit review with a human approver, and wire-transfer escalation |
| Hosted agents | An employee-benefits review and advisor pair; the update recasts it as a **Fabrikam Insurance** group-benefits broker assistant |
| Observability and evaluation | Quality, safety and tool-call accuracy scoring for a **Contoso Wealth** advisory agent |

## Agenda at a glance

Full timings, plus half-day and one-day variants, are on the [agenda page](./agenda.md). Set up your environment first with [Prerequisites and setup](./prerequisites.md).

| Day | Module | Status |
|---|---|---|
| 1 | [Foundry Agent Service: prompt agents and built-in tools](./modules/01-foundry-agent-service.md) | Available |
| 1 | [Tools and MCP](./modules/02-tools-and-mcp.md) | Available; update planned |
| 1 | [Grounding and Foundry IQ](./modules/03-grounding-and-foundry-iq.md) | Available; update planned |
| 1 | [Memory and routines](./modules/04-memory-and-routines.md) | Available |
| 1 | [Model router (coming soon)](./modules/05-model-router.md) | Rewrite in progress |
| 1–2 | [Multi-agent and workflows](./modules/08-multi-agent-and-workflows.md) | Available |
| 1 | [Agent-to-agent with the A2A tool (coming soon)](./modules/09-a2a-tool.md) | Rewrite in progress |
| 2 | [Agent Framework fundamentals](./modules/06-agent-framework-fundamentals.md) | Available |
| 2 | [Context, sessions and middleware](./modules/07-context-sessions-middleware.md) | Available |
| 2 | [Hosted agents with skills](./modules/10-hosted-agents.md) | Being updated |
| 2 | [Observability and evaluation](./modules/11-observability-and-evaluation.md) | Available; update planned |
| 2 | [Improvement loop: Agent Insights and the optimizer (coming soon)](./modules/12-improvement-loop.md) | New |
| 2 | [Guardrails and governance (coming soon)](./modules/13-guardrails-and-governance.md) | New |
| 2 | [AgentOps: GitOps for agents](./modules/14-agentops.md) | Being updated |
| Optional | [Bring your own use case](./modules/15-bring-your-own-use-case.md) | Available |
| Optional | [Lab: agent data layer with Azure Cosmos DB (coming soon)](./modules/16-lab-agent-data-layer.md) | Planned lab |
| Optional | [Lab: FSI agentic reporting copilot (coming soon)](./modules/17-lab-fsi-reporting-copilot.md) | Planned lab |
| Optional | [Lab: claims and KYC document intake with Content Understanding (coming soon)](./modules/18-lab-document-intake.md) | Planned lab |

## Ignite 2026 update

:::note[Update in progress]
The workshop is being updated for the capabilities Microsoft announced at Ignite 2026.[^whatsnew] The update will:

- Move the hosted-agent and AgentOps modules to hosted-agent **protocol 2.0.0** and the single `azure.yaml` configuration. Protocol 1.0.0 is no longer supported, so these two modules do not deploy until the update ships.[^migrate]
- Add a **Toolbox** module: one governed MCP endpoint for an agent's tools, with versioning and tool search.[^toolbox]
- Rebuild **model router** and **agent-to-agent** around the real services: a model router deployment (or `model="auto"`) and the generally available `a2a` tool.[^router][^a2a]
- Refresh **Foundry IQ** with the Files knowledge source and current API versions.[^iq-files]
- Add an **improvement loop** (Agent Insights, rubric and multi-turn evaluation, the agent optimizer) and a **guardrails and governance** module (agent guardrails, Entra Agent ID, Agent 365, cost controls).[^insights][^optimizer][^guardrails][^a365]
- Refresh every SDK to its current release and move the remaining classic Agents API calls to Conversations and Responses.
- Add optional labs on an agent data layer, an FSI reporting copilot and document intake.

Until then, each module page describes the repo as it is today and marks what will change.
:::

## Related labs

- [LTG1185: Build an AI customer support agent](/labs/w1-ltg1185-support-agent): a short, guided first agent.
- [BRK240: Agent platform demo](/labs/w1-brk240-agent-platform-demo): hosted agents, Toolbox, skills and the improvement loop end to end.
- [BRK300: Agentic retrieval](/labs/w2-brk300-agentic-retrieval): goes deeper than the Foundry IQ module.
- [LAB663: Model router and agent optimizer](/labs/w4-lab663-model-router-optimizer): the hands-on version of the coming model router and improvement-loop modules.
- [LAB661: Continuous improvement for agents](/labs/w4-lab661-continuous-improvement): evaluation-driven iteration.
- [LAB667: Building multi-agent systems](/labs/w5-lab667-multi-agent): more orchestration patterns.

New to the site? Start with [Start here](/docs/intro) and the shared [environment setup](/docs/environment-setup). Facilitators should read the [delivery guide](/docs/delivery-guide) and [Responsible AI in financial services](/docs/responsible-ai-fsi).

[^readme]: Repo README, mission statement and learning path: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/README.md
[^readme-setup]: Repo README, "Getting Started" (Entra-only authentication): https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/README.md#-getting-started
[^nb-a]: Foundry Agent Service notebooks: https://github.com/dhangerkapil/agentic-ai-immersion/tree/6901eb9c62d021f000664adbbd8cd69015284eb7/azure-ai-agents
[^nb-af]: Agent Framework notebooks: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/README.md
[^hosted]: Hosted agents guide: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/hosted-agents/README.md
[^nb-c]: Observability and evaluation notebooks: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/observability-and-evaluations/README.md
[^agentops]: AgentOps guide: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/AgentOps/README.md
[^whatsnew]: Microsoft Foundry Blog, "What's new in Microsoft Foundry, Ignite 2026": https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-ignite-2026/
[^migrate]: Microsoft Learn, Migrate hosted agents to the latest version: https://learn.microsoft.com/azure/foundry/agents/how-to/migrate-hosted-agent-preview
[^toolbox]: Microsoft Learn, What is Toolbox in Foundry?: https://learn.microsoft.com/azure/foundry/agents/concepts/toolbox-overview
[^router]: Microsoft Learn, What is model router?: https://learn.microsoft.com/azure/foundry/openai/concepts/model-router
[^a2a]: Microsoft Learn, Connect to an A2A agent endpoint from Foundry Agent Service: https://learn.microsoft.com/azure/foundry/agents/how-to/tools/agent-to-agent
[^iq-files]: Azure Updates, "Generally Available: Files knowledge source for Foundry IQ": https://azure.microsoft.com/updates?id=581368
[^insights]: Microsoft Learn, Find recurring issues with insights: https://learn.microsoft.com/azure/foundry/observability/how-to/agent-insights
[^optimizer]: Microsoft Learn, What is the agent optimizer?: https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview
[^guardrails]: Microsoft Learn, Guardrails and controls overview in Microsoft Foundry: https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview
[^a365]: Microsoft Learn, Microsoft Agent 365 integration with Foundry: https://learn.microsoft.com/azure/foundry/agents/concepts/agent-365-integration
