---
title: "00 Setup and preflight"
sidebar_label: "00 Setup and preflight"
sidebar_position: 0
---

# 00 Setup and preflight

**Duration:** 30 minutes · **Runs:** your machine, against the Foundry control plane and one inference call · **Required:** yes, nothing later works without it[^1]

## Learning objectives

1. Authenticate to Microsoft Foundry with Microsoft Entra ID and no API key.
2. Explain why the workshop has no key-based fallback, and what that costs you.
3. Run preflight and read every line of its report.
4. Identify the capacity numbers that decide whether a live class will work.
5. Recognise a leaked-credential failure before it reaches a commit.[^1]

## What you build

A green, secret-free preflight report that proves the identity, roles, Claude deployments, hosting version and class capacity of your environment.

## Files used

- [00-setup/README.md](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/00-setup/README.md) — the lab guide
- [src/fsi_workshop/cli.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/src/fsi_workshop/cli.py) — the `fsi-workshop` command and its checks
- [src/fsi_workshop/auth.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/src/fsi_workshop/auth.py) — token providers and scopes
- [config/models.example.yaml](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/config/models.example.yaml) and [.env.example](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/.env.example)

## How it works

**One authentication path.** You sign in with `az login`. The workshop asks that session for a short-lived Entra bearer token and passes the Anthropic SDK a zero-argument token provider, which the SDK calls on every request, so expiry is handled without refresh code. The reference Foundry account sets `disableLocalAuth: true`, so API keys are refused by the platform, not merely discouraged.[^1] Microsoft Learn documents Entra sign-in for the Claude Messages API endpoint alongside API keys.[^2]

**Why `AzureCliCredential` first.** In a classroom, `DefaultAzureCredential` can silently pick up a stale managed identity or a leftover service principal and produce a `401` that looks like a Foundry problem. The workshop tries the Azure CLI credential first, so the identity in the report is the one the learner just signed in as.[^1]

**Why preflight fails on a stray key.** `ANTHROPIC_FOUNDRY_AUTH_TOKEN` and `ANTHROPIC_FOUNDRY_API_KEY` take precedence over the Azure credential chain in the Anthropic SDK. A stray value means your code stops exercising keyless auth while still appearing to work.[^3]

**Capacity is a design input.** Foundry enforces three independent Claude limits: requests per minute, uncached input tokens per minute and output tokens per minute.[^4] Preflight runs the arithmetic for your class size and treats insufficient headroom as a failure.[^3]

```mermaid
flowchart LR
    A["Learner workstation<br/>fsi-workshop CLI"] -->|"az login"| B["Microsoft Entra ID"]
    B -->|"bearer token"| A
    A -->|"POST /anthropic/v1/messages"| C["Microsoft Foundry"]
    C -->|"RBAC check"| D["Claude deployment"]
    D -->|"response and usage"| A
    C -.->|"local auth disabled"| E["no API-key path"]
```

## Steps

1. Create a virtual environment and install all four extras: `pip install -e ".[dev,notebooks,agent-sdk,agents]"`.
2. Sign in: `az login --tenant <your tenant guid>` and `az account set --subscription <your subscription guid>`.
3. Copy `.env.example` to `.env` and `config/models.example.yaml` to `config/models.yaml`, then edit both.
4. Validate offline: `fsi-workshop validate-config`.
5. Run `fsi-workshop preflight --class-size 12` with your real class size.
6. Read every line, especially the **hosting version**, the **capacity** lines and any `[warn]`.
7. Failure injection: set `ANTHROPIC_API_KEY` to a dummy value, point a role at a deployment that doesn't exist, and set both `resource` and `base_url`. Watch preflight name each problem, then revert.[^1]

## FSI angle

Woodgrove Bank's architecture review board has approved a time-boxed proof of concept for Claude on Foundry. Before any analytics team writes a prompt, the platform engineer has to show the environment is sound: the right identity, the right models, enough capacity, and no long-lived secrets anywhere. The redacted preflight JSON (`--json .artifacts/preflight.json`) is the artifact that goes into the review record.[^1]

:::note[Coming in the Ignite 2026 update]
- Roles will map to Claude Opus 5.5, Sonnet 5.5 and Haiku 5.5. Haiku 5.5 is generally available hosted on Azure, so the small role no longer falls back to Sonnet.[^4]
- Microsoft Learn's Entra sample for the Messages API uses the token scope `https://ai.azure.com/.default`, while the repo uses the Cognitive Services scope.[^2][^5] The update will align with Learn or document both after a live test.
- Setup will cover the choice between Global Standard and Data Zone Standard (US) deployments for teams with US data-processing requirements; Opus 5.5, Sonnet 5.5 and Haiku 5.5 all support Data Zone Standard (US) when hosted on Azure.[^4]
- Infrastructure as code will replace the manual provisioning steps.
:::

## Check your understanding

1. Preflight passes every check, but a learner's first notebook call returns `401`. Name two likely causes.

   <details><summary>Answer</summary>

   A role assignment that hasn't propagated yet (allow a few minutes after any RBAC change), or the Jupyter kernel running in a different environment or identity context from the one preflight ran in. Also check that no API-key variable was set after preflight ran.

   </details>

2. Why does the repo refuse to ship an API-key fallback, even though a key would be simpler?

   <details><summary>Answer</summary>

   The reference account disables local auth, so a key path would be dead code that teaches a pattern the platform refuses and that would fail a bank's security review later. The cost is that a learner blocked on role assignment can't proceed, so the facilitator must have pre-provisioned identities ready.

   </details>

3. What is the difference between `foundry.resource` and `foundry.base_url`, and why can't you set both?

   <details><summary>Answer</summary>

   Both locate the Foundry Anthropic endpoint, one by resource name and one by full URL. The Anthropic SDK treats them as mutually exclusive and raises `ValueError` before any network call. The SDK also reads them from environment variables, so you can trip this without editing YAML.

   </details>

[^1]: Repo [00-setup/README.md](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/00-setup/README.md) (sections 1–3, 7–9 and 13–14).
[^2]: Microsoft Learn, [Deploy and use Claude models in Microsoft Foundry: Call the Claude Messages API](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-claude#call-the-claude-messages-api).
[^3]: Repo [README.md](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/README.md) (Authentication: Entra ID only; The capacity problem, stated plainly).
[^4]: Microsoft Learn, [Claude models in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/claude-models) (Available Claude models; Deployment types and regions; Quotas and rate limits).
[^5]: Repo [src/fsi_workshop/auth.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/src/fsi_workshop/auth.py#L40-L52).
