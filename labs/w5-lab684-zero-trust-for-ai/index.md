---
title: "LAB684: Zero Trust for AI: Securing Agents in Your Organization"
sidebar_label: "Guide"
sidebar_position: 1
---

:::info[At a glance]
**Week 5** in the learning path  
**Time:** 75 min in the hosted lab; 2-2.5 h self-paced including the AI and DevSecOps task guidance; +1-2 h for the optional live Assessment against a test tenant you own  
**Needs:** Browser only (Microsoft Edge) with public resources. Optional: a test tenant you own plus PowerShell 7.6+ on Windows to run a live Zero Trust Assessment  
**Repo:** [microsoft/ignite26-LAB684](https://github.com/microsoft/ignite26-LAB684) at commit `b460b31`

[One-page cheatsheet](./cheatsheet.md)
:::


A planning lab, not a build lab. You use the public **Zero Trust Workshop** to read Microsoft's implementation guidance by pillar, including the new **AI** and **DevSecOps** guidance and the AI memory guidance. Then you read a **sample Zero Trust Assessment report** the way a security architect would: result, evidence, remediation. Finally you turn one finding into the first item of a 12-24 month roadmap[^r1][^r5]. The lab is fully self-paced: it needs no clone, no install and no sign-in[^r2].

## At a glance

| Item | Detail |
|---|---|
| What you build | A set of sample planning notes and a prioritized roadmap. Workshop task statuses and notes are recorded in the browser, then printed with **Actions > Report**[^r10]. Nothing is deployed. |
| Time | 75 minutes as scheduled at Ignite[^se1]. Self-paced, about 2-2.5 h if you read the AI and DevSecOps task guidance properly. |
| Difficulty | Labelled 400 (Expert)[^se1]. The clicking is easy. The 400-level part is judging evidence, for example knowing that a *registered* phishing-resistant method doesn't mean it's *required* at sign-in[^r8], and sequencing cross-pillar dependencies. |
| Cost estimate | None. Both resources are free public websites[^r4]. The optional live Assessment runs locally in PowerShell and has no Azure cost. Its scope depends on the licences in the tenant you assess[^L3]. |
| Needs | Microsoft Edge[^r2]. Optional live Assessment: PowerShell 7.6+, Windows for full coverage, the Visual C++ Redistributable, and a Global Reader-type account in a tenant you're allowed to assess[^L3]. |
| Can run self-paced? | **Yes.** The repo's "On your own" path says to skip the Cloud Admin section and use the public Workshop and the sample report[^r2][^r9]. The only part you can't do is the instructor-directed admin portal tour in the lab tenant[^r9]. |

**What you can do with what you have**

| Part | Reading-only | Browser + public resources | Your Azure sandbox | M365 / Entra admin tenant |
|---|---|---|---|---|
| 1 Explore the Workshop | | ✓ | | |
| 2 Explore the sample Assessment | | ✓ | | |
| 3 Cloud Admin + admin portals | ✓ (skip) | | | Required (lab tenant only) |
| 4 Return to the Workshop, build a roadmap | | ✓ | | |
| Optional live Assessment | | | | A tenant **you own**, never the Microsoft corporate tenant |

## Why this matters

Banks already run Zero Trust programmes for people and devices. Agents add identities that get tokens with no interactive user session, device or MFA signal, so classic Conditional Access has nothing to evaluate unless you extend it[^L4]. For a regulated firm, that is a control gap auditors will find.

- **Accountability.** Every agent needs a unique identity and a named owner or sponsor, and you need to be able to log agent identity, action and "on behalf of" user[^L13]. In the sample report, 2 of 17 agents have neither an owner nor a sponsor[^w4].
- **Model and agent risk.** Excessive agency guidance says: scope what the AI can do, use approval workflows, and keep kill switches[^L15]. That's a model-risk control framework expressed for agents.
- **Data protection and residency.** The Workshop's data guidance covers prompts, grounding data, outputs **and agent memory**, using Purview DSPM, labels, DLP, audit, retention and insider risk[^L2].
- **Evidence for the regulator.** The Workshop's output is a First / Then / Next backlog that weighs regulatory requirements and licensing[^L2]. The Assessment adds configuration evidence, but it doesn't replace the cross-functional review[^L2].
- **Speed without "Mona Lisa" lockdown.** BRK473's financial services session warns against treating every agent as something to block until proven safe[^s12]. A prioritized roadmap is how you avoid that.

## Concepts you need

**Zero Trust for AI (SAF AI pillar).** In the Microsoft Security Adoption Framework, the AI pillar applies the three Zero Trust principles (verify explicitly, use least privilege, assume compromise) to AI applications, agents and runtimes, AI and agent identities, data, and more[^L1]. Its control areas start with *map and assess AI risk* and *register agents and enforce lifecycle governance*, then move on to authentication and access[^L1]. The lab states the principles as verify explicitly, least privilege, and **assume breach**[^r5].

**Zero Trust Workshop.** A free web app with eight pillar tabs: Identity, Devices, Data, Network, Infrastructure, Security Operations, AI and DevSecOps[^r7][^w1]. Each pillar is a dependency chart of task cards grouped by area. Each card shows effort, user impact and a status, and has notes and a **View details** link to the implementation guidance[^r7][^w1]. The statuses offered are Not Reviewed, Not Started, In Planning, Planned, In Progress, Completed, Blocked, First Party Other, Third Party, Will Not Pursue, MS Roadmap, Follow Up and Not Applicable[^w1]. The **Actions** menu offers Report, Export, Import and Reset Pillar[^w1]. Microsoft's delivery guide recommends running the pillars in order: Identity, Devices, Data, Network, Infrastructure, SecOps, AI, DevSecOps (new)[^w3].

**Zero Trust Assessment.** A PowerShell module (`ZeroTrustAssessment`) that connects to Microsoft Graph, Azure, Exchange Online, Security & Compliance, SharePoint Online and AIP. It runs read-only checks and writes an HTML report, `ZeroTrustAssessmentReport.html`[^L3]. It doesn't remediate anything. Skipped checks from missing licences aren't evidence of compliance. It's a community project without official Microsoft product support[^L3][^w4]. Results can be imported into the Workshop[^L3].

**AI pillar checks for agent identity.** Microsoft Entra Agent ID has two identity types: the **agent identity**, and an optional 1:1 **agent's user account** for systems that need a user object. Conditional Access treats them as separate principal types, so a policy targeting one doesn't cover the other[^L4]. That's why the Assessment checks both[^w4].

**Microsoft Entra Agent ID and Conditional Access for agents.** Agent ID extends Entra's adaptive access, risk detection, lifecycle management and network controls to agents, and logs all agent authentication[^L5]. Conditional Access for agents evaluates user and agent context, device, location and risk before Entra issues a token[^L6]. In BRK344, an agent acting for a user "cannot get more access than" that user[^s5].

**Agent 365 Registry.** The tenant inventory of agents, with counts of ownerless, unmanaged and at-risk agents[^L8]. Agent 365 brings Entra, Purview and Defender risk signals into one place[^L7]. At Ignite, Microsoft announced preview governance of MCP servers from Azure AI Gateway and LiteLLM. It also announced finer controls for local and shadow agents and MCP servers, beyond simply blocking them[^n2]. **Dynamic Agent Risk** (preview) produces a single low, medium or high risk per agent from runtime, exposure and blast-radius signals. Entra, Purview, Defender, Intune and the admin center all show it[^n1][^L12].

**AI memory guidance.** Workshop task *Define memory protection requirements for agent development* treats agent memory as "a durable control layer". A threat actor can plant content now that steers the agent later. It sets five principles[^w2]:
- establish intent and provenance before writing;
- enforce boundaries outside the model;
- treat retrieval as a risk decision;
- give security teams full lifecycle visibility;
- keep users in control.

For Foundry builders, the matching product feature is Foundry Agent Service memory (preview). Memory stores are segmented with a `scope` parameter, for example per user or per team[^L17].

**DevSecOps pillar (new).** It covers six areas: DevOps identity and access, source code security, supply chain and dependency security, CI/CD pipeline security, IaC and container security, and DevOps posture and governance. It includes AI-specific tasks such as *Implement supply chain security for AI/ML pipelines and model artifacts* and *Establish AI development tool governance and allowlisting*[^w1].

**Purview and Defender for agents.** Purview DSPM **AI observability** lists cloud and local agents with activity in the last 30 days, how many are high risk, and how many have sensitive interactions[^L9]. Defender enables discovery, posture and threat detection for agents automatically when you onboard to Agent 365[^L11]. BRK338 states the principle: agents "don't create the risk", they amplify existing data risk[^s8].

## Architecture

There's no infrastructure in this repo[^r2]. Two views help instead: who governs what in a Zero Trust for AI estate, and how the Assessment and Workshop work together.

**1. Zero Trust for AI control plane (who governs what)**

```mermaid
flowchart TB
  subgraph GOV["Govern and register"]
    A365["Agent 365 Registry<br/>inventory, owners, approvals, tools/MCP"]
    POLT["Policy templates and<br/>agent management rules"]
  end
  subgraph ID["Verify explicitly: identity"]
    AID["Entra Agent ID<br/>agent identity + agent user account<br/>blueprint, sponsor, owner"]
    CA["Conditional Access for agents<br/>+ ID Protection (risky agents)"]
    IGA["Lifecycle workflows,<br/>access packages"]
  end
  subgraph DATA["Least privilege: data"]
    PV["Purview: DSPM AI observability,<br/>labels, DLP, IRM, audit, retention"]
    MEM["Agent memory requirements<br/>(Workshop AI_181)"]
  end
  subgraph NET["Network and gateways"]
    GSA["Global Secure Access,<br/>AI / API gateway, MCP controls"]
  end
  subgraph BUILD["Build securely"]
    FDY["Foundry guardrails,<br/>Azure Policy (approved models)"]
    DSO["DevSecOps: repos, pipelines,<br/>supply chain, IaC"]
  end
  subgraph SOC["Assume breach: detect and respond"]
    DEF["Defender for AI agents,<br/>Defender for Cloud AI"]
    SEN["Sentinel / SIEM"]
    DAR["Dynamic Agent Risk (preview)"]
  end
  AGENT(("Agent"))
  AGENT --> AID --> CA
  AGENT --> A365
  A365 --> POLT
  AID --> IGA
  AGENT --> PV
  AGENT --> MEM
  AGENT --> GSA
  FDY --> AGENT
  DSO --> FDY
  AGENT --> DEF --> SEN
  DEF --> DAR
  PV --> DAR
  CA --> DAR
  DAR -.-> A365
```

Walk-through: the Workshop's AI pillar areas map onto these boxes almost one to one[^w1][^L2]:
- *Discover AI Agents, Apps, and Workloads* and *Register all agents* map to Agent 365 and Defender discovery.
- *Secure AI Authentication and Access* maps to Entra Agent ID, Conditional Access and identity governance.
- *Secure AI Network Access* maps to Global Secure Access and gateways.
- *Secure AI Data Access* maps to Purview.
- *Build Agents Securely* covers guardrails, Azure Policy, memory, MCP approval and red teaming.
- *AI Threat Protection, Detection, & Response* maps to Defender and Sentinel.

Dynamic Agent Risk is the shared signal that Microsoft says is visible across the admin center, Defender, Entra, Intune and Purview[^n1].

**2. Assessment → Workshop → roadmap loop**

```mermaid
flowchart LR
  T["Tenant you own<br/>(Graph, Azure, EXO, SPO, AIP)"] -->|"Connect-ZtAssessment<br/>Invoke-ZtAssessment (read-only)"| R["ZeroTrustAssessmentReport.html<br/>result + evidence + remediation"]
  S["Public sample report<br/>(this lab)"] --> F
  R --> F["Finding you trust<br/>(evidence read, not just Pass/Fail)"]
  F --> W["Workshop task card<br/>status + notes"]
  W --> REP["Actions > Report"]
  REP --> RM["12-24 month roadmap<br/>First / Then / Next"]
```

In the lab you start at the sample-report box[^r8]. The live path, which the lab doesn't run, is documented on Learn[^L3].

## Before you start

- **Browser:** Microsoft Edge[^r2]. No clone, no install, no sign-in for the self-paced path[^r2][^r6].
- **Privacy:** never paste credentials, Temporary Access Passes, QR codes or real organizational data into notes. Use sample planning notes[^r6][^r7].
- **Saving work:** the Workshop keeps your statuses in the browser session. To keep a copy, use **Actions > Export** and restore it with **Import**[^w1]. How long statuses persist without exporting was **unverified**.
- **Optional live Assessment (beyond the self-paced lab):**
  - PowerShell 7.6+ (Windows PowerShell 5.1 isn't supported).
  - Windows for SharePoint and AIP coverage.
  - The Visual C++ Redistributable (x64).
  - A clean `pwsh -NoProfile` process, ideally on a dedicated VM.
  - Global Reader-type runtime access and Azure Reader.
  - A new, protected output folder[^L3].

  Telemetry is on by default; use `-DisableTelemetry` to turn it off[^L3]. **Run it only against a tenant you own and are authorized to assess.** Never point it at the Microsoft corporate tenant.

## Lab steps

The repo's self-paced path is: Explore the Workshop → Explore the Assessment → (skip Cloud Admin) → Return to the Workshop[^r2].

### Part 1: Explore the Zero Trust Workshop (browser: yes)

1. Open Microsoft Edge and go to `https://zerotrust.microsoft.com/`[^r7].
   - **You'll see:** the **Identity** tab selected, a **Filter Areas** menu, an **Actions** menu, a link to the workshop delivery guide, and a dependency chart of task cards grouped by area (for Identity: Application Access, AuthN and AuthZ controls; Users and Groups; Identity Governance; Operations)[^w1].
2. Explore the pillar tabs: **Identity, Devices, Data, Network, Infrastructure, Security Operations, AI, DevSecOps**[^r7].
3. Open a task card to see its recommended work, status and notes, then select **View details** for the implementation guidance[^r7].
   - **You'll see:** a side panel with the status list and a 1,000-character notes box. **View details** opens the matching page on the Zero Trust guidance site in a new tab[^w1].
4. **DevSecOps:** review one recommendation about repositories, dependencies or pipelines[^r7].
   - **You'll see:** six areas, from *DevOps Identity and Access* to *DevOps Posture and Governance*. Good cards for an AI audience are *Implement supply chain security for AI/ML pipelines and model artifacts*, *Configure Workload Identity Federation for keyless CI/CD* and *Implement governance policies for AI-assisted code generation*[^w1].
5. **AI memory:** find the memory guidance and answer three questions: who can write memory, who can access it, and how it's checked before reuse[^r7].
   - **Where it is:** the **AI** tab > *Build Agents Securely* area > **Define memory protection requirements for agent development**. *Define memory governance and observability requirements* is in the same area, and *Configure Microsoft 365 Copilot memory controls* is under *Secure AI Data Access*[^w1].
   - **The answers from the guidance:** writes are gated on legitimate intent and provenance. Access is isolated per user, agent and tenant by deterministic controls *outside the model*. Retrieval is re-checked for relevance, freshness and tampering before it influences behaviour[^w2].
6. Record which recommendations you reviewed and the questions you'd need answered before applying them. Use sample information only[^r7].

:::note[Under the hood]
The AI pillar has seven areas: *Discover AI Agents, Apps, and Workloads*; *Register all agents*; *Secure AI Authentication and Access*; *Secure AI Network Access*; *Secure AI Data Access*; *Build Agents Securely*; *AI Threat Protection, Detection, & Response*[^w1]. Cards marked "Cross-pillar task" depend on work in another pillar, such as Identity or Data. That's why the delivery guide runs Identity first[^w3]. Learn describes the same AI implementation areas and the First / Then / Next prioritization[^L2]. Several AI cards line up with LAB662: *Configure agent management rules for automated governance*, *Triage discovered agents, block unapproved, and assign ownership*, *Assign Azure Policy to govern AI model deployments*[^w1].
:::

**Checkpoint:** you can name the seven AI areas, find the memory task, and explain why memory is called a "durable control layer"[^w2].

### Part 2: Explore the Zero Trust Assessment sample report (browser: yes)

1. Open `https://microsoft.github.io/zerotrustassessment/demo/`[^r8].
2. Start with **Overview**, then pick a pillar[^r8].
   - **You'll see (12 Dec 2026, v2.5.0):** tenant "Contoso" with about 1.0K users, 300 devices, 64 groups, 48 apps and **17 agents**; per-pillar test counts (for example AI 33/48 tests); and an **Agent identity accountability** widget: Owner + Sponsor 8, Owner without Sponsor 4, Sponsor without Owner 3, neither 2[^w4]. Some product names in the demo have been replaced with synthetic placeholder words (for example "Nivora Teluvi 05123 Sentinel"). Read past them[^w4].
3. Open a finding and review what was checked, the result, the evidence and the remediation links[^r8]. Suggested finding: **AI > "Conditional Access policies cover both agent identities and agent users"** (Risk High, Failed).
   - **You'll see:** user impact Low, effort Low, test ID 61009, and required licences shown as Entra Premium plus Agent 365. There's an evidence table of Conditional Access policies: four target *Some Agent Identities or Blueprints* in **Report-only** state (Fail) and one is **Enabled** (Pass). Then the explanation: agent identity and agent user are separate principal types, so without an enforced policy for both, agent tokens are allowed by default. Remediation links cover Conditional Access for Agent ID (preview), Identity Protection for agents, app filters and custom security attributes[^w4]. Learn's AI-pillar Assessment page carries the same explanation[^L4].
4. Record one finding, its evidence and a next step[^r8].

:::note[Under the hood]
Read the evidence, not just the badge. The repo's own example: a check showing users have *registered* phishing-resistant methods doesn't show those methods are *required* at sign-in[^r8]. The sample finding above is the agent version: Report-only policies *exist* but don't enforce. The sample is a prepared report, not a scan of any lab tenant[^r8]. A live report would come from `Invoke-ZtAssessment` and land at `.\ZeroTrustReport\ZeroTrustAssessmentReport.html`[^L3].
:::

Other AI findings in the sample worth reading at 400 level[^w4]:
- *AI administrative roles have assigned principals* (Failed).
- *Agent identities and blueprint principals have assigned technical owners and no disabled agents remain in the directory* (Failed).
- *AI Gateway protects enterprise generative AI applications from prompt injection attacks* (Failed).
- *Risk-based Conditional Access blocks risky agent identities* (Passed).
- *Agents deployed to ... 365 Copilot are discoverable in the Agent Registry* (Passed).

**Checkpoint:** you can explain why a Pass or Fail without its evidence isn't a decision.

### Part 3: Cloud Admin account and admin portals (skip; reading-only)

In the hosted lab, the instructor told attendees which admin portal to open and when to sign in with the **Cloud Admin** account or a Temporary Access Pass. If prompted for MFA, the lab VM had a "Contoso Authenticator App" to scan the QR code[^r9]. Self-paced learners go straight to Part 4[^r9]. To learn what you'd have seen in a real tenant, read Learn's Conditional Access for agents page[^L6] and the Agent 365 Registry page[^L8]. LAB662 walks through the Registry step by step.

**Checkpoint:** you understand that Part 3 was only a guided tour and that you didn't miss a graded step.

### Part 4: Return to the Workshop and build the roadmap (browser: yes)

1. Go back to `https://zerotrust.microsoft.com/`[^r10].
2. Find the Workshop recommendation that matches your sample finding. Don't assume the sample describes any real tenant[^r10]. For the Conditional Access finding, go to **AI > Secure AI Authentication and Access > Design Conditional Access Posture for Agents** and **Deploy Attribute-Based Conditional Access Policies for Agents**[^w1].
3. Set the task status (for example **In Planning**). Record your current position, your decision (investigate or improve) and the next step, labelled as *sample planning notes*[^r10][^w1].
4. Add the DevSecOps and AI memory cards you reviewed to your notes[^r10].
5. Select **Actions > Report** to see recommendations alongside your saved statuses and notes[^r10]. It opens in a new tab, so allow pop-ups if nothing appears[^w1].
6. Turn the report into a 12-24 month roadmap across identity, devices, data, network, AI and SecOps. Name the **first** recommendation and the evidence behind it[^r10]. Learn's framing for prioritization: put each project into First, Then or Next, weighing risk, dependencies, effort, user impact, licensing, regulatory requirements and readiness[^L2].

:::note[Under the hood]
A defensible first pick for an FSI tenant with agents usually comes from *Register all agents* or *Secure AI Authentication and Access*. Inventory and identity are prerequisites for almost every later control. Learn's unmanaged-agent-sprawl guidance starts with inventory and then unique Entra identities per agent[^L14]. That's a judgement for your notes, not a repo instruction.
:::

**Checkpoint (the repo's completion list):**
- You reviewed the DevSecOps and AI memory guidance.
- You read a sample finding with its evidence and remediation.
- You connected it to a Workshop recommendation with a next step.
- You reviewed **Actions > Report** and picked a first priority[^r11].

## Go further

1. **Run a real Assessment on a test tenant you own (beyond the repo).** In a fresh `pwsh -NoProfile`:

   ```powershell
   Install-PSResource -Name ZeroTrustAssessment -Scope CurrentUser
   Connect-ZtAssessment -Tenant contoso.onmicrosoft.com
   Invoke-ZtAssessment -DisableTelemetry
   ```

   These come from Learn; replace the tenant domain with yours[^L3]. Compare the skipped checks with your licences, then import the results into the Workshop[^L3].
2. **Map three AI findings to cards.** For *AI Gateway protects ... from prompt injection* and the two owner/sponsor findings, find the matching AI-pillar cards and write the dependency chain[^w4][^w1].
3. **Design a memory standard for a Foundry agent (beyond the repo).** Take AI_181's five principles and write how you'd implement each with Foundry memory (preview): which `scope` to use per user, where provenance metadata lives, and how retrieved memories get re-checked[^w2][^L17].
4. **Trace one control end to end into LAB662.** Pick *Assign Azure Policy to govern AI model deployments*[^w1] and implement it with the approved-models policy from LAB662[^L19]. Then confirm it in Foundry **Manage > Compliance**[^L20]. Since Ignite, Foundry Canvas and the VS Code toolkit also show the relevant policies to developers while they build (GA)[^n4].
5. **Compare risk views.** Read how Defender computes agent risk (runtime, exposure, blast radius)[^L12] and how Purview shows high-risk agents in AI observability[^L9]. Note where Dynamic Agent Risk would replace manual triage[^n1].
6. **Break the evidence on purpose (thought exercise).** Write the evidence you'd expect if all five Conditional Access policies in the sample were switched from Report-only to Enabled, and which Workshop status you'd then set[^w4].

## Troubleshooting

| Symptom | Likely cause | Fix | Source |
|---|---|---|---|
| **Report** shows nothing | Opens in a new tab and pop-ups are blocked | Allow pop-ups for the site | [^w1] |
| Statuses gone after closing the browser | Browser-held state | Use **Actions > Export** / **Import** | [^w1] |
| Odd product names in the sample report | Demo uses synthetic placeholder names | Read past them | [^w4] |
| "View details" opens a new tab | By design; it links to the guidance site | Expected | [^w1] |
| Prompted to sign in or set up MFA | Hosted-lab Cloud Admin flow | Self-paced: skip that section | [^r9] |
| Live Assessment: assembly or Graph load errors | Conflicting modules already loaded | Retry in a fresh `pwsh -NoProfile` process | [^L3] |
| Live Assessment: many skipped checks | Missing services, licences or permissions | Skipped isn't Passed; fix access and rerun | [^L3] |
| Live Assessment fails on PowerShell 5.1 | Unsupported host | Use PowerShell 7.6+ | [^L3] |
| Output folder wiped | Fresh run prompts to clear a non-empty folder | Always use a new folder | [^L3] |

## Clean up

Nothing is deployed. To reset the Workshop, use **Actions > Reset Pillar** for each pillar you changed[^w1], or clear site data in Edge (general). If you ran a live Assessment, delete the report output folder. Learn says reports can contain tenant configuration and personal information[^L3].

## Self-check

1. What does each tool do in this lab?
<details><summary>Answer</summary>The Assessment checks tenant configuration and produces findings with evidence and remediation. The Workshop organizes implementation guidance by pillar and records statuses, decisions and next steps[^r5].</details>

2. Why isn't a registered phishing-resistant method enough?
<details><summary>Answer</summary>Registration doesn't prove the method is required at sign-in. You need the enforcement evidence[^r8].</details>

3. Why does the Assessment check both agent identities and agent user accounts?
<details><summary>Answer</summary>Conditional Access treats them as separate principal types; a policy targeting one doesn't cover the other[^L4].</details>

4. In the sample's failed Conditional Access finding, what made four policies fail?
<details><summary>Answer</summary>They were in Report-only state; only the Enabled policy passed[^w4].</details>

5. Name AI_181's five memory principles.
<details><summary>Answer</summary>Intent and provenance before persistence; boundaries outside the model; retrieval as a risk decision; full lifecycle visibility; users in control[^w2].</details>

6. How should Workshop projects be prioritized?
<details><summary>Answer</summary>First, Then or Next, weighing risk, dependencies, effort, user impact, licensing, regulatory requirements and readiness[^L2].</details>

7. Does the Assessment change your tenant?
<details><summary>Answer</summary>No. It doesn't apply remediation. It's a community project without official product support[^L3].</details>

8. Which pillar order does the delivery guide recommend, and where are AI and DevSecOps?
<details><summary>Answer</summary>Identity, Devices, Data, Network, Infrastructure, SecOps, then AI, then DevSecOps (new)[^w3].</details>

9. What does Dynamic Agent Risk combine, and what's its status?
<details><summary>Answer</summary>Identity, access, data, endpoint, cloud and network signals plus posture and blast radius, into a low, medium or high risk. It's in preview[^n1].</details>

10. In Purview, where do you see agents with sensitive interactions?
<details><summary>Answer</summary>DSPM > AI observability: cloud and local agents with activity in the last 30 days[^L9].</details>

## Explaining it to a customer

- "Zero Trust doesn't change for agents. Its three principles now apply to a new kind of identity that gets tokens without a user, device or MFA signal[^L4][^L1]."
- "Start with inventory and identity. Register every agent and give it a unique Entra identity with a sponsor. Everything else depends on that[^L14][^L1]."
- "Agent memory is a new attack surface. Set write, isolation and retrieval rules before agents ship, not after[^w2]."
- "The Assessment gives you evidence, the Workshop gives you a sequenced backlog, and together they give you a roadmap you can defend to audit[^r5][^L2]."
- "Microsoft runs the same model at scale. Its Responsible AI team says agents must be identifiable as agents across systems[^s1]."

**Likely objections from a bank**

- *"Can we run the Assessment against production?"* It reads configuration and doesn't remediate. But its outputs can contain tenant configuration and personal information, so restrict the output folder, decide on telemetry (`-DisableTelemetry`), and use a dedicated host[^L3].
- *"Our CA policies already cover service principals."* Agent identities and agent users are separate principal types. The sample shows Report-only agent policies failing[^L4][^w4].
- *"Does this replace our risk assessment?"* No. Learn says Assessment results "do not replace" the cross-functional inventory, risk, architecture and operational review done in the Workshop[^L2].
- *"Who's accountable when an agent misbehaves?"* The Entra sponsor or owner, plus Agent 365 ownership. Learn's least-privilege guidance calls for a named owner, sponsor and approver per agent[^L13]. BRK344 showed fallback recipients for orphaned agents[^s4].
- *"How do we contain a compromised agent fast?"* Risk-based Conditional Access blocks risky agents, Defender adds real-time protection for Foundry and Copilot Studio agents, and Agent 365 can block an agent while you investigate[^L6][^L18][^L7].

## Sessions to pair with this lab

- [BRK248](https://ignite.microsoft.com/en-US/sessions/BRK248): Trust at scale, governance lessons from Microsoft. [02:10] from thousands of AI releases to hundreds of thousands of agents; [31:39] agents must be identifiable; [36:21] existing security primitives extended to agents.
- [BRK214](https://ignite.microsoft.com/en-US/sessions/BRK214): Agent 365 at enterprise scale. ⚠️ The published transcript is from a different (Windows 365) session, so use the slide text: slide 35 (know, shape, watch), slide 41 (action center targeted for Dec 2026; Dynamic Agent Risk with Zenity, Cyera, Darktrace and Check Point signals).
- [BRK344](https://ignite.microsoft.com/en-US/sessions/BRK344): A365 and Entra across platforms. [01:07] agents must not outlive their purpose; [19:41] an agent can't exceed its user's access; [39:49] NVIDIA: the agent should never hold a usable token; [42:03] revoke in one place.
- [BRK250](https://ignite.microsoft.com/en-US/sessions/BRK250): Govern AI everywhere. [02:29] without proof of what agents did, you lose trust; [04:41] bank policy needs (PII, investment guarantees, human approval); [23:55] HPE: fail closed if policy can't be checked.
- [BRK253](https://ignite.microsoft.com/en-US/sessions/BRK253): Operate AI at enterprise scale with Foundry. [18:31] each agent gets its own Entra identity; [35:45] compliance dashboard with a jailbreak policy; [37:56] Defender and Purview insights inside Foundry.
- [BRK338](https://ignite.microsoft.com/en-US/sessions/BRK338): Purview as you scale agents (same speaker as this lab, Safeena Begum Lepakshi[^se1]). [08:52] agents amplify existing data risk; [22:12] insider risk policies for agents; [27:57] DLP for local agents; [33:53] Compliance Manager and the EU AI Act.
- [BRK473](https://ignite.microsoft.com/en-US/sessions/BRK473): Trusted agents in financial services. [02:33] not everything is a Mona Lisa; [14:29] environments are risk-assessed; [16:51] AI intake policy.

## References

[^r1]: Repo: [README.md#L9-L13](https://github.com/microsoft/ignite26-LAB684/blob/b460b31048e951615b7c44362adef09179dda1f5/README.md#L9-L13)
[^r2]: Repo: [README.md#L25-L31](https://github.com/microsoft/ignite26-LAB684/blob/b460b31048e951615b7c44362adef09179dda1f5/README.md#L25-L31)
[^r4]: Repo: [README.md#L47-L51](https://github.com/microsoft/ignite26-LAB684/blob/b460b31048e951615b7c44362adef09179dda1f5/README.md#L47-L51)
[^r5]: Repo: [instructions/README.md#L3-L14](https://github.com/microsoft/ignite26-LAB684/blob/b460b31048e951615b7c44362adef09179dda1f5/instructions/README.md#L3-L14)
[^r6]: Repo: [instructions/README.md#L16-L22](https://github.com/microsoft/ignite26-LAB684/blob/b460b31048e951615b7c44362adef09179dda1f5/instructions/README.md#L16-L22)
[^r7]: Repo: [instructions/README.md#L24-L33](https://github.com/microsoft/ignite26-LAB684/blob/b460b31048e951615b7c44362adef09179dda1f5/instructions/README.md#L24-L33)
[^r8]: Repo: [instructions/README.md#L35-L46](https://github.com/microsoft/ignite26-LAB684/blob/b460b31048e951615b7c44362adef09179dda1f5/instructions/README.md#L35-L46)
[^r9]: Repo: [instructions/README.md#L48-L62](https://github.com/microsoft/ignite26-LAB684/blob/b460b31048e951615b7c44362adef09179dda1f5/instructions/README.md#L48-L62)
[^r10]: Repo: [instructions/README.md#L64-L71](https://github.com/microsoft/ignite26-LAB684/blob/b460b31048e951615b7c44362adef09179dda1f5/instructions/README.md#L64-L71)
[^r11]: Repo: [instructions/README.md#L73-L78](https://github.com/microsoft/ignite26-LAB684/blob/b460b31048e951615b7c44362adef09179dda1f5/instructions/README.md#L73-L78)
[^L1]: Learn: [Secure AI with Zero Trust](https://learn.microsoft.com/security/saf/technologies/ai/overview)
[^L2]: Learn: [Microsoft Zero Trust Workshop - AI security](https://learn.microsoft.com/security/zero-trust/workshop-zero-trust-ai-security)
[^L3]: Learn: [Get started with the Zero Trust Assessment](https://learn.microsoft.com/security/zero-trust/assessment/get-started)
[^L4]: Learn: [Configure agent identity security with the Zero Trust Assessment](https://learn.microsoft.com/security/zero-trust/assessment/ai-pillar)
[^L5]: Learn: [What is Microsoft Entra Agent ID?](https://learn.microsoft.com/entra/agent-id/what-is-microsoft-entra-agent-id)
[^L6]: Learn: [Conditional Access for agents](https://learn.microsoft.com/entra/identity/conditional-access/agent-id)
[^L7]: Learn: [Overview of Microsoft Agent 365](https://learn.microsoft.com/microsoft-agent-365/overview)
[^L8]: Learn: [Manage agent registry in Microsoft 365 admin center](https://learn.microsoft.com/microsoft-agent-365/admin/agent-registry-overview)
[^L9]: Learn: [Learn about Data Security Posture Management](https://learn.microsoft.com/purview/data-security-posture-management-learn-about)
[^L11]: Learn: [Enable security for AI agents using Microsoft Defender](https://learn.microsoft.com/defender-xdr/security-for-ai/get-started-defender-security-for-ai)
[^L12]: Learn: [Understand AI agent risk in Microsoft Defender](https://learn.microsoft.com/defender-xdr/security-for-ai/ai-agent-risk-assessment)
[^L13]: Learn: [Least privilege for AI agents (agentic identities + RBAC)](https://learn.microsoft.com/security/zero-trust/sfi/least-privilege-for-ai-agents)
[^L14]: Learn: [12. Unmanaged Agent Sprawl & Collusion (Agents)](https://learn.microsoft.com/security/zero-trust/catalog-ai-attack-techniques/unmanaged-agent-sprawl)
[^L15]: Learn: [9. Excessive Agency (Agents)](https://learn.microsoft.com/security/zero-trust/catalog-ai-attack-techniques/excessive-agency)
[^L17]: Learn: [Create and use memory in Foundry Agent Service (preview)](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
[^L18]: Learn: [Protect AI agents in real time using Microsoft Defender](https://learn.microsoft.com/defender-xdr/security-for-ai/ai-agent-real-time-protection)
[^L19]: Learn: [Built-in policies for model deployment in Microsoft Foundry portal](https://learn.microsoft.com/azure/foundry/how-to/model-deployment-policy)
[^L20]: Learn: [Monitor AI governance and compliance in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/control-plane/how-to-manage-compliance-security)
[^w1]: Web: [Microsoft Zero Trust Workshop](https://zerotrust.microsoft.com/) (public app; pillar tabs, AI and DevSecOps task cards, task panel statuses, Actions menu observed 12 Dec 2026)
[^w2]: Web: [Define memory protection requirements for agent development (Workshop guidance AI_181)](https://microsoft.github.io/zerotrustassessment/docs/workshop-guidance/AI/AI_181)
[^w3]: Web: [Zero Trust Workshop delivery guide](https://microsoft.github.io/zerotrustassessment/docs/workshop-guidance/delivery-guide)
[^w4]: Web: [Microsoft Zero Trust Assessment demo report](https://microsoft.github.io/zerotrustassessment/demo/) (v2.5.0; Overview and AI tab, finding test ID 61009, observed 12 Dec 2026)
[^se1]: Session: [LAB684](https://ignite.microsoft.com/en-US/sessions/LAB684) note metadata: level "(400) Expert", duration 75 min, speakers include Safeena Begum Lepakshi (no transcript)
[^s1]: Session: [BRK248](https://ignite.microsoft.com/en-US/sessions/BRK248) at [31:39], "it's really important that agentic AI systems in a broader ecosystem of systems can be identified as agents."
[^s4]: Session: [BRK344](https://ignite.microsoft.com/en-US/sessions/BRK344) at [12:10], "you can now provide a fallback recipient who is typically an AI admin"
[^s5]: Session: [BRK344](https://ignite.microsoft.com/en-US/sessions/BRK344) at [19:41], "the Brianna helper cannot get more access than what Brianna can get."
[^s8]: Session: [BRK338](https://ignite.microsoft.com/en-US/sessions/BRK338) at [08:52], "Because the agents don't create the risk. They just accelerate, they amplify those data risks"
[^s12]: Session: [BRK473](https://ignite.microsoft.com/en-US/sessions/BRK473) at [02:33], "think that everything is a Mona Lisa and has to be monitored closely and blocked until used"
[^n1]: News: [Dynamic Agent Risk within Agent 365 in preview](https://news.microsoft.com/events/ignite/2026/book-of-news/#security-dynamic-agent-risk-within-agent-365-in-preview)
[^n2]: News: [Microsoft Agent 365 expands governance for agents and their tools](https://news.microsoft.com/events/ignite/2026/book-of-news/#security-microsoft-agent-365-expands-governance-for-agents-and-their-tools)
[^n4]: News: [Generally Available: Governance policy guidance in Foundry Canvas and VS Code](https://azure.microsoft.com/updates?id=581463)
