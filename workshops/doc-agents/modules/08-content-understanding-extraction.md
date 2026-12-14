---
title: "8. Extract claims and KYC packs with Content Understanding (coming soon)"
sidebar_label: "8. Content Understanding (coming soon)"
sidebar_position: 8
---

# 8. Extract claims and KYC packs with Content Understanding (coming soon)

:::info[Coming soon]
This module is planned for the Ignite 2026 update and is not in the repo yet. Until it ships, use it as a design discussion and work through the [LAB664 lab guide](/labs/w3-lab664-content-understanding) for hands-on practice.
:::

## Why this module

The current repo accepts only native, unprotected Word documents and converts them with its own DOCX parser. It estimates page numbers with a characters-per-page heuristic, and a code comment notes that real page numbers would come from Document Intelligence.[^readme][^docx] Financial-services document workflows rarely start that clean: claims files and know-your-customer (KYC) packs arrive as scanned PDFs, photos, forms with checkboxes, and multi-page tables.

Azure Content Understanding in Foundry Tools is built for this. It turns unstructured documents into structured data, with content extraction (printed and handwritten text, selection marks, signatures, paragraphs, tables including multi-page tables, and hierarchical sections) and field extraction that can extract, classify or generate values to your schema.[^learn-cu] Its grounding and confidence option is the bridge to this workshop's pattern: Learn recommends using confidence scores and source grounding to route low-confidence or insufficiently grounded extractions to human review, and to let high-confidence, grounded results continue automatically.[^learn-cu]

## What it will teach

- Choose between prebuilt and custom analyzers. Content Understanding has domain-specific analyzers for identity verification (passports and other ID documents), financial documents such as bank statements, US mortgage documents, procurement documents and contracts, plus `prebuilt-layout` and `prebuilt-read` for scanned or image-based content.[^learn-prebuilt]
- Turn on field-level confidence and source grounding (`estimateFieldSourceAndConfidence`) and use them to decide what goes to a reviewer.[^learn-cu]
- Feed extracted fields into the same commitment, citation and human-review flow you used in modules 1 to 5, so every extracted value points back to its location in the source document.
- See where agentic mode (preview) fits: reasoning across a document for multistep calculations, validation against a set of conditions and complex tables.[^learn-cu]

```mermaid
flowchart LR
  P[Claims or KYC pack<br/>PDF, scans, photos] --> CU[Content Understanding<br/>analyzer]
  CU --> F[Fields with confidence<br/>and source grounding]
  F -->|high confidence, grounded| C[Commitments to verify<br/>with citations]
  F -->|low confidence or ungrounded| H[Human review]
  C --> V[Verifier and reviewer<br/>workspace]
  H --> V
```

## Planned outline

1. Generate a fictional document pack (no real people, accounts or policies).
2. Analyze it with a prebuilt analyzer and inspect fields, confidence and grounding.
3. Create a custom analyzer for the fields the scenario needs.
4. Map extracted fields into the canonical commitment rows and run the verifier against the governing document.
5. Route low-confidence fields and `needs_review` verdicts to the reviewer workspace, then evaluate against a labeled answer key as in module 6.

## FSI angle

Both scenarios use fictional companies and synthetic documents only.

- **Contoso Insurance claims pack:** a first-notice-of-loss form, a contractor's repair estimate with line items, photos, and the policy declarations page. Content Understanding extracts the loss date, cause of loss, claimed items and amounts; the verifier checks each claimed item against the policy wording's coverage, limits and exclusions, and cites the clause. A claims handler decides every coverage question.
- **Woodgrove Bank KYC pack:** an account-opening form, a scanned identity document, a utility bill as proof of address, and a recent bank statement. Extracted name, date of birth, address and document expiry are compared across documents; mismatches or low-confidence fields go to an onboarding analyst with the exact source location highlighted. The analyst, not the model, approves the customer.

## Sources behind this module

- Microsoft Ignite 2026 session [BRK245: Trusted agents need Document Intelligence and Content Understanding](https://ignite.microsoft.com/en-US/sessions/BRK245).
- Microsoft Ignite 2026 lab [LAB664: Build agentic document workflows with Content Understanding](https://ignite.microsoft.com/en-US/sessions/LAB664), with the site's [lab guide](/labs/w3-lab664-content-understanding).

## Check your understanding

1. Which Content Understanding capability lets you send only uncertain extractions to a person?

   <details><summary>Answer</summary>Field-level confidence and source grounding, which you opt into with <code>estimateFieldSourceAndConfidence</code> in the analyzer configuration (or <code>estimateSourceAndConfidence</code> on a field).</details>

2. Why does grounding matter for this workshop's pattern?

   <details><summary>Answer</summary>The whole design depends on every value pointing back to an exact source location that a reviewer can check. Grounded extraction keeps that traceability for scanned and image-based documents that the DOCX parser cannot read.</details>

[^readme]: Repo README, "Supported inputs": [README.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/README.md)
[^docx]: Repo DOCX ingestion: [scaffold/backend/app/ingestion/docx_to_html.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/ingestion/docx_to_html.py#L1-L26)
[^learn-cu]: Microsoft Learn, [Azure Content Understanding in Foundry Tools document solutions](https://learn.microsoft.com/azure/ai-services/content-understanding/document/overview)
[^learn-prebuilt]: Microsoft Learn, [Prebuilt analyzers in Azure Content Understanding in Foundry Tools](https://learn.microsoft.com/azure/ai-services/content-understanding/concepts/prebuilt-analyzers)
