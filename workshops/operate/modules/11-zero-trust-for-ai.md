---
title: "11. Zero Trust for AI"
sidebar_label: "11. Zero Trust for AI"
sidebar_position: 11
---

# 11. Zero Trust for AI

**Track:** agent governance · **Format:** hands-on in the browser · **Time:** 25 minutes

This module is built on the site's lab guide [LAB684: Zero Trust for AI](/labs/w5-lab684-zero-trust-for-ai). It is a planning exercise, not a build: it needs only a browser and public resources.

## Learning objectives

- Apply the three Zero Trust principles to AI agents, agent identities and their data.
- Navigate the Zero Trust Workshop's AI and DevSecOps guidance, including agent memory.
- Read a Zero Trust Assessment finding the way a security architect would: result, evidence, remediation.
- Turn one finding into the first item on a prioritized roadmap.

## What you build

A short set of sample planning notes and a prioritized roadmap item, recorded in the public Zero Trust Workshop and printed with **Actions > Report**. Nothing is deployed, and you never enter real organizational data.

**Files used:** the [LAB684 lab guide](/labs/w5-lab684-zero-trust-for-ai), the public [Zero Trust Workshop](https://zerotrust.microsoft.com/) and the public [Zero Trust Assessment sample report](https://microsoft.github.io/zerotrustassessment/demo/).

## How it works

**Zero Trust for AI.** Microsoft's Security Adoption Framework applies the three Zero Trust principles (verify explicitly, use least privilege, assume breach) to AI applications, agents, runtimes, AI and agent identities, and data. Its control areas start with mapping AI risk and registering agents with lifecycle governance, then authentication and access[^saf-ai].

**The Workshop and the Assessment.** The Zero Trust Workshop organizes implementation guidance by pillar, including AI, and produces a prioritized First / Then / Next plan[^workshop-ai]. The Zero Trust Assessment is a PowerShell module that runs read-only checks against a tenant and writes an HTML report; results can be imported into the Workshop[^assessment]. Run a live assessment only against a tenant you own and are authorized to assess.

**Agent identities are two principal types.** Entra Agent ID has the agent identity and an optional agent user account. Conditional Access treats them as separate principal types, so a policy that targets one doesn't cover the other, which is why the AI pillar checks both[^ai-pillar][^ca-agents].

**Least privilege and excessive agency.** Every agent needs a unique identity and a named owner or sponsor, with logs of the agent's identity, action and the user it acts for[^least-priv]. The excessive-agency guidance says to scope what the AI can do, use approval workflows, and keep kill switches[^excessive].

```mermaid
flowchart LR
  T["Tenant you own"] -- "read-only assessment" --> R["Report: result, evidence, remediation"]
  S["Public sample report"] --> F["A finding you trust"]
  R --> F
  F --> W["Workshop task: status and notes"]
  W --> RM["Roadmap: First / Then / Next"]
```

## Steps

1. **Explore the Workshop.** Open the Zero Trust Workshop, review the pillar tabs, open a task card and its **View details** guidance. On the **AI** tab, find the agent memory task under building agents securely, and answer: who can write memory, who can read it, and how is it checked before reuse?
2. **Read the sample Assessment.** Open the sample report, start at **Overview**, then pick the AI pillar. Open a finding such as Conditional Access coverage of agent identities and agent users, and read the evidence table and remediation links, not just the pass or fail badge.
3. **Build the roadmap.** Back in the Workshop, find the task that matches your finding, set a status, add sample notes and a next step, and print **Actions > Report**.

The lab guide has the detailed path, the expected screens and more findings to read.

## FSI angle

Woodgrove Bank already runs a Zero Trust programme for people and devices. Its first AI roadmap item comes from the agent-identity finding: Conditional Access policies for agents exist but are report-only. *First:* move one policy targeting agent blueprints to enforced for the payments domain. *Then:* require a sponsor on every blueprint. *Next:* extend agent risk signals into the security operations runbook. Each item names its regulatory driver, so the plan doubles as evidence for the bank's examiners.

## Check your understanding

1. A Conditional Access policy targets agent identities only. What gap remains?

<details><summary>Answer</summary>

Agent user accounts are a separate principal type, so the policy doesn't cover them. Target both, as the AI pillar check expects.

</details>

2. The Assessment shows a pass. Is that enough to close the roadmap item?

<details><summary>Answer</summary>

Read the evidence first. A pass on a registered control doesn't prove the control is required or enforced; for example, report-only policies exist but don't enforce. Skipped checks from missing licences aren't evidence of compliance either.

</details>

3. Name two controls the excessive-agency guidance recommends for agents.

<details><summary>Answer</summary>

Scope what the AI can do (least privilege), use approval workflows for consequential actions, and keep kill switches. Any two.

</details>

## Related Ignite 2026 sessions

- [LAB684: Zero Trust for AI: Securing Agents in Your Organization](https://ignite.microsoft.com/en-US/sessions/LAB684)
- [THR996: Your Agent Has Access. Now Prove What It Did.](https://ignite.microsoft.com/en-US/sessions/THR996)
- [BRK344: Build, secure and govern agents across platforms with A365 and Entra](https://ignite.microsoft.com/en-US/sessions/BRK344)

[^saf-ai]: Learn: [Secure AI with Zero Trust](https://learn.microsoft.com/security/saf/technologies/ai/overview)
[^workshop-ai]: Learn: [Microsoft Zero Trust Workshop - AI security](https://learn.microsoft.com/security/zero-trust/workshop-zero-trust-ai-security)
[^assessment]: Learn: [Get started with the Zero Trust Assessment](https://learn.microsoft.com/security/zero-trust/assessment/get-started)
[^ai-pillar]: Learn: [Configure agent identity security with the Zero Trust Assessment](https://learn.microsoft.com/security/zero-trust/assessment/ai-pillar)
[^ca-agents]: Learn: [Conditional Access for agents](https://learn.microsoft.com/entra/identity/conditional-access/agent-id)
[^least-priv]: Learn: [Least privilege for AI agents](https://learn.microsoft.com/security/zero-trust/sfi/least-privilege-for-ai-agents)
[^excessive]: Learn: [Excessive agency (agents)](https://learn.microsoft.com/security/zero-trust/catalog-ai-attack-techniques/excessive-agency)
