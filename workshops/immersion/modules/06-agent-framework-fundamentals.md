---
title: "06 Agent Framework fundamentals"
sidebar_label: "06 Agent Framework fundamentals"
sidebar_position: 6
description: Build Foundry-backed agents in code with Microsoft Agent Framework, including function tools, hosted tools, MCP, multi-turn sessions and skills.
---

# 06 Agent Framework fundamentals

**Day 2 · 90 minutes · hands-on**

## Learning objectives

- Create an agent in code with Microsoft Agent Framework's `FoundryChatClient` and `as_agent()`.
- Give it **function tools** written in Python, and the Foundry-hosted Code Interpreter, File Search, Web Search and MCP tools.
- Keep a multi-turn conversation in an `AgentSession`.
- Package reusable know-how as **skills**, both file-based (`SKILL.md`) and defined in code.

## What you build

A set of banking and investment agents, each adding one capability, ending with an FSI agent that combines a credit-risk calculator skill and a compliance-checker skill.

| Notebook | Focus | Scenario |
|---|---|---|
| [`1-azure-ai-basic`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/agents/azure-ai-agents/1-azure-ai-basic.ipynb) | Client, agent, streaming and non-streaming runs | Financial advisor |
| [`2-azure-ai-with-explicit-settings`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/agents/azure-ai-agents/2-azure-ai-with-explicit-settings.ipynb) | Explicit endpoint and model settings | Investment portfolio advisor |
| [`3-azure-ai-with-existing-ai-agent`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/agents/azure-ai-agents/3-azure-ai-with-existing-ai-agent.ipynb) | Pattern for a persistent advisor agent (the text describes an older provider API; the code uses `as_agent`) | Financial advisor |
| [`4-azure-ai-with-function-tools`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/agents/azure-ai-agents/4-azure-ai-with-function-tools.ipynb) | Tools on the agent, on the run, or both | Banking operations |
| [`5-azure-ai-with-code-interpreter`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/agents/azure-ai-agents/5-azure-ai-with-code-interpreter.ipynb) | Code Interpreter | Loan amortization, portfolio analysis |
| [`6-azure-ai-with-file-search`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/agents/azure-ai-agents/6-azure-ai-with-file-search.ipynb) | File Search over an uploaded policy file | Loan policy Q&A |
| [`7-azure-ai-with-web-search`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/agents/azure-ai-agents/7-azure-ai-with-web-search.ipynb) | Web Search | Market research |
| [`8-azure-ai-with-hosted-mcp`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/agents/azure-ai-agents/8-azure-ai-with-hosted-mcp.ipynb) | MCP with a user-approval handler | Documentation lookup |
| [`9-azure-ai-with-existing-multi-turn-thread`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/agents/azure-ai-agents/9-azure-ai-with-existing-multi-turn-thread.ipynb) | Multi-turn `AgentSession` | Loan application |
| [`skills/1-agent-with-skills`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/skills/1-agent-with-skills.ipynb) | File-based and code-defined skills | Credit risk and transaction compliance |

Live in class: 1, 4, 8, 9 and the skills notebook. The others are short variations for self-paced practice.

## How it works

**Why a framework as well as the service?** Module 01 defined agents *in* Foundry. Agent Framework is Microsoft's open-source SDK for building agents and multi-agent workflows *in your code*, in Python or .NET, while still using Foundry models and tools.[^af-overview][^af-readme] You get ordinary Python control flow, unit tests and middleware, which later modules rely on.

**Client, then agent.** Every notebook starts with `FoundryChatClient(credential=...)`, which reads `FOUNDRY_PROJECT_ENDPOINT` and `FOUNDRY_MODEL` from `.env`, then calls `client.as_agent(name=..., instructions=..., tools=[...])`.[^nb1][^env]

**Two kinds of tools.** *Function tools* are plain Python functions with type annotations; the framework turns them into tool schemas and runs them in your process.[^nb4] *Hosted tools* (`CodeInterpreterTool`, `FileSearchTool`, `WebSearchTool`, the Foundry MCP tool) run inside Foundry.[^nb5][^nb7][^nb8] Notebook 4 shows that tools can be attached to the agent, passed to a single run, or both.

**Sessions carry the conversation.** An `AgentSession` holds the history so follow-up turns have context, as notebook 9 shows with a multi-step loan conversation.[^nb9]

**Skills are packaged instructions plus optional scripts.** A skill is a folder with a `SKILL.md` (and optional references or scripts) or an inline `Skill` defined in code. A `SkillsProvider` advertises the available skills and loads one only when the agent needs it, which keeps the prompt small.[^skills]

```mermaid
flowchart LR
  C[FoundryChatClient] --> A["as_agent()"]
  A --> FT[Function tools: Python in your process]
  A --> HT[Hosted tools: Code Interpreter, File Search, Web Search, MCP]
  A --> SP[SkillsProvider: credit-risk, compliance]
  A --> S[AgentSession: multi-turn history]
```

## Steps

1. Confirm `FOUNDRY_MODEL` is set in `.env`; without it the Agent Framework notebooks fail with "Model is required".[^env]
2. Run notebooks 1 to 9 in `agent-framework/agents/azure-ai-agents/` in order (live or self-paced as above).
3. Run `agent-framework/skills/1-agent-with-skills.ipynb`: load the file-based credit-risk skill from `fsi-skills/`, define the transaction-compliance skill in code, then combine both in one agent.

:::tip
Notebook 6 (File Search) has been the most fragile notebook in this folder because it uploads files through an older client library. If it fails in your environment, run the Foundry Agent Service version (`azure-ai-agents/3-file-search.ipynb`) instead.
:::

## FSI angle

**Proseware Credit Union** wants its lending assistant to call internal Python functions for rate quotes and eligibility rules (function tools), use Code Interpreter for amortization schedules, and follow the credit union's own credit-risk method. The method lives in a `SKILL.md` maintained by the credit-risk team and reviewed like any other policy document, so analysts change the method without touching agent code.

:::note[Coming in the Ignite 2026 update]
The update will move these notebooks to the current Agent Framework release, which no longer needs pre-release installs, and the current Foundry integration package.[^af-pypi] It will retire the last calls to the classic Agents API in notebooks 5 and 6 (classic agents are deprecated and retire on 31 March 2027),[^classic] merge the three near-identical "basic" notebooks into one, and update the explanatory text to the current class names.
:::

## Check your understanding

1. What is the practical difference between a function tool and a hosted tool?

   <details><summary>Answer</summary>A function tool is your Python code, run in your process with your credentials. A hosted tool (Code Interpreter, File Search, Web Search, MCP) runs inside Foundry; you configure it but don't execute it.</details>

2. Why load skills through a `SkillsProvider` instead of pasting them into the instructions?

   <details><summary>Answer</summary>The provider only loads a skill's full content when the agent needs it, keeping the prompt short, and it lets domain teams own and version the skill files separately from agent code.</details>

3. Which notebook would you use to show a loan application conversation that spans several turns?

   <details><summary>Answer</summary>Notebook 9, which keeps the conversation in an <code>AgentSession</code>.</details>

[^af-overview]: Microsoft Learn, Microsoft Agent Framework overview: https://learn.microsoft.com/agent-framework/overview/agent-framework-overview
[^af-readme]: Repo `agent-framework/README.md`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/README.md
[^nb1]: `agent-framework/agents/azure-ai-agents/1-azure-ai-basic.ipynb`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/agents/azure-ai-agents/1-azure-ai-basic.ipynb
[^env]: Repo `.env.example` (Agent Framework section): https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/.env.example
[^nb4]: `agent-framework/agents/azure-ai-agents/4-azure-ai-with-function-tools.ipynb`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/agents/azure-ai-agents/4-azure-ai-with-function-tools.ipynb
[^nb5]: `agent-framework/agents/azure-ai-agents/5-azure-ai-with-code-interpreter.ipynb`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/agents/azure-ai-agents/5-azure-ai-with-code-interpreter.ipynb
[^nb7]: `agent-framework/agents/azure-ai-agents/7-azure-ai-with-web-search.ipynb`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/agents/azure-ai-agents/7-azure-ai-with-web-search.ipynb
[^nb8]: `agent-framework/agents/azure-ai-agents/8-azure-ai-with-hosted-mcp.ipynb`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/agents/azure-ai-agents/8-azure-ai-with-hosted-mcp.ipynb
[^nb9]: `agent-framework/agents/azure-ai-agents/9-azure-ai-with-existing-multi-turn-thread.ipynb`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/agents/azure-ai-agents/9-azure-ai-with-existing-multi-turn-thread.ipynb
[^skills]: `agent-framework/skills/README.md` and `1-agent-with-skills.ipynb`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/agent-framework/skills/README.md
[^af-pypi]: PyPI, agent-framework: https://pypi.org/project/agent-framework/
[^classic]: Microsoft Learn, Threads, runs, and messages (classic): https://learn.microsoft.com/azure/foundry-classic/agents/concepts/threads-runs-messages
