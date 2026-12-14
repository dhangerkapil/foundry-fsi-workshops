---
title: Grounded Document Agents
sidebar_label: Overview
sidebar_position: 1
---

<img class="workshop-banner" src="/foundry-fsi-workshops/img/ws-doc-agents.svg" alt="" />

In this half-day workshop you run an evidence-grounded review system that checks each structured commitment (for example one row of a term sheet or a coverage schedule) against a Word agreement. For every commitment it returns `pass`, `fail` or `needs_review` with an exact paragraph or table citation, proposes wording for each affected clause, and routes every consequential decision to a human reviewer, who exports an audited JSON record.[^readme] You start fully offline on synthetic data, then switch on Foundry IQ agentic retrieval and Microsoft Foundry models to see how grounding, citation guards and human review fit together.[^readme][^quickstart]

:::info[At a glance]
**Duration:** Half day (about 4 hours); a 1-day variant adds the Azure deployment, see the [agenda](./agenda.md)  
**Level:** 200–300  
**Audience:** Developers, AI engineers and solution architects who build document review workflows for legal operations, procurement, vendor risk, lending and insurance operations  
**Format:** Instructor-led, hands-on; local first (no Azure needed), then a shared or per-attendee Foundry project and Azure AI Search service  
**Source repo:** [dhangerkapil/ai-agents-contract-review-evidence-grounded](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded)
:::

## What you will build

- A pipeline that converts a DOCX agreement into annotated HTML with stable `p-N` (paragraph) and `tbl-N` (table) IDs, then into paragraph-preserving chunks that carry those IDs.[^arch]
- A retrieval tier that tries Foundry IQ agentic retrieval first, falls back to hybrid and semantic search in Azure AI Search, and finally to lexical scoring over chunks stored in the database, so every passage keeps its citation IDs.[^retriever]
- A verifier that returns a schema-validated verdict, evidence quote and affected locations, with guards that downgrade an unknown citation or an unquoted `fail` to `needs_review`.[^verifier]
- A redline suggester that proposes three drafting variants per affected clause, and a review workspace where a person accepts, edits, rejects or escalates each one.[^readme][^redline]
- An audited JSON export, plus an offline evaluation harness and a retrieval benchmark that score the run against a synthetic redlined contract.[^readme][^evalrun][^bench]

## Who it is for

Developers and architects who need AI to check documents against other documents and must be able to show where every answer came from. You should be comfortable with Python, a terminal and reading JSON. Some familiarity with Azure AI Search helps for module 3. The repo is a reference implementation, not legal advice and not an autonomous approver; the human reviewer stays in charge of every change.[^readme]

:::caution[Synthetic data only]
The sample is an industry-neutral managed-services agreement with a synthetic obligations file. The repo contains no live Azure identifiers, credentials or customer documents.[^readme] Use synthetic or approved test documents only when you adapt it.
:::

## Financial-services scenarios

All companies below are fictional. The repo's README already names financial services (term sheet or control matrix against an executed agreement) and insurance (quote, binder or coverage schedule against policy wording) as target domains; adapting to them means mapping the source records into the repo's canonical commitment schema.[^readme][^contracts]

| Scenario | Commitments (source) | Governing document | Who decides |
|---|---|---|---|
| **Woodgrove Bank** commercial lending: pricing grid, financial covenants and reporting deadlines from a syndicated-loan term sheet | Term-sheet rows | Draft credit agreement | Credit officer |
| **Contoso Insurance** binder-to-policy check: limits, deductibles and endorsements from the binder | Coverage schedule rows | Issued policy wording | Underwriting assistant, then underwriter |
| **Fabrikam Capital** third-party risk: required clauses such as audit rights, subcontractor notice, exit support and incident notification | Control-matrix rows | Outsourcing agreement | Vendor-risk analyst |

## Agenda at a glance

Full timings, including the 1-day variant, are on the [agenda](./agenda.md) page.

| Block | Module | Format |
|---|---|---|
| Setup | [Prerequisites and setup](./prerequisites.md) | Hands-on |
| 1 | [Commitments, citations and human decisions](./modules/01-commitments-and-citations.md) | Talk |
| 2 | [Run the review locally](./modules/02-run-locally.md) | Lab |
| 3 | [Ground retrieval with Foundry IQ](./modules/03-foundry-iq-retrieval.md) | Talk and lab |
| 4 | [Verify with citations](./modules/04-verify-with-citations.md) | Talk and lab |
| 5 | [Redlines and the reviewer workspace](./modules/05-redlines-and-review.md) | Lab |
| 6 | [Evaluate detection, language and retrieval](./modules/06-evaluate.md) | Lab |
| 7 | [Deploy to Azure (optional)](./modules/07-deploy-to-azure.md) | Lab (1-day variant) |
| 8 | [Extract claims and KYC packs with Content Understanding (coming soon)](./modules/08-content-understanding-extraction.md) | Discussion |
| 9 | [Clean-up and production decisions](./modules/09-production-decisions.md) | Discussion |
| Wrap-up | [Resources](./resources.md) | Reference |

## Ignite 2026 update

:::note[Update in progress]
The repo was published in August 2026 and calls models directly with an earlier SDK generation.[^requirements][^foundryclient] The update will:

- Move model calls to the Azure OpenAI v1 API (no dated `api-version`) and the Responses API, with JSON-schema structured outputs for the verifier and the redline suggester.[^learn-v1][^learn-so]
- Move to the generally available Foundry IQ knowledge-base contract (`2026-10-01`) and the stable Azure AI Search SDK, and show retrieval reasoning effort and the knowledge base's MCP endpoint.[^learn-effort][^learn-retrieve]
- Add an option to use **Microsoft-Decision-1.1**, now generally available, for the `pass` / `fail` / `needs_review` decision with calibrated confidence, leaving the language model to write reasoning and redlines.[^bon-decision]
- Add Foundry evaluations: a rubric evaluator built from a golden set, multi-turn evaluation, and human annotation to capture reviewer judgments.[^bon-improve][^learn-rubric]
- Add an `azd` deployment, a lighter "Foundry and Search only" path, a clean-up section, and a current Node.js LTS front end.
- Add synthetic financial-services documents (term sheet against credit agreement, binder against policy) and a Content Understanding extraction module for claims and KYC packs.[^learn-cu]
- Offer an optional variant that runs the verifier and redline workflow as a hosted agent in Foundry Agent Service.[^learn-hosted]
:::

## Related labs

- [BRK300: Building agentic retrieval, from DIY to Foundry IQ](/labs/w2-brk300-agentic-retrieval): the knowledge source, knowledge base and reasoning-effort concepts behind module 3.
- [LAB673: Foundry IQ hands-on](/labs/w2-lab673-foundry-iq): build and query knowledge bases in the Foundry portal and in code.
- [LAB664: Agentic document workflows with Content Understanding](/labs/w3-lab664-content-understanding): document extraction with confidence and grounding, the basis for the coming module 8.

Other workshops on this site that pair well: *Microsoft IQ for Financial Services* (more Foundry IQ) and *Agentic Payments and Decisioning* (decision models with human sign-off). A related sample, [doc-editorial-review](https://github.com/dhangerkapil/doc-editorial-review), shows a different long-document pattern; see [Resources](./resources.md).

[^readme]: Repo README: [README.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/README.md)
[^quickstart]: Repo quickstart: [QUICKSTART.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/QUICKSTART.md)
[^arch]: Repo architecture: [docs/architecture.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/docs/architecture.md)
[^contracts]: Repo data contracts: [docs/data-contracts.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/docs/data-contracts.md)
[^retriever]: Repo retriever: [scaffold/backend/app/rag/retriever.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/rag/retriever.py)
[^verifier]: Repo verifier: [scaffold/backend/app/agents/verifier.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/agents/verifier.py)
[^redline]: Repo redline prompt: [scaffold/backend/app/agents/redline_prompt.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/agents/redline_prompt.md)
[^evalrun]: Repo evaluation script: [scripts/evaluate_run.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scripts/evaluate_run.py)
[^bench]: Repo retrieval benchmark: [scripts/retrieval_bench.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scripts/retrieval_bench.py)
[^requirements]: Repo backend dependencies: [scaffold/backend/requirements.txt](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/requirements.txt)
[^foundryclient]: Repo model client: [scaffold/backend/app/rag/foundry_client.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/rag/foundry_client.py)
[^learn-v1]: Microsoft Learn, [Azure OpenAI in Microsoft Foundry Models v1 API](https://learn.microsoft.com/azure/foundry/openai/api-version-lifecycle)
[^learn-so]: Microsoft Learn, [Structured outputs](https://learn.microsoft.com/azure/foundry/openai/how-to/structured-outputs)
[^learn-effort]: Microsoft Learn, [Set the retrieval reasoning effort](https://learn.microsoft.com/azure/search/agentic-retrieval-how-to-set-retrieval-reasoning-effort)
[^learn-retrieve]: Microsoft Learn, [Query a knowledge base using the retrieve action or MCP endpoint](https://learn.microsoft.com/azure/search/agentic-retrieval-how-to-retrieve)
[^bon-decision]: Microsoft Ignite 2026 Book of News, [Microsoft-Decision-1.1 now generally available](https://news.microsoft.com/events/ignite/2026/book-of-news/#microsoft-foundry-microsoft-decision-1-1-now-generally-available)
[^bon-improve]: Microsoft Ignite 2026 Book of News, [Turning production experience into better agents](https://news.microsoft.com/events/ignite/2026/book-of-news/#microsoft-foundry-turning-production-experience-into-better-agents)
[^learn-rubric]: Microsoft Learn, [Rubric evaluators](https://learn.microsoft.com/azure/foundry/concepts/evaluation-evaluators/rubric-evaluators)
[^learn-cu]: Microsoft Learn, [Content Understanding document solutions](https://learn.microsoft.com/azure/ai-services/content-understanding/document/overview)
[^learn-hosted]: Microsoft Learn, [What are hosted agents?](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
