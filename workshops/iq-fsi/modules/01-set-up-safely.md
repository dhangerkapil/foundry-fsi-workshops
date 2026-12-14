---
title: "1. Set up safely"
sidebar_label: "1. Set up safely"
sidebar_position: 1
---

# 1. Set up safely

:::info[Needs]
**Azure** (Owner on a subscription). The full deployment also takes a Microsoft 365 tenant ID and an analyst user; see [Choose your path](../prerequisites.md#choose-your-path).
:::

## Learning objectives

- Deploy a multi-agent solution next to existing resources without touching them.
- Use a Terraform plan gate and an inventory diff as guardrails that act **before** a change.
- Know which deployment steps are automated and which need a person.

## What you build

An isolated deployment of the advisor team: a resource group with the container registry, Cosmos DB, the app on Azure Container Apps and Application Insights; a Foundry project with the `team-lead`, `team-specialist` and `team-judge` deployments, the hosted agent `advisor-team` and its toolboxes; the Foundry IQ firm library in Azure AI Search; optionally the Fabric workspace and Web IQ connection.[^1]

## Files it uses

- [scripts/Deploy-AdvisorTeam.ps1](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/scripts/Deploy-AdvisorTeam.ps1): the stepped deployment
- [scripts/Test-Preflight.ps1](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/scripts/Test-Preflight.ps1), [scripts/check_plan.py](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/scripts/check_plan.py), [scripts/approved-additions.json](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/scripts/approved-additions.json), [scripts/Compare-SharedInventory.ps1](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/scripts/Compare-SharedInventory.ps1): the guardrails
- [scripts/Use-IsolatedAzure.ps1](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/scripts/Use-IsolatedAzure.ps1): the isolated profile
- [terraform/](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/tree/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/terraform): Azure and Entra resources
- [docs/DEPLOYMENT.md](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/DEPLOYMENT.md) and [docs/ISOLATION.md](https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/ISOLATION.md)

## How it works

**Two levels of isolation.** By default everything is created in a new resource group (complete isolation). With `-ExistingFoundryAccountId`, `-ExistingSearchServiceId` or `-ExistingFabricCapacityId`, the deployment adds only items under its own names inside those shared resources (logical isolation): a project `proj-advteam-<suffix>`, the `team-*` deployments, toolboxes and search items, and a Fabric workspace "Advisor Team".[^2]

**Guardrails before a change.** The Guard step's preflight fails if a planned name already exists and isn't this deployment's. Every Terraform plan is exported and checked by a plan gate: inside a shared scope, a plan may only create items whose names match an approved list; updates and deletes there are refused, and a refused plan applies nothing. After the deployment, an inventory diff compares a fresh read-only snapshot with the baseline and exits with 1 on any change it didn't approve.[^3]

```mermaid
flowchart LR
    C["Config"] --> G["Guard: preflight"]
    G --> P["Platform: terraform plan"]
    P --> CP{"Plan gate"}
    CP -->|"approved additions only"| A["apply"]
    CP -->|"anything else"| X["refused"]
    A --> S["Scripts: connections, toolboxes, index"]
    S --> V["Verify: inventory diff"]
```

**An isolated profile.** Each deployment gets its own Azure CLI sign-in, Terraform state, Python environment and work folder under `%LOCALAPPDATA%\advisor-team\<TEAM_PROFILE>`, so other terminals and projects keep their own sign-ins.[^4]

**What isolation doesn't cover.** Model quota, the load on a shared Search service or Fabric capacity, the tenant (Entra ID, Agent 365 and the Work IQ tenant policy see every agent), and people clicking in a portal.[^5] In a regulated firm, that list is the start of your change-management conversation.

## Steps

1. Create the profile's Python environment (see [Prerequisites and setup](../prerequisites.md#set-up-the-advisor-team)).
2. Write the settings and sign in: `.\scripts\Deploy-AdvisorTeam.ps1 @deploy -Step Config`. It writes `.env.local` and `terraform/terraform.tfvars`, looks up the advisor and analyst, and records the Web IQ boundary terms.[^6]
3. Preview: `.\scripts\Deploy-AdvisorTeam.ps1 @deploy -Step Platform -WhatIf`. Read the plan with your group: what is created, and where.
4. Deploy: `.\scripts\Deploy-AdvisorTeam.ps1 @deploy` (add `-WebIqApiKey` for Web IQ, `-FabricSku ''` to skip Fabric).
5. Run the checks yourself at any time:[^3]

   ```powershell
   .\scripts\Test-Preflight.ps1
   .\scripts\Get-SharedInventory.ps1 -Label baseline     # once, before the first deployment
   .\scripts\Compare-SharedInventory.ps1                  # after any change: exit code 1 on a violation
   ```

6. Open the app: `terraform -chdir=terraform output -raw ui_url`.

In a classroom, the instructor runs steps 2–4 the day before and walks through the plan and the guardrail output live.

## FSI angle

Woodgrove Bank's AI platform team runs one shared Foundry account and one Azure AI Search service for several business lines. Its change board will not approve a sample that can modify shared resources. Deploying with `-Existing...Id`, the plan gate, and an inventory diff that fails the run on any unapproved change gives the board evidence before and after: the plan, the approved-additions list and the diff report.

## Check your understanding

1. What does the plan gate do when a Terraform plan would update an existing index in a shared Search service?
2. Why does each deployment get its own Azure CLI profile?
3. Name two things that logical isolation does not protect.

<details><summary>Answer</summary>

1. It refuses the plan, and nothing is applied: inside a shared scope only approved additions (by name pattern) and listed role assignments are allowed, and updates or deletes are refused unless this deployment created the item.
2. So the deployment's sign-in, Terraform state and work files never mix with your other projects, and your default `az` sign-in is never read or changed.
3. Any two of: model quota, load on shared Search or Fabric, the Fabric capacity's paused or running state, tenant-wide items such as the Work IQ tenant policy, and people changing things in a portal.

</details>

[^1]: docs/DEPLOYMENT.md, "What gets deployed": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/DEPLOYMENT.md#L13-L24
[^2]: docs/ISOLATION.md, "Two levels" and "The names this solution uses": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/ISOLATION.md#L9-L37
[^3]: docs/ISOLATION.md, "The guardrails": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/ISOLATION.md#L39-L91
[^4]: docs/ISOLATION.md, "The isolated profile": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/ISOLATION.md#L93-L111
[^5]: docs/ISOLATION.md, "What logical isolation doesn't cover": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/ISOLATION.md#L123-L137
[^6]: docs/DEPLOYMENT.md, "Step 1: settings and a preview": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/DEPLOYMENT.md#L67-L88
