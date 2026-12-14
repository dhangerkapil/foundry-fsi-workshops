---
title: "08 Claude Agent SDK"
sidebar_label: "08 Claude Agent SDK"
sidebar_position: 8
---

# 08 Claude Agent SDK

**Duration:** 125 minutes · **Notebooks:** 30–33 · **SDK:** `claude-agent-sdk` · **Runs:** your machine, through the Claude Code harness, against the Foundry inference endpoint[^1]

## Learning objectives

1. Run the Claude Agent SDK against Claude on Foundry and explain the harness's cold and warm cost.
2. Keep a streaming session with `ClaudeSDKClient` and expose domain data through in-process MCP tools.
3. Govern the runtime with permission modes, `can_use_tool`, and PreToolUse and PostToolUse hooks, and know what working-directory and sandbox settings don't protect.
4. Resume and fork sessions, define subagents with their own tool limits, and load skills and plugins explicitly.[^2]

## What you build

A governed, read-only KYC and fraud case-review agent that runs the Claude Code harness as a library, with narrow MCP tools, an explicit permission policy and a bounded budget.

## Notebooks and files

| Notebook | What it covers | Time |
| --- | --- | --- |
| [30-agent-sdk-on-foundry.ipynb](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/08-claude-agent-sdk/30-agent-sdk-on-foundry.ipynb) | Agent SDK on Foundry and the harness cost | 30 min |
| [31-custom-tools-and-mcp.ipynb](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/08-claude-agent-sdk/31-custom-tools-and-mcp.ipynb) | Streaming client and in-process MCP tools | 30 min |
| [32-permissions-and-hooks.ipynb](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/08-claude-agent-sdk/32-permissions-and-hooks.ipynb) | Permissions, hooks and sandbox boundaries | 35 min |
| [33-sessions-and-subagents.ipynb](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/08-claude-agent-sdk/33-sessions-and-subagents.ipynb) | Sessions, plugins and subagents | 30 min |

Supporting files: [src/fsi_workshop/agent_sdk_demos.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/src/fsi_workshop/agent_sdk_demos.py), [src/fsi_workshop/auth.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/src/fsi_workshop/auth.py#L94-L127) (`agent_sdk_env()`), and [docs/09-agent-sdk.md](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/docs/09-agent-sdk.md).

## How it works

**A harness, not an API call.** The Claude Agent SDK is the harness behind Claude Code, usable as a library. It brings its own loop, tools, permissions and sessions, and it still runs on your laptop against the same Foundry inference endpoint as modules 01–07.[^3]

**How the notebooks sign in today.** The Messages API notebooks use a refreshing token provider. The Agent SDK notebooks call `agent_sdk_env()`, which sets `ANTHROPIC_BASE_URL` and mints a static `ANTHROPIC_AUTH_TOKEN` that expires in roughly an hour, so you call it shortly before each session. It also pins the harness's small, fast model to the Opus deployment, because the reference tenant had no Haiku deployment and the harness otherwise defaults to a Haiku name.[^4]

**Cold starts are expensive.** The harness ships a large system prompt and tool schema on every cold session. Measured in the repo: about $0.11 for a cold Opus session against about $0.01 warm in the same directory, roughly fifteen times apart. The cache that makes the warm session cheap lasts five minutes.[^3] Use the harness when you need sessions, tools, permissions or subagents, not for one-shot prompts.[^5]

**Governance in the runtime.** Permission modes, a `can_use_tool` callback and PreToolUse and PostToolUse hooks decide what the agent may do. `cwd`, `add_dirs` and sandbox settings bound the local context but aren't an operating-system security boundary. The repo rejects `bypassPermissions`, because governance teams reject that pattern.[^6]

**Sessions, subagents and skills.** Sessions can be resumed and forked, but token lifetime still applies. Subagents are separate definitions with their own instructions and tool limits. Setting `setting_sources` controls which user, project or local settings load; filesystem skills are found only at `.claude/skills/<name>/SKILL.md`, and a skill anywhere else fails silently.[^7][^3]

```mermaid
flowchart LR
    NB["Notebook"] --> SDK["Claude Agent SDK<br/>(bundled Claude Code harness)"]
    SDK -->|"permission policy and hooks"| T["In-process MCP tools<br/>(read-only case data)"]
    SDK -->|"Messages API"| F["Claude on Foundry"]
    SDK --> S["Sessions, subagents,<br/>skills, plugins"]
```

## Steps

1. Run `30-agent-sdk-on-foundry.ipynb`: print the SDK code, run one bounded `query()` and read the reported usage and cost.
2. Run `31-custom-tools-and-mcp.ipynb`: open a `ClaudeSDKClient` session, expose one read-only fraud-alert tool as an in-process MCP server, and inspect `get_context_usage()`.
3. Run `32-permissions-and-hooks.ipynb`: read the policy callback and hooks, then run a case review that keeps writes and shell commands outside the happy path.
4. Run `33-sessions-and-subagents.ipynb`: build the resume and fork options, an `AgentDefinition` subagent and a plugin config, and load a `SKILL.md` explicitly.[^2]

Keep the segment continuous and stagger starts: simultaneous cold starts are where room capacity runs out.[^3]

## FSI angle

Woodgrove Bank wants an analyst assistant that reviews a prepared KYC or fraud case file, drafts a credit memo or case note, and never writes outside its workspace. The permission policy allows reads, hooks log every tool call, and subagents get only the tools they need. A Proseware Securities surveillance team could reuse the same structure to draft trade-surveillance alert narratives for an analyst to sign off.

:::note[Coming in the Ignite 2026 update]
- **Simpler, longer-lived sign-in.** The notebooks will switch to Foundry's native integration: set `CLAUDE_CODE_USE_FOUNDRY=1` and `ANTHROPIC_FOUNDRY_RESOURCE`, sign in with `az login`, and the harness uses your Azure CLI session with Microsoft Entra ID, with no captured token to expire.[^8] The repo's own hosted Agent SDK container already uses this path.[^9]
- The Opus, Sonnet and Haiku tiers will map to the 5.5 models through `ANTHROPIC_DEFAULT_OPUS_MODEL`, `ANTHROPIC_DEFAULT_SONNET_MODEL` and `ANTHROPIC_DEFAULT_HAIKU_MODEL`, and the cold and warm costs will be re-measured.[^8]
- A new page on **Claude Code on Foundry in CI**: Microsoft Learn documents running Claude Code in GitHub Actions against Foundry.[^8]
- A "choose your stack" overview comparing the Messages API, the Agent SDK, Agent Framework and Foundry hosted agents, following the Ignite 2026 guidance on Claude agent stacks.[^10]
:::

## Check your understanding

1. An Agent SDK session that worked in the morning fails with `401` after lunch. What is the likely cause in the current notebooks?

   <details><summary>Answer</summary>

   The static `ANTHROPIC_AUTH_TOKEN` minted by `agent_sdk_env()` expired after about an hour. Call the helper again before the session. The update removes this by using the native Foundry integration with your Azure CLI sign-in.

   </details>

2. Why can a single cold Agent SDK session exhaust a small deployment's per-minute input budget?

   <details><summary>Answer</summary>

   The harness sends a large system prompt and tool schema on a cold start, tens of thousands of input tokens, which can exceed a 20,000 input-tokens-per-minute allocation on its own.

   </details>

3. You put a skill in `skills/credit-memo/SKILL.md` and the agent never uses it. Why?

   <details><summary>Answer</summary>

   The SDK discovers project skills only at `.claude/skills/<name>/SKILL.md`. Anywhere else it fails silently and the model falls back to general knowledge.

   </details>

[^1]: Repo [08-claude-agent-sdk/README.md](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/08-claude-agent-sdk/README.md).
[^2]: Repo notebook sources in [notebooks_src/08-claude-agent-sdk/](https://github.com/dhangerkapil/foundry-claude-workshop/tree/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/08-claude-agent-sdk).
[^3]: Repo [README.md](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/README.md) (Repository structure; The capacity problem, stated plainly; Claude capability coverage).
[^4]: Repo [src/fsi_workshop/auth.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/src/fsi_workshop/auth.py#L94-L127).
[^5]: Repo [notebooks_src/08-claude-agent-sdk/30-agent-sdk-on-foundry.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/08-claude-agent-sdk/30-agent-sdk-on-foundry.py).
[^6]: Repo [notebooks_src/08-claude-agent-sdk/32-permissions-and-hooks.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/08-claude-agent-sdk/32-permissions-and-hooks.py).
[^7]: Repo [notebooks_src/08-claude-agent-sdk/33-sessions-and-subagents.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/08-claude-agent-sdk/33-sessions-and-subagents.py).
[^8]: Microsoft Learn, [Configure Claude Code for Microsoft Foundry](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/configure-claude-code) (Authenticate with Foundry; Configure Claude Code for Foundry; GitHub Actions).
[^9]: Repo [src/hosted_agents/fsi-claude-agent-sdk/main.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/src/hosted_agents/fsi-claude-agent-sdk/main.py#L32-L82).
[^10]: Microsoft Ignite 2026, [THRSP1157: Building agents with Claude in Foundry: Choosing your stack](https://ignite.microsoft.com/en-US/sessions/THRSP1157).
