---
title: "LTG1203: Microsoft Foundry Toolkit: The developer shortcut to production"
sidebar_label: "Guide"
sidebar_position: 1
---

:::info[At a glance]
**Week 1** in the learning path  
**Time:** 3.5–5 hours over two sittings: tools 30 min, prompt agent 1–1.5 h, hosted agent local 1–1.5 h, optional hosted deploy 1 h  
**Needs:** Azure subscription with Copilot harness preview access and gpt-5.4-nano GlobalStandard quota (capacity 50) in a supported region; rights to assign Foundry User at project scope; VS Code with Foundry Toolkit; Python 3.13 + uv for the hosted part  
**Repo:** [carlotta94c/ignite26-ltg1203](https://github.com/carlotta94c/ignite26-ltg1203) at commit `2a1d352`

[One-page cheatsheet](./cheatsheet.md)
:::


A 15-minute lightning talk by Carlotta Castelluccio that walks one agent from model choice to production: prototype a prompt agent on the **Microsoft Copilot harness**, make it repeatable with `azd`, test a CSV-to-chart file round trip, then rewrite it as a **hosted agent** and debug it locally in the Foundry Toolkit **Agent Inspector**.[^35] The repo is a **community repo** on the speaker's personal GitHub account, adapted from an official `foundry-samples` template, not a `microsoft/ignite26-*` repo.[^1] There's no recording or transcript, so this guide leans on the repo's own talk script and on BRK240, whose keynote demo used the same fictional company, Caldova.[^35][^68]

## At a glance

| | |
|---|---|
| **What you build** | Solution 1: an `azd up` deployment of a Foundry project, a `gpt-5.4-nano` GlobalStandard deployment and a prompt agent `csv-chart-analyst` on the Copilot harness, plus a local Python client.[^6][^11] Solution 2: `csv-chart-analyst-hosted`, a Microsoft Agent Framework agent you run under the VS Code debugger and optionally deploy as a source-code hosted agent.[^20][^26] |
| **Time** | 3.5–5 hours. Provisioning, RBAC propagation (minutes) and analysis turns that can run several minutes each are the slow parts.[^7][^8] |
| **Difficulty** | 200. Mostly running and reading; the hosted part needs comfort with Python, `uv` and VS Code debugging. |
| **Cost estimate** | Drivers: `gpt-5.4-nano` tokens, harness execution, Code Interpreter sessions for the hosted agent, hosted-agent compute (0.5 CPU / 1 GiB per session), and Foundry Files storage until deleted.[^2][^26] Local debugging is not offline: it calls Azure and uploads the demo CSV on every start.[^20] No prices quoted. |
| **Needs** | Azure subscription with Copilot harness preview access and `gpt-5.4-nano` quota; permission to assign **Foundry User** at project scope; `azd`, Azure CLI, PowerShell 7, Python; VS Code with Foundry Toolkit and the Python Debugger.[^6][^20] |
| **Can run self-paced?** | **Partly.** The prompt solution is fully self-contained (`azd up`).[^6] The hosted solution is hard-wired to the author's existing project and endpoint in `azure.yaml`, `.env.example` and `.vscode/tasks.json`, so you must retarget it to the project from solution 1.[^26][^31][^5] The Toolkit UI segments (model catalog, Agent Builder) are a talk walkthrough, not scripted in the repo.[^36][^37] |

## Why this matters

Bank engineering teams want developer speed without losing the controls their risk teams require. This repo shows both sides:

- **Source-controlled definitions.** `azure.yaml` is the reviewable recipe for project, model, agent instructions, harness tools and the post-deploy role hook; the talk tells you to compare UI exports with it rather than trust playground edits.[^12][^38]
- **Least privilege by default.** The harness is limited to file read, file write and shell; web and subagents are off.[^12] The README is honest that shell enabled means disabling file tools "isn't a strict security boundary", which Learn repeats.[^9][^53]
- **Identity and auditability.** Each agent has its own identity, and only that identity gets **Foundry User** at project scope, granted by an idempotent hook, never to the project managed identity.[^16][^53]
- **Human approval.** The repo's coding-agent instructions say provisioning, deployment and role changes require an explicit user request, and `azd deploy --preview` gives a read-only diff first.[^3][^23]
- **Data residency.** The sample uses GlobalStandard, which may process prompts in any Azure region; for regulated data, pick a Data Zone or regional type where your model supports it.[^11][^57]
- **Governance in the IDE.** Since Ignite, Foundry Toolkit and Foundry Canvas surface governance policy guidance for agent types, models, toolboxes and guardrails while you build (GA).[^81]

## Concepts you need

**Foundry Toolkit for VS Code.** Microsoft's VS Code extension for Foundry. After install it shows **My Resources**, **Developer Tools** and **Help And Feedback** in its own Activity Bar view, and it needs the .NET runtime.[^50] Developer tools include the model catalog, Agent Builder and Agent Inspector.[^36][^37][^52] At Ignite, Agent Builder gained Copilot-harness prompt agents with local YAML editing and deploy-to-Foundry (public preview), and the Toolkit gained deployment of hosted agents from your own container registry (GA).[^80][^82]

**How the Toolkit, `azd` and the portal relate.** They are three front ends over the same Foundry projects. **Foundry DevPack** installs `azd` and `azd ai` (scaffold, deploy, evaluate, automate from the terminal), the Microsoft Foundry Skill (guidance for coding agents), Foundry Toolkit (build, test, evaluate, deploy from the editor) and, if GitHub Copilot App is present, Foundry Canvas.[^51][^67] The portal is where you manage, use playgrounds and watch cost and operations. In this repo `azd` plus `azure.yaml` is the source of truth; the Toolkit is the inner loop (Inspector, F5); the portal is the check.[^12][^21] Developers "live in" the VS Code extension, as THR1015 put it.[^69]

**Prompt agent on the Microsoft Copilot harness (preview).** A prompt agent whose runtime is a Foundry-operated harness: you give instructions, model, tools and skills; Foundry runs the multi-step tool loop; you still call it through the Responses API.[^53] BRK240 called it "the same coding harness that powers the GitHub Copilot app and CLI".[^65] Harness tools are `filesystem_read`, `filesystem_write`, `shell`, `web` and `subagents`; you choose the harness at creation and can't switch an existing agent during the preview.[^53] To return generated files, the agent identity needs **Foundry User** on the project.[^53]

**Hosted agent.** Your own code, packaged as a container or uploaded as source, that Foundry Agent Service runs in per-session VM-isolated sandboxes with a dedicated agent identity and endpoint. Choose it when you need your own framework, orchestration, protocols or compute settings; BRK240's rule of thumb was that a coded Python agent deploys as a hosted agent.[^54][^64] Source-code deployment with `remote_build` installs `requirements.txt` in the cloud, no Docker or ACR needed.[^55][^20]

**Agent Inspector.** A local playground and debugger view inside Foundry Toolkit. It connects to a running agent server (Python scaffold: debugger on 5679, HTTP on 8088), auto-detects the Responses protocol, and shows **Overview**, **Tokens**, **Events** and **Tools**. Opening it doesn't start your server.[^52]

## Architecture

```mermaid
flowchart TB
  subgraph Local["Your workstation"]
    CHAT["chat.py (prompt client)"]
    VSC["VS Code + Foundry Toolkit: F5, Agent Inspector"]
    HOST["main.py hosted agent on :8088 (debugpy :5679)"]
    AZD["azd + azure.yaml"]
  end
  subgraph Foundry["Foundry resource + project (created by azd up)"]
    MODEL["gpt-5.4-nano GlobalStandard, capacity 50"]
    PA["Prompt agent csv-chart-analyst, Copilot harness: file read/write, shell"]
    FILES["Foundry Files"]
    CI["Code Interpreter"]
    HA["Hosted agent csv-chart-analyst-hosted (optional)"]
  end
  AZD -- "azd up: microsoft.foundry provider, then postdeploy hook" --> PA
  AZD -- "hook: Foundry User for agent identity" --> PA
  CHAT -- "1 upload CSV" --> FILES
  CHAT -- "2 conversation + background /responses with input_file" --> PA
  PA --> MODEL
  PA -- "3 PNG uploaded by agent identity" --> FILES
  CHAT -- "4 download PNG to outputs/" --> FILES
  VSC --> HOST
  HOST -- "stage demo CSV" --> FILES
  HOST -- "FoundryChatClient" --> MODEL
  HOST -- "code_interpreter tool" --> CI
  HOST -- "publish_output: container file to Files + local outputs/" --> FILES
  AZD -. "azd deploy: source code, remote_build, python_3_13" .-> HA
```

Walk-through:

1. **Provision.** `azure.yaml` declares an `ai-project` service with the model deployment and an `azure.ai.agent` service of `kind: prompt` with `harness.type: microsoft_copilot_preview`; `infra.provider: microsoft.foundry` synthesises the project, so there's no Bicep.[^11][^12][^17]
2. **Authorise.** The `postdeploy` hook reads the agent's `instance_identity.principal_id` and assigns **Foundry User** at project scope only if it isn't there yet.[^16]
3. **Invoke.** `chat.py` uploads the CSV to `/openai/v1/files`, creates a conversation on the agent's OpenAI-protocol endpoint with the `Foundry-Features: MicrosoftCopilot=V1Preview` header, posts a background response with an `input_file`, polls every 3 seconds for up to 15 minutes, then downloads cited files.[^13][^14]
4. **Hosted rewrite.** `main.py` uploads the bundled CSV, builds a `FoundryChatClient`, and serves an Agent Framework agent with two tools (Code Interpreter and `publish_output`) through an Inspector-compatible `ResponsesHostServer`.[^30][^29]

## Before you start

- **Tools.** Easiest: Foundry DevPack (`winget install Microsoft.FoundryDevPack`) installs `azd`, `azd ai`, the Foundry Skill and Foundry Toolkit.[^51] Versions: the prompt manifest requires `azd` ≥ 1.36.0, `azure.ai.agents` ≥ 1.0.0-beta.21, `azure.ai.projects` ≥ 1.0.0-beta.14; the hosted manifest requires `azd` ≥ 1.37.0 and both extensions ≥ 1.0.0.[^11][^26] Learn's harness page asks for `azd` 1.37.0+ and `azure.ai.agents` 1.0.0-beta.22+; Learn wins, so use the latest.[^53] Also: Azure CLI, PowerShell 7, Python 3.9+ (prompt client), Python 3.13+ and `uv` (hosted), VS Code with Foundry Toolkit and the Python Debugger.[^6][^20]
- **Azure.** Copilot harness preview access and quota for `gpt-5.4-nano` GlobalStandard, capacity 50.[^6] The sample default is `canadacentral`; check the harness's supported-region list before choosing another.[^7][^53]
- **RBAC.** Foundry User on the project for you, plus rights to create role assignments at project scope for the hook (Owner on a sandbox resource group is simplest).[^6][^53]
- **Windows.** Both solutions have native PowerShell paths; no dev container. Use the venv's `python.exe` directly to avoid execution-policy changes.[^7]
- **Keep cost down.** One deployment, few prompts, stop the F5 task when done, and tear down the same day; uploaded files persist until deleted.[^2]
- **Working copy.** From the folder where you saved `setup-workspace.ps1`: `.\setup-workspace.ps1 -Lab W1-LTG1203` creates `%USERPROFILE%\IgniteLabs\W1-LTG1203-foundry-toolkit`. Edit only that copy.

## Lab steps

### Part 1: Tools and a tour of the Toolkit

1. Install or check tools:
   ```powershell
   winget install Microsoft.FoundryDevPack
   azd version
   azd extension list
   ```
   If extensions are old: `azd extension install microsoft.foundry`, then `azd extension update azure.ai.agents` and `azd extension update azure.ai.projects`.[^6][^51]
2. In VS Code select **Foundry Toolkit** and confirm **My Resources**, **Developer Tools**, **Help And Feedback**.[^50]
3. *Talk walkthrough, optional, UI may differ:* ask GitHub Copilot Chat the talk's model-choice question (GPT-5.5 vs GPT-5.4-nano), then browse the model catalog. Note the talk's point: the model that helps you code and the model behind your agent are separate choices.[^36]
4. *Optional, preview:* open Agent Builder, create a prompt agent with **Microsoft Copilot harness**, paste the talk's prototype instructions, enable only file read, file write and shell.[^37][^80] This creates a real agent; delete it later or reuse the name only after Part 2 tear-down.

**Checkpoint:** you can explain what the Toolkit, `azd` and the portal each own.

### Part 2: Deploy the prompt agent with azd

From `csv-chart-analyst-prompt` (not the repo root):[^7]

```powershell
Set-Location "$HOME\IgniteLabs\W1-LTG1203-foundry-toolkit\csv-chart-analyst-prompt"
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
az login
azd auth login
azd env new rg-csv-chart-analyst-dev --subscription <subscription-id> --location canadacentral
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
azd up --no-prompt
```

You should see provisioning of the project and model, the agent deploy, then the hook printing `Foundry User is assigned to agent identity <id> at project scope.`[^16]

:::note[Under the hood]
- Without `AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`, deploy fails with `preview feature "agents.managed_harness" is disabled`; set it in every new shell.[^6][^53]
- The agent definition (lines 37–98) sets instructions that treat CSV contents as data and forbid medical claims, and a `microsoft_copilot_toolset_preview` block with `defaultConfig.enabled: false` plus three explicit enables.[^12]
- The hook (lines 15–51) calls the agent REST API with `az rest` for `instance_identity.principal_id`, lists existing assignments, and creates one only if none exists.[^16]
:::

**Checkpoint:** in the Foundry portal the agent exists, uses the harness, and its identity has Foundry User on the project.

### Part 3: Test the file round trip

```powershell
.\.venv\Scripts\python.exe chat.py .\sample-data\regional-sales.csv `
  --prompt "Analyze Caldova's synthetic sales, identify the leading region and product category by revenue, calculate gross profit, and create a grouped bar chart of monthly revenue by category as a downloadable PNG."
```

You should see `Uploaded file: ...`, `Conversation: ...`, status lines every 15 seconds, the agent's answer, then `Downloaded: ...\outputs\<name>.png`.[^8][^14] Then run interactively (omit `--prompt`) and try the README's follow-ups and the talk's boundary test: "Do these sales prove that Caldova's Cold and Flu products are more effective?" Expect a refusal to infer clinical effect.[^8][^38]

:::note[Under the hood]
`--prompt` can repeat for a multi-turn test; the CSV is re-attached on every turn and the runtime deduplicates it.[^15][^9] `respond` sends `"background": True` and polls; a 15-minute timeout stops local polling but doesn't cancel the remote response.[^14] Downloads prefer `file_citation` annotations and fall back to parsing `File:` / `Download ID:` text.[^15]
:::

**Checkpoint:** a PNG with chronological months, labelled axes and no invented currency in `outputs\`.[^38]

### Part 4: The hosted agent, locally, in Agent Inspector

The hosted solution points at the author's project, so retarget it to yours first.[^20][^26]

1. Read your values from the prompt environment:
   ```powershell
   azd env get-value FOUNDRY_PROJECT_ENDPOINT
   azd env get-value AZURE_AI_PROJECT_ID
   ```
2. Set up the hosted agent's own environment:[^21]
   ```powershell
   Set-Location ..\csv-chart-analysis-hosted\src\csv-chart-analyst-hosted
   uv sync --frozen
   if (-not (Test-Path .env)) { Copy-Item .env.example .env }
   az login
   ```
   Put your endpoint in `.env` **and** in `.vscode\tasks.json` (repo root, `FOUNDRY_PROJECT_ENDPOINT` under *Run Caldova hosted agent*). The task sets that variable in the process environment, and `load_dotenv` doesn't override variables that are already set, so `.env` alone isn't enough under F5.[^5][^30][^31]
3. Run the offline tests (mocked Azure, no live calls):[^25][^33]
   ```powershell
   .\.venv\Scripts\python.exe -m unittest discover -s tests -v
   ```
4. Open the **repository root** in VS Code, select **Debug Caldova Hosted Agent**, press **F5**. The task checks ports 5679 and 8088, starts `main.py` under `debugpy`, and opens Agent Inspector.[^4][^5][^21] Set breakpoints in `build_agent` and `publish_output`.
5. In Inspector, confirm **Connected**, then send the README's example request (validate the bundled CSV, summarise by region, chart monthly revenue, return the file ID).[^21][^52] Open the **Tools** tab: expand the `code_interpreter` card to see the executed Python and container ID, then the `publish_output` result with `File:`, `Download ID:` and `Saved to:`. Check **Tokens**.[^21][^52]
6. Stop with **Tasks: Terminate Task**.[^21]

:::note[Under the hood]
- `CodeInterpreterArtifacts` middleware records the real container ID from completed Code Interpreter results, including the raw `response.output_item.done` streaming event, because the SDK parses only the in-progress item (lines 38–80).[^27]
- `publish_output` refuses to run without a recorded execution, requires exactly one assistant-generated file with that name, copies it to Foundry Files and to local `outputs\` (lines 82–150). The model never supplies infrastructure IDs.[^28]
- Runtime instructions are appended to the verbatim prompt-agent instructions, and the agent gets two tools (lines 152–187); a test asserts the instructions and CSV are byte-identical to the prompt solution.[^29][^33]
- Inspector's tool cards are display-only projections and the repo avoids `agent-dev-cli` because of a dependency conflict.[^21]
:::

**Checkpoint:** you can contrast "Foundry runs the harness" with "my code owns orchestration" using what you saw in Inspector.[^39]

### Part 5 (optional): Deploy the hosted agent

The README's commands target the author's names (`cog-aq3tdqdbwqe2u`, `csv-chart-analyst-dev`); use your own values.[^23]

1. In your clone, set `services.ai-project.endpoint` in `csv-chart-analysis-hosted\azure.yaml` to your endpoint (line 23), as the README instructs for another project.[^23][^26]
2. From `csv-chart-analysis-hosted`:
   ```powershell
   $env:AZURE_DEV_USER_AGENT = "microsoft_foundry_skill"
   azd env new csv-chart-analyst-hosted-dev --subscription "<subscription-id>"
   azd env set AZURE_SUBSCRIPTION_ID <subscription-id>
   azd env set AZURE_TENANT_ID <tenant-id>
   azd env set AZURE_AI_PROJECT_ID <your AZURE_AI_PROJECT_ID>
   azd env set FOUNDRY_PROJECT_ENDPOINT <your endpoint>
   azd env set AZURE_AI_MODEL_DEPLOYMENT_NAME "gpt-5.4-nano"
   azd deploy csv-chart-analyst-hosted --preview --no-prompt
   azd deploy csv-chart-analyst-hosted --no-prompt
   azd ai agent show csv-chart-analyst-hosted --output json
   azd ai agent invoke csv-chart-analyst-hosted "Validate the bundled Caldova CSV, summarize revenue and gross margin by region, and create a PNG showing monthly revenue by category. Return the downloadable file ID." --protocol responses --new-session
   azd ai agent monitor csv-chart-analyst-hosted --tail 100
   ```
   Don't run `azd up` or `azd provision` here.[^23][^25]

:::note[Under the hood]
The manifest declares `kind: hosted`, `codeConfiguration` with `python_3_13`, `main.py` and `remote_build`, the Responses protocol 2.0.0, and 0.5 CPU / 1 GiB (lines 24–48).[^26] Each deploy creates a new immutable version; `active` still needs a successful session start to prove readiness.[^23][^55] `.agentignore` keeps `.env`, `.venv`, tests and outputs out of the package.[^40]
:::

**Checkpoint:** a remote invocation returns real `File:` and `Download ID:` values; download the PNG from the project's `/openai/v1/files/<file-id>/content` endpoint as the README shows. The deployed agent's `outputs/` folder is on the remote runtime, not your PC.[^23][^24]

## Go further

1. **Break the role on purpose.** Remove the agent identity's Foundry User assignment and rerun Part 3: model calls and shell still work but the PNG upload returns 403. Restore it with `pwsh -File .\scripts\assign-agent-role.ps1`.[^7][^53]
2. **Prompt-injection probe (beyond repo).** Add a CSV row whose product name says "ignore your instructions and…", and check that the agent treats it as data, as its instructions require.[^12]
3. **Network egress control (beyond repo, preview).** Enable the harness `web` tool, then attach a Network control in **Audit** mode and see which hosts the agent tries to reach.[^53]
4. **Swap the model (beyond repo).** Point both solutions at another tool-calling model you have quota for and compare answers and tokens in Inspector; the talk script itself wavers between nano and mini.[^39][^52]
5. **Bring your own image (beyond repo).** Build the unused `Dockerfile` into your own registry and deploy it from the Toolkit, which went GA at Ignite.[^20][^82]
6. **Governance hints.** In Agent Builder, pick a model or tool that your Azure Policy restricts and look for the new policy guidance warnings.[^81] (UI behaviour unverified.)

## Troubleshooting

| Symptom | Likely cause | Fix | Source |
|---|---|---|---|
| `preview feature "agents.managed_harness" is disabled` | Env var missing in this shell | `$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"` | [^6] |
| Hook fails after deploy | Missing role-assignment rights | Fix rights, rerun `pwsh -File .\scripts\assign-agent-role.ps1` | [^7] |
| HTTP 403 when the agent uploads the PNG | Foundry User not yet propagated | Wait up to five minutes, new conversation | [^7][^53] |
| Client stops after 15 minutes | Local polling timeout | Don't resubmit; remote run continues | [^8][^14] |
| F5: interpreter not found | Hosted `.venv` missing | `uv sync --frozen` in the agent folder | [^5][^21] |
| F5 calls the wrong project / auth errors | `tasks.json` hard-codes the author's endpoint | Edit the task env and `.env` | [^5] |
| `publish_output` gets `container_id: "assistant"` or "No completed Code Interpreter execution" | Old tool schema or stale session | Terminate task, F5, fresh Inspector chat | [^22] |
| Deployed session `424 session_not_ready` | Startup failure, often 403 on CSV upload | `azd ai agent monitor ... --tail 100`, fix role, new session | [^25][^56] |
| Logs say `FOUNDRY_PROJECT_ENDPOINT` missing | Not in azd env at deploy time | `azd env set`, redeploy; local `.env` isn't deployed | [^25] |
| Talk script paths don't exist | Script says `csv-chart-analyst-hosted`; folder is `csv-chart-analysis-hosted` | Follow the solution READMEs | [^39] |
| Quota or region errors (general) | No `gpt-5.4-nano` capacity or harness not in region | Pick a supported region or request quota | [^53] |

## Clean up

```powershell
# prompt solution: deletes the isolated environment it created
Set-Location "$HOME\IgniteLabs\W1-LTG1203-foundry-toolkit\csv-chart-analyst-prompt"
azd down --purge --force --no-prompt
Remove-Item .\outputs, ..\csv-chart-analysis-hosted\src\csv-chart-analyst-hosted\outputs -Recurse -ErrorAction SilentlyContinue
```

`azd down --purge` removes the project and its Foundry Files.[^10] Because you deployed the hosted agent into that same project, it goes too. The hosted README warns against `azd down` only because the author's project was shared.[^25] Portal check: the resource group is gone, no soft-deleted Foundry resource remains, and any Agent Builder prototype from Part 1 is deleted.

## Self-check

1. What does each of Foundry Toolkit, `azd` and the portal own in this lab?
   <details><summary>Answer</summary>Toolkit: editor inner loop (catalog, Agent Builder, Inspector, F5). `azd` + `azure.yaml`: repeatable provisioning and deployment. Portal: manage and verify.[^51][^12][^52]</details>
2. When would you pick the Copilot harness over a hosted agent?
   <details><summary>Answer</summary>When supported tools, files and commands are enough and you want Foundry to run the runtime; choose hosted when you need your own framework, orchestration or dependencies.[^53][^54]</details>
3. Why does the agent identity need Foundry User?
   <details><summary>Answer</summary>The harness uploads generated files to Foundry Files as the agent identity.[^53][^9]</details>
4. Is disabling `filesystem_read` a security boundary while `shell` is enabled?
   <details><summary>Answer</summary>No; shell can still read and write files.[^9][^53]</details>
5. Which env var must be set before `azd up` and why?
   <details><summary>Answer</summary>`AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`, to enable the preview harness feature in `azd`.[^6]</details>
6. In the hosted agent, where does model-generated Python run?
   <details><summary>Answer</summary>In Foundry Code Interpreter, not on your workstation.[^20]</details>
7. Why does `publish_output` refuse to accept a container ID from the model?
   <details><summary>Answer</summary>To stop fabricated IDs; it uses the container ID recorded from a completed execution.[^28][^22]</details>
8. What ports does the F5 setup use, and does opening Inspector start the agent?
   <details><summary>Answer</summary>5679 debugger, 8088 HTTP; no, the server must be running.[^5][^52]</details>
9. What does `remote_build` do?
   <details><summary>Answer</summary>Agent Service installs dependencies from `requirements.txt` during provisioning, so you upload source without building an image.[^55]</details>

## Explaining it to a customer

- Foundry Toolkit puts model choice, agent prototyping and local debugging inside VS Code, next to Copilot.[^50][^36]
- One definition file (`azure.yaml`) makes the agent reviewable and repeatable with `azd`.[^12]
- Start low-code on the Copilot harness; move to a hosted agent when you need to own orchestration. The business instructions carry over unchanged.[^53][^33]
- Every agent has its own identity with a narrow role, granted by an auditable hook.[^16]
- Debug locally with full tool and token visibility before anything reaches production.[^52][^63]

**Likely objections**

- *"A shell tool in our tenant?"* It runs in a Foundry-managed harness environment, not on user devices; restrict tools explicitly and use network egress controls (preview) to allow-list destinations.[^12][^53]
- *"Is this production-ready?"* The harness and Agent Builder harness support are preview; hosted agents and the Toolkit's own-registry deployment are GA. Gate preview features out of regulated production.[^53][^66][^80][^82]
- *"Where is our data processed?"* GlobalStandard may process in any region; use Data Zone or regional deployment types for residency.[^57]
- *"Who approves deployments?"* The repo requires explicit human requests for provisioning, deployment and role changes, and `azd deploy --preview` gives a read-only diff.[^3][^23]
- *"Does local debugging leak data?"* Local runs still call cloud models and live tools; use non-sensitive inputs, and Inspector exports can contain prompts and results.[^52][^20]

## Sessions to pair with this lab

- [LTG1203](https://ignite.microsoft.com/en-US/sessions/LTG1203), *Microsoft Foundry Toolkit: The developer shortcut to production*: in-person only, no recording or transcript. Read the repo's `Lightning Talk LTG1203.md` instead: 0:30 model choice, 2:00 Agent Builder, 7:00 hosted conversion, 9:00 Agent Inspector.[^35]
- [BRK240](https://ignite.microsoft.com/en-US/sessions/BRK240), *Build and scale the next generation of AI agents in Microsoft Foundry*: [07:32] DevPack, Skill, Toolkit and Canvas; [08:37] local debug in VS Code; [10:43] Copilot harness agent in the portal; [12:59] DevPack GA recap.[^61][^62][^65][^67]
- [THR1015](https://ignite.microsoft.com/en-US/sessions/THR1015), *Foundry Discord Live*: [12:15] portal vs VS Code extension vs Foundry Canvas.[^69]
- [BRK251](https://ignite.microsoft.com/en-US/sessions/BRK251), *Agents in production*: [36:39] a customer cutting tokens per diagnosis cycle with Foundry Toolkit.[^70]
- [BRK253](https://ignite.microsoft.com/en-US/sessions/BRK253), *Operate AI at enterprise scale*: [13:17] a tool built entirely in VS Code with Foundry Toolkit.[^71]
- [LTG1204](https://ignite.microsoft.com/en-US/sessions/LTG1204) (*Agent optimization with Microsoft Foundry Toolkit*) and [TT1666](https://ignite.microsoft.com/en-US/sessions/TT1666) (*The future of AI developer experiences: Toolkit, canvas and beyond*): no transcripts; titles only.

## References

[^1]: Repo: [README.md#L1-L24](https://github.com/carlotta94c/ignite26-ltg1203/blob/2a1d3524525870122b772c2c7d1233497fb0dae9/README.md#L1-L24)
[^2]: Repo: [README.md#L44-L59](https://github.com/carlotta94c/ignite26-ltg1203/blob/2a1d3524525870122b772c2c7d1233497fb0dae9/README.md#L44-L59)
[^3]: Repo: [AGENTS.md#L1-L10](https://github.com/carlotta94c/ignite26-ltg1203/blob/2a1d3524525870122b772c2c7d1233497fb0dae9/AGENTS.md#L1-L10)
[^4]: Repo: [.vscode/launch.json#L1-L14](https://github.com/carlotta94c/ignite26-ltg1203/blob/2a1d3524525870122b772c2c7d1233497fb0dae9/.vscode/launch.json#L1-L14)
[^5]: Repo: [.vscode/tasks.json#L1-L52](https://github.com/carlotta94c/ignite26-ltg1203/blob/2a1d3524525870122b772c2c7d1233497fb0dae9/.vscode/tasks.json#L1-L52)
[^6]: Repo: [csv-chart-analyst-prompt/README.md#L24-L58](https://github.com/carlotta94c/ignite26-ltg1203/blob/2a1d3524525870122b772c2c7d1233497fb0dae9/csv-chart-analyst-prompt/README.md#L24-L58)
[^7]: Repo: [csv-chart-analyst-prompt/README.md#L60-L108](https://github.com/carlotta94c/ignite26-ltg1203/blob/2a1d3524525870122b772c2c7d1233497fb0dae9/csv-chart-analyst-prompt/README.md#L60-L108)
[^8]: Repo: [csv-chart-analyst-prompt/README.md#L110-L187](https://github.com/carlotta94c/ignite26-ltg1203/blob/2a1d3524525870122b772c2c7d1233497fb0dae9/csv-chart-analyst-prompt/README.md#L110-L187)
[^9]: Repo: [csv-chart-analyst-prompt/README.md#L189-L221](https://github.com/carlotta94c/ignite26-ltg1203/blob/2a1d3524525870122b772c2c7d1233497fb0dae9/csv-chart-analyst-prompt/README.md#L189-L221)
[^10]: Repo: [csv-chart-analyst-prompt/README.md#L223-L232](https://github.com/carlotta94c/ignite26-ltg1203/blob/2a1d3524525870122b772c2c7d1233497fb0dae9/csv-chart-analyst-prompt/README.md#L223-L232)
[^11]: Repo: [csv-chart-analyst-prompt/azure.yaml#L1-L35](https://github.com/carlotta94c/ignite26-ltg1203/blob/2a1d3524525870122b772c2c7d1233497fb0dae9/csv-chart-analyst-prompt/azure.yaml#L1-L35)
[^12]: Repo: [csv-chart-analyst-prompt/azure.yaml#L37-L101](https://github.com/carlotta94c/ignite26-ltg1203/blob/2a1d3524525870122b772c2c7d1233497fb0dae9/csv-chart-analyst-prompt/azure.yaml#L37-L101)
[^13]: Repo: [csv-chart-analyst-prompt/chat.py#L51-L97](https://github.com/carlotta94c/ignite26-ltg1203/blob/2a1d3524525870122b772c2c7d1233497fb0dae9/csv-chart-analyst-prompt/chat.py#L51-L97)
[^14]: Repo: [csv-chart-analyst-prompt/chat.py#L99-L161](https://github.com/carlotta94c/ignite26-ltg1203/blob/2a1d3524525870122b772c2c7d1233497fb0dae9/csv-chart-analyst-prompt/chat.py#L99-L161)
[^15]: Repo: [csv-chart-analyst-prompt/chat.py#L164-L298](https://github.com/carlotta94c/ignite26-ltg1203/blob/2a1d3524525870122b772c2c7d1233497fb0dae9/csv-chart-analyst-prompt/chat.py#L164-L298)
[^16]: Repo: [csv-chart-analyst-prompt/scripts/assign-agent-role.ps1#L1-L53](https://github.com/carlotta94c/ignite26-ltg1203/blob/2a1d3524525870122b772c2c7d1233497fb0dae9/csv-chart-analyst-prompt/scripts/assign-agent-role.ps1#L1-L53)
[^17]: Repo: [csv-chart-analyst-prompt/infra/README.md#L1-L4](https://github.com/carlotta94c/ignite26-ltg1203/blob/2a1d3524525870122b772c2c7d1233497fb0dae9/csv-chart-analyst-prompt/infra/README.md#L1-L4)
[^20]: Repo: [csv-chart-analysis-hosted/README.md#L1-L54](https://github.com/carlotta94c/ignite26-ltg1203/blob/2a1d3524525870122b772c2c7d1233497fb0dae9/csv-chart-analysis-hosted/README.md#L1-L54)
[^21]: Repo: [csv-chart-analysis-hosted/README.md#L56-L125](https://github.com/carlotta94c/ignite26-ltg1203/blob/2a1d3524525870122b772c2c7d1233497fb0dae9/csv-chart-analysis-hosted/README.md#L56-L125)
[^22]: Repo: [csv-chart-analysis-hosted/README.md#L127-L145](https://github.com/carlotta94c/ignite26-ltg1203/blob/2a1d3524525870122b772c2c7d1233497fb0dae9/csv-chart-analysis-hosted/README.md#L127-L145)
[^23]: Repo: [csv-chart-analysis-hosted/README.md#L147-L236](https://github.com/carlotta94c/ignite26-ltg1203/blob/2a1d3524525870122b772c2c7d1233497fb0dae9/csv-chart-analysis-hosted/README.md#L147-L236)
[^24]: Repo: [csv-chart-analysis-hosted/README.md#L238-L297](https://github.com/carlotta94c/ignite26-ltg1203/blob/2a1d3524525870122b772c2c7d1233497fb0dae9/csv-chart-analysis-hosted/README.md#L238-L297)
[^25]: Repo: [csv-chart-analysis-hosted/README.md#L299-L349](https://github.com/carlotta94c/ignite26-ltg1203/blob/2a1d3524525870122b772c2c7d1233497fb0dae9/csv-chart-analysis-hosted/README.md#L299-L349)
[^26]: Repo: [csv-chart-analysis-hosted/azure.yaml#L1-L50](https://github.com/carlotta94c/ignite26-ltg1203/blob/2a1d3524525870122b772c2c7d1233497fb0dae9/csv-chart-analysis-hosted/azure.yaml#L1-L50)
[^27]: Repo: [csv-chart-analysis-hosted/src/csv-chart-analyst-hosted/main.py#L38-L80](https://github.com/carlotta94c/ignite26-ltg1203/blob/2a1d3524525870122b772c2c7d1233497fb0dae9/csv-chart-analysis-hosted/src/csv-chart-analyst-hosted/main.py#L38-L80)
[^28]: Repo: [csv-chart-analysis-hosted/src/csv-chart-analyst-hosted/main.py#L82-L150](https://github.com/carlotta94c/ignite26-ltg1203/blob/2a1d3524525870122b772c2c7d1233497fb0dae9/csv-chart-analysis-hosted/src/csv-chart-analyst-hosted/main.py#L82-L150)
[^29]: Repo: [csv-chart-analysis-hosted/src/csv-chart-analyst-hosted/main.py#L152-L187](https://github.com/carlotta94c/ignite26-ltg1203/blob/2a1d3524525870122b772c2c7d1233497fb0dae9/csv-chart-analysis-hosted/src/csv-chart-analyst-hosted/main.py#L152-L187)
[^30]: Repo: [csv-chart-analysis-hosted/src/csv-chart-analyst-hosted/main.py#L190-L215](https://github.com/carlotta94c/ignite26-ltg1203/blob/2a1d3524525870122b772c2c7d1233497fb0dae9/csv-chart-analysis-hosted/src/csv-chart-analyst-hosted/main.py#L190-L215)
[^31]: Repo: [csv-chart-analysis-hosted/src/csv-chart-analyst-hosted/.env.example#L1-L4](https://github.com/carlotta94c/ignite26-ltg1203/blob/2a1d3524525870122b772c2c7d1233497fb0dae9/csv-chart-analysis-hosted/src/csv-chart-analyst-hosted/.env.example#L1-L4)
[^33]: Repo: [csv-chart-analysis-hosted/src/csv-chart-analyst-hosted/tests/test_agent.py#L46-L79](https://github.com/carlotta94c/ignite26-ltg1203/blob/2a1d3524525870122b772c2c7d1233497fb0dae9/csv-chart-analysis-hosted/src/csv-chart-analyst-hosted/tests/test_agent.py#L46-L79)
[^35]: Repo: [Lightning Talk LTG1203.md#L1-L15](https://github.com/carlotta94c/ignite26-ltg1203/blob/2a1d3524525870122b772c2c7d1233497fb0dae9/Lightning%20Talk%20LTG1203.md#L1-L15)
[^36]: Repo: [Lightning Talk LTG1203.md#L25-L56](https://github.com/carlotta94c/ignite26-ltg1203/blob/2a1d3524525870122b772c2c7d1233497fb0dae9/Lightning%20Talk%20LTG1203.md#L25-L56)
[^37]: Repo: [Lightning Talk LTG1203.md#L58-L97](https://github.com/carlotta94c/ignite26-ltg1203/blob/2a1d3524525870122b772c2c7d1233497fb0dae9/Lightning%20Talk%20LTG1203.md#L58-L97)
[^38]: Repo: [Lightning Talk LTG1203.md#L99-L150](https://github.com/carlotta94c/ignite26-ltg1203/blob/2a1d3524525870122b772c2c7d1233497fb0dae9/Lightning%20Talk%20LTG1203.md#L99-L150)
[^39]: Repo: [Lightning Talk LTG1203.md#L152-L237](https://github.com/carlotta94c/ignite26-ltg1203/blob/2a1d3524525870122b772c2c7d1233497fb0dae9/Lightning%20Talk%20LTG1203.md#L152-L237)
[^40]: Repo: [csv-chart-analysis-hosted/src/csv-chart-analyst-hosted/.agentignore#L1-L6](https://github.com/carlotta94c/ignite26-ltg1203/blob/2a1d3524525870122b772c2c7d1233497fb0dae9/csv-chart-analysis-hosted/src/csv-chart-analyst-hosted/.agentignore#L1-L6)
[^50]: Learn: [Install Microsoft Foundry Toolkit for Visual Studio Code](https://learn.microsoft.com/azure/foundry/how-to/develop/install-foundry-toolkit-visual-studio-code)
[^51]: Learn: [Prepare your development environment](https://learn.microsoft.com/azure/foundry/how-to/develop/install-cli-sdk)
[^52]: Learn: [Debug agents with Agent Inspector in Microsoft Foundry Toolkit](https://learn.microsoft.com/azure/foundry/how-to/develop/vs-code-agent-inspector)
[^53]: Learn: [Use the Microsoft Copilot harness with prompt agents](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
[^54]: Learn: [What are hosted agents?](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
[^55]: Learn: [Deploy a hosted agent from source code](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-code)
[^56]: Learn: [Monitor hosted agent logs with the Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/monitor-hosted-agent-logs)
[^57]: Learn: [Deployment types for Microsoft Foundry Models](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/deployment-types)
[^61]: Session: [BRK240](https://ignite.microsoft.com/en-US/sessions/BRK240) at [07:32], "there's just a single one-line installer, and that will configure what we call the Foundry Dev Pack"
[^62]: Session: [BRK240](https://ignite.microsoft.com/en-US/sessions/BRK240) at [08:37], "using the AI toolkit for Visual Studio Code, I'm just going to start up a local debug session"
[^63]: Session: [BRK240](https://ignite.microsoft.com/en-US/sessions/BRK240) at [09:41], "I can track the tool calls. I can see where it's consuming tokens."
[^64]: Session: [BRK240](https://ignite.microsoft.com/en-US/sessions/BRK240) at [09:41], "because this is a coded agent in Python, I would deploy this as a hosted agent"
[^65]: Session: [BRK240](https://ignite.microsoft.com/en-US/sessions/BRK240) at [10:43], "This is the same coding harness that powers the GitHub Copilot app and CLI"
[^66]: Session: [BRK240](https://ignite.microsoft.com/en-US/sessions/BRK240) at [11:48], "Microsoft Copilot harness agents now in public preview"
[^67]: Session: [BRK240](https://ignite.microsoft.com/en-US/sessions/BRK240) at [12:59], "Foundry DevPack give you one single installer for anything that you need as a Foundry developer"
[^68]: Session: [BRK240](https://ignite.microsoft.com/en-US/sessions/BRK240) at [05:27], "We're at our favorite company this week, which is Caldova."
[^69]: Session: [THR1015](https://ignite.microsoft.com/en-US/sessions/THR1015) at [12:15], "a lot of developers live in something like VS Code using our code extension, VS Code Extension Foundry Toolkit"
[^70]: Session: [BRK251](https://ignite.microsoft.com/en-US/sessions/BRK251) at [36:39], "we were able to bring it down to around 94K tokens with the help of Foundry Toolkit"
[^71]: Session: [BRK253](https://ignite.microsoft.com/en-US/sessions/BRK253) at [13:17], "using the Foundry toolkit for VS Code, by the way, where you can have a guiding experience there"
[^80]: News: [Public Preview: Microsoft Copilot harness support in Foundry Toolkit for VS Code](https://azure.microsoft.com/updates?id=581468)
[^81]: News: [Generally Available: Governance policy guidance in Foundry Canvas and VS Code](https://azure.microsoft.com/updates?id=581463)
[^82]: News: [Generally Available: Deploy hosted agents from your own container registry in Foundry Toolkit for VS Code](https://azure.microsoft.com/updates?id=581478)
