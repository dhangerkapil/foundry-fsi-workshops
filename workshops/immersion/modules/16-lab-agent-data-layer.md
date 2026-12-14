---
title: "16 Lab: agent data layer with Azure Cosmos DB (coming soon)"
sidebar_label: "16 Lab: agent data layer (coming soon)"
sidebar_position: 16
description: An optional lab, being prepared, on using one Azure Cosmos DB account as an agent's data layer for records, lookups, vector search and memory.
---

# 16 Lab: agent data layer with Azure Cosmos DB (coming soon)

**Optional lab · about 90–120 minutes including provisioning (planned)**

:::note[Coming in the Ignite 2026 update]
This optional lab is being adapted from a separate sample repository, [ai-agents-cosmosdb-unified-store](https://github.com/dhangerkapil/ai-agents-cosmosdb-unified-store/tree/759f4cabec9d78081b42bfe5118d25f5e8437193) (pinned to commit `759f4ca`). The sample runs today, but its scenario is retail device trade-in; the lab version will use a financial-services scenario and add the Ignite 2026 Cosmos DB and Foundry features described below.
:::

## Why this lab

Many agent apps end up with four data services: a relational database for records, a search service for keyword queries, a vector database for embeddings, and a cache for sessions. The sample shows the alternative: a **single Azure Cosmos DB for NoSQL account** that serves structured lookups, keyword filters and vector search for a Foundry agent, with one SDK and one role assignment.[^readme]

## What the sample does today

- A Foundry **prompt agent** created with `agents.create_version(PromptAgentDefinition(...))` and called through Conversations and Responses, the same pattern as [module 01](./01-foundry-agent-service.md).[^agent]
- Four Python **function tools**, each reading one Cosmos DB container; FAQ answers come from a `VectorDistance` similarity query over `text-embedding-3-large` vectors.[^readme][^agent]
- A Gradio UI on Azure Container Apps behind Microsoft Entra sign-in.[^readme]

## What the lab will teach

- Model customer records, cases and an FAQ or policy corpus in Cosmos DB, with ownership checks enforced in the tool code, not in the prompt.
- Create a container with a **vector policy** at creation time (it can't be added later) and query it with `TOP N` vector search.[^cosmos-vector]
- Expose the data to agents through the **managed MCP server in Azure Cosmos DB** (preview) instead of hand-written tools, optionally shared through a Foundry toolbox.[^cosmos-mcp][^toolbox]
- Compare two ways to give an agent long-term memory: Foundry Agent Service **memory** (preview, see [module 04](./04-memory-and-routines.md)) and Cosmos DB as your own memory store, with retention you control.[^memory]

```mermaid
flowchart LR
  A[Foundry agent] -->|tools or managed MCP| C[(Azure Cosmos DB account)]
  C --> R[Customer and account records]
  C --> D[Cases and disputes]
  C --> V[Policy FAQ with vector index]
  C --> M[Advisor-approved client memory]
```

## FSI angle (planned scenario)

A **Contoso Bank** card-dispute assistant: containers for customers, card accounts, disputes (status, reason code, provisional-credit date) and a policy FAQ. The agent can tell a signed-in customer the status of *their* dispute (ownership is checked server-side), explain the provisional-credit timeline, and answer FAQ questions with hybrid search. It never decides the dispute outcome.

## Check your understanding

1. Why must ownership checks live in the tool code rather than the agent's instructions?

   <details><summary>Answer</summary>Instructions can be ignored or manipulated by a crafted prompt. Code that checks the signed-in user's identity against the record owner enforces access regardless of what the model is asked.</details>

2. Why does the vector policy need to be defined when the container is created?

   <details><summary>Answer</summary>Azure Cosmos DB for NoSQL supports the vector policy only on new containers; it can't be modified later, so provisioning code must create it up front.</details>

[^readme]: `ai-agents-cosmosdb-unified-store` README: https://github.com/dhangerkapil/ai-agents-cosmosdb-unified-store/blob/759f4cabec9d78081b42bfe5118d25f5e8437193/README.md
[^agent]: `ai-agents-cosmosdb-unified-store` `src/agent.py`: https://github.com/dhangerkapil/ai-agents-cosmosdb-unified-store/blob/759f4cabec9d78081b42bfe5118d25f5e8437193/src/agent.py
[^cosmos-vector]: Microsoft Learn, Index and query vectors in Azure Cosmos DB for NoSQL in Python: https://learn.microsoft.com/azure/cosmos-db/how-to-python-vector-index-query
[^cosmos-mcp]: Azure Updates, "Public Preview: Managed MCP Server in Azure Cosmos DB": https://azure.microsoft.com/updates?id=578434
[^toolbox]: Microsoft Learn, What is Toolbox in Foundry?: https://learn.microsoft.com/azure/foundry/agents/concepts/toolbox-overview
[^memory]: Microsoft Learn, Create and use memory in Foundry Agent Service (preview): https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage
