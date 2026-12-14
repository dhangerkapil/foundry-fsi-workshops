---
title: Resources
sidebar_position: 5
---

# Resources

## Repositories

- [dhangerkapil/foundry-usage-metering](https://github.com/dhangerkapil/foundry-usage-metering) (MIT), pinned on this site at commit [`658a48d`](https://github.com/dhangerkapil/foundry-usage-metering/tree/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd)
  - [README](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/README.md)
  - [Request-level metering guide](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/request-level-metering.md)
  - [Billing audit design](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/billing-audit.md), [implementation guide](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/billing-audit-implementation-guide.md), [user guide](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/billing-audit-user-guide.md), [script reference](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/billing-audit-script-reference.md) and [demo runbook](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/billing-audit-demo-runbook.md)
  - [Claude (CCU) audit](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/claude-ccu-audit.md) and [its demo runbook](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/claude-ccu-demo-runbook.md)
  - [AI Gateway comparison](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/ai-gateway-comparison.md) and [demo walkthrough](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/demo-walkthrough.md)
- [dhangerkapil/foundry-model-catalog-watcher](https://github.com/dhangerkapil/foundry-model-catalog-watcher) (MIT), pinned at commit [`224be17`](https://github.com/dhangerkapil/foundry-model-catalog-watcher/tree/224be1773b4d18f26e92ff6e9bdf8108cfc1755c)

Both repositories are personal projects provided as-is, not official Microsoft products. Several behaviors they document are observed rather than published contracts; re-verify measured figures before you rely on them.

## Microsoft Learn

**Cost and FinOps**

- [Cost and FinOps in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/concepts/manage-costs)
- [Analyze Microsoft Foundry costs in Azure Cost Management](https://learn.microsoft.com/azure/foundry/how-to/analyze-costs-cost-management)
- [View subscription costs in the Foundry portal (preview)](https://learn.microsoft.com/azure/foundry/how-to/view-subscription-costs) and [View project, agent, and model costs (preview)](https://learn.microsoft.com/azure/foundry/how-to/view-project-costs)
- [Cost controls overview (preview)](https://learn.microsoft.com/azure/foundry/concepts/cost-controls) and [Create and manage cost controls (preview)](https://learn.microsoft.com/azure/foundry/how-to/create-cost-controls)
- [Cost optimization overview for Microsoft Foundry](https://learn.microsoft.com/azure/foundry/concepts/optimize-costs)
- [Claude Consumption Units (CCU) billing in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/claude-models-billing)
- [Azure Retail Prices overview](https://learn.microsoft.com/rest/api/cost-management/retail-prices/azure-retail-prices)
- [Tutorial: Create and manage budgets](https://learn.microsoft.com/azure/cost-management-billing/costs/tutorial-acm-create-budgets)

**Monitoring and logs**

- [Monitor model deployments in Microsoft Foundry Models](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/monitor-models)
- [Enable diagnostic logging for Microsoft Foundry](https://learn.microsoft.com/azure/foundry/how-to/diagnostic-logging)
- [Supported metrics for Microsoft.CognitiveServices/accounts](https://learn.microsoft.com/azure/azure-monitor/reference/supported-metrics/microsoft-cognitiveservices-accounts-metrics)
- [Models - List (Azure AI Services account management)](https://learn.microsoft.com/rest/api/aiservices/accountmanagement/models/list) and [Model retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

**Gateways**

- [What is AI Gateway?](https://learn.microsoft.com/azure/ai-gateway/overview) and [AI Gateway concepts](https://learn.microsoft.com/azure/ai-gateway/concepts)
- [AI gateway in Azure API Management](https://learn.microsoft.com/azure/api-management/genai-gateway-capabilities)
- [llm-token-limit](https://learn.microsoft.com/azure/api-management/llm-token-limit-policy), [llm-emit-token-metric](https://learn.microsoft.com/azure/api-management/llm-emit-token-metric-policy) and [llm-content-safety](https://learn.microsoft.com/azure/api-management/llm-content-safety-policy) policies
- [About MCP servers in Azure API Management](https://learn.microsoft.com/azure/api-management/mcp-server-overview) and [Govern MCP tools by using a gateway](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/governance)
- [Configure AI Gateway](https://learn.microsoft.com/azure/foundry/configuration/enable-ai-api-management-gateway-portal) (Foundry portal)

**Identity and governance**

- [Overview of Microsoft Agent 365](https://learn.microsoft.com/microsoft-agent-365/overview) and [Manage agent registry in Microsoft 365 admin center](https://learn.microsoft.com/microsoft-agent-365/admin/agent-registry-overview)
- [Govern tools with Microsoft Agent 365 and AI Gateway](https://learn.microsoft.com/azure/ai-gateway/agent-365)
- [What is Microsoft Entra Agent ID?](https://learn.microsoft.com/entra/agent-id/what-is-microsoft-entra-agent-id), [Create an agent identity blueprint](https://learn.microsoft.com/entra/agent-id/create-blueprint) and [Conditional Access for agents](https://learn.microsoft.com/entra/identity/conditional-access/agent-id)
- [Agent identity concepts in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-identity)
- [Foundry governance](https://learn.microsoft.com/azure/foundry/control-plane/overview) and [Monitor AI governance and compliance in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/control-plane/how-to-manage-compliance-security)
- [Guardrails and controls overview in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Built-in policies for model deployment in Microsoft Foundry portal](https://learn.microsoft.com/azure/foundry/how-to/model-deployment-policy)
- [Secure AI with Zero Trust](https://learn.microsoft.com/security/saf/technologies/ai/overview) and [Get started with the Zero Trust Assessment](https://learn.microsoft.com/security/zero-trust/assessment/get-started)
- [Considerations for multitenant agentic systems](https://learn.microsoft.com/azure/architecture/guide/multitenant/considerations/agentic-systems)

## Ignite 2026 announcements

- [Generally Available: Azure AI Gateway](https://azure.microsoft.com/updates?id=580080)
- [Generally Available: Unified Model API in Azure API Management](https://azure.microsoft.com/updates?id=580036)
- [Generally Available: Microsoft Agent 365 integration with Azure API Management](https://azure.microsoft.com/updates?id=580055)
- [Public Preview: Cost controls for model and agent spending in Microsoft Foundry](https://azure.microsoft.com/updates?id=581323)
- [Public Preview: Use model router with AI Gateway](https://azure.microsoft.com/updates?id=581398)
- [What's new in Microsoft Foundry, Ignite 2026](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-ignite-2026/)

## Ignite 2026 sessions

**FinOps**

- [BRK247: Token economics: Get more from your production AI budget](https://ignite.microsoft.com/en-US/sessions/BRK247)
- [BRK260: The next evolution of AI FinOps: From cost to value](https://ignite.microsoft.com/en-US/sessions/BRK260)
- [BRK262: Scale agents, not risk: Governance and FinOps for the enterprise](https://ignite.microsoft.com/en-US/sessions/BRK262)
- [LIVE77: Token optimization for agents, models, and context in Microsoft Foundry](https://ignite.microsoft.com/en-US/sessions/LIVE77)
- [LTG1206: Agent FinOps: Designing agents that scale responsibly](https://ignite.microsoft.com/en-US/sessions/LTG1206)
- [THR979: Follow the Tokens: Finding the Real Cost of Your Foundry AI Models](https://ignite.microsoft.com/en-US/sessions/THR979)

**Gateways and governance**

- [BRK425: Secure and manage AI workloads at enterprise scale with AI Gateway](https://ignite.microsoft.com/en-US/sessions/BRK425)
- [BRK253: Operate AI at enterprise scale with Microsoft Foundry](https://ignite.microsoft.com/en-US/sessions/BRK253)
- [BRK214: Manage and Secure your AI Agents at Enterprise Scale with Agent 365](https://ignite.microsoft.com/en-US/sessions/BRK214)
- [BRK344: Build, secure and govern agents across platforms with A365 and Entra](https://ignite.microsoft.com/en-US/sessions/BRK344)
- [BRK250: Govern AI everywhere: From open frameworks to enterprise control](https://ignite.microsoft.com/en-US/sessions/BRK250)
- [THR1001: Many Domain Agents, One Governance Model: An Azure Pattern](https://ignite.microsoft.com/en-US/sessions/THR1001)
- [THR994: Trusting Your AI Workforce: Securing and Governing Enterprise Agents](https://ignite.microsoft.com/en-US/sessions/THR994)
- [THR996: Your Agent Has Access. Now Prove What It Did.](https://ignite.microsoft.com/en-US/sessions/THR996)
- [LAB662](https://ignite.microsoft.com/en-US/sessions/LAB662), [LAB684](https://ignite.microsoft.com/en-US/sessions/LAB684) and [LAB722](https://ignite.microsoft.com/en-US/sessions/LAB722)
- [BRK448: Run secure agent loops in production with isolated sandboxes at scale](https://ignite.microsoft.com/en-US/sessions/BRK448)

## Related labs on this site

- [THR979: Follow the Tokens](/labs/w4-thr979-foundry-token-costs)
- [THR1001: Many domain agents, one governance model](/labs/w5-thr1001-domain-agents-governance)
- [LAB662: Design your enterprise agent governance model](/labs/w5-lab662-agent-governance)
- [LAB684: Zero Trust for AI](/labs/w5-lab684-zero-trust-for-ai)
- [LAB722: Operate secure, multi-tenant agentic apps on Azure Container Apps](/labs/w5-lab722-aca-multitenant-agents)
- [LAB663: Build smarter AI systems with model router and agent optimizer](/labs/w4-lab663-model-router-optimizer)
- [LAB661: Continuous improvement for agents](/labs/w4-lab661-continuous-improvement)

## Site resources

- [Start here](/docs/intro)
- [Environment setup](/docs/environment-setup)
- [Delivering a workshop](/docs/delivery-guide)
- [Responsible AI in financial services](/docs/responsible-ai-fsi)
- [FAQs](/docs/faq)
