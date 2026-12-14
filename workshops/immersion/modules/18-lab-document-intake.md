---
title: "18 Lab: claims and KYC document intake with Content Understanding (coming soon)"
sidebar_label: "18 Lab: document intake (coming soon)"
sidebar_position: 18
description: An optional lab, being prepared, that turns claim forms and identity documents into structured, confidence-scored data an agent can act on, with people reviewing low-confidence fields.
---

# 18 Lab: claims and KYC document intake with Content Understanding (coming soon)

**Optional lab · duration to be confirmed**

:::note[Coming in the Ignite 2026 update]
This lab is being rebuilt from earlier workshop material on current APIs. There is no public repository for it yet; this page describes what it will cover.
:::

## Why this lab

Most financial-services processes still start with a document: a claim form, a bank statement, a proof of address, a passport. Agents are much more reliable when they receive **structured fields with confidence scores and source locations** rather than raw PDFs. Azure Content Understanding in Foundry Tools extracts content and fields from documents with analyzers, and reports confidence and grounding so you can decide what needs human review.[^cu][^quality]

## What it will teach

- Choose between **prebuilt analyzers** and a **custom analyzer** with your own field schema for a claim form or KYC document.[^prebuilt][^cu]
- Read extraction results: fields, confidence, and grounding back to the source page and region.[^quality]
- Route low-confidence or high-impact fields to a person before an agent uses them.
- Hand the structured result to an agent: a claims-triage workflow from [module 08](./08-multi-agent-and-workflows.md), or a KYC review agent with the middleware controls from [module 07](./07-context-sessions-middleware.md).

```mermaid
flowchart LR
  D[Claim form or ID document] --> CU[Content Understanding analyzer]
  CU --> F[Fields + confidence + grounding]
  F --> C{Confidence above threshold?}
  C -->|Yes| A[Claims or KYC agent]
  C -->|No| H[Human review]
  H --> A
```

## FSI angle (planned scenarios)

- **Fabrikam Insurance** first notice of loss: extract policy number, loss date, location and damage description from a scanned claim form, then pass them to the claims-triage workflow.
- **Woodgrove Bank** KYC refresh: extract name, address and document expiry from synthetic identity documents and a proof-of-address letter, flag mismatches against the customer record, and queue anything below the confidence threshold for an analyst.

All sample documents will be synthetic.

## Check your understanding

1. Why pass structured fields, rather than the raw document, to the agent?

   <details><summary>Answer</summary>Structured fields with confidence and grounding are easier to validate, route and audit, and reduce the chance the agent misreads or invents a value.</details>

2. What should happen to a low-confidence date of birth on a KYC document?

   <details><summary>Answer</summary>It should go to a human reviewer, using the grounding information to show where on the document it came from, before any agent or system relies on it.</details>

## Learn more

- Hands-on now: [LAB664: Agentic document workflows with Content Understanding](/labs/w3-lab664-content-understanding)
- Ignite 2026 session: [LAB664](https://ignite.microsoft.com/en-US/sessions/LAB664)

[^cu]: Microsoft Learn, What is Azure Content Understanding in Foundry Tools?: https://learn.microsoft.com/azure/ai-services/content-understanding/overview
[^quality]: Microsoft Learn, Validate document analyzer quality with confidence, grounding, and labeled samples: https://learn.microsoft.com/azure/ai-services/content-understanding/document/analyzer-improvement
[^prebuilt]: Microsoft Learn, Prebuilt analyzers in Azure Content Understanding in Foundry Tools: https://learn.microsoft.com/azure/ai-services/content-understanding/concepts/prebuilt-analyzers
