---
title: "9. Governed agents through an AI gateway"
sidebar_label: "9. Governed agents via AI gateway"
sidebar_position: 9
---

# 9. Governed agents through an AI gateway

**Track:** agent governance · **Format:** instructor demo (attendees can deploy it later, self-paced) · **Time:** 45 minutes

This module is built on the site's lab guide [THR1001: Many domain agents, one governance model](/labs/w5-thr1001-domain-agents-governance). The lab deploys a community reference pattern presented at Ignite 2026; the guide describes it as demo and learning material, not a production landing zone, and uses Microsoft Learn as the authority for product facts.

## Learning objectives

- Describe the pattern: one governed entry at an AI gateway for both model calls and tool calls, one Foundry project and agent per business domain, and one Microsoft Entra agent identity per agent.
- Explain how an Entra app role, checked at the gateway, decides which domain's MCP tools an agent may call, and how to change that without changing code.
- Show content safety on tool arguments, per-domain token budgets and per-domain token metrics.
- Know which identity controls (Conditional Access for agents, lifecycle policies) need extra licensing.

## What you build

In the lab: a resource group with API Management Standard v2 as the AI gateway (three MCP servers, three REST APIs and two model routes), a Foundry account with one project per domain, Azure AI Content Safety, three mock line-of-business APIs on an internal Container Apps environment, and one Entra app with three app roles. Two agents are created by a deployment hook. In this workshop, the instructor shows the running deployment.

**Files used:** the [THR1001 lab guide](/labs/w5-thr1001-domain-agents-governance) and its one-page cheatsheet, which link the pinned reference repository and the five files that are the pattern (the authorization policy fragment, the MCP and model API policies, the domain table and the Foundry connections).

## How it works

**Agent identity.** In Foundry, an agent identity is a special service principal for an AI agent, created under an *agent identity blueprint*. Creating an agent provisions its own identity, and that identity starts with no permissions[^agent-identity]. Entra Agent ID gives agents identity, access and audit; extending Conditional Access, ID Protection and governance to agents requires additional licensing[^entra-agent-id]. Blueprints must have a sponsor, the accountable person or group[^blueprint].

**Tool access as an app role.** When a Foundry tool uses agent identity authentication, the Agent Service exchanges credentials for an agent-identity token scoped to the tool's audience and passes it to the MCP server[^agent-identity][^mcp-auth]. In the lab, the gateway's Entra app has three application-only roles and **assignment required**, so an agent identity without a role gets no token; the gateway then checks the `roles` claim on every `tools/call`. A denied call returns an MCP error result so the agent run continues and reports the denial, and the backend never sees it. Revoking an app role changes the agent's reach without a redeploy.

**The AI gateway in API Management.** API Management's AI gateway capabilities govern model APIs, MCP servers and agent APIs: token limits and quotas, token metrics, content safety and managed-identity authentication to backends[^apim-ai]. API Management can expose a REST API as an MCP server, turning operations into MCP tools[^mcp-apim]. In the lab:

- `llm-content-safety` checks tool arguments and prompts, and returns 403 on harmful content or a prompt attack[^content-safety].
- `llm-token-limit` gives each domain its own tokens-per-minute budget (429 when exceeded)[^token-limit].
- `llm-emit-token-metric` emits token metrics with a domain dimension, the raw material for showback[^emit].

Foundry can route agents' model calls through a gateway connection, and MCP tool traffic through either Azure AI Gateway or API Management[^byo-model][^govern-mcp].

```mermaid
flowchart LR
  subgraph ENTRA["Microsoft Entra ID"]
    APP["Gateway app<br/>roles per domain, assignment required"]
    ID["Agent identity per agent"]
  end
  AG["Foundry agent<br/>one per domain"] -- "model call" --> GW["AI gateway<br/>token limit, content safety, token metrics"]
  AG -- "tool call with agent identity token" --> GW
  ID -. "token only if a role is assigned" .-> APP
  GW -- "allowed" --> API["Line-of-business API"]
  GW -- "denied: error result, DENY trace" --> AG
  GW --> MON["Application Insights"]
```

**Conditional Access for agents.** Conditional Access evaluates agent token requests. For agents without a user, you target the agent identity or its blueprint, and a blueprint-targeted policy also covers identities created later[^ca-agents]. Run new policies report-only first.

**Foundry governance.** Learn now calls the operator view *Foundry governance* (previously Foundry Control Plane), under **Manage** in the Foundry portal, with fleet, cost, operations and compliance views[^foundry-gov].

## Steps

The lab runs these steps from a terminal; see the guide for expected output and troubleshooting.

1. **Read and test offline.** Clone the pinned reference, create the virtual environment, and run the policy checks and tests. No Azure needed.
2. **Deploy.** `azd auth login`, `az login`, `azd env new <name> --location swedencentral`, then `azd up` (30 to 45 minutes, mostly API Management).
3. **Trace one request, then break a boundary.** `.venv\Scripts\python -m agents.run_demo2`: the support agent's own tools succeed, its call to the customer-operations credit-note tool is denied at the gateway, and a planted instruction in a ticket is treated as data. Open the trace in the Foundry portal and the `DENY` record in Application Insights; the backend's call count stays at zero.
4. **Gateway policy and budgets.** `.venv\Scripts\python -m agents.run_demo3`: an MCP call without a token gets 401, a jailbreak string in a tool argument is blocked, one domain hits its token budget (429) while another doesn't, and token usage appears per domain.
5. **Identities in Entra.** `.venv\Scripts\python -m identity.show_agent_identities` lists each agent identity, its blueprint, sponsors and gateway roles.
6. **Change access without changing code.** Revoke one app role from the support agent's identity with `identity.assign_agent_roles --revoke`, wait a few minutes, rerun demo 2 and watch that tool become denied; then restore it.
7. **Clean up** with the repository's teardown script, as the guide describes.

## FSI angle

Contoso Bank's AI platform hosts a Payments agent, a Wealth agent and a Complaints agent. Each has its own agent identity. The refunds tool sits behind an app role that no agent holds, so a refund can only go through the human-approval workflow; segregation of duties is a reviewable Entra assignment rather than a code path. Each domain has its own token budget and token metrics at the gateway, which feed the monthly showback, and the trace of every denied call is retained as audit evidence.

:::note[Coming in the Ignite 2026 update]
When this workshop's own materials are updated, this module will add the generally available **Azure AI Gateway** service (federated MCP servers, cost and token limits) and the **Agent 365** integration for MCP server inventory and tool-level control, next to the API Management pattern the lab uses today[^aigw-ga][^aigw-a365].
:::

## Check your understanding

1. Why can the support agent list the customer-operations tools but not call them?

<details><summary>Answer</summary>

Listing tools only requires a valid token, so Foundry can load the tool list at the start of a run. The domain's app role is enforced on `tools/call`, and the support agent's identity doesn't hold the customer-operations role.

</details>

2. How do you remove an agent's access to a set of tools without redeploying?

<details><summary>Answer</summary>

Remove the app role assignment from the agent's identity. With assignment required, new tokens no longer carry that role, and the gateway's role check denies the call.

</details>

3. A Conditional Access policy should cover the next customer-operations agent before it exists. What do you target?

<details><summary>Answer</summary>

The agent identity blueprint. A blueprint-targeted policy also applies to agent identities created from it later.

</details>

## Related Ignite 2026 sessions

- [THR1001: Many Domain Agents, One Governance Model: An Azure Pattern](https://ignite.microsoft.com/en-US/sessions/THR1001)
- [BRK425: Secure and manage AI workloads at enterprise scale with AI Gateway](https://ignite.microsoft.com/en-US/sessions/BRK425)
- [BRK344: Build, secure and govern agents across platforms with A365 and Entra](https://ignite.microsoft.com/en-US/sessions/BRK344)
- [BRK250: Govern AI everywhere: From open frameworks to enterprise control](https://ignite.microsoft.com/en-US/sessions/BRK250)

[^agent-identity]: Learn: [Agent identity concepts in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-identity)
[^entra-agent-id]: Learn: [What is Microsoft Entra Agent ID?](https://learn.microsoft.com/entra/agent-id/what-is-microsoft-entra-agent-id)
[^blueprint]: Learn: [Create an agent identity blueprint](https://learn.microsoft.com/entra/agent-id/create-blueprint)
[^mcp-auth]: Learn: [Set up authentication for Model Context Protocol (MCP) tools](https://learn.microsoft.com/azure/foundry/agents/how-to/mcp-authentication)
[^apim-ai]: Learn: [AI gateway in Azure API Management](https://learn.microsoft.com/azure/api-management/genai-gateway-capabilities)
[^mcp-apim]: Learn: [About MCP servers in Azure API Management](https://learn.microsoft.com/azure/api-management/mcp-server-overview)
[^content-safety]: Learn: [Enforce content safety checks on LLM requests (llm-content-safety)](https://learn.microsoft.com/azure/api-management/llm-content-safety-policy)
[^token-limit]: Learn: [Limit large language model API token usage (llm-token-limit)](https://learn.microsoft.com/azure/api-management/llm-token-limit-policy)
[^emit]: Learn: [Emit metrics for consumption of large language model tokens (llm-emit-token-metric)](https://learn.microsoft.com/azure/api-management/llm-emit-token-metric-policy)
[^byo-model]: Learn: [Bring your own model to Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/ai-gateway)
[^govern-mcp]: Learn: [Govern MCP tools by using a gateway](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/governance)
[^ca-agents]: Learn: [Conditional Access for agents](https://learn.microsoft.com/entra/identity/conditional-access/agent-id)
[^foundry-gov]: Learn: [Foundry governance](https://learn.microsoft.com/azure/foundry/control-plane/overview)
[^aigw-ga]: Azure Updates: [Generally Available: Azure AI Gateway](https://azure.microsoft.com/updates?id=580080)
[^aigw-a365]: Learn: [Govern tools with Microsoft Agent 365 and AI Gateway](https://learn.microsoft.com/azure/ai-gateway/agent-365)
