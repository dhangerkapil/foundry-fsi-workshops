---
title: Prerequisites and setup
sidebar_label: Prerequisites and setup
sidebar_position: 3
---

# Prerequisites and setup

This page lists what the source repos need today and the commands they document, copied from the repos. Read [Environment setup](/docs/environment-setup) for the site-wide basics first.

## Choose your path

Each Microsoft IQ has its own prerequisites:

| IQ | What it needs | How the agents reach it | Runs as |
|---|---|---|---|
| **Foundry IQ** | Azure only: an Azure AI Search service (Basic, semantic ranker) and an embedding deployment | A knowledge base, through the `team-foundryiq` toolbox | The Foundry project's managed identity; no user consent[^1] |
| **Web IQ** | Azure only: a paid subscription, a Web IQ resource and an API key | The `team-webiq` toolbox | An API key in the Foundry connection; no user consent[^1][^2] |
| **Fabric IQ** | A Microsoft Fabric capacity (F2 or larger; the repo defaults to F8) | The Fabric data agent, through the `team-fabric` toolbox | The signed-in user, after one-time consent[^1][^3] |
| **Work IQ** | A Microsoft 365 tenant with licensed users and Work IQ API usage-based billing | Work IQ MCP and Work IQ Chat (A2A), through toolboxes | The signed-in user, under the tenant's Work IQ policy[^1][^4] |

**Path A: full tenant (all four IQs).** What the repo documents: a Microsoft 365 demo or developer tenant, an Azure subscription where you are Owner, optionally Fabric and Web IQ. Use this for the instructor's environment.[^3]

**Path B: no Microsoft 365 tenant (Azure only).** For attendees without a demo tenant:

- **Hands-on:** Foundry IQ and Web IQ questions, the boundary guard, the durable state store and the review packs, against the instructor's deployment or your own. The repo's rehearsal runner marks the Foundry IQ and Web IQ segments as needing no consent (`--segments firm web --have webiq`), and the console host runs the agents locally against deployed resources.[^5]
- **Fabric IQ:** hands-on only if you have a Fabric capacity; `-FabricSku ''` skips Fabric, and the portfolio agent then reports Fabric IQ as unavailable.[^3]
- **Work IQ:** an instructor demo or a read-through of the module pages. The agents say which IQ was not checked instead of guessing, and a review pack with no Microsoft 365 history is labelled degraded.[^6]
- **Today's limits:** the deploy script still requires `-TenantId` and an `-AnalystUpn` that resolves to a user in your Microsoft Entra directory, and the repo doesn't document a deployment that leaves out the Work IQ step (unverified).[^7] The [Web IQ at scale](./modules/08-web-iq-at-scale.md) lab is fully Azure-only.

The Ignite 2026 update will make Path B a supported route, with a Fabric-free synthetic portfolio.

## Accounts and roles

**Microsoft 365 tenant (Path A only)**[^3]

- Exchange Online, SharePoint, OneDrive and Teams; a demo or developer tenant is best.
- **The advisor:** you, signed in as a Global Administrator (app registrations, admin consent, the Work IQ service principal).
- **The analyst:** a second licensed user with a mailbox and Teams (`-AnalystUpn`).
- **Work IQ API access:** usage-based billing with Copilot Credits, and both users in a spending policy that includes the Work IQ API. See the [Work IQ overview](https://learn.microsoft.com/microsoft-365/copilot/extensibility/work-iq/) and [Enable your tenant for Work IQ](https://learn.microsoft.com/microsoft-365/copilot/extensibility/work-iq/enable-work-iq).

**Azure**[^3]

- A subscription where you are **Owner**, in a region with Foundry hosted agents (the repo defaults to `eastus2`).
- Azure AI Search capacity for a Basic service with the semantic ranker (`-SearchLocation` picks another region).
- Optional: a Fabric capacity; a Web IQ API key (`-WebIqApiKey` or the `WEBIQ_API_KEY` environment variable). The key goes only to Azure Resource Manager and lives in the Foundry connection.
- Optional add-on: Microsoft Purview pay-as-you-go billing for AI apps and a compliance administrator, for the DLP module.[^8]

## Quota and model deployments

The deployment creates three role-based deployments so judges never share the agents' quota:[^3][^9]

| Deployment | Default model | SKU and capacity | Used by |
|---|---|---|---|
| `team-lead` | `gpt-5.6-luna` | DataZone Standard, 100K tokens a minute | The lead, writer and reviewer agents |
| `team-specialist` | `gpt-5.6-luna` | DataZone Standard, 100K tokens a minute | The four specialist agents (in parallel) |
| `team-judge` | `gpt-5.5` | Global Standard, 150K tokens a minute | Evaluations, Insights and the optimizer |
| (Foundry IQ) | `text-embedding-3-large` | 50K tokens a minute | The firm-library index |

DataZone quota is shared across the zone's regions: if it runs short, put `team-specialist` in another region with `-SpecialistLocation`. The four specialists share one deployment, and back-to-back Work IQ-heavy questions can hit rate limits (HTTP 429); leave a minute between them.[^10]

## Tools

On a Windows machine:[^3]

- PowerShell 7.4+, Azure CLI, Python 3.12+ (3.14 recommended), Node.js 20+ and Git.
- No Docker: images build in Azure Container Registry. Terraform is installed into the deployment's profile if it's missing.
- The scripts use an isolated profile per deployment under `%LOCALAPPDATA%\advisor-team\<TEAM_PROFILE>`: its own Azure CLI sign-in, Terraform state, Python environment and work files. Your normal `az` sign-in is never read or changed.

For the Web IQ lab: Python 3.10 or later and the Azure CLI, on any OS.[^11]

## Set up the advisor team

**1. Create the profile's Python environment** (for the Python scripts and the tests):[^3]

```powershell
. .\scripts\Use-IsolatedAzure.ps1
python -m venv $env:UV_PROJECT_ENVIRONMENT
& "$env:UV_PROJECT_ENVIRONMENT\Scripts\python.exe" -m pip install --pre -e ".[dev,ui]"
```

**2. Write the settings and preview the plan.** The Config step writes two git-ignored files (`.env.local` and `terraform/terraform.tfvars`), signs the isolated profile in by device code and changes nothing in Azure. `-Step Platform -WhatIf` runs a Terraform plan without changing anything.[^12]

```powershell
git clone https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry.git
cd microsoft-iq-durable-harness-foundry
$deploy = @{
    TenantId       = '<tenant guid>'
    SubscriptionId = '<subscription guid>'
    ResourceGroup  = 'rg-advisor-team'
    AnalystUpn     = '<the analyst user principal name>'
}
.\scripts\Deploy-AdvisorTeam.ps1 @deploy -Step Config
.\scripts\Deploy-AdvisorTeam.ps1 @deploy -Step Platform -WhatIf
```

**3. Deploy.** The steps run in order (Config, Guard, Platform, WorkIq, Fabric, FoundryIq, WebIq, Agent, Ui, Quality, Prewarm, Verify), and each is safe to rerun alone with `-Step`. Content, the Microsoft 365 story, is opt-in.[^12]

```powershell
.\scripts\Deploy-AdvisorTeam.ps1 @deploy                                                        # without Web IQ
.\scripts\Deploy-AdvisorTeam.ps1 @deploy -WebIqApiKey (Read-Host 'Web IQ API key' -AsSecureString)   # with Web IQ
```

Useful parameters: `-FabricSku ''` skips Fabric; `-SpecialistLocation` and `-SearchLocation` move quota-bound resources; `-Existing...Id` reuses a shared Foundry account, Search service or Fabric capacity under new names; `-TeamMode solo` releases the single agent under the main name.[^12]

**4. The steps that need a person (Path A).** The script prints them with your story week's dates:[^13]

1. **Work IQ for the tenant.** Microsoft 365 admin center > **Agents** > **Tools** > **Work IQ MCP** > **Policies** > **Tenant Default**: Directory lookups off; Allow write actions and Allow create on; partial update, replace and delete off. The repo never changes the policy itself.
2. **Consent, once per user and agent.** Open the app (`terraform -chdir=terraform output -raw ui_url`) as the advisor, send a prompt, click each **Authorize** link once, then **Retry**. Repeat as the analyst in a separate browser profile. Foundry IQ and Web IQ need no user consent.
3. **Record the review** in your own tenant, after the Content step (about four minutes), from the script template `data/hydration/meeting-script.md`.
4. **The story's Monday.** Publish the draft document, then save the review as the lead agent's "last discussion" (the repo's prompt names the story's fictional client):

   ```powershell
   .\data\hydration\Publish-DemoContent.ps1 -Stage Monday -ReplaceFiles 'IPS v2 DRAFT.docx'
   .\scripts\Invoke-Agent.ps1 -Prompt "Save Friday's Q4 portfolio review with <client> as our last discussion."
   ```

:::warning[Use a demo tenant]
The Content step writes fictional mail, a calendar event and files into the advisor's mailbox, SharePoint and OneDrive. Never run it in a tenant another demo or real users rely on.[^12]
:::

**5. Verify.**[^5]

```powershell
. .\scripts\Use-IsolatedAzure.ps1 -RequireLogin
$py = Join-Path $env:UV_PROJECT_ENVIRONMENT 'Scripts\python.exe'
& $py scripts\rehearse.py --segments firm web --have webiq       # no consent needed: Foundry IQ, Web IQ, the guard
& $py scripts\rehearse.py --have workiq-consent fabric webiq      # every segment, after consent
& $py scripts\review_packs.py --crash-test --approve              # W3 review packs on advisor-team, with the crash test
```

**6. Test (optional).** `& $py -m pytest tests` runs more than 400 tests; the bash-based deployment tests need Linux, and `.\scripts\Test-AgentInAcr.ps1 -Tests tests` runs the whole suite on Linux in Azure Container Registry.[^14]

## Set up the Web IQ lab

From the root of [batch-web-iq-search-optimization](https://github.com/dhangerkapil/batch-web-iq-search-optimization):[^11]

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q
```

The offline steps need nothing else. To run live you also need a Web IQ resource connected in the Web IQ portal, a Foundry project with a Web IQ connection, a Global Batch deployment (or Data Zone Batch for data-zone processing), **Foundry User** on the project for whoever calls the toolbox, and a role with Azure OpenAI file and batch data actions (for example Cognitive Services OpenAI Contributor) for whoever submits batches. Azure credits don't apply to Web IQ.[^11]

## Clean up

**The advisor team.**[^15]

```powershell
.\scripts\Remove-AdvisorTeam.ps1 -WhatIf          # what would be removed
.\scripts\Remove-AdvisorTeam.ps1 -PurgeFoundry    # remove; asks before destroying
```

- It removes the Fabric workspace, the candidate agent, extra app instances, this deployment's app registrations and everything Terraform created. Shared resources you passed with `-Existing...Id` are kept; only this deployment's additions go.
- Between sessions, pause a Fabric capacity you own: `.\scripts\Set-FabricCapacityState.ps1 -State Paused`. Resume it about an hour before you need it.[^16]
- Remove the hourly evaluation with `.\evals\Invoke-FoundryQuality.ps1 schedule -Delete`.[^16]
- The Microsoft 365 story stays in the tenant; delete the story's mail, calendar event and client folders by hand.

**The Web IQ lab.**[^17]

```bash
python option-2-two-stage-web-iq/toolbox.py delete --project-endpoint <project endpoint> --name webiq-search
```

Delete the Global Batch deployment and the Web IQ connection if you created them only for the lab. `run` already deletes its batch files and local evidence when a job finishes.

[^1]: docs/ARCHITECTURE.md, "Identity and security": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/ARCHITECTURE.md#L287-L337
[^2]: Microsoft Learn, Microsoft Web IQ FAQ (paid subscriptions; no SLA; not covered by the DPA or EU Data Boundary): https://learn.microsoft.com/web-iq/resources/faq
[^3]: docs/DEPLOYMENT.md, "What gets deployed" and "Before you start": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/DEPLOYMENT.md#L13-L65
[^4]: Microsoft Learn, Work IQ API overview (delegated authentication; requests run as the signed-in user): https://learn.microsoft.com/microsoft-365/copilot/extensibility/work-iq/api-overview
[^5]: docs/DEPLOYMENT.md, "Verify": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/DEPLOYMENT.md#L194-L208
[^6]: docs/ARCHITECTURE.md, W1 and W3: https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/ARCHITECTURE.md#L118-L215
[^7]: scripts/Deploy-AdvisorTeam.ps1, parameters and steps: https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/scripts/Deploy-AdvisorTeam.ps1#L1-L110
[^8]: docs/DEPLOYMENT.md, "Microsoft Purview (add-on)": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/DEPLOYMENT.md#L257-L273
[^9]: docs/ARCHITECTURE.md, "Models": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/ARCHITECTURE.md#L355-L365
[^10]: docs/DEMO-RUNBOOK.md, "Last verified" (specialist rate limits): https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/DEMO-RUNBOOK.md#L18-L57
[^11]: Search then batch, docs/07-deploy-and-run.md, "What you need" to "Create and test the toolbox": https://github.com/dhangerkapil/batch-web-iq-search-optimization/blob/71bd2027a2921901bdca7019645012212a32b2ca/docs/07-deploy-and-run.md#L5-L80
[^12]: docs/DEPLOYMENT.md, "Step 1" and "Step 2": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/DEPLOYMENT.md#L67-L134
[^13]: docs/DEPLOYMENT.md, "Step 3: the steps that need a person": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/DEPLOYMENT.md#L136-L164
[^14]: docs/DEPLOYMENT.md, "Test": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/DEPLOYMENT.md#L210-L220
[^15]: docs/DEPLOYMENT.md, "Remove everything": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/DEPLOYMENT.md#L296-L316
[^16]: docs/DEMO-RUNBOOK.md, "After the demo": https://github.com/dhangerkapil/microsoft-iq-durable-harness-foundry/blob/03abe5f159ba2efd1bfe01050e77c1ed6b513d81/docs/DEMO-RUNBOOK.md#L271-L283
[^17]: Search then batch, docs/07-deploy-and-run.md, "8. Clean up": https://github.com/dhangerkapil/batch-web-iq-search-optimization/blob/71bd2027a2921901bdca7019645012212a32b2ca/docs/07-deploy-and-run.md#L142-L148
