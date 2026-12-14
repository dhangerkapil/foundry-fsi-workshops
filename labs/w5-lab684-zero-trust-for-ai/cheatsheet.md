---
title: "LAB684 cheatsheet"
sidebar_label: "Cheatsheet"
sidebar_position: 2
---


Repo: https://github.com/microsoft/ignite26-LAB684 @ `b460b31048e951615b7c44362adef09179dda1f5`. Browser only (Edge). No clone, no install, no sign-in. Skip the Cloud Admin section.

## Steps, in order
1. Open `https://zerotrust.microsoft.com/`. Go through the tabs: Identity, Devices, Data, Network, Infrastructure, Security Operations, **AI**, **DevSecOps**.
2. Open a card, read its status and notes, select **View details**.
3. DevSecOps: read one repo, dependency or pipeline card (for example *Implement supply chain security for AI/ML pipelines and model artifacts*).
4. AI memory: AI tab > *Build Agents Securely* > **Define memory protection requirements for agent development** (guidance page AI_181).
5. Open `https://microsoft.github.io/zerotrustassessment/demo/`. Start at **Overview**, then **AI**.
6. Open the finding **Conditional Access policies cover both agent identities and agent users** (High, Failed, test 61009). Read what was checked, the evidence and the remediation.
7. Back in the Workshop: AI > *Secure AI Authentication and Access* > **Design Conditional Access Posture for Agents**. Set a status, add notes labelled "sample planning notes".
8. **Actions > Report** (new tab). Pick the first roadmap item and the evidence for it.

## Optional live Assessment (a tenant you own only)
```powershell
pwsh -NoProfile
Install-PSResource -Name ZeroTrustAssessment -Scope CurrentUser
Connect-ZtAssessment -Tenant contoso.onmicrosoft.com
Invoke-ZtAssessment -DisableTelemetry
```
Report: `.\ZeroTrustReport\ZeroTrustAssessmentReport.html`. Needs PowerShell 7.6+, Windows for full coverage, the Visual C++ Redistributable (x64), Global Reader-type access, and a new output folder.

## Key names
- Workshop Actions: Report, Export, Import, Reset Pillar
- Statuses: Not Reviewed, Not Started, In Planning, Planned, In Progress, Completed, Blocked, First Party Other, Third Party, Will Not Pursue, MS Roadmap, Follow Up, Not Applicable
- AI areas: Discover; Register all agents; Secure AI Authentication and Access; Secure AI Network Access; Secure AI Data Access; Build Agents Securely; AI Threat Protection, Detection, & Response
- Sample report: Contoso, 17 agents; owner/sponsor split 8 / 4 / 3 / 2

## Concepts, one line each
- **Zero Trust for AI**: verify explicitly, least privilege, assume breach, applied to agents, models, data and memory.
- **Workshop**: pillar task chart with statuses and notes, rolled up into a First/Then/Next roadmap.
- **Assessment**: read-only PowerShell checks; skipped is not passed; community-supported.
- **Agent identity vs agent user**: separate Conditional Access principal types; cover both.
- **Report-only CA**: doesn't enforce, so the check fails.
- **AI memory**: provenance before writing; isolation outside the model; retrieval treated as a risk decision; lifecycle visibility; user control.
- **Dynamic Agent Risk** (preview): one low/medium/high risk per agent across Entra, Purview, Defender, Intune and the admin center.

## Teardown
Nothing to delete. Workshop: Actions > Reset Pillar, or clear site data. Live run: delete the output folder.
