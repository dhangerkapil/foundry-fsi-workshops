---
title: "9. Clean-up and production decisions"
sidebar_label: "9. Clean-up and production"
sidebar_position: 9
---

# 9. Clean-up and production decisions

## Learning objectives

- Remove everything the workshop created, locally and in Azure.
- List the decisions an organization must make before the pattern touches real agreements.
- Separate what the code guarantees (grounding guards, audit, idempotency) from what people and policy must supply.

## What you build

A clean workstation and subscription, and a one-page decision record for your own use case.

**Files used**

- [README.md, "Known production decisions" and "Generalizing the solution"](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/README.md)
- [SECURITY.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/SECURITY.md)
- [docs/deployment-runbook.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/docs/deployment-runbook.md)
- [PACKAGE-MANIFEST.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/PACKAGE-MANIFEST.md)

## How it works

**What the code already enforces.** No flagged verdict is stored without a retrieved citation; unknown citations and unquoted conflicts become `needs_review`; checks are idempotent; reviewer decisions and state transitions are audited; and nothing edits the source document.[^arch][^verifier] These properties are necessary but not sufficient for production use.

**What people must decide.** The README lists the decisions to make before processing real contracts: domain-owner-approved benchmark labels and acceptance thresholds; the `pass` / `fail` / `needs_review` and forced-review policy; reviewer capacity and escalation; acceptable drafting strength; audit and document retention; who owns final Word generation; and tenant, networking, identity and incident ownership.[^readme] It warns against "generalizing by simply changing model prompts": the canonical mapping, benchmark, reviewer policy and retention and security decisions are part of the product.[^readme]

**Security basics.** Configure Microsoft Entra ID for every shared or cloud environment, keep `DEV_USER` empty in Azure, prefer managed identities, store Function keys and callback tokens as managed secrets, never commit `.env` files, populated parameters, customer documents or exports, and review retention, deletion, networking and sensitivity-label policies first.[^security]

**Operations.** The runbook asks you to monitor queued and running activities and failed checks, alert when checks are pending but nothing is running, resume by re-triggering the same run, retain audit and export evidence by policy, and roll back by routing traffic to a prior immutable Container Apps revision.[^runbook]

```mermaid
flowchart LR
  CODE[Code guarantees:<br/>grounding guards, audit,<br/>idempotency] --> PROD[Ready for<br/>controlled use]
  PEOPLE[People and policy:<br/>benchmark, thresholds,<br/>reviewers, retention] --> PROD
  PLATFORM[Platform:<br/>identity, network,<br/>secrets, monitoring] --> PROD
```

## Steps

1. Clean up using the steps on the [prerequisites](../prerequisites.md#clean-up) page: local files, the Foundry IQ knowledge base and source (`scripts/provision_foundry_iq.py --delete`), the search index if shared, and the module 7 resource group and app registrations.[^provision]
2. Write a one-page decision record for one of the scenarios below. For each production decision in the README, record an owner, a target (for example a detection recall threshold from module 6) and the evidence you will use.
3. Review the site's [Responsible AI in financial services](/docs/responsible-ai-fsi) page and add any model-risk or human-oversight requirements your organization applies.

## FSI angle

**Fabrikam Capital** (fictional) plans to use the pattern for outsourcing agreements in its third-party risk program. Its decision record names the vendor-risk lead as benchmark owner, sets a detection recall target agreed with internal audit, forces human review for every `fail` and for any check below a confidence threshold, keeps exports for the agreement's life plus the firm's retention period, and assigns final contract drafting to legal. The model is described in the firm's AI inventory as a drafting assistant, not a decision maker.

:::note[Coming in the Ignite 2026 update]
The update will add a documented clean-up section to the repo and an `azd down` path for the new template. It will also cover operating the system as an agent: generally available Agent Insights to spot recurring failures, and governance options for identity and tool access.[^bon-improve]
:::

## Check your understanding

1. Is changing the prompts enough to adapt the system to a new document domain?

   <details><summary>Answer</summary>No. The README says the canonical mapping, the expert benchmark, the reviewer policy and the retention and security decisions are part of the product; prompts are only one piece.</details>

2. Which Azure resources are not deleted when you delete the module 7 resource group?

   <details><summary>Answer</summary>The existing Foundry project and Azure AI Search service, which the template reuses rather than creates. Remove the knowledge base, knowledge source and index separately, and delete the Entra app registrations.</details>

[^readme]: Repo README, "Known production decisions" and "Generalizing the solution": [README.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/README.md)
[^arch]: Repo architecture: [docs/architecture.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/docs/architecture.md)
[^verifier]: Repo verifier: [scaffold/backend/app/agents/verifier.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/agents/verifier.py#L577-L710)
[^security]: Repo security guidance: [SECURITY.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/SECURITY.md)
[^runbook]: Repo deployment runbook, "Operations": [docs/deployment-runbook.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/docs/deployment-runbook.md)
[^provision]: Repo provisioning script: [scripts/provision_foundry_iq.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scripts/provision_foundry_iq.py)
[^bon-improve]: Microsoft Ignite 2026 Book of News, [Turning production experience into better agents](https://news.microsoft.com/events/ignite/2026/book-of-news/#microsoft-foundry-turning-production-experience-into-better-agents)
