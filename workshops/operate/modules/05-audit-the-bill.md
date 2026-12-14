---
title: "5. Lab C: Audit the bill every day"
sidebar_label: "5. Lab C: Audit the bill"
sidebar_position: 5
---

# 5. Lab C: Audit the bill every day

**Track:** FinOps for AI · **Format:** instructor demo, then attendees deploy their own copy · **Time:** 45 minutes (plus deployment the day before)

## Learning objectives

- Deploy the Foundry billing audit with one Deploy to Azure form, onto new or existing resources, with least-privilege roles for its copy identity.
- Read the audit in the workbook and in Azure Monitor dashboards with Grafana: data checks, audit summary, daily view, request lookup and "not comparable" rows.
- Explain the two audit methods: token quantities for models billed in tokens, and an effective-discount check for Claude billed in CCU.

## What you build

A daily, read-only audit of every selected Foundry resource. The deployment creates six custom tables in a Log Analytics workspace, a data collection rule, an Azure Automation account with a runbook that copies billed usage, token metrics, deployments and Anthropic's list rates every day, the **Foundry billing audit** workbook, and two dashboards with Grafana[^impl-what].

**Files used**

- [`billing-audit/azuredeploy.bicep`](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/billing-audit/azuredeploy.bicep) (built to [`azuredeploy.json`](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/billing-audit/azuredeploy.json)) and its portal form [`createUiDefinition.json`](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/billing-audit/createUiDefinition.json)
- [`billing-audit/Copy-FoundryBilledUsage.ps1`](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/billing-audit/Copy-FoundryBilledUsage.ps1): the daily copy runbook
- [`billing-audit/foundry-billing-audit.workbook`](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/billing-audit/foundry-billing-audit.workbook) and [`billing-audit/grafana/`](https://github.com/dhangerkapil/foundry-usage-metering/tree/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/billing-audit/grafana)
- Guides: [design](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/billing-audit.md), [implementation](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/billing-audit-implementation-guide.md), [user guide](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/billing-audit-user-guide.md), [demo runbook](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/billing-audit-demo-runbook.md), [Claude (CCU) audit](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/claude-ccu-audit.md)

## How it works

**Two billing models, two methods.** For Azure OpenAI and other models billed in tokens, the audit asks whether the tokens Foundry logged add up to the tokens Cost Management billed, per UTC day, deployment and token type, and prices any difference at the billed rate. For Claude, billed in CCU, it asks whether the bill carries the contracted discount[^design].

**Three records in a chain.** Your gateway's record of each request joins Foundry's usage log on `apim-request-id`; Foundry's requests, added up per day, deployment and token type, are compared with the billed rows. A request in the logs with no gateway record suggests a call that bypassed the gateway; a gateway record missing from the logs is an undelivered log row; a day where logs and bill differ is a billing difference[^design-how]. Cost Management has no per-request data, so the finest billed detail is one UTC day, one deployment (from the `deployment` tag) and one meter[^design]. In two live tests, Foundry's logs priced at the billed rate came within 0.03 percent of Cost Management[^design].

```mermaid
flowchart LR
  GW["Gateway records<br/>FoundryGatewayRequests_CL"] -- "apim-request-id" --> LOGS["Foundry usage logs<br/>AzureDiagnostics"]
  LOGS -- "sum per day, deployment, token type" --> CMP{"Compare"}
  COPY["Daily copy runbook<br/>Automation managed identity"] --> BILL["Billed usage<br/>FoundryBilledUsage_CL"]
  BILL --> CMP
  CMP --> WB["Workbook and Grafana dashboards"]
```

**Claude: is the discount on the bill?** Claude bills in CCU at $0.01 each, and a negotiated discount appears only as fewer CCU. The audit rebuilds the CCU the same tokens would cost at Anthropic's list rates, from Azure Monitor's token metrics (including cache reads and writes), and computes the effective discount as 1 − billed CCU ÷ expected CCU, summed over the days compared. Rows read *Discount as contracted*, *Discount differs*, or *Billed above/below list (investigate)*, with a default tolerance of 2 points. This part needs no Foundry diagnostic setting[^ccu-method]. Learn documents CCU billing and where Claude cost appears in Cost Management[^claude-billing][^analyze-claude].

**Least privilege for the copy.** The copy runs as the Automation account's system-assigned managed identity with only Monitoring Metrics Publisher on the data collection rule, Cost Management Reader on each subscription, and Monitoring Reader on each selected Foundry resource[^impl-identity]. A new Automation account is the default, because every runbook in a shared account could use the same identity[^impl-choose].

## Steps

**The day before** (see [Prerequisites and setup](../prerequisites.md)):

1. Check the prerequisites and your roles, then select **Deploy to Azure** in the repository's README or deploy from the command line[^impl-cli]. Choose the audit workspace, the Automation account, the Foundry resources to audit, and the workspaces that receive Foundry's logs. The deployment takes about two minutes[^impl-what].
2. After the first copy (about an hour later), open the Automation account's **Jobs** and confirm the job completed and sent rows to each table; give new tables up to 30 minutes to show rows[^impl-check].
3. Optionally, play a gateway for a few hours before the demo so request lookups show *Tokens match*[^runbook-before]:

   ```powershell
   ./billing-audit/Invoke-BillingAuditDemo.ps1 -SubscriptionId <audit-subscription-id> -ResourceGroup <audit-resource-group> `
       -FoundryResourceName <foundry-resource-name> -SkipCopy -NoPause
   ```

**In the session** (the demo runbook's 15 steps in 45 minutes[^runbook]):

4. **Part A, models billed in tokens (24 minutes).** In **Monitor > Workbooks > Foundry billing audit**, start on **Data checks**, then **Audit summary** for a 30-day window, **Daily** for one UTC day, **Requests** to look up an `apim-request-id`, and **Not comparable**. Show the same audit in the **Foundry billing audit: Azure OpenAI and other models** dashboard with Grafana.
5. **Part B, Claude in CCU (21 minutes).** On the **Claude (CCU)** tab, check readiness, compare expected with billed CCU, enter a hypothetical 20 percent contracted discount, and review the edge cases. Show the **Claude (CCU) billing audit** dashboard.
6. Give attendees the roles to read the audit (Reader on the workbook or dashboard, Log Analytics Reader on the workspaces, and Reader on the Foundry resources for the resource lists)[^runbook-before].

Never show another organization's data, and never show real contract terms without permission; the runbook uses a hypothetical discount for the contract step[^runbook].

## FSI angle

Fabrikam Insurance negotiated a discount on Claude for claims summarization. Each month, the FinOps team exports the **Claude (CCU)** tab for the month as evidence that the effective discount matched the contract within tolerance, and files it with procurement and third-party risk management. In the same workbook, the platform team watches the **Data checks** tab for any Foundry resource whose logs stopped arriving, because a silent logging gap would weaken the request-level audit for its token-billed models.

:::note[Coming in the Ignite 2026 update]
The update will add tag-based chargeback to the audit, by Foundry project, agent and model deployment, using the `project`, `deployment` and `agent.name` cost tags, and will add a Contoso Bank storyline and sample gateway records to the runbooks[^analyze].
:::

## Check your understanding

1. The audit for token-billed models takes its rate from the bill. What does that mean it can and can't check?

<details><summary>Answer</summary>

It checks quantities: whether the logged tokens add up to the billed tokens, with any difference priced at the billed rate. It doesn't check whether a negotiated price was applied. The Claude (CCU) method is the one that checks a price, by comparing billed CCU with list.

</details>

2. Why does the audit default to a new Automation account rather than an existing one?

<details><summary>Answer</summary>

Every runbook in an account can use its system-assigned managed identity. In a shared account, other runbooks could read the bills and metrics, or write rows into the audit's tables and change what it reports.

</details>

3. Today's and yesterday's calls don't appear in the audit summary. Is the copy broken?

<details><summary>Answer</summary>

No. Billing arrives a day late, so the audit always leaves out today and yesterday.

</details>

[^design]: Repo: [docs/billing-audit.md](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/billing-audit.md#L1-L92)
[^design-how]: Repo: [docs/billing-audit.md, "How it works"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/billing-audit.md#L93-L129)
[^ccu-method]: Repo: [docs/claude-ccu-audit.md, "The method"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/claude-ccu-audit.md#L23-L101)
[^impl-what]: Repo: [docs/billing-audit-implementation-guide.md, "4. Deploy"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/billing-audit-implementation-guide.md#L203-L256)
[^impl-cli]: Repo: [docs/billing-audit-implementation-guide.md, "From the command line"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/billing-audit-implementation-guide.md#L257-L289)
[^impl-check]: Repo: [docs/billing-audit-implementation-guide.md, "5. Check that it works"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/billing-audit-implementation-guide.md#L290-L323)
[^impl-identity]: Repo: [docs/billing-audit-implementation-guide.md, "What the copy identity gets"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/billing-audit-implementation-guide.md#L132-L155)
[^impl-choose]: Repo: [docs/billing-audit-implementation-guide.md, "3. Choose new or existing resources"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/billing-audit-implementation-guide.md#L156-L202)
[^runbook]: Repo: [docs/billing-audit-demo-runbook.md](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/billing-audit-demo-runbook.md#L1-L35)
[^runbook-before]: Repo: [docs/billing-audit-demo-runbook.md, "Before the demo"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/billing-audit-demo-runbook.md#L36-L101)
[^claude-billing]: Learn: [Claude Consumption Units (CCU) billing in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/claude-models-billing)
[^analyze-claude]: Learn: [Analyze Microsoft Foundry costs in Azure Cost Management, analyze Claude costs](https://learn.microsoft.com/azure/foundry/how-to/analyze-costs-cost-management#analyze-claude-costs)
[^analyze]: Learn: [Analyze Microsoft Foundry costs in Azure Cost Management](https://learn.microsoft.com/azure/foundry/how-to/analyze-costs-cost-management)
