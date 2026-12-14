---
title: "01 Foundry Agent Service: prompt agents and built-in tools"
sidebar_label: "01 Foundry Agent Service"
sidebar_position: 1
description: Create a versioned prompt agent, talk to it through Conversations and Responses, and add Code Interpreter, File Search and Web Search.
---

# 01 Foundry Agent Service: prompt agents and built-in tools

**Day 1 · 105 minutes · hands-on**

## Learning objectives

- Create a **prompt agent** as a versioned resource in a Foundry project and call it through the Conversations and Responses APIs.
- Add **Code Interpreter** so the agent computes answers instead of guessing them.
- Ground answers in your own documents with **File Search** over a vector store.
- Bring in current public information with **Web Search**, with citations.
- Clean up agent versions and vector stores.

## What you build

A financial-services advisor agent, then three variants of it: a loan calculator with Code Interpreter, a banking-policy Q&A agent with File Search, and a market-research agent with Web Search.

| Notebook | Scenario in the repo |
|---|---|
| [`azure-ai-agents/1-basics.ipynb`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/azure-ai-agents/1-basics.ipynb) | Financial services advisor |
| [`azure-ai-agents/2-code-interpreter.ipynb`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/azure-ai-agents/2-code-interpreter.ipynb) | Loan payments, loan comparison, portfolio risk |
| [`azure-ai-agents/3-file-search.ipynb`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/azure-ai-agents/3-file-search.ipynb) | Banking policy document search |
| [`azure-ai-agents/4-web-search.ipynb`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/azure-ai-agents/4-web-search.ipynb) | Financial market research |

## How it works

**A prompt agent is a versioned definition, not a running process.** You create it with `project_client.agents.create_version(...)` and a `PromptAgentDefinition` (model, instructions, tools). Each change creates a new version, so you can roll forward and back and see exactly which instructions produced which answer.[^nb1][^quickstart]

**Conversations hold state; Responses do the work.** The notebook gets an OpenAI-compatible client from the project, creates a conversation with `conversations.create()`, and sends each user turn with `responses.create(...)` pointing at the agent. The conversation keeps the history, so follow-up questions work without you resending earlier turns.[^nb1]

**Tools are declared on the agent and called by the model.** Code Interpreter runs Python in a managed sandbox, which is why it is the right tool for amortization schedules and risk math.[^nb2] File Search uploads documents into a vector store and lets the agent retrieve passages from them; the notebook also covers the storage role and networking the service needs to read your files.[^nb3] Web Search returns live results with citations and replaces the older Bing Grounding tool; the notebook shows the migration.[^nb4][^websearch]

```mermaid
flowchart LR
  U[User question] --> C[Conversation]
  C --> R[responses.create]
  R --> A["Prompt agent (version n)"]
  A -->|calls| CI[Code Interpreter]
  A -->|calls| FS[File Search over vector store]
  A -->|calls| WS[Web Search]
  A --> O[Answer with citations]
```

## Steps

1. Run `1-basics.ipynb`: sign in with `AzureCliCredential`, create the advisor agent with `PromptAgentDefinition`, create a conversation, and ask a series of banking questions with `responses.create`.
2. Run `2-code-interpreter.ipynb`: create the loan calculator agent with `CodeInterpreterTool`, then calculate a loan payment, compare two loans and analyze portfolio risk.
3. Run `3-file-search.ipynb`: generate sample banking documents, create a vector store, create the search agent with `FileSearchTool`, and ask policy questions.
4. Run `4-web-search.ipynb`: create the research agent with `WebSearchTool` and stream answers about current market conditions.
5. Run each notebook's clean-up cell. In several notebooks the agent delete call is commented out; uncomment it if you want the agent removed (see [clean-up](../prerequisites.md#clean-up)).

## FSI angle

**Woodgrove Bank** wants a first-line assistant for branch staff. Fee schedules and product terms live in PDF policy documents that change quarterly, so File Search grounds those answers. Mortgage affordability questions go to Code Interpreter so the numbers are computed, not generated. Web Search is limited to general market context and is switched off for anything that sounds like personalized advice. Each change to the instructions is a new agent version, which gives the bank's model-risk team a clear record of what was live when.

:::note[Coming in the Ignite 2026 update]
The agent pattern in this module is current and stays the same. The update will refresh the pinned SDK versions, review the default model choice, and restore the delete calls so each notebook cleans up after itself.
:::

## Check your understanding

1. Why does the workshop create agents with `create_version` rather than editing one agent in place?

   <details><summary>Answer</summary>Each version is an immutable definition (model, instructions, tools). Versioning lets you compare, roll back and audit exactly which configuration produced a given response, which matters for model-risk and change-management reviews.</details>

2. A user asks the File Search agent a question and it answers "I couldn't access the documents". What should you check first?

   <details><summary>Answer</summary>The storage role and networking. The user (and the project identity) need Storage Blob Data Contributor, and the managed service must be able to reach the project storage account; a private-only account without a reachable private endpoint causes 403 errors.</details>

3. Which tool should answer "What will my monthly payment be on a 30-year loan at 6.5%?" and why?

   <details><summary>Answer</summary>Code Interpreter. It runs real Python, so the amortization math is computed and reproducible rather than produced by the language model.</details>

[^nb1]: `azure-ai-agents/1-basics.ipynb`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/azure-ai-agents/1-basics.ipynb
[^quickstart]: Microsoft Learn, What are prompt agents?: https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents
[^nb2]: `azure-ai-agents/2-code-interpreter.ipynb`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/azure-ai-agents/2-code-interpreter.ipynb
[^nb3]: `azure-ai-agents/3-file-search.ipynb`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/azure-ai-agents/3-file-search.ipynb
[^nb4]: `azure-ai-agents/4-web-search.ipynb`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/azure-ai-agents/4-web-search.ipynb
[^websearch]: Microsoft Learn, Web search tool: https://learn.microsoft.com/azure/foundry/agents/how-to/tools/web-search
