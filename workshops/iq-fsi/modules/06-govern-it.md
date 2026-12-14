---
title: "6. Govern it"
sidebar_label: "6. Govern it"
sidebar_position: 6
---

# 6. Govern it

:::info[Needs]
**Guardrails and Prompt Shields: Azure.** **Purview DLP and the Defender audit trail: a Microsoft 365 tenant** with Microsoft Purview pay-as-you-go billing for AI apps, a compliance administrator, and Defender with the Microsoft 365 connector. Most rooms run this module as an instructor demo.
:::

## Learning objectives

- Layer controls at run time: model guardrails, Purview DLP on prompts and answers, least privilege per role.
- Find every Work IQ call an agent made for one user in the logs a security team already has.
- Close the loop from policy to enforcement to evidence to improvement.

## What you build

The Purview add-on on the lead agent, a DLP policy scoped to the agent's Entra app, and an audit query that lines up the agents' traces with Agent 365, Microsoft Graph and Purview records.[^1]

## Files it uses

- [src/advisor_team/purview.py](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/src/advisor_team/purview.py): Agent Framework's Purview middleware and the `PurviewGate`
- [scripts/Set-PurviewDlpForAgent.ps1](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/scripts/Set-PurviewDlpForAgent.ps1): the demo DLP policy
- [scripts/Get-WorkIqAuditTrail.ps1](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/scripts/Get-WorkIqAuditTrail.ps1): traces lined up with the audit logs
- [terraform/foundry.tf](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/terraform/foundry.tf): the deployment's guardrail policy
- Advanced hunting queries: [docs/DEMO-WALKTHROUGH.md, Appendix A](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/DEMO-WALKTHROUGH.md#appendix-a-defender-advanced-hunting-queries)

## How it works

**Controls that act as each request comes in.**[^2]

- **Guardrails on every deployment.** Terraform sets content filters on prompts and completions. In the demo tenant, the policies also carry Microsoft Defender for AI checks and Prompt Shields indirect-attack detection: blocking on the lead and judge deployments, detect-only on the specialist deployment and on tool results.
- **Least privilege between roles, in code.** One hosted agent means one Entra agent identity, so separation between roles is enforced by tools: only the market specialist reaches the internet, the reviewer can only read, and only the lead holds the draft tool, which always needs approval.
- **Purview DLP.** With the add-on on, the middleware sends each prompt and each final answer of the lead's turns to Purview as the signed-in user's activity. A DLP policy scoped to the agent blocks a prompt that carries a U.S. Social Security number before any agent sees it, and raises an alert.

**Evidence in the logs you already have.** Each call to the agents is an Agent 365 audit record; each Microsoft Graph request Work IQ makes is in the Graph activity logs under the user's object ID; Purview Audit records what Work IQ read and each DLP match. Microsoft Defender advanced hunting reads them all, and `Get-WorkIqAuditTrail.ps1` lines up the agents' Work IQ calls with those logs.[^2]

```mermaid
flowchart LR
    P["Policy<br/>Work IQ tenant policy, DLP, agent ID"] --> E["Enforcement<br/>as the user, DLP block, approvals"]
    E --> V["Evidence<br/>Defender, Purview Audit, alerts"]
    V --> I["Improvement<br/>traces, evaluations, optimizer"]
    I --> P
```

**Known limits.** Purview checks the lead's turns (the user's prompt and the final answer), not messages between agents. Traces capture prompts and tool payloads by default for the synthetic tenant (`agent_capture_content`); turn that off before any real data.[^3][^4]

## Steps

1. Turn on Purview: set `enable_purview = true` in `terraform/terraform.tfvars`, then:[^1]

   ```powershell
   .\scripts\Deploy-AdvisorTeam.ps1 @deploy -Step Agent
   .\scripts\Set-PurviewDlpForAgent.ps1 -UserPrincipalName <compliance admin>
   ```

   A new policy can take up to an hour to apply.
2. Send the repo's DLP test prompt (a synthetic Social Security number) and read Purview's block message. In rehearsal it came back in 11 s.[^5]
3. Ask the web to look up a client's position: the boundary guard declines before anything reaches Web IQ.
4. In the Defender portal, run the walkthrough's advanced hunting query for the advisor. Expect Graph records within minutes, the DLP match within about fifteen minutes, Purview Audit within an hour, and Agent 365 records after two hours or more.[^5]
5. Line up the logs with the traces:

   ```powershell
   .\scripts\Get-WorkIqAuditTrail.ps1 -Minutes 60 -UserPrincipalName <user>
   ```

6. View-only: the agent's entry in Agent 365, where an admin governs it.

## FSI angle

Fabrikam Insurance's CISO asks three questions before any agent touches claims data: what stops a handler pasting a policyholder's identifier into a prompt, who can see what the agent read, and how an investigator reconstructs one handler's session. The answers here are a Purview DLP policy scoped to the agent, Work IQ running as the handler with Microsoft 365 permissions applied, and one Defender query over the Agent 365, Graph and Purview records under the handler's name.

:::note[Coming in the Ignite 2026 update]
The update will add **cost controls** for model and agent spending, **central governance of hosted-agent outbound domains**, and the **updated Guardrails experience** (all preview) to this module, and Web IQ Scopes as a policy layer next to the boundary guard.[^6]
:::

## Check your understanding

1. Which controls stop an injected instruction in a web page from changing what the brief says?
2. Why is the hourly prompt-injection evaluation not the protection itself?
3. What does Purview not see in this design?

<details><summary>Answer</summary>

1. Typed specialist reports read as quoted evidence, each role holding only its own tools, Prompt Shields on the deployments, and the compliance reviewer and number check before the advisor sees the brief.
2. It audits traces after the fact for a person to review; the protection happens as each request comes in (guardrails, Prompt Shields and the deterministic controls in code).
3. Messages between agents, and the review-packs steps, which the app sends and code answers. It checks the lead's turns: the user's prompt and the final answer.

</details>

[^1]: docs/DEPLOYMENT.md, "Microsoft Purview (add-on)": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/DEPLOYMENT.md#L257-L273
[^2]: docs/ARCHITECTURE.md, "Identity and security": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/ARCHITECTURE.md#L287-L337
[^3]: docs/ARCHITECTURE.md, "What this sample doesn't claim": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/ARCHITECTURE.md#L447-L458
[^4]: Repo README, "Responsible AI and data": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/README.md#L198-L222
[^5]: docs/DEMO-RUNBOOK.md, "Last verified" and "Before the demo": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/DEMO-RUNBOOK.md#L18-L107
[^6]: Azure Updates: cost controls (preview) https://azure.microsoft.com/updates?id=581323 ; central governance of hosted-agent outbound domains (preview) https://azure.microsoft.com/updates?id=581328 ; updated Guardrails experience (preview) https://azure.microsoft.com/updates?id=581338
