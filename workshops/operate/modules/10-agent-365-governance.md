---
title: "10. Enterprise agent governance with Agent 365"
sidebar_label: "10. Agent 365 governance model"
sidebar_position: 10
---

# 10. Enterprise agent governance with Agent 365

**Track:** agent governance · **Format:** demo, with the Azure parts hands-on · **Time:** 40 minutes

This module is built on the site's lab guide [LAB662: Design your enterprise agent governance model](/labs/w5-lab662-agent-governance), a no-code lab about governing agents rather than building them. It uses a fictional supply-chain company; this page adds the financial-services view.

## Learning objectives

- Explain which control lives where: Agent 365 for the tenant's inventory, ownership and approvals; Foundry for fleet health, cost, guardrails and policy compliance; Entra Agent ID for identity.
- Enforce an approved-models allow-list with Azure Policy, and see a blocked deployment in the Foundry catalog.
- Prove a guardrail block from trace metadata rather than from the model's wording.
- Follow the human-approval gate when a Foundry agent is published to Microsoft 365 Copilot.

## What you build

In your Azure sandbox: one Azure Policy assignment that allows only approved model publishers, a guardrail on a test agent, and a look at fleet, cost and compliance views. The Agent 365 parts need a Microsoft 365 tenant with Agent 365 and the AI Administrator role; without one, the instructor demonstrates them or attendees read them through.

**Files used:** the [LAB662 lab guide](/labs/w5-lab662-agent-governance), which links the lab's public instructions and screenshots.

## How it works

**Agent 365.** Agent 365 is Microsoft's control plane for agents: observe them across the enterprise, govern how they access systems, data and tools, and secure them with Microsoft identity and security capabilities[^convergence]. Governance in Agent 365 means clear ownership, approval workflows, access controls, policy templates and activity records, with Microsoft Purview keeping a record of agent activity for audits[^a365-overview].

**The Agent Registry.** The tenant-wide inventory in the Microsoft 365 admin center shows **Total agents**, **Agents without owners**, **Unmanaged agents** and **Agents at risk**[^registry]. Approving or blocking an agent doesn't grant or revoke the permissions of services it connects to; plugins, skills and MCP servers are governed separately under **Agents > Tools**[^actions].

**Two kinds of ownership.** An agent identity blueprint in Entra Agent ID must have a **sponsor** (the accountable user or group) and should have an **owner** (who can change it)[^blueprint]. That is distinct from the owner shown in the Agent Registry, so be precise when a risk committee asks who is accountable.

**Foundry governance.** The **Manage** area of the Foundry portal brings fleet, cost and compliance views together. Its compliance view combines Azure Policy results, Defender for Cloud recommendations and Purview insights; it is a view, and enforcement stays in the underlying services[^foundry-gov][^compliance].

**Guardrails.** A guardrail is a named collection of controls. Each control defines a risk, the intervention points to scan (user input, tool call, tool response, output) and the action. Agent guardrails are in preview; tool call and tool response apply to agents only. For prompt agents, the agent's guardrail fully overrides its model deployment's guardrail[^guardrails].

**Azure Policy for model deployments.** The built-in definition *Foundry model deployments should only use approved models* restricts deployments to approved publishers or asset IDs. The catalog still shows a blocked model, but **Deploy** is disabled with the reason[^policy]. Policy governs what can exist; a guardrail governs what can happen.

**Publishing needs approval.** Publishing a Foundry agent to Microsoft 365 Copilot and Teams for *people in your organization* requires admin approval in the Microsoft 365 admin center[^publish].

```mermaid
flowchart LR
  subgraph M365["Microsoft 365 admin center"]
    REG["Agent 365 Registry<br/>inventory, owners, tools, rules"]
    REQ["Requests<br/>admin approval"]
  end
  subgraph AZ["Azure"]
    POL["Azure Policy<br/>approved models, Deny"]
    FDY["Foundry project<br/>agents, guardrails, traces"]
    MAN["Foundry Manage<br/>fleet, cost, compliance"]
  end
  ENTRA["Entra Agent ID<br/>identity, sponsor, owner"]
  POL -- "deny at deploy time" --> FDY
  FDY -- "publish" --> REQ --> REG
  ENTRA -.-> REG
  FDY --> MAN
```

## Steps

1. **Assign the model policy** (Azure sandbox). In **Policy > Authoring > Assignments**, assign *Foundry model deployments should only use approved models* to your resource group with effect `Deny` and allowed publishers `["OpenAI","Microsoft"]`. The CLI route from Learn[^policy]:

   ```azurecli
   az policy definition list \
      --query "[?displayName=='Foundry model deployments should only use approved models'].{name:name, id:id}" \
      --output table
   ```

   Allow at least 15 minutes before testing; compliance data can take longer[^policy].
2. **Find every agent** (Agent 365 tenant). In the Microsoft 365 admin center, open **Agents**, then **All agents**: read the summary cards, filter by source, open the Agent Map and **Tools**, assign an owner to an ownerless agent, and review the agent management rules.
3. **Fleet and cost** (Azure sandbox). In the Foundry portal, open **Manage**, review fleet health and **Cost**, and open one agent's traces.
4. **Prove a guardrail.** Assign a guardrail with **User prompt attacks** set to block on user input to a test agent. Send a normal prompt, then a prompt-injection attempt in a new conversation. Confirm the block in the failed trace's metadata, not in the reply text.
5. **See the policy work.** Open **Manage > Compliance > Policy**, then try to deploy a model from a publisher that isn't on the allow-list: **Deploy** is disabled with a reason.
6. **Publish and approve** (Agent 365 tenant). Publish a Foundry agent to Microsoft 365 Copilot for people in your organization, then review and approve the request in the admin center, and find the same request in Foundry's traces after a test.

## FSI angle

Woodgrove Bank's second line of defence asks three questions of every agent: does it exist in the inventory, who is accountable, and what stops it from doing something it shouldn't. The Agent 365 Registry answers the first; Entra sponsors answer the second; the approved-models policy, guardrails that block (not just annotate), and the admin approval gate before publishing answer the third. The monthly model-risk report includes the count of ownerless agents and every policy exception granted.

:::note[Coming in the Ignite 2026 update]
When this workshop's own materials are updated, this module will add a short exercise that links Agent 365 inventory to the cost views in module 6, so each agent's owner also sees its cost, and will connect the model lifecycle watch (module 8) to the approved-models policy as a review workflow.
:::

## Check your understanding

1. You block an agent in the Agent Registry. Does that revoke its access to a shared MCP server?

<details><summary>Answer</summary>

Not necessarily. Approving or blocking an agent doesn't grant or revoke connected-service permissions. Govern MCP servers, plugins and skills separately under **Agents > Tools**.

</details>

2. A user asks a model to ignore its instructions and the model politely refuses. Is that evidence that a guardrail works?

<details><summary>Answer</summary>

No. A model saying no isn't the platform enforcing a rule. Look for a platform content-filter block and the detection fields in the trace metadata.

</details>

3. Why do you need both Azure Policy and guardrails?

<details><summary>Answer</summary>

Azure Policy controls what can be deployed (which models exist). Guardrails control what can happen at run time (which inputs, tool calls and outputs are blocked).

</details>

## Related Ignite 2026 sessions

- [BRK214: Manage and Secure your AI Agents at Enterprise Scale with Agent 365](https://ignite.microsoft.com/en-US/sessions/BRK214)
- [BRK253: Operate AI at enterprise scale with Microsoft Foundry](https://ignite.microsoft.com/en-US/sessions/BRK253)
- [BRK262: Scale agents, not risk: Governance and FinOps for the enterprise](https://ignite.microsoft.com/en-US/sessions/BRK262)
- [THR994: Trusting Your AI Workforce: Securing and Governing Enterprise Agents](https://ignite.microsoft.com/en-US/sessions/THR994)

[^convergence]: Learn: [Agent Registry convergence with Microsoft Agent 365](https://learn.microsoft.com/entra/agent-id/agent-registry-convergence)
[^a365-overview]: Learn: [Overview of Microsoft Agent 365, governance](https://learn.microsoft.com/microsoft-agent-365/overview#governance)
[^registry]: Learn: [Manage agent registry in Microsoft 365 admin center](https://learn.microsoft.com/microsoft-agent-365/admin/agent-registry-overview)
[^actions]: Learn: [Governance and lifecycle actions for agents available in Microsoft 365 admin center](https://learn.microsoft.com/microsoft-agent-365/admin/agent-actions)
[^blueprint]: Learn: [Create an agent identity blueprint](https://learn.microsoft.com/entra/agent-id/create-blueprint)
[^foundry-gov]: Learn: [Foundry governance](https://learn.microsoft.com/azure/foundry/control-plane/overview)
[^compliance]: Learn: [Monitor AI governance and compliance in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/control-plane/how-to-manage-compliance-security)
[^guardrails]: Learn: [Guardrails and controls overview in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
[^policy]: Learn: [Built-in policies for model deployment in Microsoft Foundry portal](https://learn.microsoft.com/azure/foundry/how-to/model-deployment-policy)
[^publish]: Learn: [Publish agents to Microsoft Copilot and Microsoft Teams in the Foundry portal](https://learn.microsoft.com/azure/foundry/agents/how-to/publish-copilot)
