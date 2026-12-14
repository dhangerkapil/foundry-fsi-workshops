---
title: "12. Multi-tenant agent platforms"
sidebar_label: "12. Multi-tenant agent platforms"
sidebar_position: 12
---

# 12. Multi-tenant agent platforms

**Track:** agent governance · **Format:** talk and walkthrough of a running deployment · **Time:** 20 minutes

This module is built on the site's lab guide [LAB722: Operate secure, multi-tenant agentic apps on Azure Container Apps](/labs/w5-lab722-aca-multitenant-agents). The lab operates a fictional research application in which a Foundry hosted agent delegates work, through a Foundry Toolbox, to specialist agents running in on-demand Azure Container Apps Sandboxes. Swap "customer" for "business unit" and it's the reference shape for a bank's internal agent platform.

## Learning objectives

- Explain why tenant isolation must come from deterministic code and infrastructure, not from prompts.
- Trace identity, tool, compute and quality boundaries along one request.
- Describe how Azure Container Apps Sandboxes contain model-generated code, and how egress policy and snapshots help.
- Identify the cost and data-residency controls a risk committee will ask about.

## What you build

Nothing new in this workshop. The lab deploys, with `azd up`, a Foundry project with a model deployment, an Azure Container Apps environment with a frontend and an execution manager, a Sandbox group with a prepared snapshot, a container registry, a Toolbox and a hosted agent. You then operate it and prove that one customer can't read another customer's run.

**Files used:** the [LAB722 lab guide](/labs/w5-lab722-aca-multitenant-agents), which links the lab's public repository and its self-paced instructions.

## How it works

**Prompts are not security boundaries.** Architecture Center guidance for multitenant agentic systems is explicit: tenant context must come from deterministic code, not from system instructions, and approval workflows add to deterministic checks for high-risk actions[^multitenant]. In the lab, every run is bound to a user, customer and conversation by the execution manager, and every read is filtered by owner.

**Sandboxes for untrusted code.** An Azure Container Apps Sandbox is an isolated microVM that boots from a disk image or snapshot, can be stopped and resumed, and sits behind managed ingress and egress proxies[^sandboxes]. Egress policy is set at creation; Learn recommends default deny plus an allow list for untrusted code[^egress]. The lab creates each specialist's Sandbox from an approved snapshot, labels it with the run's owner, and deletes it afterwards.

**Hosted agents and Toolbox.** A Foundry hosted agent runs your container with a dedicated Entra agent identity and isolates each session[^hosted]. A Toolbox exposes a managed set of tools through one MCP-compatible endpoint with centralized authentication[^toolbox]. In the lab, the Toolbox calls the execution manager through a project connection that authenticates with the project's managed identity, and every caller presents a token for one dedicated API audience[^mi].

**Brain and hands.** Agent loops run inside the Sandbox, but model inference stays in Foundry: the execution manager relays model calls with its own identity, so the Sandbox holds no token and needs no outbound network.

```mermaid
flowchart LR
  U["Business-unit user"] --> FE["Frontend<br/>managed identity"]
  FE --> EX["Execution manager<br/>ownership store, run grants"]
  FE --> HA["Foundry hosted agent"]
  HA --> TB["Toolbox<br/>one MCP endpoint"]
  TB -- "project managed identity" --> EX
  EX -- "create from snapshot, egress deny" --> SB["Sandbox per run and role"]
  EX -- "model relay" --> M["Model deployment"]
  EX --> QA["Independent QA and deterministic checks"]
```

**Data residency.** The lab deploys every resource into one region, but its model uses a Global deployment type. Learn notes that Global deployments may process inference data in any Azure region where the model is deployed, while Data Zone deployments keep processing within the data zone[^deployment-types]. A regulated deployment should choose the deployment type deliberately.

## Steps

The lab runs over two sittings; in this workshop the instructor walks through a running deployment.

1. **Deploy** to your own subscription with the lab's quickstart and `azd up`, then inspect the deployment values.
2. **Locate the application and its tool boundary:** the hosted agent, the Toolbox, the project connection and the execution manager's allowed callers.
3. **Create and inspect a Sandbox** manually, including its egress policy and labels, then delete it.
4. **Ask a research question** and watch task Sandboxes appear and disappear, with model turns relayed by the execution manager.
5. **Prove isolation:** a second customer's attempt to read the first customer's run is denied by the ownership check.
6. **Clean up** with `azd down`, plus the tenant-level app registration, as the guide describes.

## FSI angle

Contoso Bank builds one internal agent platform for Retail Lending, Wealth, Treasury Operations and Compliance. Each business unit is a tenant: runs are bound to the unit and user in deterministic code, generated code runs only in Sandboxes with default-deny egress, and acceptance needs an independent check rather than the orchestrator's own summary. The platform team adds the gateway records from module 4 and the cost tags from module 6, so each unit's runs, tokens and Sandbox time can be charged back, and chooses a Data Zone deployment to keep inference processing in the US data zone.

## Check your understanding

1. Why isn't "the system prompt tells the agent to only use this customer's data" an isolation control?

<details><summary>Answer</summary>

Prompts and instructions aren't security boundaries. Tenant context must come from deterministic code, such as an ownership check on every read, so a model can't be talked out of it.

</details>

2. What does a default-deny egress policy protect against in a Sandbox?

<details><summary>Answer</summary>

Model-generated code reaching arbitrary network destinations, for example to exfiltrate data. Only explicitly allowed destinations are reachable.

</details>

3. The platform deploys everything in one US region. Is inference guaranteed to stay in that region?

<details><summary>Answer</summary>

Not with a Global deployment type, which may process inference data in any region where the model is deployed. Use a Data Zone or regional deployment type when residency requires it.

</details>

## Related Ignite 2026 sessions

- [LAB722: Operate secure, multi-tenant agentic apps on Azure Container Apps](https://ignite.microsoft.com/en-US/sessions/LAB722)
- [BRK448: Run secure agent loops in production with isolated sandboxes at scale](https://ignite.microsoft.com/en-US/sessions/BRK448)
- [BRK423: Build AI-native with Azure's agentic application platform](https://ignite.microsoft.com/en-US/sessions/BRK423)

[^multitenant]: Learn: [Considerations for multitenant agentic systems](https://learn.microsoft.com/azure/architecture/guide/multitenant/considerations/agentic-systems)
[^sandboxes]: Learn: [Azure Container Apps Sandboxes overview](https://learn.microsoft.com/azure/container-apps/sandboxes-overview)
[^egress]: Learn: [Egress policies and network controls for Azure Container Apps Sandboxes](https://learn.microsoft.com/azure/container-apps/sandboxes-egress-policies)
[^hosted]: Learn: [What are hosted agents?](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
[^toolbox]: Learn: [What is Toolbox in Foundry?](https://learn.microsoft.com/azure/foundry/agents/concepts/toolbox-overview)
[^mi]: Learn: [What is managed identities for Azure resources?](https://learn.microsoft.com/entra/identity/managed-identities-azure-resources/overview)
[^deployment-types]: Learn: [Deployment types for Microsoft Foundry Models](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/deployment-types)
