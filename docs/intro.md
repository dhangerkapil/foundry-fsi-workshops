---
title: Start here
sidebar_position: 1
---

Foundry FSI Workshops is a set of hands-on workshops and lab guides for financial-services teams that build on Microsoft Foundry. Every exercise uses fictional companies and synthetic data, so you can run them in a sandbox subscription without customer information.

:::caution[Community content]
This is community workshop content. It is not official Microsoft documentation, and it doesn't replace the product documentation on [Microsoft Learn](https://learn.microsoft.com/azure/foundry/). Product names are trademarks of their owners. Where a page states a product fact, it cites the public source, so you can check it against the current documentation before you rely on it.
:::

## How the site is organized

The site has three parts.

| Part | What it contains | Where to find it |
| --- | --- | --- |
| **Workshops** | Seven instructor-led or self-paced workshops. Each one has an overview, a delivery agenda, prerequisites and setup, one page per module, and a resources page. Each workshop documents its GitHub repository as it is today and marks what the Ignite 2026 update will change. | The **Workshops** menu, or the table below |
| **Labs** | Sixteen self-paced guides for running Microsoft Ignite 2026 labs and session demos in your own Azure subscription, arranged as a six-week learning path. | [Labs overview](/labs) |
| **Resources** | Shared pages that apply to every workshop: environment setup, how to deliver a workshop, responsible AI in financial services, and FAQs. | [Environment setup](/docs/environment-setup), [Delivering a workshop](/docs/delivery-guide), [Responsible AI in financial services](/docs/responsible-ai-fsi), [FAQs](/docs/faq) |

## The workshops

| Workshop | Duration | Level | Audience | Status |
| --- | --- | --- | --- | --- |
| [Agentic AI Immersion](/workshops/agentic-ai-immersion) | 2 days + optional labs | 200–300 | Developers, AI engineers, solution architects | Updating for Ignite 2026 |
| [Claude on Microsoft Foundry](/workshops/claude-on-foundry) | 2 days | 200–300 | Application and platform engineers | Updating for Ignite 2026 |
| [Microsoft IQ for Financial Services](/workshops/microsoft-iq-fsi) | 1 day | 300 | Architects and AI engineers | Updating for Ignite 2026 |
| [Agentic Payments and Decisioning](/workshops/agentic-payments) | 1 day | 300 | Payments architects and AI engineers | Updating for Ignite 2026 |
| [Fine-tuning and Model Customization](/workshops/fine-tuning) | 2 days + optional day 3 | 300–400 | ML engineers and model risk teams | Being prepared for publication |
| [Grounded Document Agents](/workshops/document-agents) | Half day | 200–300 | Developers and reviewers of document workflows | Updating for Ignite 2026 |
| [Operate and Govern Foundry](/workshops/operate-govern) | Half day to 1 day | 200–300 | Platform, FinOps and governance teams | Updating for Ignite 2026 |

Levels follow the usual Microsoft convention: 200 is intermediate, 300 is advanced, and 400 is expert.

## Choose your path

Pick the row closest to what your team wants to achieve. Start with the workshop, then add the labs for depth on a single topic.

| If your goal is to... | Start with this workshop | Add these labs |
| --- | --- | --- |
| Build your first production-style agents on Foundry, end to end | [Agentic AI Immersion](/workshops/agentic-ai-immersion) | [BRK240: Agent platform demo](/labs/w1-brk240-agent-platform-demo), [LTG1185: Customer support agent](/labs/w1-ltg1185-support-agent), [LTG1203: Foundry Toolkit](/labs/w1-ltg1203-foundry-toolkit) |
| Standardize on Anthropic Claude models inside your Azure controls | [Claude on Microsoft Foundry](/workshops/claude-on-foundry) | [LTG1203: Foundry Toolkit](/labs/w1-ltg1203-foundry-toolkit), [LAB663: Model router and agent optimizer](/labs/w4-lab663-model-router-optimizer) |
| Ground agents in enterprise knowledge (documents, data, Microsoft 365, web) | [Microsoft IQ for Financial Services](/workshops/microsoft-iq-fsi) | [BRK300: Agentic retrieval](/labs/w2-brk300-agentic-retrieval), [BRK301: Microsoft IQ agents](/labs/w2-brk301-microsoft-iq-agents), [LAB673: Foundry IQ](/labs/w2-lab673-foundry-iq) |
| Automate a decisioning workflow (payments, disputes, fraud triage) with people signing off on adverse actions | [Agentic Payments and Decisioning](/workshops/agentic-payments) | [LAB667: Multi-agent systems](/labs/w5-lab667-multi-agent), [BRK300: Agentic retrieval](/labs/w2-brk300-agentic-retrieval) |
| Decide whether fine-tuning beats prompting and retrieval, and document it for model risk | [Fine-tuning and Model Customization](/workshops/fine-tuning) | [LAB661: Continuous improvement for agents](/labs/w4-lab661-continuous-improvement), [LAB663: Model router and agent optimizer](/labs/w4-lab663-model-router-optimizer) |
| Review agreements, statements or filings with citations to the exact paragraph | [Grounded Document Agents](/workshops/document-agents) | [LAB664: Content Understanding](/labs/w3-lab664-content-understanding), [LAB673: Foundry IQ](/labs/w2-lab673-foundry-iq) |
| Measure, charge back and cap AI spend across teams | [Operate and Govern Foundry](/workshops/operate-govern) | [THR979: Foundry token costs](/labs/w4-thr979-foundry-token-costs), [LAB663: Model router and agent optimizer](/labs/w4-lab663-model-router-optimizer) |
| Govern and secure agents at scale (identity, gateways, policy, Zero Trust) | [Operate and Govern Foundry](/workshops/operate-govern) | [LAB662: Agent governance](/labs/w5-lab662-agent-governance), [THR1001: Domain agents governance](/labs/w5-thr1001-domain-agents-governance), [LAB684: Zero Trust for AI](/labs/w5-lab684-zero-trust-for-ai), [LAB722: Multi-tenant agents on Container Apps](/labs/w5-lab722-aca-multitenant-agents) |
| Evaluate agents and keep improving them after release | [Agentic AI Immersion](/workshops/agentic-ai-immersion) | [LAB661: Continuous improvement for agents](/labs/w4-lab661-continuous-improvement), [LTG1185: Customer support agent](/labs/w1-ltg1185-support-agent) |
| Build a voice channel for a contact center | No workshop yet | [BRK244: Voice agents](/labs/w6-brk244-voice-agents) |

If you are planning a customer engagement rather than learning on your own, read [Delivering a workshop](/docs/delivery-guide) next.

## Before you begin

- **Use a sandbox subscription.** You need an Azure subscription where you can create resources and assign roles: Owner, or Contributor plus User Access Administrator. [Environment setup](/docs/environment-setup) explains why and what else to check.
- **Check model quota and region first.** Many failed setups come from missing quota or a model that isn't offered in the chosen region. Each workshop's prerequisites page lists the models and regions its repo expects.
- **Install the tools once.** Azure CLI, Azure Developer CLI (`azd`) with the Foundry extensions, Python, Git, VS Code with the Foundry Toolkit, and Docker if you use dev containers. See [Environment setup](/docs/environment-setup).
- **Sign in with Microsoft Entra ID, not keys.** The workshops assume keyless authentication with role assignments.
- **Use synthetic data only.** Never load customer, employee or production data into a workshop environment, even in a private subscription.
- **Expect previews to move.** Some features the workshops use are in preview. Re-check the linked Learn pages and the repo's issues if a step behaves differently.
- **Clean up the same day.** Delete the resource group (or run `azd down --purge`) when you finish, so nothing keeps billing. See [Cost control and clean-up](/docs/environment-setup#cost-control-and-clean-up).
- **Read the responsible AI guidance.** [Responsible AI in financial services](/docs/responsible-ai-fsi) explains the patterns that every workshop reuses, such as human approval for adverse actions and evidence-grounded answers.

Questions about cost, regions, Claude models or licensing are answered in the [FAQs](/docs/faq).
