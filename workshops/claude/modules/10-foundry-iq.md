---
title: "10 Claude with Foundry IQ (coming soon)"
sidebar_label: "10 Foundry IQ (coming soon)"
sidebar_position: 10
---

# 10 Claude with Foundry IQ (coming soon)

:::info[Planned module]
This module is planned for the Ignite 2026 update and has no notebooks yet. This page describes what it will teach and why.
:::

## What it will teach

How to give a Claude agent grounded, cited answers over a governed knowledge base, instead of hand-built retrieval. You will:

1. Create a Foundry IQ knowledge base with knowledge sources over synthetic policy and procedure documents.
2. Connect the knowledge base to a Claude prompt agent in Foundry Agent Service through its MCP endpoint, directly or through a Toolbox.
3. Write agent instructions that make the agent call the knowledge base and cite what it retrieved, and say "I don't know" when the answer isn't there.
4. Inspect the retrieval metadata and citations, and test permission-aware results.

## Why it matters

**Claude has no embeddings model.** The repo's current answer is to pair Claude with a separate embeddings deployment; its retrieval module is designed but not built.[^1] Azure AI Search is now Foundry IQ. It provides knowledge bases made of knowledge sources, with agentic retrieval that uses a model to plan queries, select sources, run parallel searches and return extractive results with citations.[^2]

**Permissions travel with the answer.** Foundry IQ can synchronise access-control lists for supported sources, honour Microsoft Purview sensitivity labels and run queries under the caller's Microsoft Entra identity, so agents return only content the user may see.[^2] For a bank, that is the difference between a helpful branch assistant and a data-leak incident.

**Agents consume it over MCP.** Foundry Agent Service connects to a knowledge base through an MCP tool, and Microsoft Learn recommends instructions that require the knowledge-base tool and citations.[^3] A Toolbox can bundle Foundry IQ with other tools behind one MCP endpoint.[^4]

```mermaid
flowchart LR
    U["Branch staff question"] --> A["Claude prompt agent"]
    A -->|"MCP: knowledge_base_retrieve"| KB["Foundry IQ knowledge base"]
    KB --> S1["Lending policy"]
    KB --> S2["AML procedures manual"]
    KB -->|"references and citations"| A
    A --> R["Cited answer or 'I don't know'"]
```

The planned pattern keeps Claude as the **agent that consumes** the knowledge base. Whether a Claude model can also serve as the knowledge base's query-planning model is unverified and will be tested before the module is published.

## FSI angle

Woodgrove Bank's branch staff ask policy questions such as "what documents do I need for a sole-trader account?" The agent answers only from the lending policy and AML manual in the knowledge base, cites the paragraph it used, and says it doesn't know when the documents are silent. Staff without access to a restricted procedure never see it in an answer.

## Related

- Lab: [BRK300: Building agentic retrieval, from DIY to Foundry IQ](/labs/w2-brk300-agentic-retrieval)
- Lab: [LTG1185: Build an AI customer support agent](/labs/w1-ltg1185-support-agent) (Foundry IQ knowledge base in a Toolbox)
- Earlier modules: [04 Documents and citations](./04-documents-and-citations.md), [09 Foundry Agent Service](./09-foundry-agent-service.md)

## Check your understanding

1. Why not just use the repo's current approach of a separate embeddings deployment?

   <details><summary>Answer</summary>

   It works, but you build and maintain chunking, embedding, ranking, citations and permission filtering yourself. Foundry IQ provides those as a managed knowledge base with agentic retrieval and query-time permission enforcement.

   </details>

2. The agent answers without citations. What should you check?

   <details><summary>Answer</summary>

   That the agent has the MCP tool and the retrieve tool is allowed, that the instructions require using the knowledge base and citing sources, and that the knowledge base actually contains retrievable content.

   </details>

[^1]: Repo [README.md](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/README.md) (Workshop scope and boundaries; Claude capability coverage).
[^2]: Microsoft Learn, [What is Foundry IQ?](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-foundry-iq) (Capabilities).
[^3]: Microsoft Learn, [Connect a Foundry IQ knowledge base to Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/foundry-iq-connect).
[^4]: Microsoft Learn, [Connect agents to Model Context Protocol servers: Use Foundry Toolboxes as MCP endpoints](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/model-context-protocol#use-foundry-toolboxes-as-mcp-endpoints).
