---
title: "14 AgentOps: GitOps for agents"
sidebar_label: "14 AgentOps"
sidebar_position: 14
description: Treat an agent's prompts, configuration, tools and infrastructure as code, with validation, automated deployment, promotion gates and rollback in GitHub Actions.
---

# 14 AgentOps: GitOps for agents

**Day 2 · 30 minutes · walkthrough (local tests are hands-on)**

:::caution[Cloud deployment is paused until the update]
The pipeline deploys a hosted agent, and the hosted-agent samples currently declare a protocol version the platform no longer accepts (see [module 10](./10-hosted-agents.md)). Run the local validation and tests below, and treat the deploy and rollback workflows as a reference design until the update ships.
:::

## Learning objectives

- Explain why prompts, tool definitions and model settings need the same change control as application code.
- Read a GitOps pipeline for an agent: **validate** on pull request, **build and deploy** on merge, **promote** through environment approval gates, and **roll back** to a known-good version.
- Keep a Foundry toolbox definition as code ("toolbox-as-code").
- Run the offline validation and unit tests locally.

## What you build

Nothing new in Azure today; you run the validation and tests for an "Employee Benefits Concierge" hosted agent and walk through its pipeline.

| Path | What it is |
|---|---|
| [`AgentOps/README.md`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/AgentOps/README.md) | Pipeline overview, activation steps, required secrets and variables |
| [`AgentOps/docs/architecture.md`](https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/AgentOps/docs/architecture.md) | Architecture of the pipeline and runtime |
| [`AgentOps/src/`](https://github.com/dhangerkapil/agentic-ai-immersion/tree/6901eb9c62d021f000664adbbd8cd69015284eb7/AgentOps/src) | `agents/agent.py` and `agent_config.json`, `prompts/system.txt` and `instructions.txt`, `tools/toolbox_config.py` |
| [`AgentOps/infra/`](https://github.com/dhangerkapil/agentic-ai-immersion/tree/6901eb9c62d021f000664adbbd8cd69015284eb7/AgentOps/infra) | Bicep for the model deployment, with dev, test and prod parameter files |
| [`AgentOps/tests/`](https://github.com/dhangerkapil/agentic-ai-immersion/tree/6901eb9c62d021f000664adbbd8cd69015284eb7/AgentOps/tests) | Unit, integration and smoke tests |
| [`AgentOps/.github/workflows/`](https://github.com/dhangerkapil/agentic-ai-immersion/tree/6901eb9c62d021f000664adbbd8cd69015284eb7/AgentOps/.github/workflows) | `validate.yml`, `build-deploy.yml`, `rollback.yml` |

## How it works

**Everything that changes behavior is in Git.** Prompts are plain text files, agent settings are a JSON file, the toolbox is created by a versioned Python script, and the model deployment is Bicep. A change to any of them goes through a pull request and review.[^readme]

**The pipeline.** `validate.yml` runs on every pull request: it validates the config and prompts and runs unit tests. `build-deploy.yml` runs on merge: it builds the image once, deploys to dev and runs a smoke test. Promotion to test and prod reuses the same image tag behind GitHub environment approval gates. `rollback.yml` is run by hand to redeploy a previous known-good tag.[^readme]

**No stored passwords.** The workflows sign in to Azure with OpenID Connect federation, and the agent uses managed identity at run time.[^readme][^oidc]

```mermaid
flowchart LR
  PR[Pull request] --> V[validate.yml: config, prompts, unit tests]
  V --> M[Merge]
  M --> B[build-deploy.yml: build once]
  B --> D[Deploy to dev + smoke test]
  D --> G1{Approval gate}
  G1 --> T[Test]
  T --> G2{Approval gate}
  G2 --> P[Prod]
  P -.-> RB[rollback.yml: redeploy known-good tag]
```

## Steps

Run locally from `AgentOps/` with the workshop virtual environment active:[^readme]

```bash
python scripts/validate_agent.py     # config + prompt validation (offline)
pytest tests/unit -v                  # unit tests (offline)
python scripts/smoke_test.py          # builds the agent + one live turn (needs az login)
```

Or, as in the repo's main README:[^main-readme]

```powershell
cd AgentOps
pip install -r requirements.txt
python -m pytest tests/unit tests/integration -q
```

To activate the pipeline in your own fork, the repo documents these steps: copy the workflows to the repository root (GitHub Actions only runs workflows from the root `.github/workflows/`), set up OIDC federated sign-in, add the `AZURE_CLIENT_ID`, `AZURE_TENANT_ID`, `AZURE_SUBSCRIPTION_ID` secrets and a `FOUNDRY_PROJECT_DEV` variable, then open a pull request.[^readme]

```bash
cp AgentOps/.github/workflows/*.yml .github/workflows/
```

## FSI angle

At **Woodgrove Bank**, a change to the servicing agent's system prompt is a change to customer-facing behavior, so it follows the bank's change-management policy. The prompt change is a pull request reviewed by the product owner and compliance; the validation job checks it against the bank's prompt rules; the deploy job runs the evaluation set from module 11 before promotion; and the approval gate for production is held by the change-advisory board. If a problem appears, `rollback.yml` restores the previous version in minutes, with a full audit trail in Git.

:::note[Coming in the Ignite 2026 update]
The update will rebuild the pipeline on the documented **Azure Developer CLI** path for hosted-agent CI/CD with GitHub OIDC, move the workflows to the repository root so they run as shipped, refresh the Bicep, and add evaluation and guardrail checks as promotion gates.[^cicd][^cicd-quickstart] The agent will move to protocol 2.0.0 and the current toolbox integration, and the scenario will move to financial services.
:::

## Check your understanding

1. Why build the image once and promote the same tag, rather than rebuilding for each environment?

   <details><summary>Answer</summary>So the exact artifact tested in dev and test is what runs in prod. Rebuilding can pull different dependencies and invalidate the earlier testing.</details>

2. Why don't the workflows in `AgentOps/.github/workflows/` run on their own?

   <details><summary>Answer</summary>GitHub Actions only runs workflows from the repository root <code>.github/workflows/</code>. They must be copied there (or <code>AgentOps/</code> used as its own repository).</details>

3. Which parts of an agent should be reviewed in a pull request?

   <details><summary>Answer</summary>Anything that changes behavior: prompts and instructions, model and parameter settings, tool and toolbox definitions, and infrastructure.</details>

[^readme]: Repo `AgentOps/README.md`: https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/AgentOps/README.md
[^main-readme]: Repo README, "Phase 5: AgentOps": https://github.com/dhangerkapil/agentic-ai-immersion/blob/6901eb9c62d021f000664adbbd8cd69015284eb7/README.md#-phase-5-agentops-gitops-for-agents
[^oidc]: Microsoft Learn, Use GitHub Actions to connect to Azure with OpenID Connect: https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect
[^cicd]: Microsoft Learn, Set up CI/CD for hosted agents with the Azure Developer CLI: https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli
[^cicd-quickstart]: Microsoft Learn, Quickstart: Hosted agent CI/CD templates: https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent
