---
title: "13. Capstone: Contoso Bank chargeback (coming soon)"
sidebar_label: "13. Capstone (coming soon)"
sidebar_position: 13
---

# 13. Capstone: Contoso Bank chargeback (coming soon)

**Track:** both · **Format:** guided discussion today; end-to-end lab after the update · **Time:** 25 minutes

:::note[Coming in the Ignite 2026 update]
The update will add a financial-services storyline that runs through the runbooks, with sample gateway records for a fictional bank and insurer. Until then, run this module as a guided discussion using the worksheet below.
:::

## What it will teach and why

Every module so far answers one question. The capstone puts them together into the monthly process a bank's platform, finance and risk teams actually run: who used what, does it reconcile to the bill, who pays for it, and what stopped anyone from overspending or overreaching.

## The storyline

Contoso Bank (fictional) runs one shared Foundry resource for three lines of business: Retail Banking, Cards and Wealth.

1. **Meter.** The bank's gateway authenticates each employee, stamps every request with a line-of-business ID, and records the `apim-request-id` and the token usage from each response, using the provider-aware rules from module 4[^rlm].
2. **Reconcile.** The daily billing audit compares Foundry's logs and the gateway's records with Cost Management. Any *Investigate* row on the audit summary is explained before month-end[^audit].
3. **Allocate.** Each line of business has its own Foundry project. Month-end chargeback uses the `project`, `deployment` and `agent.name` cost tags in Cost Management, remembering that the `project` tag (preview) covers only Models sold by Azure[^analyze].
4. **Control.** The Cards pilot has a token cost control: alert at 80 percent, block at 100 percent. The gateway recognizes `x-ms-budget-cause: budget_exceeded` and stops retrying[^create].
5. **Assure.** For Claude, the Claude (CCU) audit shows whether the bill carried the negotiated discount, and the evidence goes to procurement[^ccu].
6. **Govern.** New models arrive through the model lifecycle watch and the approved-models policy; each agent has an identity, a sponsor and gateway-enforced tool access (modules 8 to 10).

```mermaid
flowchart LR
  GW["Gateway records<br/>LOB ID + apim-request-id"] --> AUD["Daily billing audit"]
  AUD --> CHG["Month-end chargeback<br/>project, deployment, agent.name tags"]
  CC["Cost control<br/>Cards pilot budget"] --> GW
  CCU["Claude CCU audit"] --> PROC["Procurement evidence"]
  WATCH["Model lifecycle watch"] --> POL["Approved-models policy"]
```

## Worksheet

Work through these in small groups, using your own organization's structure in place of Contoso Bank's:

1. Which surface is your system of record for tokens, for money and for attribution?
2. Which allocation key will finance accept: Foundry project, agent, deployment, or a line-of-business ID recorded by the gateway? What do you do with spend the tags don't cover?
3. Where do you enforce limits: per user at the gateway, per project or agent with cost controls, or both? Who gets the alert, and who can raise a budget?
4. What evidence does internal audit need each month, and which workbook tab or export provides it?
5. What happens, step by step, when a new model becomes deployable in your region?

## FSI angle

The same pattern serves the other fictional firms in this workshop: Fabrikam Insurance uses step 5 as its negotiated-rate assurance for claims summarization, and Woodgrove Capital Markets adds per-analyst attribution for its research agent, with alerts when gateway token counts drift from Azure Monitor's.

## Check your understanding

1. Why is the gateway, not Foundry's logs, the meter of record for chargeback by line of business?

<details><summary>Answer</summary>

Only the gateway knows the end user and the line of business, and it sees every call, including ones the logs miss. Foundry's logs are the independent check, joined on `apim-request-id`.

</details>

2. A cost control blocked the Cards pilot, but finance's month-end number for Cards is lower than the cost control's total. Which is right?

<details><summary>Answer</summary>

Finance's number from Cost Management is the billed figure. A cost control keeps a running estimate that isn't reconciled with the bill during the preview, and the request that crosses a threshold can still complete.

</details>

[^rlm]: Repo: [docs/request-level-metering.md](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/request-level-metering.md)
[^audit]: Repo: [docs/billing-audit.md](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/billing-audit.md)
[^ccu]: Repo: [docs/claude-ccu-audit.md](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/claude-ccu-audit.md)
[^analyze]: Learn: [Analyze Microsoft Foundry costs in Azure Cost Management](https://learn.microsoft.com/azure/foundry/how-to/analyze-costs-cost-management)
[^create]: Learn: [Create and manage cost controls (preview)](https://learn.microsoft.com/azure/foundry/how-to/create-cost-controls)
