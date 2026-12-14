---
title: "LAB722: Operate secure, multi-tenant agentic apps on Azure Container Apps"
sidebar_label: "Guide"
sidebar_position: 1
---

:::info[At a glance]
**Week 5** in the learning path  
**Time:** 4–6 hours over two sittings (≈1.5–2 h deploy and verify, ≈1.5 h guided parts, ≈1–1.5 h code reading and Go further)  
**Needs:** Azure subscription (Owner-level on a new RG), Entra permission to create an app registration, gpt-5.2 GlobalStandard quota in westus3, access to ACA Express + ACA Sandboxes + Foundry hosted agents, aca Sandbox CLI, Python 3.13 x64, PowerShell 7.3+, azd 1.35.1+  
**Repo:** [microsoft/ignite26-LAB722](https://github.com/microsoft/ignite26-LAB722) at commit `ec4a7e0`

[One-page cheatsheet](./cheatsheet.md)
:::


You operate (not build) a fictional pharma research app, "Caldova", in which a Microsoft Foundry hosted orchestrator delegates work through a Foundry Toolbox to specialist agents that run inside on-demand Azure Container Apps (ACA) Sandboxes, with a separate QA agent and a deterministic checker deciding whether the answer is accepted.[^1] The point of the lab is to trace identity, tool, compute and quality boundaries along the request path, prove that one customer cannot read another customer's run, and watch task compute appear and disappear.[^2] Swap "customer" for "business unit" and this is the reference shape for a bank's internal multi-tenant agent platform.

## At a glance

| | |
|---|---|
| **What you build** | Nothing new: `azd up` deploys a Foundry project with `gpt-5.2`, an ACA Express environment with two Python services (frontend and execution manager), an ACA Sandbox group with a preloaded agent disk image/seed/snapshot, an ACR, a `runtime-research` Toolbox and the `reactor-research-orchestrator` hosted agent. You then operate and inspect it.[^6][^29] |
| **Time** | 4–6 hours over two sittings. The Skillable version is a 75-minute in-person lab, but self-deploying adds provisioning, hosted-version readiness waits (the helper waits up to 900 s) and likely tenant/quota troubleshooting.[^28] |
| **Difficulty** | 300. Easy to click through; the value is in reading the ownership, grant and Sandbox code. |
| **Cost estimate** | No prices given here. Drivers: (1) `gpt-5.2` GlobalStandard tokens for orchestrator, three agents and answer calls;[^22][^37] (2) hosted-agent session compute, billed on *allocated* CPU/memory per session (the version asks for 1 CPU / 2 GiB);[^67][^32] (3) two Express apps at 0.5 vCPU / 1 GiB each, pinned to `minReplicas: 1`, so they never scale to zero;[^25] ACA consumption is billed per vCPU-second and GiB-second with a monthly free grant;[^71] (4) Sandboxes: a teaching seed created at 2 cores / 4 GiB / 40 GiB plus up to two task Sandboxes per run; stopped Sandboxes incur no compute charges;[^30][^62] (5) ACR Basic, Log Analytics, Application Insights.[^24] Rates: [Container Apps pricing](https://azure.microsoft.com/pricing/details/container-apps/) and the [Foundry Agent Service pricing page](https://azure.microsoft.com/pricing/details/foundry-agent-service/) linked from Learn.[^71][^67] |
| **Needs** | See front matter and [Before you start](#before-you-start). |
| **Can run self-paced?** | **Partly.** The repo's guided path targets a prepared Skillable VM; workstation deployment is supported through the quickstart but the README calls it "facilitator/developer setup".[^2] It needs tenant permission to create an Entra app registration, regional access to Express, Sandboxes and hosted agents, and model quota.[^4] The image catalog itself records `attendee_ready: false` and `human_validation: not_run`.[^55] |

## Why this matters

A bank building one internal agent platform for many business units (retail lending, wealth, treasury operations, compliance) has the same problem as Caldova: one runtime, many tenants, and agents that generate and execute code against regulated data. This lab shows the controls a risk committee will ask about, implemented in code you can read:

- **Tenant isolation that does not depend on the model.** Ownership of every run is bound to user, customer and conversation in the execution manager's store, and every read goes through a SQL query filtered by owner.[^43] Architecture Center guidance is explicit that prompts and system instructions are not security boundaries and tenant context must come from deterministic code.[^70]
- **Per-tenant data and compute boundaries.** Each specialist runs in its own request-owned microVM Sandbox labelled with run, user, customer and conversation, created from an approved snapshot with default-deny egress and full traffic inspection, and deleted afterwards.[^47][^48]
- **Sandboxed code execution.** Model-generated Python runs as UID 65534 with a cleared environment, no-new-privileges and CPU/memory/process limits, inside a Sandbox that holds no Azure token.[^51][^50]
- **Identity and secrets.** Frontend, execution manager and Foundry project each authenticate with their own managed identity to a dedicated `api://` audience; delegated user tokens are rejected.[^39][^26]
- **Model risk and auditability.** Acceptance is decided by a separate QA agent plus a deterministic known-answer check, not by the orchestrator's final message; every run produces an evidence artifact with hashes, receipts and an event timeline.[^46][^54]
- **Cost control.** Hard budgets: two concurrent runs globally, one per owner, at most two task Sandboxes at once, 12 model turns and 180 seconds per agent, and `sandbox_seconds` recorded per run.[^43][^47][^50][^46]
- **Data residency.** Every resource is deployed into one region (`westus3` by default) and the dataset is preloaded into the snapshot, so a request never downloads data or a model into the Sandbox.[^20][^13] One caveat a bank must catch: the model uses the `GlobalStandard` SKU, and Global deployment types may process inference data in any Azure region (data at rest stays in the geography); a regulated deployment would pick a Data Zone or regional type instead.[^22][^94]

What it does **not** show: human approval of high-risk actions (Architecture Center recommends approval workflows in addition to deterministic checks),[^70] real Entra users per tenant (Alice and Bob are application demo accounts, not Azure accounts),[^18] or a highly available ownership store.[^42]

## Concepts you need

**Azure Container Apps Express.** A deployment model for HTTP apps with opinionated defaults, consumption CPU and scale-from-zero, managed in a separate UI at `containerapps.azure.com`.[^61] It supports user-assigned (not system-assigned) managed identities, app secrets (no Key Vault references), log streaming and console access; it does not support Easy Auth, custom domains, Dapr or multiple revisions.[^61] In this repo "Express" is the ACA hosting mode, not the Node.js framework; both services are Python (Starlette).[^3] The Bicep sets `environmentMode: 'Express'` on a `Microsoft.App/managedEnvironments@2026-03-02-preview` resource.[^21]

**ACA Sandboxes.** A first-class resource type (`Microsoft.App/SandboxGroups`): each sandbox is an isolated microVM that boots from a disk image or snapshot in under a second, can be stopped (no compute charge) and resumed, and sits behind managed ingress and egress proxies outside the VM.[^62] A **sandbox group** is the regional ARM resource that scopes disk images, snapshots, volumes, secrets and identities; individual sandboxes are managed on a separate data plane that requires the **Container Apps SandboxGroup Data Owner** role.[^62][^65] The **egress policy** (default action, ordered rules with Allow/Deny/Transform/Rewrite, and traffic inspection Full/Partial/None) is set at create time; Learn recommends default `Deny` plus an allow list for untrusted code, and notes that without a policy outbound access is unrestricted.[^64][^62] The repo drives all of this through the separate `aca` CLI, not `az`.[^4]

**Sandboxes vs dynamic sessions.** ACA dynamic sessions are pool-managed, ephemeral, Hyper-V-isolated environments for LLM-generated code.[^66] Learn now recommends Sandboxes for new projects that need programmable lifecycle, snapshots, volumes and egress policies with credential injection.[^62] BRK448 frames Sandboxes as the lesson learned from dynamic sessions: customers wanted their own images and dependencies.[^76]

**Disk image → seed → snapshot.** The preparation script converts the pinned specialist-agent OCI image into a sandbox-group disk, boots an identity-free teaching **seed** from it with deny-by-default egress, verifies that the preloaded `agent_runtime.py` hash matches your checkout, and snapshots it as the **baseline**. Every task Sandbox is then created from that snapshot.[^30][^47]

**Foundry hosted agents.** You package agent code as a container; Agent Service pulls it, assigns a dedicated Entra agent identity, exposes an endpoint (Responses, Invocations or Activity protocols) and runs each session in its own VM-isolated sandbox.[^67] The **project managed identity** is used by the platform for infrastructure such as AcrPull and is not the agent's runtime identity.[^67] The repo registers a hosted version with `cpu="1"`, `memory="2Gi"`, the `responses` protocol and an immutable image digest, and refuses floating tags.[^32] Creation is not readiness: the helper polls until the exact version is `active`.[^28]

**Foundry Toolbox.** A managed collection of tools exposed through one MCP-compatible endpoint, with centralized authentication, guardrails and versioning; agents connect to the endpoint and discover tools at runtime.[^68] Here the Toolbox `runtime-research` contains one OpenAPI tool, `reactor-execution`, built from `openapi.json`, which authenticates through a project connection rather than a key.[^32][^12] The Ignite blog positions Toolboxes as "build once, reuse across your agent fleet".[^89]

**Project connection with Project Managed Identity.** `reactor-swarm-execution` is a connection (category `OpenAPI`, `authType: ProjectManagedIdentity`, target = execution URL, audience = the dedicated `api://` app). It is not a tool; it tells Foundry how to get a token when the Toolbox calls the execution manager.[^29][^12]

**Managed identity and a dedicated API audience.** Managed identities let code obtain Entra tokens without handling credentials; user-assigned identities have an independent lifecycle and are the type Express supports.[^69][^61] The lab creates an Entra application `LAB722 <rg> reactor execution API` whose `api://<appId>` is the audience every caller must request; the execution manager validates issuer, tenant, audience and that the caller's object ID is on an allow list.[^31][^39]

**Application-asserted identity vs service identity vs run grant.** Three different things travel with a request. Alice/Bob are app accounts authenticated by the execution manager (Argon2 hashes via `pwdlib`);[^42] the frontend asserts the user via `X-Reactor-User` *only* after its own managed-identity token is validated; and a short-lived, single-use **run grant** (a random token stored only as a SHA-256 digest) authorizes the specialist operations for one run, user, customer and conversation.[^40][^44] The grant is injected by runtime code, never by the model.[^38]

**Brain vs hands (model relay).** Agent loops run inside the Sandbox, but model inference stays in Foundry: the Sandbox writes a request file, and the execution manager reads it, calls the model with its own managed identity and writes the response back over the authenticated `aca sandbox exec` channel. No token or outbound network is needed in the Sandbox.[^50][^52][^48] BRK423 describes the same principle as "splitting the brain from the hand".[^83]

**Independent acceptance.** The orchestrator's summary is explicitly told that "the backend decides acceptance". Acceptance requires the QA agent's pass and per-role deterministic assessments against the frozen source records.[^37][^46][^54]

## Architecture

```mermaid
flowchart LR
    U["Browser<br/>(Alice or Bob, app accounts)"] -->|"1 sign-in, CSRF, session cookie"| FE
    subgraph EXP["ACA Express environment (westus3)"]
        FE["lab722-research-frontend<br/>Python, UAMI frontend-mi"]
        EX["lab722-research-execution<br/>Python, UAMI execution-mi<br/>SQLite ownership store"]
    end
    FE -->|"2 MI token aud=api://exec-app<br/>X-Reactor-User, create run + grant"| EX
    FE -->|"3 Responses API, metadata = binding + grant, store=false"| HO
    subgraph FDY["Foundry account + project 'reactor'"]
        HO["Hosted agent<br/>reactor-research-orchestrator"]
        TB["Toolbox runtime-research<br/>OpenAPI tool reactor-execution"]
        CN["Connection reactor-swarm-execution<br/>ProjectManagedIdentity"]
        M["gpt-5.2 deployment<br/>GlobalStandard"]
    end
    HO -->|"4 plan (model call)"| M
    HO -->|"5 MCP call reactor___clinical_trials etc.<br/>X-Reactor-Run-Grant"| TB
    TB --> CN
    CN -->|"6 project MI token aud=api://exec-app"| EX
    subgraph SBX["ACA Sandbox group (max 8)"]
        SNAP["Agent disk -> teaching seed -> baseline snapshot"]
        T1["Task Sandbox clinical_trials"]
        T2["Task Sandbox drug_specialist"]
        T3["Task Sandbox quality_assurance"]
    end
    EX -->|"7 aca sandbox create/exec/delete<br/>labels run,user,customer,conversation<br/>egress Deny + Full inspection"| SNAP
    SNAP --> T1 & T2 & T3
    EX -->|"8 model relay with execution MI"| M
    EX -->|"9 deterministic checks, evidence artifact"| FE
    ACR["ACR Basic (mirrored hosted image)"] -.->|"AcrPull via project MI"| HO
```

Walk-through, following one research question:

1. **Frontend.** The browser signs in with a demo account. The frontend enforces a CSRF token and origin check, forwards the credentials to the execution manager for verification, and keeps only the returned user ID in a `same_site="strict"` session cookie.[^36] On submit it asks the execution manager to create the run, then requests a grant.[^35]
2. **Execution manager as the authority.** Every route first validates the service caller's token; user-facing routes accept only the frontend's object ID, specialist routes accept only the Foundry project's object ID.[^40] The run gets a server-generated `run_id` and `conversation_id`, and an idempotency key is bound to the exact input.[^43]
3. **Hosted orchestrator call.** The frontend calls the hosted agent's Responses endpoint with its own managed-identity token, placing the binding (IDs plus grant) in request metadata and setting `store: False` so the grant is not retained in the transcript.[^34]
4. **Plan.** The orchestrator asks the model for a JSON plan with exactly three roles and validates it; the model is told never to choose ownership, endpoints, grants or tools.[^37]
5. **Toolbox.** The orchestrator calls `reactor___clinical_trials` and `reactor___drug_specialist` concurrently, then `reactor___quality_assurance`, via the Toolbox MCP endpoint, with at most one revision cycle.[^37] `binding.py` copies only the server-issued fields into the call; anything the model proposed for identity, URL or header is dropped.[^38]
6. **Connection.** The Toolbox reaches the execution manager's `/agents/<role>` route with a project managed-identity token for the dedicated audience.[^29][^41]
7. **Sandboxes.** The swarm verifies the grant, consumes it once, and asks `TaskSandboxes` to create a Sandbox from the snapshot with ownership labels, `--egress-default Deny` and `--traffic-inspection Full`; it re-reads the Sandbox and refuses to proceed if labels, snapshot or egress policy do not match.[^45][^47] A semaphore caps active task Sandboxes at two.[^47]
8. **Model relay.** The agent loop inside the Sandbox requests model turns through a root-only file bridge; the execution manager relays them to the model with its own identity, enforcing the role's tool schema, 12 turns and wall-time budget, and emits `model_requested`, `tool_selected` and `model_completed` events.[^48][^52]
9. **Acceptance and cleanup.** Results and execution receipts are validated (code hash, UID 65534, cleared environment, frozen-file hashes), each specialist is assessed against the frozen source, QA must pass, and only then is evidence persisted. The Sandbox is deleted in a `finally` block that survives cancellation, and cleanup is acknowledged in the store.[^48][^49][^46]

Infrastructure is split: Bicep provisions the foundation (Log Analytics, App Insights, ACR, Foundry account/project/model, Express environment, Sandbox group and operator role assignments);[^20][^22][^23][^24] the `postprovision` hook then creates the Entra API, mirrors the hosted image, builds the agent disk/seed/snapshot, deploys the two Express apps with their identities and scoped roles, and registers the connection, Toolbox and hosted agent.[^19][^28][^29][^25][^26]

## Before you start

**Tools (exact versions from the repo).** Git; PowerShell **7.3+**; Python **3.13+**, x64 recommended on Windows (your 3.12 is too old; native wheels fail on ARM64); Azure CLI; Azure Developer CLI **1.35.1+**; and the prepared **`aca` Sandbox CLI** on `PATH`, which is separate from `az`.[^4][^19] Docker Desktop and Node.js are not needed because the quickstart consumes pinned images.[^4] The repo is PowerShell-native, including the `azd` hooks (`shell: pwsh`), so no WSL or dev container is required; the only Linux commands run in the Sandbox's browser terminal.[^19][^13] For the `aca` CLI, follow the CLI path on Learn's Sandboxes get-started page; no install command is given in the repo.[^63]

**Azure resources, model and region.** The template defaults to `westus3`, project `reactor`, `gpt-5.2` version `2025-12-11`, `GlobalStandard`, capacity `40`, and a Sandbox-group limit of eight.[^20][^65] Check model quota in your subscription before `azd up`. Learn lists West US 3 for both Express and hosted agents;[^61][^67] the Sandboxes pages I opened do not list regions, so Sandbox availability in your region is (unverified) until provisioning succeeds.

**Identity and RBAC.**
- An Entra user account (the Validate hook calls `az ad signed-in-user show`) with deployment and role-assignment rights on the target resource group, for example Owner (general).[^27][^4]
- Permission to create an Entra application and service principal. Your tenant may require a `serviceManagementReference`; the hook prompts for it privately.[^31][^5]
- The deployment grants your user **Foundry User** on the project and **Container Apps SandboxGroup Data Owner** on the sandbox group;[^22][^23][^73][^65] the apps get Foundry User (frontend on project, execution on account) and SandboxGroup Data Owner (execution); the project identity gets AcrPull on the ACR and Foundry User.[^26][^28]
- Use a **new, unused resource group**: Validate refuses an RG that holds resources not tagged for this `azd` environment.[^27]

**Windows notes.** Run everything in PowerShell 7, not Windows PowerShell 5.1 (scripts declare `#requires -Version 7.3`). Use a fresh clone in a working folder (for example `C:\src`), not your read-only reference clone. Never commit `.azure` or `.build-contexts`.[^7]

**Keep cost down.**
- Do the whole lab in one or two sittings and tear down the same day.
- Delete your manual inspection Sandbox after Part 4 (general advice; the repo only warns not to delete teaching seeds).[^8]
- Consider stopping the teaching seed in the Sandboxes portal between sittings; stopped Sandboxes have no compute charge (general; effect on re-preparation unverified).[^62]
- Do not stop the execution app between sittings: its ownership state lives in the container, so a restart creates a new, empty authority and forgets previous runs.[^53][^42]

## Lab steps

The repo's self-paced path is [`instructions/reactor-2-skillable.md`](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/instructions/reactor-2-skillable.md). Its section 1 is Skillable-specific (VM shortcut, TAP sign-in, `C:\Lab\Reactor2`), so Part 1 below replaces it with the repo's workstation quickstart, and Parts 2–6 follow the guide's sections 1.2–5, with paths adapted where noted.[^9]

### Part 1: Deploy to your own subscription

1. **Clone and create the virtual environment.**[^5]

   ```powershell
   git clone https://github.com/microsoft/ignite26-LAB722.git
   Set-Location .\ignite26-LAB722

   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r .\infra\local-reactor\requirements.txt
   ```

   *You should see:* the pinned orchestrator packages (Agent Framework, `azure-ai-projects`, `azure-identity`, `mcp`, `pydantic`) plus `duckdb` and `requests` install.[^93] Check `python --version` reports 3.13 x64 first.[^4]

2. **Sign in and select the subscription.**[^5]

   ```powershell
   az login
   azd auth login
   az account set --subscription '<your-subscription-id>'
   az account show --query '{subscription:id,tenant:tenantId,state:state}' -o json
   ```

   The last command comes from the repo's troubleshooting table; confirm subscription, tenant and `Enabled`.[^8]

3. **Create the azd environment.**[^5]

   ```powershell
   azd env new caldova-research --subscription '<your-subscription-id>' --location westus3
   azd env set AZURE_RESOURCE_GROUP '<your-new-resource-group>'
   azd env set FOUNDRY_PROJECT_NAME reactor
   azd env set REACTOR_PYTHON (Resolve-Path .\.venv\Scripts\python.exe).Path
   ```

   Optional overrides, only if your region supports them: `azd env set FOUNDRY_MODEL_CAPACITY 40`.[^7]

4. **Run `azd up`.**[^5]

   ```powershell
   azd up
   ```

   *You should see,* in order: the Validate hook printing `Local allocation: <sub>/<rg>`; Bicep provisioning; then prompts for an optional private `serviceManagementReference` (press Enter if your tenant does not require one) and for two distinct **Alice/Bob demo passwords** of at least 12 characters.[^27][^28][^29][^5] Store them in your password manager; they are not Azure credentials and are not written to the azd environment.[^5] Success ends with `Research frontend: <url>`, `Learner values: <path>` and "Services and exact hosted version are ready. Verify a real accepted research run in the browser."[^28]

   > [!note] Under the hood
   > `azure.yaml` replaces the default `up` with a single `azd: provision` step plus two interactive `pwsh` hooks: `preup` runs `prepare-local-reactor.ps1 -Mode Validate`, `postprovision` runs `-Mode Research`.[^19] Validate checks `azd`, `az`, `aca` and the Python imports, records your object ID as `LAB_USER_PRINCIPAL_ID`, and refuses foreign resources in the RG.[^27] Research assigns roles, `az acr import`s the hosted image into *your* ACR by digest and refuses a digest mismatch, creates a managed-identity registry connection for the project, creates or reuses the dedicated Entra API, calls `prepare-reactor-swarm.ps1`, waits for the exact hosted version to be `active`, connects the frontend and writes `learner-values.json`.[^28] The swarm script prepares the agent snapshot, deploys both Express apps via `reactor.bicep`, creates the `reactor-swarm-execution` connection and reads it back, registers the Toolbox, verifies that the Toolbox advertises the three operations with a required `X-Reactor-Run-Grant`, then registers the hosted agent.[^29][^33] Express pulls the services image anonymously; only the hosted agent uses your ACR, through the project identity.[^6]

5. **If a hook fails,** keep the exact error and inspect the retained deployment or hosted version, then resume without reprovisioning:[^7]

   ```powershell
   .\scripts\prepare-local-reactor.ps1 -Mode Research
   ```

   The helper reuses recorded state and refuses to continue over active owned tasks; do not clear state to force a new version.[^7]

**Checkpoint:** `azd up` finished, you have the frontend URL, and the hosted version is active. A responsive page alone is not an accepted research run.[^5]

### Part 2: Inspect your deployment values

1. **Load the values file.** The repo's command reads `C:\Lab\Reactor2\learner-values.json` on Skillable;[^10] on a workstation the file is written to `.build-contexts\research-<environment>\learner-values.json` (adapted path):[^28]

   ```powershell
   $v = Get-Content '.\.build-contexts\research-caldova-research\learner-values.json' -Raw |
       ConvertFrom-Json

   $v | Format-List -Property ($v.PSObject.Properties.Name | Sort-Object)
   ```

   *You should see:* `SubscriptionId`, your `ResourceGroupName`, `Region = westus3`, `FrontendName`/`ExecutionName`, `FrontendObjectId`/`ExecutionObjectId`/`ProjectObjectId`, `ExecutionApiAudience`, `SandboxGroupName`, `AgentDiskId`, `SeedId`, `SnapshotId`, `HostedName`, `HostedVersion`, `ToolboxEndpoint`, `ExecutionConnectionId` and `HostedConnected = True`.[^29][^28] Keep this in a notes file; the guide refers to these as `$FrontendName`, `$SnapshotId` and so on.[^10]

:::note[Under the hood]
The file holds only non-secret identifiers by design; the README forbids storing demo passwords or tokens in azd or `.build-contexts`.[^6][^7]
:::

**Checkpoint:** you can name the three identities (frontend, execution, project) and their object IDs.

### Part 3: Locate the application and its tool boundary

*Predict first:* should the three specialist roles already occupy three running task Sandboxes?[^11]

1. **Explore Express.** Open `https://containerapps.azure.com`, select your subscription and resource group, and open `$FrontendName` and `$ExecutionName`. Confirm **Running / Ready for traffic** and **Environment mode: Express**; open the log stream and console.[^11] Learn notes that some Azure portal windows for Express environments aren't functional, which is why the dedicated portal is used.[^61]

2. **Read the environment variables.** Frontend: `AZURE_CLIENT_ID`, `EXECUTION_API_AUDIENCE`, `EXECUTION_ENDPOINT`, `FRONTEND_PUBLIC_ORIGIN`, `HOSTED_RESPONSES_ENDPOINT`, `REACTOR_COMPONENT=frontend`. Execution: the above identity values plus `FRONTEND_OBJECT_ID`, `PROJECT_OBJECT_ID`, `MODEL_DEPLOYMENT`, `REACTOR_MODEL_ENDPOINT`, `REACTOR_AGENT_SWARM_ENABLED=true`, `SANDBOX_GROUP`, `SANDBOX_REGION`, `SANDBOX_SNAPSHOT_ID` and two secret references for the demo passwords.[^11][^25] Note `AZURE_CLIENT_ID` is a *client* ID while `FRONTEND_OBJECT_ID` is a *principal/object* ID.[^11]

3. **Identity blade.** Compare the attached user-assigned identities with `$FrontendObjectId` and `$ExecutionObjectId`.[^11]

   > [!note] Under the hood
   > One services image starts as either component based on `REACTOR_COMPONENT`. The execution component builds a `ServiceTokenVerifier` that permits exactly two caller object IDs, the frontend and the project, and enables the model relay only when the swarm flag is `true`.[^53] Both apps use `minReplicas: 1, maxReplicas: 1` and external HTTPS ingress on port 8080 with `allowInsecure: false`; the demo passwords are Express app secrets because Express does not support Key Vault references.[^25][^61]

4. **Locate Foundry and Toolbox.** Open `https://ai.azure.com`, your Foundry account, project **reactor**. Find the hosted agent **reactor-research-orchestrator** (an active version must exist) and the Toolbox **runtime-research**. Under connected resources, open **reactor-swarm-execution** and confirm authentication **Project Managed Identity**, target and audience matching `$ExecutionUrl` and `$ExecutionApiAudience`.[^12]

5. **Distinguish the three objects.** `runtime-research` = Toolbox (MCP endpoint); `reactor-execution` = the OpenAPI tool inside it; `reactor-swarm-execution` = the project connection with the URL, audience and auth. The Toolbox advertises `reactor___clinical_trials`, `reactor___drug_specialist` and `reactor___quality_assurance`, each requiring a request body and `X-Reactor-Run-Grant`.[^12][^33]

   > [!note] Under the hood
   > `setup-reactor-foundry.py` loads `openapi.json`, overwrites `servers` with your execution URL and wraps it in `OpenApiToolboxTool(name="reactor-execution")` authenticated by `OpenApiProjectConnectionSecurityScheme(project_connection_id=...)`; no key is stored anywhere.[^32] Each definition is fingerprinted (SHA-256) into metadata so re-runs reuse the identical version instead of creating new ones.[^32]

*Explain:* which component creates the Sandbox when the orchestrator selects a specialist tool, and where does the specialist's agent loop run?[^12] (Answer in the Self-check.)

**Checkpoint:** you can draw the path browser → Express frontend → hosted agent → Toolbox → connection → Express execution manager, and say which identity authenticates each hop.

### Part 4: Create and inspect an agent Sandbox manually

This Sandbox is only for exploration; the application never uses it.[^13]

1. **Record the baseline.** Open `https://sandboxes.azure.com`, select your subscription, resource group and `$SandboxGroupName`. On **Overview**, record the teaching Sandbox, custom image and snapshot and match them to `$SeedId`, `$AgentDiskId` and `$SnapshotId`. Under **Sandboxes**, use **Refresh sandboxes**: expect one sandbox, one disk image and one snapshot before any research.[^13]

2. **Create your Sandbox.** **Create from custom image** → select the entry containing `$AgentDiskId` (the portal may show the RG, a UUID and a date rather than a friendly name) → tier **L: 2 cores / 4 GiB / 40 GiB** → name label `reactor-manual-inspection`. Under **Advanced → Network Egress Policy** choose traffic inspection **Full**, default action **Deny**, and add an **Allow** rule for host `open.fda.gov`. Leave ports, volumes and connectors empty; **Create** once and wait for **Running**.[^13] The L tier matches Learn's resource-tier table.[^62]

3. **Inspect the workload and data** in the Sandbox's browser terminal (Linux, not PowerShell):[^13]

   ```bash
   head -45 /opt/lab722-agent/src/reactor/agent_runtime.py
   ls -l /opt/lab722-data
   sha256sum /opt/lab722-data/* /opt/lab722-agent/src/reactor/agent_runtime.py
   ```

   *You should see:* the three `ROLE_INSTRUCTIONS`, `VERSION = "research-agent-v4"`, `MAX_TURNS = 12`, `WALL_SECONDS = 180`, and three data files with `-r--r--r--` permissions.[^13][^50]

   > [!note] Under the hood
   > The runner refuses to execute if the frozen files' hashes differ from `PINS` or if any file is writable; generated Python then runs after `setgroups([])`, `setgid/setuid(65534)`, `prctl(PR_SET_NO_NEW_PRIVS)` and limits of 15 s CPU, 256 MiB address space, 16 processes, 64 files and 16 MiB file size.[^51] Code and data are preloaded; a Sandbox does not download the dataset or a model during a request.[^13]

4. **Exercise the egress rules.** *Predict:* which works, `open.fda.gov` or `example.com`? Then paste:[^14]

   ```bash
   python3 - <<'PY'
   from urllib.request import urlopen
   from urllib.error import HTTPError

   for url in ("https://www.bing.com/", "https://open.fda.gov/apis/", "https://example.com/"):
       try:
           with urlopen(url, timeout=15) as response:
               print(f"{url}: HTTP {response.status}")
       except HTTPError as error:
           print(f"{url}: HTTP {error.code}")
   PY
   ```

   *You should see:* **HTTP 200** for `open.fda.gov`, **HTTP 403** for `example.com` and `bing.com`.[^14]

   > [!note] Under the hood
   > The 403 comes from the egress proxy outside the microVM, not from anything in the Sandbox; with **Full** inspection, Deny rules are enforced and non-HTTP traffic is blocked.[^64] BRK448's point is that code inside the Sandbox "cannot change parameters of the policy".[^77] Task Sandboxes created by the app use the same posture, with *no* allow rules, and the execution manager refuses any Sandbox whose returned policy is not `Deny`/`Full`.[^47]

5. **Clean up your manual Sandbox** from the portal (suggestion, not a repo step). Leave the seed, disk image and snapshot alone.[^8]

**Checkpoint:** you have seen a 200 and two 403s and can explain why the agent never needs outbound internet.

### Part 5: Ask a real research question

1. **Sign in.** Open `$FrontendUrl` and sign in as **alice** with the password you chose in Part 1. (On Skillable, passwords are read from an encrypted `demo-credentials.clixml`; locally you supplied them.)[^15][^5] *Expected:* **user-alice / customer-alice (application-asserted)**. Login sometimes needs repeating.[^15]

2. **Submit.** Keep the Sandbox portal open beside the app. Select **semaglutide**, condition **Obesity**, and ask:[^15]

   > For semaglutide, show obesity trials by phase and summarize report mentions in this frozen sample. Cite the selected source IDs and explain the coverage limitations.

   Click **Ask research** once. Expand **Inspect execution** and record the run ID, conversation ID and idempotency key.[^15][^57]

3. **Watch compute appear.** Immediately **Refresh sandboxes** and inspect the new rows and their **+ more** labels: `run`, `user`, `customer`, `conversation`, `step`, `purpose: reactor-task`. Refresh as work progresses.[^15] *Predict:* three roles do not mean three simultaneous Sandboxes; clinical and drug specialists run concurrently (at most two task Sandboxes), and QA starts after both finish.[^15]

4. **Read the timeline** in the app for `sandbox_created`, `model_requested`, `tool_selected`, `model_completed`, validation and deletion events.[^15]

   > [!note] Under the hood
   > The orchestrator runs `asyncio.gather` over the first two roles and then QA, for up to two attempts; a QA rejection feeds bounded issues back as the second-attempt instruction.[^37] The swarm refuses QA until both specialist results for that attempt exist, refuses attempt 2 unless the first QA pass was rejected, and rejects any body keys beyond the binding, attempt and instruction ("Specialist tools cannot choose data, ownership, or model endpoints").[^45] Long operations return HTTP 202 with `pending: true` after 20 seconds and the orchestrator polls.[^41][^37]

5. **Inspect accepted evidence.** Continue only when the run is completed, evidence is **accepted**, all three assessments pass and QA has no issues. For this selection expect:[^16]

   | Evidence | Expected |
   |---|---|
   | Trial records | 30 |
   | Phase counts | PHASE1 8, PHASE2 4, PHASE3 15, PHASE4 3 |
   | Safety reports mentioning semaglutide | 21 |
   | QA | Passed, no issues, exact selected IDs |
   | Provenance | `caldova-public-lab-use-v2`, same three frozen-file hashes |

   In **Inspect execution**, enter the evidence artifact ID and select **Inspect evidence artifact**; compare ownership, source hashes, model/tool counts and receipts with the timeline.[^16] Remember the scope: the whole v2 bundle is 168 trials and 38 safety reports, a bounded frozen sample, not live coverage or clinical advice.[^60][^1]

6. **Verify cleanup independently.** **Refresh sandboxes** after completion: the task IDs from the timeline must be absent while the seed, image and snapshot remain. A JSON `cleaned: true` is not an independent deletion check.[^16]

   > [!note] Under the hood
   > Deletion happens in a `finally` block that shields the delete from cancellation; if creation's response was lost, `recover_abandoned` lists Sandboxes by the exact `lab=LAB722,purpose=reactor-task,run=<id>` selector and deletes only those, raising if anything outside that scope comes back.[^48][^49] Only after evidence is persisted does the store mark the run `cleaned`, which releases its capacity slot.[^46][^59]

**Checkpoint:** you have an accepted run, the expected counts, and portal proof that task Sandboxes were created and deleted.

### Part 6: Allowed work and denied cross-customer access

1. Keep Alice signed in and note her accepted run ID.[^17]
2. Open a separate **private browser window** (not a tab sharing cookies), sign in as **bob**, and confirm **user-bob / customer-bob**.[^17]
3. In Bob's **Inspect execution**, enter Alice's run ID and choose **Inspect owned run**. *Expect:* **403 Forbidden**, shown as **Access denied**; the UI then clears Bob's session, so sign in again.[^17]
4. Start Bob's own semaglutide/Obesity research; confirm an accepted result and Bob-owned labels in the Sandbox portal.[^17]
5. Return to Alice and try Bob's run and evidence IDs. *Expect:* denial, while Alice's own result stays accessible.[^17]

:::note[Under the hood]
Every owned read calls `_owned()`, which selects `WHERE run_id=? AND user_id=? AND customer_id=?`; no row means `AccessDenied`, which the API maps to 403.[^43][^40] Knowing a run ID is never enough, and a grant must match run, user, customer, conversation and permission exactly, be unexpired and (for execute) unconsumed.[^44] The hosted output marks the platform user context as "platform-resolved; delegation not established" because Alice is not an Entra principal.[^37]
:::

*Explain:* which identity is application-asserted, which identities authenticate service calls, and which labels carry customer context into compute?[^17]

**Checkpoint:** two accepted runs, four 403s, and you can explain each layer that produced them.

## Go further

1. **Cancel mid-run (repo-supported).** Start a run and press **Cancel current run** or **Cancel and reconcile owned run** while specialists are running.[^57] Watch the Sandboxes disappear. Read `cancel()` in `execution.py`: it marks the run cancelled, cancels swarm tasks, calls `recover_abandoned` by exact labels, then acknowledges cleanup.[^41]
2. **Idempotency and capacity (repo-supported).** Re-submit with the same idempotency key and observe the run is reused, not replayed; then, while one Alice run is active, try a second with a new key and expect HTTP 429 "Execution capacity is reserved until cleanup" (one active run per owner, two globally).[^35][^43][^40]
3. **Per-tenant cost evidence (repo-supported).** From the evidence artifact, sum `sandbox_seconds` and count model turns; in the execution app's log stream, find lines like `run=<id> role=<role> event=<event> sandbox=<id>`.[^46][^58] Sketch how you would ship these to a per-business-unit chargeback table; Architecture Center recommends monitoring tokens, tool calls and execution duration per tenant to manage noisy neighbours.[^70]
4. **Run the offline ownership tests (beyond the documented path).** The tests use only the standard library plus an injected fake password hasher. A plausible command is `python -m unittest discover -s tests -p "test_reactor_ownership.py" -v` (unverified; the repo documents no test command).[^56] Read `test_allowed_both_users_and_swapped_run_result_conversation_denied`.
5. **Secretless egress (beyond the repo).** In a fresh manual Sandbox, add a `Transform` rule that injects a header from a sandbox-group secret or managed-identity token, as Learn describes and BRK448 demos.[^64][^78] Discuss how this could replace the file-based model relay.
6. **Design exercise: tenant-scoped identities (beyond the repo).** The lab uses one shared execution identity for all customers. Using the Architecture Center identity-isolation table (shared vs tenant-scoped identities vs dedicated deployments), decide which a bank would choose for retail vs wealth BUs and what would change in `reactor-access.bicep`.[^70][^26] Note also what changing the model would touch: `main.bicep` model params, `MODEL_DEPLOYMENT` in `reactor.bicep` and `--model` in `setup-reactor-foundry.py`; editing `agent_runtime.py` locally breaks the snapshot hash check.[^20][^25][^32][^30]

## Troubleshooting

| Symptom | Likely cause | Fix | Source |
|---|---|---|---|
| Validate fails: `aca` or an import not found | `aca` CLI not on `PATH`, or venv missing packages | Install declared requirements and prepare the `aca` CLI before `azd up` | Repo[^8][^27] |
| pip build fails on Windows | ARM64 or non-3.13 Python | Use x64 Python 3.13 and recreate `.venv`; don't change pins | Repo[^8] |
| "Existing RG has resources outside this recorded local environment" | Reused a non-empty RG | Use a new RG name | Repo[^27] |
| Wrong subscription or tenant | Stale `az`/`azd` context | `az account show --query '{subscription:id,tenant:tenantId,state:state}' -o json`; check selected azd env | Repo[^8] |
| Graph error creating the execution API | Tenant blocks app registration or needs a service-management reference | Ask your tenant admin; supply the reference at the private prompt | Repo[^31][^5] |
| Model deployment fails | No `gpt-5.2` GlobalStandard quota/capacity in `westus3` | Check quota; preserve the error; don't auto-allocate replacements | Repo[^8], general |
| Express, Sandbox or hosted-agent provisioning fails | Regional or preview access | Verify region support (Learn lists West US 3 for Express and hosted agents) | Repo[^8], Learn[^61][^67] |
| Hosted version `ImageError` | Image not pullable by Foundry | Check exact version, mirrored digest, project identity `AcrPull` and registry connection | Repo[^8] |
| Frontend opens but research cannot start (503) | Hosted version not active or frontend not connected | Check `hosted_configured`; rerun `-Mode Research` | Repo[^8][^35] |
| 401/403 from the execution API | Wrong audience or caller object ID | Compare audience, `FRONTEND_OBJECT_ID`, `PROJECT_OBJECT_ID`, connection | Repo[^8][^40] |
| HTTP 429 on submit | Capacity reserved until cleanup | Wait for completion or cancel and reconcile | Repo[^43] |
| Task Sandboxes remain after cancel | Lost create response or failed delete | Reconcile by exact run labels; don't delete seeds | Repo[^8][^49] |
| Execution app restarts, old runs gone | In-container state lost on replica replacement | Expected; reinitialization forgets previous runs | Repo[^42][^53] |
| Portal blades for Express look broken | Known Express limitation | Use `containerapps.azure.com` | Learn[^61] |

## Clean up

The repo documents no workstation teardown command; its teardown script is Skillable-only and removes the allocation's API registration.[^2] Use the standard azd command (general, from Learn):[^72]

```powershell
azd down --purge
```

`--purge` permanently deletes soft-deleted resources without a prompt.[^72] Then remove what azd does not own (general):

```powershell
# The Entra application created by prepare-reactor-api.py is a tenant object, not an RG resource
az ad app list --display-name "LAB722 <your-new-resource-group> reactor execution API" --query "[].appId" -o tsv
az ad app delete --id <appId-from-previous-command>
```

The display name format comes from `prepare-reactor-api.py`.[^31] Finally delete the local `.azure` and `.build-contexts` folders of your working clone.

**Portal check:** the resource group is gone; in the Sandboxes portal no sandbox group remains; in Foundry the account is not in a soft-deleted state; under Entra **App registrations** the `LAB722 … reactor execution API` app is gone. Learn notes that deleting a sandbox group removes the sandboxes and related resources in it.[^63]

## Self-check

1. Where does a specialist's agent loop run, and where does its model inference run?
   <details><summary>Answer</summary>The loop runs inside a task Sandbox created by the execution manager; inference runs in Foundry, relayed by the execution manager with its own managed identity.[^12][^48][^52]</details>
2. Which component creates the task Sandbox when the orchestrator picks a specialist tool?
   <details><summary>Answer</summary>The execution manager (Express app), via `TaskSandboxes.execute_agent` and the `aca` CLI, using the execution identity that holds SandboxGroup Data Owner. The orchestrator only calls the Toolbox.[^47][^26]</details>
3. Why is knowing Alice's run ID not enough for Bob?
   <details><summary>Answer</summary>Every owned read filters by `run_id`, `user_id` and `customer_id`; a mismatch raises `AccessDenied` (403).[^43][^40]</details>
4. What stops the model from setting `customer_id` or the grant in a tool call?
   <details><summary>Answer</summary>`binding.py` builds the tool arguments only from the server-issued binding; the swarm rejects extra body keys; the grant is verified against stored digests.[^38][^45][^44]</details>
5. Which two caller identities may call the execution API, and what token type is rejected?
   <details><summary>Answer</summary>The frontend's and the Foundry project's managed identities (by object ID); tokens with an `scp` claim (delegated user tokens) are rejected.[^39][^53]</details>
6. Why are there never three task Sandboxes at once for one run?
   <details><summary>Answer</summary>The two specialists run concurrently, QA runs only after both finish, and a semaphore caps active task Sandboxes at two.[^37][^45][^47]</details>
7. What proves a run was accepted, as opposed to the orchestrator saying so?
   <details><summary>Answer</summary>The evidence artifact's `accepted` flag, set only when QA passes and every deterministic assessment against frozen records passes; the answer agent is told the backend decides acceptance.[^46][^54][^37]</details>
8. What prevents generated Python from reaching Azure with a token?
   <details><summary>Answer</summary>No token exists in the Sandbox (relay pattern), the process runs with a cleared environment as UID 65534 with no-new-privileges, receipts must report the identity endpoint as not exposed or failing, and egress is default-deny.[^50][^51][^49][^47]</details>
9. ACA Sandboxes or dynamic sessions for a new agent platform, according to Learn?
   <details><summary>Answer</summary>Sandboxes, when you need programmable lifecycle, snapshots, volumes and egress policies; dynamic sessions are pool-managed and ephemeral.[^62][^66]</details>
10. What is the difference between the hosted agent's identity and the project managed identity?
    <details><summary>Answer</summary>The agent identity is the per-agent runtime identity; the project managed identity is used by the platform for infrastructure such as AcrPull. In this lab the project identity also authenticates the Toolbox's OpenAPI calls through the `ProjectManagedIdentity` connection.[^67][^29]</details>

## Explaining it to a customer

**Talk track (5 bullets).**
- "An agent platform is a platform problem, not a model problem: isolation, identity, governance, observability and cost come before trust."[^74][^80]
- "Each business unit's work runs in its own short-lived microVM with deny-by-default egress; the proxy enforcing that sits outside the VM, so the agent cannot change it."[^62][^77]
- "Tenant context is enforced by deterministic code and per-run grants, never by prompts; a known run ID gets you a 403."[^70][^43]
- "Code the model writes runs with no credentials and no internet; the platform makes model calls on its behalf with managed identity."[^50][^52][^81]
- "The model never self-certifies: a separate QA agent and a deterministic check decide acceptance, and every run leaves an evidence artifact with hashes, receipts and Sandbox-seconds."[^46][^54]

**Likely objections from a bank's architecture, security or risk team.**

- *"A microVM is still shared hardware. Is it enough for model-generated code?"* Sandboxes provide a hardware-isolated kernel boundary per Sandbox, which BRK448 contrasts with containers that "share a kernel".[^62][^74] Learn is careful to add that Sandboxes reduce risk but don't make untrusted code safe, and recommends least-privilege role scope and reviewing networking and lifecycle controls.[^63] The lab layers in-VM controls (UID 65534, rlimits, no-new-privileges) on top.[^51]
- *"How do you stop prompt injection from crossing tenants?"* Treat prompts as untrusted and enforce boundaries with tenant-scoped identities, deterministic authorization and resource partitioning.[^70] Here the orchestrator never sees the grant as a model-controllable field, the backend validates every operation and QA plus deterministic evaluation gate the answer.[^38][^45][^54]
- *"Where are secrets, and who can see tokens?"* Services use managed identities; the execution API validates audience, issuer, tenant and caller object ID; the hosted call is made with `store: False` so the grant isn't retained in the transcript.[^39][^34] Gap to flag: demo passwords are Express app secrets because Express doesn't support Key Vault references.[^25][^61]
- *"Can we attribute and cap cost per business unit?"* Sandboxes carry customer labels and each run records `sandbox_seconds` and model-call events; capacity is bounded globally and per owner.[^47][^46][^43] Foundry announced cost limits at agent, project, user or custom-tag level (public preview).[^82]
- *"Is this production-ready?"* Not as-is. The Express and Sandbox Bicep use preview API versions, the ownership store is a single-replica SQLite file that fails closed when lost, users are demo accounts, and the repo's own catalog says `attendee_ready: false`.[^21][^23][^42][^55] Treat it as a reference pattern; production needs durable state, Entra-backed users (possibly delegated/OBO), and Learn's multitenancy guidance.[^70]

## Sessions to pair with this lab

- [LAB722](https://ignite.microsoft.com/en-US/sessions/LAB722): *Operate secure, multi-tenant agentic apps on Azure Container Apps* (in-person lab, not recorded, no transcript). The abstract frames the decision tree: isolation boundary per user, contain untrusted code, scale from zero, right-size CPU/memory, snapshot and resume. The digital version is [LAB722D](https://ignite.microsoft.com/en-US/sessions/LAB722D).
- [BRK448](https://ignite.microsoft.com/en-US/sessions/BRK448): *Run secure agent loops in production with isolated sandboxes at scale*.
  - [02:17] why microVMs: containers "share a kernel, and that's a thin boundary for untrusted model-generated code".[^74]
  - [15:24] scale: over 2 million daily sandboxes across 44 regions.[^75]
  - [21:41]–[24:56] custom disk images, snapshots, ingress proxy, and an egress proxy the sandbox code cannot change.[^76][^77]
  - [26:07] secretless egress via header transform; [38:29] per-user kernel isolation as a customer requirement.[^78][^79]
- [BRK240](https://ignite.microsoft.com/en-US/sessions/BRK240): *Build and scale the next generation of AI agents in Microsoft Foundry*.
  - [15:28] hosted agents get a serverless microVM sandbox, their own agent identity and an egress allow list.[^80]
  - [20:46] egress proxy credential injection, "your agent never has access to credentials".[^81]
  - [21:57] cost limits at agent, project, user or tag level; [22:59] hosted agents GA and memory snapshots.[^82][^88]
- [BRK423](https://ignite.microsoft.com/en-US/sessions/BRK423): *Build AI-native with Azure's agentic application platform*.
  - [06:26] per-agent identity and "splitting the brain from the hand"; [07:31] network inspection outside the sandbox.[^83][^84]
  - [28:35] loan-document redaction tool running inside an ACA sandbox, a directly FSI-shaped demo.[^85]
  - [42:29] a professional-services firm gives every professional a private sandbox: "Isolation becomes property of the sandbox, not of our code."[^86]
- [THR901](https://ignite.microsoft.com/en-US/sessions/THR901): *The agentic path from legacy apps to AI-native on Azure Container Apps*. [23:16]–[25:27] provisioning an app as ACA Express in the new portal.[^87]
- [LTG1279](https://ignite.microsoft.com/en-US/sessions/LTG1279): *Deploy AI apps effortlessly with Azure Container Apps Express* (in-person lightning talk, no transcript).

Related announcements: Toolboxes in Foundry,[^89] hosted agents at Ignite 2026,[^90] central governance of hosted-agent outbound domains (public preview),[^91] deploying hosted agents from your own registry (GA).[^92]

## References

[^1]: Repo: [README.md#L7-L15](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/README.md#L7-L15)
[^2]: Repo: [README.md#L17-L27](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/README.md#L17-L27) (outcomes; workstation deployment is facilitator/developer setup); see also [README.md#L135-L139](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/README.md#L135-L139) for the Skillable-only teardown.
[^3]: Repo: [README.md#L29-L55](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/README.md#L29-L55)
[^4]: Repo: [README.md#L57-L72](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/README.md#L57-L72)
[^5]: Repo: [README.md#L74-L99](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/README.md#L74-L99)
[^6]: Repo: [README.md#L101-L112](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/README.md#L101-L112)
[^7]: Repo: [README.md#L114-L133](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/README.md#L114-L133)
[^8]: Repo: [README.md#L141-L155](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/README.md#L141-L155)
[^9]: Repo: [instructions/reactor-2-skillable.md#L1-L16](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/instructions/reactor-2-skillable.md#L1-L16)
[^10]: Repo: [instructions/reactor-2-skillable.md#L47-L64](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/instructions/reactor-2-skillable.md#L47-L64)
[^11]: Repo: [instructions/reactor-2-skillable.md#L68-L113](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/instructions/reactor-2-skillable.md#L68-L113)
[^12]: Repo: [instructions/reactor-2-skillable.md#L116-L136](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/instructions/reactor-2-skillable.md#L116-L136)
[^13]: Repo: [instructions/reactor-2-skillable.md#L140-L179](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/instructions/reactor-2-skillable.md#L140-L179)
[^14]: Repo: [instructions/reactor-2-skillable.md#L181-L201](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/instructions/reactor-2-skillable.md#L181-L201)
[^15]: Repo: [instructions/reactor-2-skillable.md#L205-L242](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/instructions/reactor-2-skillable.md#L205-L242)
[^16]: Repo: [instructions/reactor-2-skillable.md#L244-L262](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/instructions/reactor-2-skillable.md#L244-L262)
[^17]: Repo: [instructions/reactor-2-skillable.md#L266-L285](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/instructions/reactor-2-skillable.md#L266-L285)
[^18]: Repo: [docs/architecture.md#L5-L30](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/docs/architecture.md#L5-L30)
[^19]: Repo: [azure.yaml#L1-L25](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/azure.yaml#L1-L25)
[^20]: Repo: [infra/local-reactor/main.bicep#L1-L65](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/infra/local-reactor/main.bicep#L1-L65)
[^21]: Repo: [infra/modules/express.bicep#L10-L17](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/infra/modules/express.bicep#L10-L17)
[^22]: Repo: [infra/modules/foundry.bicep#L46-L106](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/infra/modules/foundry.bicep#L46-L106)
[^23]: Repo: [infra/modules/sandboxes.bicep#L34-L61](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/infra/modules/sandboxes.bicep#L34-L61)
[^24]: Repo: [infra/modules/core.bicep#L12-L53](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/infra/modules/core.bicep#L12-L53)
[^25]: Repo: [infra/reactor.bicep#L68-L147](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/infra/reactor.bicep#L68-L147)
[^26]: Repo: [infra/modules/reactor-access.bicep#L25-L81](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/infra/modules/reactor-access.bicep#L25-L81)
[^27]: Repo: [scripts/prepare-local-reactor.ps1#L192-L217](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/scripts/prepare-local-reactor.ps1#L192-L217)
[^28]: Repo: [scripts/prepare-local-reactor.ps1#L253-L334](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/scripts/prepare-local-reactor.ps1#L253-L334); readiness wait in [#L123-L144](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/scripts/prepare-local-reactor.ps1#L123-L144)
[^29]: Repo: [scripts/prepare-reactor-swarm.ps1#L12-L133](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/scripts/prepare-reactor-swarm.ps1#L12-L133)
[^30]: Repo: [scripts/prepare-reactor-agent-image.ps1#L23-L69](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/scripts/prepare-reactor-agent-image.ps1#L23-L69)
[^31]: Repo: [scripts/prepare-reactor-api.py#L43-L102](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/scripts/prepare-reactor-api.py#L43-L102)
[^32]: Repo: [scripts/setup-reactor-foundry.py#L24-L84](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/scripts/setup-reactor-foundry.py#L24-L84); `--model` default at [#L115](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/scripts/setup-reactor-foundry.py#L115)
[^33]: Repo: [scripts/inspect-reactor-toolbox.py#L27-L38](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/scripts/inspect-reactor-toolbox.py#L27-L38)
[^34]: Repo: [src/reactor/frontend.py#L28-L85](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/src/reactor/frontend.py#L28-L85)
[^35]: Repo: [src/reactor/frontend.py#L158-L204](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/src/reactor/frontend.py#L158-L204)
[^36]: Repo: [src/reactor/frontend.py#L109-L156](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/src/reactor/frontend.py#L109-L156) (CSRF/origin checks, login, logout) and session middleware [#L249-L253](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/src/reactor/frontend.py#L249-L253)
[^37]: Repo: [src/reactor/hosted.py#L134-L207](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/src/reactor/hosted.py#L134-L207)
[^38]: Repo: [src/reactor/binding.py#L1-L44](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/src/reactor/binding.py#L1-L44)
[^39]: Repo: [src/reactor/service_auth.py#L29-L46](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/src/reactor/service_auth.py#L29-L46)
[^40]: Repo: [src/reactor/execution.py#L50-L113](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/src/reactor/execution.py#L50-L113) and error mapping [#L298-L301](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/src/reactor/execution.py#L298-L301)
[^41]: Repo: [src/reactor/execution.py#L144-L178](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/src/reactor/execution.py#L144-L178); `HANDOFF_SECONDS = 20` at [#L27](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/src/reactor/execution.py#L27)
[^42]: Repo: [src/reactor/ownership.py#L1-L26](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/src/reactor/ownership.py#L1-L26)
[^43]: Repo: [src/reactor/ownership.py#L274-L313](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/src/reactor/ownership.py#L274-L313) (owner-filtered reads, idempotency, capacity); default budget `capacity=2, per_owner_capacity=1` at [#L159-L168](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/src/reactor/ownership.py#L159-L168)
[^44]: Repo: [src/reactor/ownership.py#L341-L377](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/src/reactor/ownership.py#L341-L377)
[^45]: Repo: [src/reactor/swarm.py#L59-L123](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/src/reactor/swarm.py#L59-L123)
[^46]: Repo: [src/reactor/swarm.py#L196-L217](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/src/reactor/swarm.py#L196-L217)
[^47]: Repo: [src/reactor/sandboxes.py#L19-L82](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/src/reactor/sandboxes.py#L19-L82)
[^48]: Repo: [src/reactor/sandboxes.py#L83-L168](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/src/reactor/sandboxes.py#L83-L168)
[^49]: Repo: [src/reactor/sandboxes.py#L186-L228](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/src/reactor/sandboxes.py#L186-L228)
[^50]: Repo: [src/reactor/agent_runtime.py#L1-L47](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/src/reactor/agent_runtime.py#L1-L47)
[^51]: Repo: [src/runtime/remote_runner.py#L48-L67](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/src/runtime/remote_runner.py#L48-L67)
[^52]: Repo: [src/reactor/models.py#L1-L46](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/src/reactor/models.py#L1-L46)
[^53]: Repo: [src/reactor/main.py#L19-L64](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/src/reactor/main.py#L19-L64)
[^54]: Repo: [src/reactor/evaluation.py#L1-L32](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/src/reactor/evaluation.py#L1-L32)
[^55]: Repo: [data/reactor-research-images.json#L1-L26](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/data/reactor-research-images.json#L1-L26)
[^56]: Repo: [tests/test_reactor_ownership.py#L1-L30](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/tests/test_reactor_ownership.py#L1-L30)
[^57]: Repo: [src/reactor/web/index.html#L98](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/src/reactor/web/index.html#L98) and [#L142-L147](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/src/reactor/web/index.html#L142-L147)
[^58]: Repo: [src/reactor/swarm.py#L24-L30](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/src/reactor/swarm.py#L24-L30)
[^59]: Repo: [src/reactor/ownership.py#L478-L489](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/src/reactor/ownership.py#L478-L489)
[^60]: Repo: [data/README.md#L7-L13](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/data/README.md#L7-L13) (v2 bundle: 168 trials, 38 safety reports, frozen sample limits)
[^61]: Learn: [Azure Container Apps express overview](https://learn.microsoft.com/azure/container-apps/express-overview)
[^62]: Learn: [Azure Container Apps Sandboxes overview](https://learn.microsoft.com/azure/container-apps/sandboxes-overview)
[^63]: Learn: [Get started with Azure Container Apps Sandboxes](https://learn.microsoft.com/azure/container-apps/sandboxes-get-started)
[^64]: Learn: [Egress policies and network controls for Azure Container Apps Sandboxes](https://learn.microsoft.com/azure/container-apps/sandboxes-egress-policies)
[^65]: Learn: [Quickstart: Define an Azure Container Apps sandbox group using Bicep](https://learn.microsoft.com/azure/container-apps/sandboxes-quickstart-bicep) (role ID `c24cf47c-5077-412d-a19c-45202126392c` = Container Apps SandboxGroup Data Owner)
[^66]: Learn: [Dynamic sessions in Azure Container Apps](https://learn.microsoft.com/azure/container-apps/sessions)
[^67]: Learn: [What are hosted agents?](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
[^68]: Learn: [What is Toolbox in Foundry?](https://learn.microsoft.com/azure/foundry/agents/concepts/toolbox-overview)
[^69]: Learn: [What is managed identities for Azure resources?](https://learn.microsoft.com/entra/identity/managed-identities-azure-resources/overview)
[^70]: Learn: [Considerations for multitenant agentic systems](https://learn.microsoft.com/azure/architecture/guide/multitenant/considerations/agentic-systems)
[^71]: Learn: [Billing in Azure Container Apps](https://learn.microsoft.com/azure/container-apps/billing)
[^72]: Learn: [Azure Developer CLI reference: azd down](https://learn.microsoft.com/azure/developer/azure-developer-cli/reference#azd-down)
[^73]: Learn: [Azure built-in roles](https://learn.microsoft.com/azure/role-based-access-control/built-in-roles) (Foundry User, ID `53ca6127-db72-4b80-b1b0-d745d6d5456d`)
[^74]: Session: [BRK448](https://ignite.microsoft.com/en-US/sessions/BRK448) at [02:17], "containers are fast and dense, but they share a kernel, and that's a thin boundary for untrusted model-generated code"
[^75]: Session: [BRK448](https://ignite.microsoft.com/en-US/sessions/BRK448) at [15:24], "We are seeing over 2 million daily sandboxes that are running across all the 44 regions."
[^76]: Session: [BRK448](https://ignite.microsoft.com/en-US/sessions/BRK448) at [21:41], "customers really want to bring their own custom images because they want their dependencies"
[^77]: Session: [BRK448](https://ignite.microsoft.com/en-US/sessions/BRK448) at [24:56], "the agent or the code that is running inside of the sandbox cannot change parameters of the policy"
[^78]: Session: [BRK448](https://ignite.microsoft.com/en-US/sessions/BRK448) at [26:07], "the sandbox will be able to authenticate against the endpoint without having the secret"
[^79]: Session: [BRK448](https://ignite.microsoft.com/en-US/sessions/BRK448) at [38:29], "conversation for every user needed to be isolated on the kernel, not just trusting the agent"
[^80]: Session: [BRK240](https://ignite.microsoft.com/en-US/sessions/BRK240) at [15:28], "every single agent gets its own agent identity"
[^81]: Session: [BRK240](https://ignite.microsoft.com/en-US/sessions/BRK240) at [20:46], "So your agent never has access to credentials."
[^82]: Session: [BRK240](https://ignite.microsoft.com/en-US/sessions/BRK240) at [21:57], "You can set cost limits at four different levels."
[^83]: Session: [BRK423](https://ignite.microsoft.com/en-US/sessions/BRK423) at [06:26], "The second one is about splitting the brain from the hand."
[^84]: Session: [BRK423](https://ignite.microsoft.com/en-US/sessions/BRK423) at [07:31], "we need to do it outside the sandbox because we don't trust the code in the sandbox to go do it"
[^85]: Session: [BRK423](https://ignite.microsoft.com/en-US/sessions/BRK423) at [28:35], "the tool that will actually process that document securely is running inside of an ACA sandbox"
[^86]: Session: [BRK423](https://ignite.microsoft.com/en-US/sessions/BRK423) at [42:29], "Isolation becomes property of the sandbox, not of our code."
[^87]: Session: [THR901](https://ignite.microsoft.com/en-US/sessions/THR901) at [23:16], "we are trying to provision this app as Azure Container Apps Express."
[^88]: Session: [BRK240](https://ignite.microsoft.com/en-US/sessions/BRK240) at [22:59], "our Foundry hosted agents have GA'd for quite a few months"
[^89]: News: [Build once, reuse across your agent fleet: Tools and Toolboxes in Foundry](https://devblogs.microsoft.com/foundry/build-once-reuse-across-your-agent-fleet-tools-and-toolboxes-in-foundry/)
[^90]: News: [Hosted agents in Foundry Agent Service at Ignite 2026: from pilot to production inside your enterprise boundaries](https://devblogs.microsoft.com/foundry/hosted-agents-foundry-agent-service-ignite-2026/)
[^91]: News: [Public Preview: Central governance of hosted-agent outbound domains in Foundry Agent Service](https://azure.microsoft.com/updates?id=581328)
[^92]: News: [Generally Available: Deploy hosted agents from your own container registry in Foundry Toolkit for VS Code](https://azure.microsoft.com/updates?id=581478)
[^93]: Repo: [infra/local-reactor/requirements.txt#L1-L3](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/infra/local-reactor/requirements.txt#L1-L3) and [src/orchestrator/requirements.txt#L1-L7](https://github.com/microsoft/ignite26-LAB722/blob/ec4a7e09ccc8b47f5aea6f6e7a3b1ee45bf1fda7/src/orchestrator/requirements.txt#L1-L7)
[^94]: Learn: [Deployment types for Microsoft Foundry Models](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/deployment-types)
