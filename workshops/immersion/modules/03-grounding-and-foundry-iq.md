---
title: "03 Grounding and Foundry IQ"
sidebar_label: "03 Grounding and Foundry IQ"
sidebar_position: 3
description: Ground agents in your own data, from a single Azure AI Search index to a Foundry IQ knowledge base that plans retrieval across several sources.
---

# 03 Grounding and Foundry IQ

**Day 1 · 75 minutes · hands-on**

## Learning objectives

- Build an **Azure AI Search** vector index and attach it to an agent as a tool.
- Explain how **Foundry IQ** agentic retrieval differs: a knowledge base plans sub-queries across several knowledge sources and returns grounded results.
- Connect a Foundry IQ knowledge base to an agent through its **MCP endpoint** and the `knowledge_base_retrieve` tool.
- Use the same knowledge base from **Agent Framework** through a context provider.

## What you build

A fraud-investigation agent that answers questions across three sets of synthetic investigation records through one knowledge base, plus a simpler banking-product advisor over a single search index.

| Notebook | Scenario in the repo |
|---|---|
| [`azure-ai-agents/8-foundry-IQ-agents.ipynb`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/azure-ai-agents/8-foundry-IQ-agents.ipynb) | Multi-source fraud investigation (core of this module) |
| [`azure-ai-agents/5-agents-aisearch.ipynb`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/azure-ai-agents/5-agents-aisearch.ipynb) | Banking products catalog over one vector index (extension) |
| [`agent-framework/context-providers/2-azure-ai-search-context-agentic.ipynb`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/context-providers/2-azure-ai-search-context-agentic.ipynb) | Loan underwriting research with an Agent Framework context provider (extension) |

## How it works

**Classic RAG: one index, one query.** Notebook 5 creates an AI Search index with vector fields and an integrated vectorizer, uploads banking products with `text-embedding-3-large` embeddings, and gives the agent an `AzureAISearchTool` that queries that index.[^nb5] This works well when the answer lives in one place.

**Agentic retrieval: plan, search several sources, merge.** Foundry IQ adds a **knowledge base** on top of one or more **knowledge sources**. When the agent asks a question, the knowledge base uses a model to break it into sub-queries, runs them across the sources in parallel, and returns merged, cited results.[^whatis][^nb8] Notebook 8 builds three indexes of synthetic investigation content (fraud patterns, regulatory compliance guidance such as AML and KYC procedures, and investigation procedures), wraps each as a knowledge source, creates the knowledge base, and exposes it through the knowledge base's MCP endpoint.[^nb8]

**The agent reaches the knowledge base as an MCP tool.** The notebook creates a project connection to the knowledge base endpoint and gives the agent `MCPTool(..., allowed_tools=["knowledge_base_retrieve"])`, with instructions to call retrieval before answering. At run time the **project managed identity** calls Search, which is why it needs the Search Index Data Reader role, and the Search identity calls the reasoning model, which is why it needs Cognitive Services User.[^nb8][^connect][^roles]

**Agent Framework uses the same knowledge base through a context provider.** `AzureAISearchContextProvider` retrieves from a knowledge base before each model call and injects the results as context; the notebook shows the agentic mode with `extractive_data` output.[^ctx2]

```mermaid
flowchart LR
  Q[Investigator question] --> A[Fraud investigation agent]
  A -->|knowledge_base_retrieve via MCP| KB[Foundry IQ knowledge base]
  KB --> P[Query planning]
  P --> S1[Source: fraud patterns]
  P --> S2[Source: regulatory compliance]
  P --> S3[Source: investigation procedures]
  S1 & S2 & S3 --> M[Merged, cited results]
  M --> A
```

## Steps

1. Confirm the Search roles from [Prerequisites and setup](../prerequisites.md), and set `AZURE_AI_SEARCH_ENDPOINT` and `PROJECT_RESOURCE_ID` in `.env`.
2. Run `8-foundry-IQ-agents.ipynb` step by step: install packages, connect, generate synthetic fraud data, create the indexes, embed and upload documents, create knowledge sources and the knowledge base, create the MCP connection, create the agent, and test it with investigation questions.
3. Optional: run `5-agents-aisearch.ipynb` to compare single-index RAG with agentic retrieval.
4. Optional: run `context-providers/2-azure-ai-search-context-agentic.ipynb` to use a knowledge base from Agent Framework.
5. Clean up. Notebook 8's clean-up cell is commented out; uncomment it to delete the agent, knowledge base, knowledge sources and indexes.

:::tip
Role propagation is the most common failure here. A 401 from retrieval usually means the Search identity is missing **Cognitive Services User** on the Foundry account, or the project identity is missing **Search Index Data Reader** on the Search service.[^roles]
:::

## FSI angle

**Fabrikam Insurance**'s special investigations unit has three silos: policy documents, adjuster notes and past investigation reports. An investigator asks "Has this claimant's repair shop appeared in earlier staged-accident cases, and what does our procedure say to do next?" A single index cannot answer that; a knowledge base over all three sources plans one sub-query per source and returns cited passages, so the investigator can check every statement before acting.

:::note[Coming in the Ignite 2026 update]
The update will move notebook 8 to the current Foundry IQ API versions and the documented agent connection pattern, and add the **Files knowledge source**, now generally available, so you can ground an agent in uploaded documents without building an index yourself.[^files][^connect] It will recast the data as a Fabrikam Insurance claims-fraud case and add "go further" exercises on two previews announced at Ignite 2026: the **IQ Retriever Zero** retrieval model and the **Enterprise Knowledge Graph**, which links entities such as claimants, providers and vehicles.[^zero][^ekg] Notebook 5 becomes an appendix. For a deeper hands-on session today, see the [BRK300 agentic retrieval lab](/labs/w2-brk300-agentic-retrieval).
:::

## Check your understanding

1. What does a Foundry IQ knowledge base do that a single `AzureAISearchTool` index does not?

   <details><summary>Answer</summary>It plans retrieval: it breaks a question into sub-queries, runs them across several knowledge sources, and merges the results with citations. A single index tool runs one query against one index.</details>

2. Why does the project managed identity need a role on the Search service?

   <details><summary>Answer</summary>At run time the agent's MCP tool calls the knowledge base as the project identity, so that identity needs Search Index Data Reader to read the indexes behind the knowledge base.</details>

3. Why does the notebook restrict the MCP tool to `allowed_tools=["knowledge_base_retrieve"]`?

   <details><summary>Answer</summary>To expose only the retrieval operation to the agent, following least privilege, and to make the agent's behavior predictable: it can search, nothing else.</details>

[^nb5]: `azure-ai-agents/5-agents-aisearch.ipynb`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/azure-ai-agents/5-agents-aisearch.ipynb
[^nb8]: `azure-ai-agents/8-foundry-IQ-agents.ipynb`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/azure-ai-agents/8-foundry-IQ-agents.ipynb
[^whatis]: Microsoft Learn, What is Foundry IQ?: https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-foundry-iq
[^connect]: Microsoft Learn, Connect a Foundry IQ knowledge base to Foundry Agent Service: https://learn.microsoft.com/azure/foundry/agents/how-to/foundry-iq-connect
[^roles]: Repo README, required roles: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/README.md#step-6-required-azure-rbac-roles--storage-access
[^ctx2]: `agent-framework/context-providers/2-azure-ai-search-context-agentic.ipynb`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/context-providers/2-azure-ai-search-context-agentic.ipynb
[^files]: Azure Updates, "Generally Available: Files knowledge source for Foundry IQ": https://azure.microsoft.com/updates?id=581368
[^zero]: Azure Updates, "Public Preview: IQ Retriever Zero in Foundry IQ": https://azure.microsoft.com/updates?id=581343
[^ekg]: Azure Updates, "Public Preview: Enterprise Knowledge Graph in Foundry IQ": https://azure.microsoft.com/updates?id=581333
