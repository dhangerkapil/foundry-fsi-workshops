---
title: "10. Add-ons"
sidebar_label: "10. Add-ons"
sidebar_position: 10
---

# 10. Add-ons

:::info[Needs]
**The morning note: Azure only** (it uses Web IQ and Foundry IQ). **The what-if analyst: Fabric IQ** for its figures. Both are optional and self-paced.
:::

## Learning objectives

- Run the same Agent Framework workflow model on a second runtime: Azure Functions with the Durable Task Scheduler.
- Pause a workflow for a human approval without using compute while it waits.
- Let an agent compute scenarios by writing and running code in a sandbox (CodeAct).

## What you build

- **The morning note:** a weekday durable workflow that researches a watch list in parallel, writes a note, waits for the head of research's approval and publishes it to the firm library, where the firm-policy specialist then cites it.[^1]
- **The what-if analyst:** a tool that takes Fabric IQ figures from the portfolio specialist and computes a before-and-after table in a sandbox, with assumptions labelled.[^2]
- **The investment committee** (experimental, off by default): a group chat of specialists with the speaking order in code. The repo marks it as not repeatable enough for customer demos.[^2]

## Files it uses

- [functions/morning_note/function_app.py](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/functions/morning_note/function_app.py) and [functions/morning_note/requirements.txt](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/functions/morning_note/requirements.txt)
- [terraform/morning_note.tf](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/terraform/morning_note.tf)
- [scripts/Publish-MorningNote.ps1](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/scripts/Publish-MorningNote.ps1) and [scripts/Invoke-MorningNote.ps1](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/scripts/Invoke-MorningNote.ps1)
- [src/advisor_team/whatif.py](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/src/advisor_team/whatif.py) and [src/advisor_team/committee.py](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/src/advisor_team/committee.py)

## How it works

**A workflow on Azure Functions.** `function_app.py` builds an Agent Framework workflow (`WorkflowBuilder`, six executors with a fan-out and a fan-in) and hosts it with `AgentFunctionApp(workflow=...)` on a Flex Consumption Function app. Each executor runs as a durable activity, and the Durable Task Scheduler keeps the run's history, so a restart resumes after the last finished step.[^1]

```mermaid
flowchart LR
    T["Weekday timer<br/>or POST /run"] --> WL["Watch list"]
    WL --> MR["Market research<br/>Web IQ"]
    WL --> PC["Policy check<br/>Foundry IQ"]
    MR --> WR["Writer"]
    PC --> WR
    WR --> AP["Approval<br/>waits, no compute"]
    AP -->|"approved"| PB["Publish to<br/>firm library"]
```

**Approval as a request port.** The approval step calls `ctx.request_info(...)` and a `@response_handler` receives the decision; on Azure Functions the scheduler holds the pending request and the answer comes over HTTP. Only an explicit approval publishes.[^1][^3]

**Its own identity, public data only.** The Function app uses its own user-assigned managed identity, never a user's: Foundry User on the project, Search Index Data Contributor on the firm-library index only, and Durable Task Data Contributor on the scheduler. It handles public news and firm policy only, and its storage allows no public access and no shared keys.[^1]

**CodeAct in a sandbox.** The what-if analyst writes and runs Python in a Monty sandbox with no network or file access and time and memory limits.[^2]

## Steps

**The morning note** (off by default). Set `enable_morning_note = true` in `terraform/terraform.tfvars`, optionally `morning_note_watch_list` and `morning_note_schedule`, then:[^4]

```powershell
.\scripts\Deploy-AdvisorTeam.ps1 @deploy -Step Platform   # the resources and role assignments
.\scripts\Publish-MorningNote.ps1                         # the code; prints the functions the host registered
.\scripts\Invoke-MorningNote.ps1 -Tickers NVDA            # runs a note, shows the draft and asks to publish it
```

Watch the run in the Durable Task Scheduler dashboard (the script prints the endpoint), approve, then ask the advisor team for the house view in this morning's note.

**The what-if analyst** (on by default). Ask what happens to the client's cash need if NVIDIA falls 20% before the closing, and read the assumptions in the "What-if analyst" lane (budget 150 s; 73 s in rehearsal).[^5]

Afterwards, stop scheduled notes: answer a waiting run with `-Reject`, or set `morning_note_schedule = ""` and rerun the Platform step and `Publish-MorningNote.ps1`.[^6]

## FSI angle

Contoso Wealth's research desk publishes a house view each morning. The add-on drafts it from public news and firm policy, waits as long as needed for the head of research, and publishes only the approved text, which advisors' agents then cite as `IC-MN-<date>`. No client data enters the workflow.

:::note[Coming in the Ignite 2026 update]
- The Durable Task extension for Microsoft Agent Framework is now generally available; the update will move the add-on from beta packages to the GA release.[^7]
- The add-on will reach its toolboxes the same way as the main agent (`FoundryToolbox`), as the Learn toolbox guidance shows.[^8]
:::

## Check your understanding

1. Why does the morning note's approval step cost nothing while it waits?
2. Why does the add-on run under a managed identity rather than as a user?

<details><summary>Answer</summary>

1. The Durable Task Scheduler holds the pending request; no Function instance runs until the HTTP answer arrives and the workflow resumes.
2. It's a scheduled back-office job with no user present, and it handles only public news and firm policy, so least-privilege roles on a dedicated identity fit better than delegated user access.

</details>

[^1]: docs/ARCHITECTURE.md, "The morning note (O1)": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/ARCHITECTURE.md#L407-L445
[^2]: docs/ARCHITECTURE.md, "Optional add-ons": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/ARCHITECTURE.md#L396-L405
[^3]: docs/PATTERNS.md, "Human in the loop, durably": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/PATTERNS.md#L146-L162
[^4]: docs/DEPLOYMENT.md, "The morning note (add-on)": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/DEPLOYMENT.md#L239-L255
[^5]: docs/DEMO-RUNBOOK.md, "Timing table": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/DEMO-RUNBOOK.md#L145-L191
[^6]: docs/DEMO-RUNBOOK.md, "After the demo": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/DEMO-RUNBOOK.md#L271-L283
[^7]: Azure Updates, Durable Task extension for Microsoft Agent Framework (GA): https://azure.microsoft.com/updates?id=578829
[^8]: Microsoft Learn, Create and manage a toolbox in Foundry: https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox
