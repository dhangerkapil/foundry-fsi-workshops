---
title: Resources
sidebar_position: 10
---

# Resources

## Source repository

- [dhangerkapil/ai-agents-contract-review-evidence-grounded](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded): the workshop's source repo (MIT license). This workshop documents commit `0addc8a`.
- Key files at that commit: [README.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/README.md), [QUICKSTART.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/QUICKSTART.md), [docs/architecture.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/docs/architecture.md), [docs/data-contracts.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/docs/data-contracts.md), [docs/deployment-runbook.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/docs/deployment-runbook.md), [SECURITY.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/SECURITY.md).

## Related sample

[**doc-editorial-review**](https://github.com/dhangerkapil/doc-editorial-review) (commit `d63bed5`) reviews PowerPoint decks for spelling, grammar, terminology, tone, visual consistency and layout. It uses a "split-brain" design: deck parsing, visual checks and de-duplication run locally, and a Foundry prompt agent with function tools sees only the extracted text. Long decks are reviewed in overlapping chunks, with cross-chunk context carried through the Responses API's `previous_response_id`, and a final verification pass filters false positives.[^editorial] It complements this workshop: here the model verifies against another document with exact citations; there, a single long document is checked for internal consistency. A natural financial-services use is editorial QA of client-facing decks, with compliance sign-off staying human.

## Microsoft Learn

**Foundry IQ and retrieval**

- [What is Foundry IQ?](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-foundry-iq)
- [Create a knowledge base in Foundry IQ (Azure AI Search)](https://learn.microsoft.com/azure/search/agentic-retrieval-how-to-create-knowledge-base)
- [Set the retrieval reasoning effort](https://learn.microsoft.com/azure/search/agentic-retrieval-how-to-set-retrieval-reasoning-effort)
- [Query a knowledge base using the retrieve action or MCP endpoint](https://learn.microsoft.com/azure/search/agentic-retrieval-how-to-retrieve)

**Models and APIs**

- [Azure OpenAI in Microsoft Foundry Models v1 API](https://learn.microsoft.com/azure/foundry/openai/api-version-lifecycle)
- [Structured outputs](https://learn.microsoft.com/azure/foundry/openai/how-to/structured-outputs)
- [Model retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

**Documents**

- [Azure Content Understanding in Foundry Tools document solutions](https://learn.microsoft.com/azure/ai-services/content-understanding/document/overview)
- [Prebuilt analyzers in Azure Content Understanding](https://learn.microsoft.com/azure/ai-services/content-understanding/concepts/prebuilt-analyzers)

**Evaluation, hosting and orchestration**

- [Rubric evaluators](https://learn.microsoft.com/azure/foundry/concepts/evaluation-evaluators/rubric-evaluators)
- [Evaluate your AI agents](https://learn.microsoft.com/azure/foundry/observability/how-to/evaluate-agent)
- [What are hosted agents?](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Durable Functions overview](https://learn.microsoft.com/azure/azure-functions/durable/durable-functions-overview)

## Microsoft Ignite 2026

**Sessions**

- [BRK300: Building agentic retrieval: From DIY to Foundry IQ](https://ignite.microsoft.com/en-US/sessions/BRK300)
- [LAB673: Foundry IQ: Hands-on with knowledge graphs and agentic retrieval](https://ignite.microsoft.com/en-US/sessions/LAB673)
- [BRK245: Trusted agents need Document Intelligence and Content Understanding](https://ignite.microsoft.com/en-US/sessions/BRK245)
- [LAB664: Build agentic document workflows with Content Understanding](https://ignite.microsoft.com/en-US/sessions/LAB664)
- [BRK251: Agents in production: Observe, evaluate, and optimize with Foundry](https://ignite.microsoft.com/en-US/sessions/BRK251)

**Announcements**

- Book of News: [Microsoft-Decision-1.1 now generally available](https://news.microsoft.com/events/ignite/2026/book-of-news/#microsoft-foundry-microsoft-decision-1-1-now-generally-available)
- Book of News: [Turning production experience into better agents](https://news.microsoft.com/events/ignite/2026/book-of-news/#microsoft-foundry-turning-production-experience-into-better-agents)
- Azure Updates: [Generally Available: Files knowledge source for Foundry IQ](https://azure.microsoft.com/updates?id=581368)
- Azure Updates: [Public Preview: Human annotation for agent evaluations in Microsoft Foundry](https://azure.microsoft.com/updates?id=581358)
- Azure Updates: [Public Preview: Updated Guardrails experience in Microsoft Foundry](https://azure.microsoft.com/updates?id=581338)

## Related labs on this site

- [BRK300: Building agentic retrieval](/labs/w2-brk300-agentic-retrieval)
- [LAB673: Foundry IQ hands-on](/labs/w2-lab673-foundry-iq)
- [LAB664: Agentic document workflows with Content Understanding](/labs/w3-lab664-content-understanding)

## Site resources

- [Start here](/docs/intro)
- [Environment setup](/docs/environment-setup)
- [Delivering a workshop](/docs/delivery-guide)
- [Responsible AI in financial services](/docs/responsible-ai-fsi)
- [FAQs](/docs/faq)

[^editorial]: doc-editorial-review README: [README.md](https://github.com/dhangerkapil/doc-editorial-review/blob/d63bed50ea218e0315a4a1b76537fd11551fbf80/README.md)
