---
title: Agenda
sidebar_position: 2
description: Two-day delivery agenda for Agentic AI Immersion, with half-day and one-day variants and the optional labs.
---

# Agenda

The core workshop runs over **two days**. The repo has 56 notebooks plus hosted-agent, AgentOps and bring-your-own-use-case material; taught in full that is about three days of guided time, so the two-day agenda teaches the core notebooks live and leaves the rest as self-paced extensions.[^readme] Durations below are guided teaching time, including explanation and discussion, not the time a notebook takes to execute. The repo ships a validation runner that executes every notebook unattended, which facilitators can use to check an environment the day before.[^runner]

Before Day 1, every attendee should finish [Prerequisites and setup](./prerequisites.md). Portal set-up and role propagation take up to an hour and should not eat into class time.

## Two-day agenda (repo as it is today)

### Day 1: Build agents on Foundry Agent Service

| Time | Module | Notebooks | Format | Duration |
|---|---|---|---|---|
| 09:00 | Welcome, environment check, the FSI scenarios | Verify command from the README | Talk + check | 30 min |
| 09:30 | [01 Foundry Agent Service](./modules/01-foundry-agent-service.md) | `1-basics` to `4-web-search` | Hands-on | 105 min |
| 11:15 | Break | | | 15 min |
| 11:30 | [02 Tools and MCP](./modules/02-tools-and-mcp.md) | `7-mcp-tools`, `15-managed-mcp-connectors` | Hands-on | 45 min |
| 12:15 | Lunch | | | 45 min |
| 13:00 | [03 Grounding and Foundry IQ](./modules/03-grounding-and-foundry-iq.md) | `8-foundry-IQ-agents` (`5-agents-aisearch` as an extension) | Hands-on | 75 min |
| 14:15 | [04 Memory and routines](./modules/04-memory-and-routines.md) | `9-agent-memory-search`, `12-agent-memory`, `11-routines` | Hands-on | 45 min |
| 15:00 | Break | | | 15 min |
| 15:15 | [05 Model router](./modules/05-model-router.md) | `13-model-router` | Demo + discussion | 30 min |
| 15:45 | [08 Multi-agent and workflows](./modules/08-multi-agent-and-workflows.md), part A | `6-multi-agent-solution-with-workflows` | Hands-on | 45 min |
| 16:30 | [09 Agent-to-agent](./modules/09-a2a-tool.md) | `14-agent-to-agent-a2a` | Demo | 20 min |
| 16:50 | Day 1 wrap-up and clean-up | | Discussion | 10 min |

### Day 2: Code-first agents, hosting and operations

| Time | Module | Notebooks | Format | Duration |
|---|---|---|---|---|
| 09:00 | [06 Agent Framework fundamentals](./modules/06-agent-framework-fundamentals.md) | `agents/azure-ai-agents` 1, 4, 8, 9 live; 2, 3, 5–7 self-paced; `skills/1` | Hands-on | 90 min |
| 10:30 | Break | | | 15 min |
| 10:45 | [07 Context, sessions and middleware](./modules/07-context-sessions-middleware.md) | `context-providers/1`, `threads/1` and `3`, `middleware` 1, 3, 7, 9 live | Hands-on | 60 min |
| 11:45 | Lunch | | | 45 min |
| 12:30 | [08 Multi-agent and workflows](./modules/08-multi-agent-and-workflows.md), part B | `workflows` 3, 5, 6, 8, 9 live; 1, 2, 4, 7 self-paced | Hands-on | 75 min |
| 13:45 | [10 Hosted agents with skills](./modules/10-hosted-agents.md) | `10-hosted-agent-with-skills`, `hosted-agents/` local tests | Demo + hands-on | 75 min |
| 15:00 | Break | | | 15 min |
| 15:15 | [11 Observability and evaluation](./modules/11-observability-and-evaluation.md) | `1-telemetry` to `5-red-team-security-testing`; `agent-framework/observability` | Hands-on | 60 min |
| 16:15 | [14 AgentOps](./modules/14-agentops.md) | `AgentOps/` local validation and tests | Walkthrough | 30 min |
| 16:45 | Wrap-up, clean-up, next steps | | Discussion | 15 min |

:::caution[Hosted agents and AgentOps today]
The hosted-agent samples declare hosted-agent protocol 1.0.0, which the platform no longer accepts.[^migrate] Until the update ships, teach modules 10 and 14 with the **local** tests (`test_local.py`, `pytest`, `validate_agent.py`) and the architecture, and skip the cloud deploy.
:::

## Two-day agenda after the Ignite 2026 update

The update keeps the same two-day shape and adds new modules in the slots marked below. Timings are planned, not final.

| Day | Change | Duration |
|---|---|---|
| 1 | A **Toolbox** section joins [02 Tools and MCP](./modules/02-tools-and-mcp.md) | +15 min |
| 1 | [05 Model router](./modules/05-model-router.md) becomes hands-on with a real model router deployment | 40 min |
| 1 | [09 Agent-to-agent](./modules/09-a2a-tool.md) uses the `a2a` tool against a hosted agent | 20 min |
| 1 | Optional end-of-day lab on agent guardrails (from [13 Guardrails and governance](./modules/13-guardrails-and-governance.md)) | 45 min |
| 2 | [12 Improvement loop](./modules/12-improvement-loop.md) after observability and evaluation | 60 min |
| 2 | [13 Guardrails and governance](./modules/13-guardrails-and-governance.md) combined with [14 AgentOps](./modules/14-agentops.md) | 45 min |

To make room, Day 2 trims the Agent Framework fundamentals to three core notebooks and moves the middleware gallery to self-paced reference.

## One-day variant

For teams that want the Foundry Agent Service path only.

| Time | Module | Duration |
|---|---|---|
| 09:00 | Welcome and environment check | 30 min |
| 09:30 | [01 Foundry Agent Service](./modules/01-foundry-agent-service.md) | 105 min |
| 11:15 | [02 Tools and MCP](./modules/02-tools-and-mcp.md) (`15-managed-mcp-connectors` only) | 30 min |
| 11:45 | Lunch | 45 min |
| 12:30 | [03 Grounding and Foundry IQ](./modules/03-grounding-and-foundry-iq.md) | 75 min |
| 13:45 | [04 Memory and routines](./modules/04-memory-and-routines.md) | 45 min |
| 14:30 | Break | 15 min |
| 14:45 | [08 Multi-agent and workflows](./modules/08-multi-agent-and-workflows.md), part A | 45 min |
| 15:30 | [11 Observability and evaluation](./modules/11-observability-and-evaluation.md) (`1-telemetry`, `2-agent-evaluation`, `5-red-team-security-testing`) | 60 min |
| 16:30 | Wrap-up and clean-up | 15 min |

## Half-day variant

A 3.5-hour introduction for architects and technical decision makers.

| Time | Module | Duration |
|---|---|---|
| 0:00 | Welcome and the FSI scenarios | 15 min |
| 0:15 | [01 Foundry Agent Service](./modules/01-foundry-agent-service.md) (`1-basics`, `3-file-search`) | 60 min |
| 1:15 | [03 Grounding and Foundry IQ](./modules/03-grounding-and-foundry-iq.md) (instructor demo) | 45 min |
| 2:00 | Break | 15 min |
| 2:15 | [08 Multi-agent and workflows](./modules/08-multi-agent-and-workflows.md) (`6-multi-agent-solution-with-workflows`) | 45 min |
| 3:00 | [11 Observability and evaluation](./modules/11-observability-and-evaluation.md) (`2-agent-evaluation`, demo) | 30 min |

## Optional labs

Run these after the core days, or swap one in for a Day 2 afternoon.

| Lab | Format | Duration |
|---|---|---|
| [15 Bring your own use case](./modules/15-bring-your-own-use-case.md) | Hands-on with GitHub Copilot | 60–90 min |
| [16 Agent data layer with Azure Cosmos DB](./modules/16-lab-agent-data-layer.md) (coming soon) | Hands-on | about 90–120 min |
| [17 FSI agentic reporting copilot](./modules/17-lab-fsi-reporting-copilot.md) (coming soon) | Hands-on capstone | about 2–3 hours |
| [18 Claims and KYC document intake](./modules/18-lab-document-intake.md) (coming soon) | Hands-on | To be confirmed |

[^readme]: Repo README, learning path: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/README.md#-learning-path
[^runner]: Repo validation runner (executes every notebook and the hosted and AgentOps tests): https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/scripts/run-workshop-validation.ps1
[^migrate]: Microsoft Learn, Migrate hosted agents to the latest version: https://learn.microsoft.com/azure/foundry/agents/how-to/migrate-hosted-agent-preview
