---
title: Claude on Microsoft Foundry
sidebar_label: Overview
sidebar_position: 1
---

<img class="workshop-banner" src="/foundry-fsi-workshops/img/ws-claude.svg" alt="" />

A two-day, notebook-first workshop on Anthropic Claude models running in Microsoft Foundry. You call Claude through the Messages API with Microsoft Entra ID and no API keys, then build agents with the Claude Agent SDK and with Foundry Agent Service, using synthetic financial-services data throughout.[^1] Every lab teaches the feature and also the failure you will meet in your own build, from a silently truncated answer to an agent that registers cleanly but never runs.

:::info[At a glance]
**Duration:** 2 days (about 14.8 hours of hands-on notebooks plus 30 minutes of setup)[^1] · **Level:** 200–300 · **Audience:** application and platform engineers and architects · **Format:** instructor-led or self-paced Jupyter notebooks, 36 notebooks in nine capability modules · **Source repo:** [dhangerkapil/foundry-claude-workshop](https://github.com/dhangerkapil/foundry-claude-workshop)
:::

## What you will build

- An Entra-only Claude environment with a preflight check that proves identity, roles, deployments and class capacity before anyone writes a prompt.[^2]
- A complaint-triage call that reads every response field, counts tokens before spending, and tells a `401`, a `429`, a `400` and a silent truncation apart.
- Prompt contracts, cache-friendly prompt ordering and regression cases for a credit-risk summary.
- Schema-enforced KYC extraction with one validation retry and a batch budget guard.
- Image, PDF and native-citation workflows over claim documents and filing excerpts.
- Tool loops for card-fraud triage with a maker-checker approval gate before any customer-impacting action.
- Application-layer guardrails for prompt injection, PII and grounding, because Foundry has no built-in content filter on Claude deployments.[^3]
- Claude Agent SDK sessions with in-process MCP tools, permissions and hooks.
- Claude prompt agents, a Toolbox over MCP, and two hosted-agent containers running under their own managed identities in Foundry Agent Service.[^4]

## Who it is for

Engineers and architects at banks, insurers, payments firms and asset managers who know either Foundry or Claude, but not both. You should be comfortable with Python and the Azure CLI. Risk and governance staff can follow the concept pages and the governance pack in the repo without running code.[^1]

## Financial-services scenarios

All companies are fictional and all data is synthetic.

| Scenario | Fictional company | Where it appears |
| --- | --- | --- |
| Complaint triage and regulatory flags | Woodgrove Bank | [Messages API](./modules/01-messages-api.md), [Safety and evaluation](./modules/07-safety-and-evaluation.md) |
| 10-K risk-factor brief for a credit committee | Contoso Capital (issuer), Woodgrove Bank (analyst) | [Prompting and context](./modules/02-prompting-and-context.md) |
| KYC onboarding extraction | Woodgrove Bank | [Structured outputs](./modules/03-structured-outputs.md) |
| Claim photos, policy PDFs and filing citations | Fabrikam Insurance | [Documents and citations](./modules/04-documents-and-citations.md) |
| Fraud-ops effort and cost tuning | Tailspin Payments | [Model behaviour](./modules/05-model-behaviour.md) |
| Card-fraud alert triage with approval gate | Woodgrove Bank | [Tool use](./modules/06-tool-use.md) |
| KYC and fraud case review agent | Woodgrove Bank | [Claude Agent SDK](./modules/08-claude-agent-sdk.md) |
| Fraud desk prompt agent and surveillance analyst | Woodgrove Bank, Proseware Securities | [Foundry Agent Service](./modules/09-foundry-agent-service.md) |

## Agenda at a glance

The full timetable, including half-day and one-day variants, is on the [agenda page](./agenda.md). Set up first with [prerequisites and setup](./prerequisites.md).

| Day | Modules | Hands-on time |
| --- | --- | --- |
| Day 1 | [00 Setup](./modules/00-setup.md) · [01 Messages API](./modules/01-messages-api.md) · [02 Prompting and context](./modules/02-prompting-and-context.md) · [03 Structured outputs](./modules/03-structured-outputs.md) · [04 Documents and citations](./modules/04-documents-and-citations.md) · [05 Model behaviour](./modules/05-model-behaviour.md) (part 1) | about 7 h |
| Day 2 | [05 Model behaviour](./modules/05-model-behaviour.md) (part 2) · [06 Tool use](./modules/06-tool-use.md) · [07 Safety and evaluation](./modules/07-safety-and-evaluation.md) · [08 Claude Agent SDK](./modules/08-claude-agent-sdk.md) · [09 Foundry Agent Service](./modules/09-foundry-agent-service.md) | about 8 h |
| Coming soon | [10 Foundry IQ](./modules/10-foundry-iq.md) · [11 Toolbox in production](./modules/11-toolbox-in-production.md) · [12 Model router](./modules/12-model-router.md) · [13 Foundry evaluators](./modules/13-foundry-evaluators.md) · [14 Governance](./modules/14-governance.md) · [15 Multi-model with Agent Framework](./modules/15-multi-model-agent-framework.md) · [Capstone](./modules/16-capstone-dispute-desk.md) | — |

## Ignite 2026 update

:::note[Update in progress]
The repo today targets Claude Opus 5 and Sonnet 5 and was last validated in September 2026. The Ignite 2026 update will:

- **Move to the Claude 5.5 generation.** Claude Opus 5.5, Sonnet 5.5 and Haiku 5.5 are generally available hosted on Azure, with Data Zone Standard (US) deployments available.[^3] Haiku 5.5 becomes the small, fast role, so no lab runs on a substitute model. Thinking and effort lessons become model-aware, because Sonnet 5.5 and Haiku 5.5 accept thinking settings that Opus 5.5 rejects.[^3]
- **Simplify Agent SDK sign-in.** Agent SDK notebooks will use Foundry's native Claude Code integration with your Azure CLI sign-in, so a session no longer fails when a captured token expires after about an hour.[^5]
- **Re-verify the compatibility matrix** of 100 Claude capabilities on Foundry, refresh package versions, and re-run every notebook.
- **Add six new modules** on Foundry IQ, the Toolbox in production, model router with the Messages API, Foundry evaluators, governance, and multi-model agents with Microsoft Agent Framework, plus a dispute-desk capstone.
- **Add infrastructure as code** for the Foundry resource, deployments, search index and role assignments, and align scenario names in the notebooks with the fictional companies used on this site.
:::

## Related labs

- [LTG1185: Build an AI customer support agent with Microsoft Foundry](/labs/w1-ltg1185-support-agent) — Toolbox, tool search and guardrails.
- [BRK300: Building agentic retrieval, from DIY to Foundry IQ](/labs/w2-brk300-agentic-retrieval) — the retrieval background for the Foundry IQ module.
- [LAB663: Model router and agent optimizer](/labs/w4-lab663-model-router-optimizer) — routing, Rubric evaluators and optimisation.
- [THR1001: Many domain agents, one governance model](/labs/w5-thr1001-domain-agents-governance) — the governance pattern behind the governance module and capstone.

See also [Responsible AI in financial services](/docs/responsible-ai-fsi) and [Delivering a workshop](/docs/delivery-guide). Other workshops on this site, such as Agentic AI Immersion, cover Foundry agents with OpenAI models.

[^1]: Repo [README.md](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/README.md) (Start here, Learning path total and Repository structure sections).
[^2]: Repo [00-setup/README.md](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/00-setup/README.md).
[^3]: Microsoft Learn, [Claude models in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/claude-models) (available models, thinking and effort tables, deployment types, responsible AI considerations).
[^4]: Repo [09-foundry-agent-service/README.md](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/09-foundry-agent-service/README.md).
[^5]: Microsoft Learn, [Configure Claude Code for Microsoft Foundry](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/configure-claude-code); repo [src/fsi_workshop/auth.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/src/fsi_workshop/auth.py#L94-L127).
