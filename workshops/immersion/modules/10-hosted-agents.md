---
title: "10 Hosted agents with skills"
sidebar_label: "10 Hosted agents"
sidebar_position: 10
description: Package Agent Framework agents as Foundry hosted agents, compare the Invocations and Responses protocols, and add Foundry skills and a toolbox.
---

# 10 Hosted agents with skills

**Day 2 · 75 minutes · demo and hands-on**

:::caution[Cloud deployment is paused until the update]
The hosted-agent samples in the repo declare hosted-agent **protocol 1.0.0**. That version is no longer supported and the platform blocks requests to agents that use it.[^migrate] Until the update ships, run the samples **locally** with `test_local.py` and walk through the deployment steps without running them.
:::

## Learning objectives

- Explain what a **hosted agent** is: your agent code, run and scaled by Foundry in an isolated runtime with its own identity.[^hosted-concept]
- Choose between the **Invocations** protocol (one structured request, one structured response) and the **Responses** protocol (multi-turn, streaming, model-directed tools).[^hosted-readme]
- Create, list and download **Foundry skills** with the SDK, and bundle skills with a hosted agent.
- Use a **Foundry Toolbox** from a hosted agent.
- Know the `azd` commands that deploy, invoke and inspect a hosted agent.

## What you build

A skills-based credit-risk and AML-compliance hosted agent (notebook 10), and two employee-benefits hosted agents, one per protocol.

| File | What it shows |
|---|---|
| [`azure-ai-agents/10-hosted-agent-with-skills.ipynb`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/azure-ai-agents/10-hosted-agent-with-skills.ipynb) | Author credit-risk and compliance-screening skills, manage them with the SDK, generate a hosted agent project on `ResponsesHostServer`, deploy, test, clean up |
| [`hosted-agents/README.md`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/hosted-agents/README.md) | Protocol comparison, local run, deploy steps, troubleshooting |
| [`hosted-agents/benefits-review-invocations/main.py`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/hosted-agents/benefits-review-invocations/main.py) | Invocations protocol: paste a benefits program, get a structured review |
| [`hosted-agents/benefits-advisor-responses/main.py`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/hosted-agents/benefits-advisor-responses/main.py) | Responses protocol with a toolbox (web search, Code Interpreter) and two bundled skills |

## How it works

**Prompt agent or hosted agent?** A prompt agent (modules 01–05) is a definition that Foundry runs for you. A hosted agent is *your code*, for example an Agent Framework agent or workflow, packaged and run by Foundry with its own identity, scaling and session management. Use it when you need custom orchestration, code-defined tools or a framework of your choice.[^hosted-concept]

**Same agent, different host server.** Both repo samples build the agent the same way (`FoundryChatClient` to `Agent`); only the host server differs. `InvocationsHostServer` exposes a single structured request and response with no streaming and no tool use, which suits batch and API-to-API work. `ResponsesHostServer` exposes an OpenAI-compatible, streaming, multi-turn endpoint where the model decides when to call tools.[^hosted-readme]

**Skills and toolbox.** Notebook 10 creates skills as Foundry resources with `beta.skills` (create from inline content or files, list, download, delete) and uses a `SkillsProvider` in the generated agent.[^nb10] The advisor sample embeds `skills/<name>/SKILL.md` into its instructions at startup and can call a Foundry toolbox containing web search and Code Interpreter; the toolbox is created by a small script that is shared with module 14.[^hosted-readme][^toolbox-script]

**Source-code deployment.** The repo deploys from source: Foundry uploads a ZIP, restores the pinned Python dependencies remotely and starts the runtime, so no container registry or local Docker build is needed. A `Dockerfile` is included for the container-based alternative.[^hosted-readme][^deploy-code]

```mermaid
flowchart LR
  subgraph Code["Your code"]
    AG["FoundryChatClient → Agent"] --> HS1[InvocationsHostServer]
    AG --> HS2[ResponsesHostServer]
  end
  HS1 --> F1["Hosted agent: benefits-review (Invocations)"]
  HS2 --> F2["Hosted agent: benefits-advisor (Responses)"]
  F2 --> TB[Foundry Toolbox: web search, Code Interpreter]
  F2 --> SK[Skills: cost analysis, regulatory guidance]
```

## Steps

**Run locally (works today).** From the repo root, with the workshop virtual environment active:[^hosted-readme]

```bash
python hosted-agents/benefits-review-invocations/test_local.py
python hosted-agents/benefits-advisor-responses/test_local.py
```

Then work through notebook 10 sections 1–4 and 6 (author skills, manage them with the SDK, generate the project, test the skills locally).

**Deploy (walk through; resumes after the update).** The repo documents these steps:[^hosted-readme]

1. Sign in and install the extension:

   ```powershell
   az login
   az account set --subscription $SubscriptionId
   azd config set auth.useAzCliAuth true
   azd extension install azure.ai.agents
   ```

2. Provision the advisor's toolbox and skills:

   ```powershell
   $env:TOOLBOX_NAME = "agent-tools"
   python AgentOps/src/tools/toolbox_config.py
   python hosted-agents/benefits-advisor-responses/provision_skills.py
   ```

3. Initialize and deploy each agent from its folder, for example:

   ```powershell
   Push-Location hosted-agents/benefits-review-invocations
   azd ai agent init --no-prompt --project-id $ProjectResourceId --agent-name benefits-review-invocations --model-deployment gpt-5.4-mini --protocol invocations --deploy-mode code --runtime python_3_14 --entry-point main.py --dep-resolution remote_build
   azd up
   Pop-Location
   ```

4. Wait until the new version is **active**, then test with the sample payloads in the per-agent READMEs or the portal playground.
5. Clean up with notebook 10 sections 8–9 (delete skills and the hosted agent).

The deploying identity needs **Foundry Project Manager** on the project; see [Prerequisites and setup](../prerequisites.md).

## FSI angle

The repo's samples use an employee-benefits domain. In an insurance setting, **Fabrikam Insurance** brokers use the same two shapes: a batch **review** agent (Invocations) that scores a client's group-benefits program against benchmarks and returns structured gaps, and an interactive **advisor** agent (Responses) that answers broker questions, runs cost projections in Code Interpreter and checks recent market trends through web search. The regulatory-guidance skill is owned by Fabrikam's compliance team and versioned separately from the agent code.

:::note[Coming in the Ignite 2026 update]
Hosted agents are now generally available.[^s-brk240][^hosted-blog] The update will:

- Move both samples and notebook 10 to **protocol 2.0.0**, which also lets one session safely serve several users with per-user identity, and to the current agent-server packages.[^migrate][^isolate]
- Replace `agent.yaml` and `agent.manifest.yaml` with the single **`azure.yaml`** configuration the current `azd` extension expects.[^migrate]
- Use the Agent Framework **`FoundryToolbox`** integration instead of hand-wired MCP calls to the toolbox.[^af-toolbox]
- Add **egress controls**, so the agent can reach only the domains it needs, and cover deploying from your own container registry with Foundry Toolkit for VS Code.[^hosted-blog][^own-registry]
- Recast the benefits samples as a Fabrikam Insurance group-benefits broker assistant, and fold in additional topic-pipeline material from a related benefits sample.

For a full walkthrough today, see the [BRK240 agent platform lab](/labs/w1-brk240-agent-platform-demo).
:::

## Check your understanding

1. A partner system sends one benefits program and expects one JSON review back. Which protocol fits?

   <details><summary>Answer</summary>Invocations: a single structured request and response, no streaming or model-directed tools.</details>

2. Why does the repo's deployment not need Azure Container Registry?

   <details><summary>Answer</summary>It uses source-code deployment: Foundry uploads a ZIP of the code, restores dependencies remotely and runs it. The container path is an alternative.</details>

3. What must change before these samples deploy on today's platform?

   <details><summary>Answer</summary>The hosted protocol version must move from 1.0.0 to 2.0.0 (with the matching agent-server packages), and the configuration should move to a single <code>azure.yaml</code>.</details>

[^migrate]: Microsoft Learn, Migrate hosted agents to the latest version: https://learn.microsoft.com/azure/foundry/agents/how-to/migrate-hosted-agent-preview
[^hosted-concept]: Microsoft Learn, Hosted agents in Foundry Agent Service: https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents
[^hosted-readme]: Repo `hosted-agents/README.md`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/hosted-agents/README.md
[^nb10]: `azure-ai-agents/10-hosted-agent-with-skills.ipynb`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/azure-ai-agents/10-hosted-agent-with-skills.ipynb
[^toolbox-script]: Repo `AgentOps/src/tools/toolbox_config.py`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/AgentOps/src/tools/toolbox_config.py
[^deploy-code]: Microsoft Learn, Deploy a hosted agent from source code: https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-code
[^s-brk240]: Ignite 2026 session BRK240, "Build and scale the next generation of AI agents in Microsoft Foundry": https://ignite.microsoft.com/en-US/sessions/BRK240
[^hosted-blog]: Microsoft Foundry Blog, "Hosted agents in Foundry Agent Service at Ignite 2026": https://devblogs.microsoft.com/foundry/hosted-agents-foundry-agent-service-ignite-2026/
[^isolate]: Microsoft Learn, Isolate hosted agent sessions per user: https://learn.microsoft.com/azure/foundry/agents/how-to/isolate-sessions-per-user
[^af-toolbox]: Microsoft Learn (Agent Framework), Microsoft Foundry Toolbox: https://learn.microsoft.com/agent-framework/integrations/by-component/tools/foundry-toolbox
[^own-registry]: Azure Updates, "Generally Available: Deploy hosted agents from your own container registry in Foundry Toolkit for VS Code": https://azure.microsoft.com/updates?id=581478
