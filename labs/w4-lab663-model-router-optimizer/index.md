---
title: "LAB663: Build smarter AI systems with model router and agent optimizer"
sidebar_label: "Guide"
sidebar_position: 1
---

:::info[At a glance]
**Week 4** in the learning path  
**Time:** 4–5 hours over two sittings (deploy + 7 notebooks incl. service waits), plus 1–2 hours for Go further  
**Needs:** Azure subscription with Owner (or Contributor + User Access Administrator), quota for gpt-5.4, gpt-5.4-mini and model router (Global Standard); Docker Desktop for the dev container; GitHub Copilot optional  
**Repo:** [microsoft/ignite26-LAB663](https://github.com/microsoft/ignite26-LAB663) at commit `f5b60e9`

[One-page cheatsheet](./cheatsheet.md)
:::


You take TrailMate, a grounded product-support prompt agent with file search over ten manuals, and run it through a measured "hill climb": find weaknesses with **insights**, turn "good" into a number with a **Rubric evaluator**, let the **agent optimizer** propose better instructions, then test whether **model router** cuts cost without losing quality.[^1][^2] The lab's real lesson is the discipline around those features: frozen datasets, a held-out test set, complete coverage, pre-declared promotion rules and human review before anything is promoted.[^82]

## At a glance

| | |
|---|---|
| **What you build** | A Foundry project with `gpt-5.4`, `gpt-5.4-mini`, four model router deployments (`mr-default`, `mr-cost`, `mr-quality`, `mr-subset`), Application Insights tracing, and a `trailmate` prompt agent that climbs from v0 to a v3 checkpoint across seven notebooks.[^9][^6] |
| **Time** | Repo target is 60 minutes for the core notebooks, with deployment and reading before the clock starts, but the authors say the timing is unverified.[^1][^42] Plan 4–5 hours for a careful self-paced run: Module 5 alone runs six two-repeat evaluation batches plus rubric generation and an optimizer job.[^62][^67][^79] |
| **Difficulty** | 300. Python and SDK-level work in notebooks; the hard part is reading evaluation evidence, not the code. |
| **Cost estimate** | Drivers: tokens on the two chat models; model router's routing fee per million input tokens plus the selected model's usage[^85]; the LLM judge on every evaluation item; the optimizer job (one Skillable dry-run job: about 1.9M tokens, est. $5.37)[^79]; insights analysis[^88]; Application Insights ingestion[^91]. No other prices here; see the [model router pricing page](https://azure.microsoft.com/pricing/details/ai-foundry-models/model-router/). |
| **Needs** | Your own Azure subscription, Owner or Contributor + User Access Administrator, quota for the three model families in one region, and the dev container or Codespace (Python, Azure CLI, Bicep).[^3] |
| **Can run self-paced?** | **Yes.** The repo has a full self-guided path (`infra/deploy.sh` + notebooks) separate from the Skillable path.[^1] Caveats: rubric generation and the optimizer are preview, the lab calls insights through a `beta` SDK surface, and all three must work in *your* subscription; the authors also saw router + file-search HTTP 500s in their own rehearsal.[^7][^27][^42] |

## Why this matters

For a bank or insurer, "the agent seems better" is not a release criterion. Model-risk teams want evidence that a change helped on data it never saw, with no regression in a high-impact category. The lab codes exactly that: a held-out `test` set, two repeats per measurement to expose noise, a per-category and per-guard-case quality gate, and a `REVIEW_APPROVED = False` flag a human must flip before promotion.[^45][^68][^36] It maps onto the controls FSI architects ask about:

- **Auditability.** Every change is a new immutable agent version; the notebooks record version IDs, dataset fingerprints, deployment configuration and raw evaluation output.[^34][^32] Traces land in your own Application Insights with your retention settings.[^91]
- **Cost control.** Token reductions are not "savings" until every serving model has a verified regional price and every request was scored; unknown cost is never zero.[^37][^41]
- **Data residency.** The lab deploys Global Standard, which the repo flags does not promise in-region processing; Learn confirms routed requests can be processed in any geography hosting the selected model, while Data Zone Standard stays in the data zone.[^10][^85]
- **Model risk and human approval.** The lab fails closed if routing configuration changes mid-experiment, and promotion needs measurement *and* a human.[^32][^68]

## Concepts you need

**Prompt agent and versions.** TrailMate is a Foundry Agent Service prompt agent (model, instructions, a `FileSearchTool` over a vector store) declared with `PromptAgentDefinition` and saved with `agents.create_version`; every change is a new version, called by name and version through the Responses API so versions compare side by side.[^30][^33]

**Tracing.** Foundry logs server-side traces for prompt agents automatically once Application Insights is connected; no code changes, 90 days in the portal.[^91] Insights, trace-based rubric generation and the optimizer all depend on complete traces.[^88][^98]

**Insights (GA).** A *monitor* is attached to one agent; a *run* analyzes traces over a lookback window with a GPT-5-or-newer judge and groups recurring behavior into findings with category, severity, linked traces and a proposed fix. Built-in categories include Hallucinations, Output quality and Cost & tokens, and you can add your own. Learn calls them decision support that can be wrong, so validate against the traces.[^88][^120]

**Rubric evaluator.** An LLM judge that scores a response against your own weighted *dimensions*.[^95] Quality rubrics report 1–5 normalized to 0.0–1.0 (or a pass/fail checklist); safety and task-level rubrics are preview. Foundry can generate one from agent context and traces, which you then review, edit and version.[^86][^99] The lab generates it from Module 4 traces plus your written gap list.[^59]

**Agent evaluators.** Built-in, mostly pass/fail evaluators: system-level (Task Completion, Task Adherence, Intent Resolution) and process-level (Tool Call Accuracy, Tool Selection and others).[^92] The core lab uses only its rubric.

**Agent optimizer (preview).** Evaluates a baseline agent version on a dataset, generates candidate configurations (instructions, function-tool descriptions, model selection for prompt agents; skills too for hosted agents), evaluates each candidate on the same dataset, and ranks them by a 0–1 composite score.[^87] It uses two models: an optimization model that writes candidates and an eval model that scores them.[^87] Learn treats an improvement under 0.03 as noise.[^87] New at Ignite: "fix insights" sends selected insights straight into an optimization run, plus skill optimization from traces and cost optimization.[^102][^122][^123]

**Model router.** A routing model you call by one deployment name; for each request it picks a model from its pool and reports the serving model in the response's `model` field.[^85] Routing modes: **Balanced** (default; cheapest model within a small quality band of the best), **Quality**, and **Cost** (wider band). You can restrict a deployment to a model subset.[^85] Version `2025-11-18` is GA and the default; Responses API support is GA, while Messages API, Auto (`model="auto"`, no deployment), routing to your own deployments and AI Gateway integration are preview.[^85][^115][^116][^117][^118][^119] You pay a routing fee per million input tokens plus the selected model's usage.[^85]

**Held-out evaluation and the promotion gate.** The lab splits 36 cases into `practice` (traces for insights), `dev` (baseline and optimizer training) and `test` (final scoreboard, never seen by the optimizer), each covering six named failure modes.[^45][^44] A candidate is promoted only if every repeat scored all twelve questions, the gain beats the observed repeat spread on both sets, no category or guard case regressed, and a human approved.[^68][^36]

## Architecture

```mermaid
flowchart LR
  subgraph Local["Dev container / Codespace"]
    NB["Notebooks 00–06<br/>src/lab.py"]
    ST[".env · .lab-state.json<br/>.lab-results/"]
  end
  subgraph RG["rg-lab663-NNNN"]
    subgraph AIF["Foundry resource aif-lab663-xxxxxx (AIServices S0)"]
      PRJ["Project 'trailmate'<br/>(system-assigned identity)"]
      AG["Prompt agent 'trailmate'<br/>v0 → v1 → v2/v3 checkpoints"]
      VS["Vector store 'trailmate-manuals'<br/>10 manuals"]
      D1["gpt-5.4 · gpt-5.4-mini"]
      MR["mr-default · mr-cost<br/>mr-quality · mr-subset<br/>(model-router 2025-11-18)"]
      POOL["Router-selected model<br/>(from the router's pool)"]
      SVC["Evals · Rubric generation<br/>Insights monitor · Optimizer"]
    end
    APPI["Application Insights<br/>+ Log Analytics (30 days)"]
  end
  NB -- "Entra ID (DefaultAzureCredential)" --> PRJ
  NB -- "Responses API + agent_reference" --> AG
  AG -- "file_search" --> VS
  AG --> D1
  AG -. "router candidate versions" .-> MR
  MR -- "picks per request<br/>reply.model" --> POOL
  PRJ -- "server-side traces" --> APPI
  APPI --> SVC
  SVC -- "insights, rubric, scores,<br/>candidates" --> NB
  NB --> ST
```

How it fits together:

- `infra/main.bicep` wires three modules. Defaults: Global Standard SKU, 250K TPM capacity for every chat and router deployment, `gpt-5.4@2026-03-05` and `gpt-5.4-mini@2026-03-17`, and four router editions; `mr-subset` is Balanced over `gpt-5.6-sol`, `gpt-5.6-luna`, `gpt-5.4`, `gpt-5.4-mini` and `gpt-5.4-nano`.[^11]
- `modules/foundry.bicep` creates the AIServices account (public network access enabled) and project with system-assigned identities, deploys models one at a time (a router edition with no `mode`/`models` gets router defaults), and adds the project's `appinsights` connection.[^12][^13][^14] `modules/monitoring.bicep` adds Log Analytics (30-day retention) and workspace-based Application Insights.[^16]
- `modules/roles.bicep` grants **Foundry User** on the account to you and the project identity, **Monitoring Metrics Publisher** and **Monitoring Reader** on App Insights to the project identity, and **Log Analytics Reader** on App Insights to you.[^15]
- `deploy.sh` writes `.env` and runs `src/agent/01_build_agent.py`, which uploads the ten manuals to the `trailmate-manuals` vector store and creates v0 with the one-line instruction "You are a helpful agent."[^19][^29][^30]
- At runtime, `lab.connect()` builds an `AIProjectClient` with `allow_preview=True` and a policy that adds the `Foundry-Features: Evaluations=V1Preview` header, then gets an OpenAI-compatible client from it.[^31][^32] Agent calls go through `responses.create` with an `agent_reference`; evaluation runs use the `azure_ai_target_completions` data source with an `azure_ai_agent` target, so the service calls the agent and then the judge.[^33]

## Before you start

**Tools the repo expects.** The dev container (or a Codespace): Python 3.13 image with the Azure CLI (Bicep enabled) and Copilot CLI features, plus Python, Jupyter and Bicep extensions.[^25] On create, `post-create.sh` builds `.venv`, installs `requirements.txt`, runs the environment check and registers the **Python (LAB663)** kernel.[^26] The key pin is `azure-ai-projects>=2.8.0,<2.11.0`: 2.8.0 is the first with the optimization job API, and 2.11.0 removed `beta.agent_insight_monitors`, which notebook 04 uses.[^27] The environment check confirms the preview operations exist (rubric generation, insights runs, optimization jobs, candidate promotion) before any Azure call.[^28]

:::warning[Learn vs repo: SDK version]
Learn's insights article now installs `azure-ai-projects>=2.11.0` and calls `project_client.agent_insight_monitors` (no `beta`).[^88] The repo deliberately stays below 2.11.0 because its notebook uses the `beta` path.[^27] For the lab, follow the repo pin. For your own code after the lab, follow Learn.
:::

**Windows 11 notes.** You have Docker Desktop, so use **Dev Containers: Reopen in Container** on the cloned repo; that matches the README's primary path.[^1] If you prefer native Windows, the self-guided guide documents the venv setup in PowerShell[^4]:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe .\src\check_environment.py --register-kernel
```

and the repo ships a PowerShell 7 port of the deploy script, `pwsh -NoProfile -File .\infra\pwsh\deploy.ps1`, with the same questions and variables.[^23] Don't mix the two deploy paths for one environment. Notebooks 01 and 06 shell out to `az`, so on Windows it must be on the kernel's PATH and signed in.[^32]

**Azure resources, models, quota.** Six deployments at 250K TPM each by default: `gpt-5.4`, `gpt-5.4-mini`, and four `model-router@2025-11-18` deployments (so router quota for 1,000K TPM). MAI image models are optional and skipped where the region lacks them.[^11][^10] `deploy.sh` checks the regional catalog for both chat models and `model-router@2025-11-18` before creating anything.[^18] It does **not** check the five models in `mr-subset`'s list, so a region missing one of them could fail at the Bicep step (inferred from the code, not documented).[^18][^11] To lower the quota you need, set `LAB663_CAPACITY` before running the script.[^17] Lower capacity does not lower token cost; it only lowers the throttle ceiling (general).

**Region.** Stay in the default `eastus` unless quota forces a move: insights supports it, and `data/pricing.json` is pinned to it, so the cost helper reports "unknown" in any other region.[^17][^88][^39][^37]

**RBAC.** Owner, or Contributor plus User Access Administrator, to create the group and role assignments.[^3][^10] Role propagation can take minutes; the agent bootstrap waits up to 10 minutes on HTTP 403/404.[^126] GitHub Copilot is a suggested pre-check only; no notebook depends on it.[^3]

**Keep cost down.** Leave `RUN_ALL_EDITIONS = False` (notebook 06) and `COMPARE_ALL_PHOTOS = False` (notebook 03), skip the optional reasoning-effort cell (notebook 02), keep `max_candidates=3` and read the optimizer estimate first.[^69][^51][^50][^63] Rerun a waiting cell to *resume* saved run IDs rather than resubmitting, and tear down the same day with `--purge` to release quota.[^7][^21]

## Lab steps

The self-guided path is: prepare the environment, run `bash infra/deploy.sh` once, then notebooks `00` to `06` in `labs/core/` in order, one cell at a time with **Shift+Enter**.[^5][^6] Notebooks 04, 05 and 06 share `.lab-state.json`; run them sequentially, never in parallel.[^6]

:::note[What differs in the guided (Skillable) version]
At Ignite, learners got a pre-provisioned Windows VM and project, ran only notebook 01 and parts of 04–05 (up to starting the optimizer), and did the rest in the Foundry portal: starting an insights run, reading optimizer results, **Promote candidate**, switching Version 3 to `mr-default` in the playground, and scoring it with the rubric. Notebooks 05 (from 5.7) and 06 were optional "More" labs.[^80] The self-guided path keeps everything in code.
:::

### Part 0: Prepare and deploy (before the clock)

1. **Open the repo in the dev container** and let setup finish.
   *You should see:* setup reports a Bicep version and "All required tools are present." If it stops with `az bicep is not available`, run **Dev Containers: Rebuild Container**.[^3][^26]
2. **Deploy.** From the repo root:
   ```bash
   bash infra/deploy.sh
   ```
   Answer the subscription, region and chat-model prompts (or pre-set `AZURE_SUBSCRIPTION_ID`, `AZURE_LOCATION`, `LAB663_CHAT_MODELS`, `LAB663_CAPACITY`; `--yes` accepts defaults).[^17]
   *You should see:* a summary of what will be created, a `Go ahead? [y/N]` confirmation, then the deployment, and finally `TrailMate v0 is ready.`[^5][^19]

:::note[Under the hood]
The script signs in by device code if needed, checks model availability, registers the three resource providers, creates a **new** `rg-lab663-NNNN` every run, deploys `main.bicep`, writes `.env` with `umask 077`, and runs `01_build_agent.py` up to twice.[^18][^19][^20] The bootstrap refuses to reuse a `trailmate-manuals` vector store it has no local record of, waits for all ten manuals to index, and pins the v0 version ID in `.lab-state.json`.[^29][^30]
:::

3. **If only the agent step failed**, do not rerun `deploy.sh` (it would create a second resource group). Rerun just the bootstrap with the same `.env` and `.lab-state.json`:[^5]
   ```bash
   .venv/bin/python src/agent/01_build_agent.py
   ```

**Checkpoint:** `.env` exists, the portal shows six deployments and a `trailmate` agent at version 1.

### Part 1: Set the stage (notebooks 00–03)

**Notebook 00 · What are we building?** Reading only. Select the `.venv` kernel (top right should show `.venv (Python 3.13.x)`).[^6]

1. Run the cells that load a practice case and list the ten manuals.
2. Read the six failure modes: wrong product, overclaiming, making things up, wrong premise, out of lane, not useful.[^44] Run the crosstab cell.
   *You should see:* six rows by three columns (`practice`, `dev`, `test`) with two cases in every cell.[^45]
3. Run the last cell. *You should see:* `Found .env. On to notebook 01.`

**Notebook 01 · Set up and validate.** A PASS/FAIL scoreboard for every seam.

1. Run the environment, `.env` and connection cells, then **1.4**, which lists deployments and records the actual routing configuration via the Azure CLI.[^46]
2. Run **1.5**: sends "Say hello in five words." to both chat models and all four routers. *You should see:* router lines whose `answered by:` names an underlying model, not `mr-...`.[^46]

:::note[Under the hood]
`reply.model` is how a router reveals the model it chose.[^46][^90] `record_deployment_configuration()` saves each deployment's model, SKU and `routing` block and raises if it later changes, so a mid-experiment reconfiguration can't contaminate comparisons.[^32]
:::

3. Run **1.6–1.11**: pinned v0 (`'You are a helpful agent.'`), ten manuals indexed and attached, tracing connected, every quoted fact found by `src/02_validate_data.py`, then a deliberate call to a non-existent deployment.[^47]
   *You should see:* `Overall: PASS. Our camp is ready.` and a readable not-found error.

**Checkpoint:** every check passes. Re-run a failed cell after a few minutes if role assignments were still propagating.

**Notebook 02 · Choosing a model.**

1. Run **2.2–2.4**: easy, medium and hard questions about two tent manuals (manuals in the prompt, plain Responses calls, so only the model varies), sent to both models.[^48]
   *You should see:* a six-row table of seconds and tokens, then the answers.
2. Run **2.5** (dollar cost from `data/pricing.json`; "No prices yet" unless your region matches the file) and **2.8** (output tokens if only the hard question used the big model). Skip optional **2.6**, reasoning effort, whose hidden reasoning tokens are billed as output.[^49][^37][^50]

**Notebook 03 · Multi-model vs multi-modal.**

1. Run **3.2–3.3**: the small model identifies a product photo, then v0 answers "Is the Summit Breeze Jacket waterproof?" using the *confirmed* label, not the guess. *You should see:* a STOP warning if the guess was wrong (the authors' run confused it with the RainGuard jacket).[^51]
2. Run **3.4–3.6**: a hand-built router where `gpt-5.4-mini` labels each practice question easy or hard.[^52]

:::note[Under the hood]
The toy router pays for an extra labeling call per request and encodes your opinion of "hard".[^52] Model router replaces it with a trained routing model; Learn notes it routes on the text of a request only, even when images are attached.[^85]
:::

**Checkpoint:** you can say which of your questions need the big model, and why a toy router has proven nothing yet.

### Part 2: Make it work, v0 to v1 (notebook 04)

1. Run **4.1–4.2**: v0 answers practice cases `pr-03`, `pr-05`, `pr-09`, each printed next to the expected behavior.[^53]
   *You should see:* at least one answer that sounds helpful and is wrong (for example, an overclaim or an invented spec).
2. Run **4.3**: creates (or reuses) an insights monitor for `trailmate` with `gpt-5.4` as the analysis model.[^53]

:::note[Under the hood]
`project_client.beta.agent_insight_monitors.create(AgentInsightMonitorCreate(agent_name=..., model_deployment_name=...))`.[^53] Learn requires a GPT-5-or-newer GPT judge and a connected Application Insights resource; mini and nano work but larger variants give better insights.[^88] The project identity needs read access to telemetry, which the template grants as Monitoring Reader.[^15][^88]
:::

3. Run **4.4**: creates v1 with `src/agent/instructions-v1.md` (names TrailMate and its job, says nothing about missing information or off-topic requests), the same model and the same vector store. One lever: instructions.[^54]
   *You should see:* `Saved. TrailMate v1 is Foundry version 2` (your number may differ).
4. Run **4.5**: sends all twelve practice questions to v1, saving each answer to state as it goes.[^55]
5. Run **4.6**: read three v1 answers against expectations and **write down two or three problems in your own words** before Foundry weighs in.
6. Run **4.7** (a 60-second pause for ingestion), then **4.8**: starts an insights run with `lookback_hours=2`, retrying up to ten times while the service says telemetry is not ready.[^56]
   *You should see:* `Traces seen: N | analyzed: N` and `Insights created: N`. If `analyzed` is 0, wait for ingestion, set `START_NEW_INSIGHT_RUN = True` and rerun only that cell.[^56]
7. Run the two listing cells: a table of severity, category, trace count and title, then each insight's description.[^57]
8. Section **4.9**: compare Foundry's list with yours, then **edit** the `our_gaps` list (three "Replace me" lines) with gaps you actually saw, each prefixed with the failure mode it matches. The cell raises `ValueError` until you do.[^58]

:::note[Under the hood]
The gap list is saved to state and becomes one of the two sources for rubric generation in Module 5, which is why placeholder text is blocked.[^58][^59] (At Ignite, the Skillable guide supplied three prewritten gaps to save time.[^81])
:::

**Checkpoint:** v1 exists, `traces_analyzed > 0`, and `our_gaps` holds real observations. Aha: insights turned trace volume into ranked patterns with evidence, and they caught some things you didn't (and vice versa).[^57]

### Part 3: Make it better, v1 to v2 checkpoint (notebook 05)

The notebook declares its promotion rule *before* any scores: complete coverage, gain beyond the observed repeat spread on both sets, no category or guard regression, human review; otherwise keep v1.[^59]

1. Run **5.1**: loads pinned v0 and v1 and the dev/test cases.
2. Run **5.2**: generates a rubric evaluator from two sources, the Module 4 traces since `practice_started_at` and a prompt built from your gaps, using `gpt-5.4` to write it.[^59]
   *You should see:* `Rubric generation: ...` progress lines, then `Rubric created: trailmate-rubric-xxxxxx version 1`. The Skillable dry run took about 1 minute 47 seconds.[^79]

:::note[Under the hood]
`EvaluatorGenerationInputs` with a `TracesEvaluatorGenerationJobSource` and a `PromptEvaluatorGenerationJobSource`, submitted via `evaluators.begin_create_generation_job`; name and version are pinned in state.[^59] It's the code-first twin of the portal flow shown in BRK251.[^99]
:::

3. Run **5.3**: print the generated rubric, then the hand-written reference rubric `data/evaluators/trailmate-quality.yaml`.[^60] Check whether it catches "water-resistant" upgraded to "waterproof" and penalizes answering off-topic requests. The reference rubric is 1–5 and caps scores for invented specs or refusals; the generated one emits a 0–1 aggregate, so don't compare raw numbers across them.[^40][^38]
4. Run **5.4**: uploads `dev` and `test` as datasets versioned by a SHA-256 of the file, then creates one evaluation that uses your pinned rubric with `gpt-5.4` as judge.[^61]

:::note[Under the hood]
The key line is the data mapping `"response": "{{sample.output_items}}"`: the judge gets the agent's structured output, including file-search tool calls and retrieved results, not just the final text.[^61] The authors learned this the hard way: one captured tent answer scored 0.583 with final text only and 0.887 with tool evidence, because the rubric had retrieval criteria the judge couldn't otherwise verify.[^41]
:::

5. Run **5.5**: scores v0 and v1 on `dev`, **two repeats each**, then shows per-failure-mode scores.[^62]
   *You should see:* two rows with score, spread, tokens and `errored = 0`. A complete 12-question two-repeat batch took 213 seconds in the authors' rehearsal.[^6] If a run times out locally, rerun the cell: it resumes saved run IDs.[^124]

:::note[Under the hood]
`run_repeated_eval` saves run IDs the moment they exist, waits with a bound, writes the raw run and items to `.lab-results/<key>.json`, and marks the batch **invalid** if any run isn't `completed`, any item errored or was skipped, or any question lacks exactly one 0–1 rubric score.[^34] Invalid batches publish no score and no cost. Token usage is attributed per model with judge usage subtracted; if anything fails to reconcile, cost is "unknown".[^35]
:::

6. Run the **5.6** estimate cell: optimizer target = v1, training set = `dev`, evaluator = your rubric, eval model and writer model = `gpt-5.4`, `max_candidates=3`, `target_attributes=["instructions"]`.[^63]
   *You should see:* call counts and a cost range. The Skillable test run estimated about 62 agent calls and a range of roughly $0.97 to $4.88; the actual job then used about 1.9M tokens (est. $5.37), above the ceiling, and took about 10 minutes.[^81][^79]
7. Run the next cell to start the job **once**. It saves the job ID and polls for up to 20 minutes without cancelling or resubmitting.[^64] Use **The budget hearing** in the bonus notebook while you wait.[^78] A "deserialization error ... failsafe deserialization" warning is a known SDK message and safe to ignore if the job finishes.[^79]

:::warning[Learn vs repo: how optimization starts]
Learn documents prompt-agent optimization as starting from the **Optimize** tab wizard in the portal.[^87] The lab starts it from the preview SDK (`agents.begin_create_optimization_job`).[^64] Follow the repo for the lab; if the SDK call is rejected in your subscription, the portal wizard is the documented fallback (it will not populate `.lab-state.json`).
:::

8. Run **5.7–5.9**: list candidates (status, score, average tokens, rationale) and read the best one's full instructions; stage it as a *separate* agent, `trailmate-optimizer-candidate`, with v1's model and tools; then ask it the answerable guard cases and review any hedge words.[^65][^66] Ask: could it be winning by refusing too much?
9. Run **5.10–5.11**: v0, v1 and the candidate on the held-out `test` set (two repeats each), then the candidate's dev gain vs test gain.[^67]
   *You should see:* `Worth further review.` only if the gain beats the larger spread. The authors' own first run went from 0.53 to 0.55 with a 0.05 spread, which supports no claim.[^41]
10. Section **5.12**: read the instructions, guard answers and judge reasons, and only then decide on `REVIEW_APPROVED = True`. If every check passes and you approve, `promote_optimization_candidate` creates a new `trailmate` version and the cell verifies it matches what you measured; otherwise v1 is retained as the v2 checkpoint.[^68]

**Checkpoint:** `.lab-state.json` holds `v2_version` and `v2_promoted`. "No promotion" is a valid, honest outcome.[^68]

### Part 4: Make it optimal, v2 to v3 checkpoint (notebook 06)

1. Run **6.1**: loads the retained baseline and freezes the experiment *before* any router score: `RUN_ALL_EDITIONS = False` (only `mr-default`), `TOLERANCE = 0.05` maximum loss overall and in every difficulty and failure-mode category. It re-records the routing configuration.[^69]
   *Decide now* whether you want the extended four-edition run; the cell refuses to change editions or tolerance after a comparison starts.[^69]
2. Run **6.2**: the test set's difficulty mix (five easy of twelve). It's a teaching mix, not a traffic estimate.[^70]
3. Run **6.3**: sends an easy and a hard probe (with three manuals in the prompt) to each selected edition and pivots `reply.model`.[^70]
   *You should see:* which model each edition picked for each probe. The Skillable dry run hit a 400 error on this cell; if you do too, note it and move on, since it's illustrative only.[^79]

:::note[Under the hood]
The Bicep `routing` block sets the modes: `mr-cost` = Cost, `mr-quality` = Quality, `mr-subset` = Balanced over five listed models, `mr-default` = no block (router defaults).[^11][^13] Balanced picks the cheapest model within a small quality band (for example 1–2%) of the best, Cost widens the band (for example 5–6%), Quality ignores cost. A full-pool router gains new models without a version change, so record the date and observed model mix with every result.[^85][^70]
:::

4. Run **6.4–6.6**: stage `trailmate-<edition>-candidate` with the baseline's exact instructions and tools and only the model changed; evaluate it on `dev` (two repeats); then break scores down by difficulty with per-case evidence (serving model, score, error, judge reason).[^71][^72][^73]
   *You should see:* a board with validity, score, spread, errors, tokens, estimated dollars, p50/p95 latency and serving-model counts beside the baseline. `valid=False` means no comparison is possible; read the raw evidence with **Route detective** in the bonus notebook.[^72][^78]
5. Run **6.7–6.8**: the pre-declared gate on `dev` picks at most one candidate for a **single** held-out `test` check; set `REVIEW_APPROVED = True` only after reading answers and judge evidence. v3 is created on the router only if quality held on test, a priced saving was demonstrated and you approved; otherwise the v2 baseline stays.[^74][^75]
6. Run **6.9** and **6.12**: the v0 → v3 heatmap by failure mode, and the test-score delta by difficulty.[^76]

:::note[Under the hood]
`quality_failures` rejects a candidate for incomplete coverage, an overall or per-category drop beyond tolerance, or **any** guard-case drop.[^36] An earlier token-only rule in the repo hid a 0.15 drop on medium and 0.11 on hard questions for `mr-cost`, which is why cost wins now require verified prices for every serving model.[^37][^41] Learn's router-evaluation guidance agrees: set acceptance criteria first, group prompts by category, plan human review.[^89]
:::

**Checkpoint:** `.lab-state.json` holds `v3_version`, `v3_edition` and `v3_promoted`. Aha: routing is a hypothesis, not a guaranteed saving; complete per-case evidence and verified prices decide.[^77]

:::warning[Known issue: router + file search]
In the authors' isolated rehearsal, the Balanced router errored on 5 of 24 dev attempts; two questions returned HTTP 500 through both the router agent and direct `mr-default` + `file_search` calls, while `gpt-5.4` with file search and the router without tools both succeeded.[^42] Learn lists file search as a supported tool with model router as an agent's model, so treat this as a defect to reproduce and report, not a design limit.[^90] Removing grounding is not a fix.[^42]
:::

## Go further

1. **Extended router experiment (repo-supported).** Before starting notebook 06 fresh, set `RUN_ALL_EDITIONS = True` and compare all four editions on `dev`. Which edition qualifies, and does `mr-subset` ever pick a model outside its list?[^69][^70]
2. **Let the optimizer choose the model (repo-suggested).** Notebook 06 suggests adding `model` to `target_attributes` and listing the editions in `model_search_space`.[^77] Learn confirms model selection is an optimizer target for prompt agents; the exact Python keyword is (unverified), so check the SDK reference.[^87] Does it pick your edition?
3. **Break the judge on purpose (beyond the repo).** In a scratch cell, create a *second* evaluation like 5.4 but mapping `response` to final text only (template variable (unverified)) and score one captured answer both ways; reproduce the authors' 0.583 vs 0.887 gap.[^41][^61] Never swap the pinned evaluation mid-experiment.[^43]
4. **Add a built-in agent evaluator (beyond the repo).** Run Task Adherence or Tool Call Accuracy beside your rubric on the same datasets. Do they agree on the overclaiming cases?[^92][^86]
5. **Try Auto (beyond the repo, preview).** Call `openai_client.responses.create(model="auto", input=...)` with the 6.3 probes and compare `reply.model` with `mr-default`. Auto uses Balanced across the regional pool and always processes as Global Standard, which matters for FSI.[^85][^117]
6. **Apply it to your week 1 agent: LTG1185 customer support (beyond the repo).** That sample is five Foundry prompt agents (triage, diagnostics, knowledge, drafting, follow-up) coordinated by a hosted Case Manager that enforces human approval, with evaluations already in `evals/` (`run_evals.py drafting` for "Would you send this?", groundedness and indirect attack; `run_evals.py triage` for severity accuracy).[^83][^84]
   - **Insights:** after running the demo tickets, create an insights monitor for `drafting-agent` (portal **Insights** tab or the 4.3 pattern) and add a custom category such as "promises a fix date the KB doesn't support".[^88][^100]
   - **Rubric:** generate one for `drafting-agent` from its traces plus your gap list (the 5.2 pattern) and compare it with the repo's "Would you send this?" judge.[^59][^86]
   - **Optimizer:** optimize `drafting-agent`'s instructions from the portal **Optimize** tab (prompt agent), or use **Fix insight** on a confirmed finding.[^87][^122] Optimizing the hosted Case Manager needs optimizer-ready code first, so leave it alone.[^87] **Before any run, make every tool read-only or point it at the mock ticket system:** Learn warns optimization runs call tools for real, even if you never promote.[^87]
   - **Model router:** create a router deployment and stage a `triage-agent` candidate on it with only the model changed (the 6.4 pattern). Note that `run_evals.py` always scores the **latest** version of the named agent, so it can't see a separately named candidate; copy the lab's `run_repeated_eval` pattern against `evals/triage-severity.jsonl` instead, with two repeats for each version.[^127][^34] Triage is short classification, the workload where Cost mode is most plausible; the drafting step is where you'd demand Quality.[^85][^71]

## Troubleshooting

| Symptom | Likely cause | Fix | Source |
|---|---|---|---|
| Container setup stops with `az bicep is not available` | Bicep not installed in the image | **Dev Containers: Rebuild Container** | [^3][^26] |
| `Python environment is not ready` / notebook raises "Select the prepared Python (LAB663) kernel" | Wrong interpreter, or `azure-ai-projects` outside `>=2.8.0,<2.11.0` | Pick the `.venv` kernel; reinstall `requirements.txt` into `.venv`; don't upgrade to 2.11+ | [^4][^27][^28] |
| `These models aren't in the <region> catalog` | Chat model or `model-router@2025-11-18` not offered in region | Pick another region or model list; nothing was deployed | [^18] |
| Bicep fails on `mr-subset` | A subset model (`gpt-5.6-sol`, `gpt-5.6-luna`, `gpt-5.4-nano`) not available in region (inferred; not checked by the script) | Choose a region that offers them, or edit the default edition list in a fork | [^11][^18] |
| Agent step fails after infra succeeded | New project or role assignment not yet reachable (HTTP 403/404) | Rerun only `01_build_agent.py`; never rerun `deploy.sh` (new RG each time) | [^5][^126] |
| `Saved state belongs to a different project, dataset or lab format` | State fingerprint (endpoint, data hashes) mismatch | Move `.lab-state.json` and `.lab-results/` aside and start a fresh measurement | [^125] |
| `Deployed model settings changed during the experiment`, or `Cannot read deployed routing settings` | Router/model config changed between notebooks; or `az` missing from the kernel PATH / not signed in | Preserve results and remeasure baselines; use the dev container or `az login` on Windows | [^32] |
| Insights: `traces_analyzed` is 0 or telemetry not ready | Ingestion delay | Wait, set `START_NEW_INSIGHT_RUN = True`, rerun 4.8 only; don't resend practice questions | [^56] |
| Insights SDK returns 404 / run never starts | Insights not enabled for the subscription context, unsupported region, or non-GPT-5 judge | Check region list and judge model; confirm project identity can read App Insights | [^88] |
| Rubric generation fails or finds no traces | Traces not landed yet | Wait a minute and rerun 5.2; don't rerun 4.5 | [^81] |
| `TimeoutError: Evaluation is still running` | Local wait bound (20 min) hit, job still running | Rerun the same cell to resume saved run IDs | [^124] |
| `INVALID <label>: no comparable score or cost` with `TARGET_INVOCATION_FAILED` / HTTP 500 | Failed agent requests, seen with router + file search | Inspect `.lab-results/`, keep the baseline, retry with an explicit higher `attempt` only after a fix | [^34][^42] |
| Optimizer prints "Ran into a deserialization error", or the 6.3 router probe returns HTTP 400 | Known SDK warning on an empty body; the 400 was seen in the Skillable dry run | Ignore the warning if the job completes; skip 6.3 (illustrative only) | [^79] |
| Cost column always `None` | `AZURE_LOCATION` differs from `pricing.json` region, missing cached-input price, or usage didn't reconcile | Deploy in `eastus` or fill verified prices for your region with source and date | [^37][^35] |
| `429` / throttling during batches (general) | 250K TPM shared across learners or lowered `LAB663_CAPACITY` | Wait and resume; raise capacity if quota allows | [^10][^17] |
| `AuthorizationFailed` on role assignment (general) | Contributor without User Access Administrator | Use Owner or add UAA | [^3] |

## Clean up

From the repo root in the dev container:

```bash
bash infra/cleanup.sh            # deletes the RG named in .env after you type its name
bash infra/cleanup.sh --purge    # also purges the soft-deleted Foundry resource (frees model quota)
```

On Windows PowerShell 7: `./infra/pwsh/cleanup.ps1` or `./infra/pwsh/cleanup.ps1 -Purge`.[^24] The script lists everything in the group, deletes only that one group in the subscription recorded in `.env`, and never touches local files.[^21][^22] Delete `.env`, `.lab-state.json` and `.lab-results/` yourself if you don't want to keep the evidence.[^8]

**Portal check:** in the Azure portal, confirm no `rg-lab663-*` groups remain (each `deploy.sh` run creates a new one). Then run `az cognitiveservices account list-deleted` and confirm no soft-deleted `aif-lab663-*` account is still holding quota; purge it with `az cognitiveservices account purge --location <region> --resource-group <rg> --name <account>`, the same command `cleanup.sh --purge` runs.[^22]

## Self-check

1. Why does the lab use three question sets, and which one may the optimizer see?
   <details><summary>Answer</summary>`practice` produces traces for insights, `dev` is the baseline and the optimizer's training set, and `test` is held out for the scoreboard and never shown to the optimizer, so the test gain is the one you can trust.[^45][^67]</details>
2. How do you know which model a router deployment actually used?
   <details><summary>Answer</summary>The response's `model` field names the serving model; the lab prints `reply.model` in 1.5 and 6.3 and counts serving models per batch.[^46][^85][^72]</details>
3. Why does the evaluation map `response` to `{{sample.output_items}}` instead of the final text?
   <details><summary>Answer</summary>The rubric has retrieval criteria; only the structured output includes the file-search calls and results the judge needs. With final text only, the same answer scored 0.583 instead of 0.887.[^61][^41]</details>
4. When does `run_repeated_eval` mark a batch invalid, and what does it publish then?
   <details><summary>Answer</summary>If any run isn't completed, any item errored or was skipped, or any question lacks exactly one 0–1 rubric score. It then publishes no score and no cost, only the reasons and the evidence file.[^34]</details>
5. What must be true for the optimizer candidate to be promoted in 5.12?
   <details><summary>Answer</summary>No quality failures on dev and test (coverage, overall, every category, every guard case), test gain above the observed spread, dev gain above its spread, and `REVIEW_APPROVED` set by a human.[^68][^36]</details>
6. Contrast Balanced, Cost and Quality routing modes.
   <details><summary>Answer</summary>Balanced (default) takes the cheapest model within a small quality band of the best; Cost widens that band; Quality picks the highest-quality model and ignores cost.[^85]</details>
7. Your router board shows fewer tokens but `dollars = None`. Why can't you claim savings?
   <details><summary>Answer</summary>Tokens aren't dollars: cost needs verified prices for every serving model (including cached input) in the deployment region and reconciled per-model usage with the judge removed; otherwise cost is unknown, never zero.[^37][^35]</details>
8. What does an insights run need before it can produce findings?
   <details><summary>Answer</summary>A connected Application Insights resource with recent traces in the lookback window, a GPT-5-or-newer GPT judge deployment, a supported region, and telemetry read access for the identities involved, including the project's managed identity.[^88]</details>
9. What two models does the agent optimizer use, and what does promotion do?
   <details><summary>Answer</summary>An optimization model that writes candidates and an eval model that scores them; promoting a prompt-agent candidate creates a new agent version.[^87][^68]</details>

## Explaining it to a customer

**Talk track**

- "Building the agent is the start; improving it in production is the loop: insights find the problems, the optimizer proposes fixes, evaluation proves them."[^93]
- "We define 'good' as a versioned rubric your experts own, generated from real traces and edited by people, and we never change it mid-comparison."[^86][^59][^109]
- "The optimizer is a proposer. Every candidate is scored on data it trained on *and* data it never saw, and a human approves promotion."[^87][^68][^103]
- "Model router is the cost lever: one deployment, a per-request model choice, a routing mode you control, and a subset you can lock to approved models."[^85][^96]
- "We only claim savings with complete coverage and verified prices; we evaluate the router against your current model on your prompts, per category, before moving traffic."[^89][^37]

**Likely objections from a bank's architecture, security or risk team**

- *"Where does routed data get processed?"* Global Standard routing can process in any geography with the selected model; use Data Zone Standard for data-zone processing, a model subset and Azure Policy to govern which models are eligible, and avoid Auto where residency matters.[^85] AI Gateway aliases can also exclude non-regional backends per request.[^113]
- *"An LLM grading an LLM isn't evidence."* Agreed, alone. The rubric is versioned and human-editable, judge reasons are kept per item, the lab requires the judge to see tool evidence, and Learn recommends qualified human review for regulated and inconclusive results; human annotation on traces (preview) feeds expert judgment back in, and annotations stay linked to the trace.[^86][^41][^89][^121][^101]
- *"The router's model pool changes underneath us: model risk."* Pin a model subset, record routing configuration with every run, and rerun the evaluation whenever the pool, mode or traffic changes; the lab fails closed if configuration changes mid-experiment.[^89][^32]
- *"Could the optimizer touch production systems?"* Yes, if tools write. Learn warns runs invoke tools even when you don't promote; use read-only tools or isolated test resources during optimization.[^87]

## Sessions to pair with this lab

- [BRK249](https://ignite.microsoft.com/en-US/sessions/BRK249) · From traces to better agents: the Foundry improvement loop
  - [08:48] the loop in one line: insights, optimizer, evaluation.[^93]
  - [10:56] "learn from past activity": optimizing from annotated traces.[^97]
  - [13:14] Agent Insights GA, straight into optimization.[^94]
  - [18:47] optimizer preview, plus cost optimization and model router as cost levers.[^96]
- [BRK251](https://ignite.microsoft.com/en-US/sessions/BRK251) · Agents in production: Observe, evaluate, and optimize with Foundry
  - [10:59] auto-generating a quality rubric from agent context and traces.[^99]
  - [15:36] offline 67% vs live-traffic 40%: why continuous evaluation matters.[^104]
  - [17:59] insights GA; three optimizer strategies and human annotation in preview.[^100]
  - [25:51] fix insights, skills from traces, and optimize for cost.[^102]
- [BRK238](https://ignite.microsoft.com/en-US/sessions/BRK238) · Frontier tuning: Optimize AI agents for real-world business outcomes
  - [04:30] hardening rubrics against reward hacking before hill climbing.[^108]
  - [06:38] the rubric is what you keep iterating, not a one-time artifact.[^109]
- [BRK247](https://ignite.microsoft.com/en-US/sessions/BRK247) · Token economics: Get more from your production AI budget
  - [13:53] insights for cost, then evaluating multiple models per agent.[^105]
  - [15:00] model router Cost mode in the demo and cost-objective optimization with your rubric.[^106]
  - [28:57] "model plus prompt": why router and optimizer work together.[^107]
- [BRK425](https://ignite.microsoft.com/en-US/sessions/BRK425) · Secure and manage AI workloads at enterprise scale with AI Gateway
  - [18:36] auto model selection in AI Gateway (preview).[^110]
  - [19:39] powered by Foundry's router; priorities, weights, session affinity.[^111]
  - [36:09] choosing balance, quality or cost per alias.[^112]
- [LIVE77](https://ignite.microsoft.com/en-US/sessions/LIVE77) · Token optimization for agents, models, and context in Microsoft Foundry
  - [03:33] insights that flag cost spikes, then multi-model evaluation including model router.[^114]

## References

Repo links are pinned to commit `f5b60e97fe37af255c82d6bb057747f48a6a76b3`. Notebook links use `?plain=1` so the line anchors point at the raw JSON lines of the cited cells.

[^1]: Repo: [README.md#L24-L36](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/README.md?plain=1#L24-L36)
[^2]: Repo: [README.md#L38-L46](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/README.md?plain=1#L38-L46)
[^3]: Repo: [instructions/self-guided/README.md#L7-L27](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/instructions/self-guided/README.md?plain=1#L7-L27)
[^4]: Repo: [instructions/self-guided/README.md#L29-L41](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/instructions/self-guided/README.md?plain=1#L29-L41)
[^5]: Repo: [instructions/self-guided/README.md#L43-L55](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/instructions/self-guided/README.md?plain=1#L43-L55)
[^6]: Repo: [instructions/self-guided/README.md#L57-L83](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/instructions/self-guided/README.md?plain=1#L57-L83)
[^7]: Repo: [instructions/self-guided/README.md#L85-L98](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/instructions/self-guided/README.md?plain=1#L85-L98)
[^8]: Repo: [instructions/self-guided/README.md#L100-L106](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/instructions/self-guided/README.md?plain=1#L100-L106)
[^9]: Repo: [infra/README.md#L15-L24](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/infra/README.md?plain=1#L15-L24)
[^10]: Repo: [infra/README.md#L37-L49](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/infra/README.md?plain=1#L37-L49)
[^11]: Repo: [infra/main.bicep#L37-L72](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/infra/main.bicep#L37-L72)
[^12]: Repo: [infra/modules/foundry.bicep#L61-L90](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/infra/modules/foundry.bicep#L61-L90)
[^13]: Repo: [infra/modules/foundry.bicep#L115-L148](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/infra/modules/foundry.bicep#L115-L148)
[^14]: Repo: [infra/modules/foundry.bicep#L172-L192](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/infra/modules/foundry.bicep#L172-L192)
[^15]: Repo: [infra/modules/roles.bicep#L28-L101](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/infra/modules/roles.bicep#L28-L101)
[^16]: Repo: [infra/modules/monitoring.bicep#L12-L33](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/infra/modules/monitoring.bicep#L12-L33)
[^17]: Repo: [infra/deploy.sh#L17-L24](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/infra/deploy.sh#L17-L24) and defaults at [L42-L44](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/infra/deploy.sh#L42-L44)
[^18]: Repo: [infra/deploy.sh#L122-L170](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/infra/deploy.sh#L122-L170)
[^19]: Repo: [infra/deploy.sh#L184-L232](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/infra/deploy.sh#L184-L232)
[^20]: Repo: [infra/deploy.sh#L253-L269](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/infra/deploy.sh#L253-L269)
[^21]: Repo: [infra/cleanup.sh#L1-L12](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/infra/cleanup.sh#L1-L12)
[^22]: Repo: [infra/cleanup.sh#L55-L89](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/infra/cleanup.sh#L55-L89)
[^23]: Repo: [infra/pwsh/deploy.ps1#L1-L43](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/infra/pwsh/deploy.ps1#L1-L43)
[^24]: Repo: [infra/pwsh/cleanup.ps1#L1-L20](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/infra/pwsh/cleanup.ps1#L1-L20)
[^25]: Repo: [.devcontainer/devcontainer.json#L1-L25](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/.devcontainer/devcontainer.json#L1-L25)
[^26]: Repo: [.devcontainer/post-create.sh#L37-L82](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/.devcontainer/post-create.sh#L37-L82)
[^27]: Repo: [src/agent/requirements.txt#L1-L10](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/src/agent/requirements.txt#L1-L10) and [requirements.txt#L1-L8](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/requirements.txt#L1-L8)
[^28]: Repo: [src/check_environment.py#L14-L77](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/src/check_environment.py#L14-L77)
[^29]: Repo: [src/agent/01_build_agent.py#L58-L106](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/src/agent/01_build_agent.py#L58-L106)
[^30]: Repo: [src/agent/01_build_agent.py#L109-L155](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/src/agent/01_build_agent.py#L109-L155) and [src/agent/instructions-v0.md](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/src/agent/instructions-v0.md)
[^31]: Repo: [src/lab.py#L46-L55](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/src/lab.py#L46-L55)
[^32]: Repo: [src/lab.py#L62-L99](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/src/lab.py#L62-L99)
[^33]: Repo: [src/lab.py#L111-L146](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/src/lab.py#L111-L146)
[^34]: Repo: [src/lab.py#L280-L377](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/src/lab.py#L280-L377) and `item_scores` at [L209-L233](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/src/lab.py#L209-L233)
[^35]: Repo: [src/lab.py#L236-L277](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/src/lab.py#L236-L277)
[^36]: Repo: [src/lab.py#L438-L458](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/src/lab.py#L438-L458)
[^37]: Repo: [src/lab.py#L465-L490](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/src/lab.py#L465-L490)
[^38]: Repo: [data/README.md#L1-L22](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/data/README.md?plain=1#L1-L22)
[^39]: Repo: [data/pricing.json#L1-L15](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/data/pricing.json#L1-L15). Note: `data/README.md` says the price values are intentionally blank, but at this commit the file carries `eastus` retail rates dated 2026-11-03; verify them against the Azure pricing page before use.
[^40]: Repo: [data/evaluators/trailmate-quality.yaml#L1-L40](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/data/evaluators/trailmate-quality.yaml#L1-L40)
[^41]: Repo: [docs/narrative.md#L116-L137](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/docs/narrative.md?plain=1#L116-L137)
[^42]: Repo: [docs/narrative.md#L139-L153](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/docs/narrative.md?plain=1#L139-L153)
[^43]: Repo: [docs/narrative.md#L103-L114](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/docs/narrative.md?plain=1#L103-L114)
[^44]: Repo: [labs/core/00-set-the-stage.ipynb#L97-L110](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/labs/core/00-set-the-stage.ipynb?plain=1#L97-L110)
[^45]: Repo: [labs/core/00-set-the-stage.ipynb#L134-L171](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/labs/core/00-set-the-stage.ipynb?plain=1#L134-L171)
[^46]: Repo: [labs/core/01-setup-and-validate.ipynb#L130-L190](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/labs/core/01-setup-and-validate.ipynb?plain=1#L130-L190)
[^47]: Repo: [labs/core/01-setup-and-validate.ipynb#L192-L300](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/labs/core/01-setup-and-validate.ipynb?plain=1#L192-L300)
[^48]: Repo: [labs/core/02-model-selection.ipynb#L100-L134](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/labs/core/02-model-selection.ipynb?plain=1#L100-L134)
[^49]: Repo: [labs/core/02-model-selection.ipynb#L180-L207](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/labs/core/02-model-selection.ipynb?plain=1#L180-L207)
[^50]: Repo: [labs/core/02-model-selection.ipynb#L215-L254](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/labs/core/02-model-selection.ipynb?plain=1#L215-L254)
[^51]: Repo: [labs/core/03-multi-model-vs-multimodal.ipynb#L69-L172](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/labs/core/03-multi-model-vs-multimodal.ipynb?plain=1#L69-L172)
[^52]: Repo: [labs/core/03-multi-model-vs-multimodal.ipynb#L179-L242](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/labs/core/03-multi-model-vs-multimodal.ipynb?plain=1#L179-L242)
[^53]: Repo: [labs/core/04-make-it-work.ipynb#L69-L129](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/labs/core/04-make-it-work.ipynb?plain=1#L69-L129)
[^54]: Repo: [labs/core/04-make-it-work.ipynb#L137-L181](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/labs/core/04-make-it-work.ipynb?plain=1#L137-L181) and [src/agent/instructions-v1.md](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/src/agent/instructions-v1.md)
[^55]: Repo: [labs/core/04-make-it-work.ipynb#L183-L210](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/labs/core/04-make-it-work.ipynb?plain=1#L183-L210)
[^56]: Repo: [labs/core/04-make-it-work.ipynb#L245-L313](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/labs/core/04-make-it-work.ipynb?plain=1#L245-L313)
[^57]: Repo: [labs/core/04-make-it-work.ipynb#L321-L359](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/labs/core/04-make-it-work.ipynb?plain=1#L321-L359) and the aha at [L438-L446](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/labs/core/04-make-it-work.ipynb?plain=1#L438-L446)
[^58]: Repo: [labs/core/04-make-it-work.ipynb#L367-L408](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/labs/core/04-make-it-work.ipynb?plain=1#L367-L408)
[^59]: Repo: [labs/core/05-make-it-better.ipynb#L10-L133](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/labs/core/05-make-it-better.ipynb?plain=1#L10-L133)
[^60]: Repo: [labs/core/05-make-it-better.ipynb#L141-L188](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/labs/core/05-make-it-better.ipynb?plain=1#L141-L188)
[^61]: Repo: [labs/core/05-make-it-better.ipynb#L190-L269](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/labs/core/05-make-it-better.ipynb?plain=1#L190-L269)
[^62]: Repo: [labs/core/05-make-it-better.ipynb#L277-L337](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/labs/core/05-make-it-better.ipynb?plain=1#L277-L337)
[^63]: Repo: [labs/core/05-make-it-better.ipynb#L339-L406](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/labs/core/05-make-it-better.ipynb?plain=1#L339-L406)
[^64]: Repo: [labs/core/05-make-it-better.ipynb#L408-L434](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/labs/core/05-make-it-better.ipynb?plain=1#L408-L434) and `wait_for_optimization_job` at [src/lab.py#L192-L206](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/src/lab.py#L192-L206)
[^65]: Repo: [labs/core/05-make-it-better.ipynb#L442-L504](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/labs/core/05-make-it-better.ipynb?plain=1#L442-L504)
[^66]: Repo: [labs/core/05-make-it-better.ipynb#L506-L572](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/labs/core/05-make-it-better.ipynb?plain=1#L506-L572)
[^67]: Repo: [labs/core/05-make-it-better.ipynb#L574-L654](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/labs/core/05-make-it-better.ipynb?plain=1#L574-L654) and the aha at [L716-L724](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/labs/core/05-make-it-better.ipynb?plain=1#L716-L724)
[^68]: Repo: [labs/core/05-make-it-better.ipynb#L662-L708](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/labs/core/05-make-it-better.ipynb?plain=1#L662-L708)
[^69]: Repo: [labs/core/06-make-it-optimal.ipynb#L10-L85](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/labs/core/06-make-it-optimal.ipynb?plain=1#L10-L85)
[^70]: Repo: [labs/core/06-make-it-optimal.ipynb#L93-L164](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/labs/core/06-make-it-optimal.ipynb?plain=1#L93-L164)
[^71]: Repo: [labs/core/06-make-it-optimal.ipynb#L166-L199](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/labs/core/06-make-it-optimal.ipynb?plain=1#L166-L199)
[^72]: Repo: [labs/core/06-make-it-optimal.ipynb#L207-L255](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/labs/core/06-make-it-optimal.ipynb?plain=1#L207-L255)
[^73]: Repo: [labs/core/06-make-it-optimal.ipynb#L257-L289](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/labs/core/06-make-it-optimal.ipynb?plain=1#L257-L289)
[^74]: Repo: [labs/core/06-make-it-optimal.ipynb#L291-L374](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/labs/core/06-make-it-optimal.ipynb?plain=1#L291-L374)
[^75]: Repo: [labs/core/06-make-it-optimal.ipynb#L376-L404](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/labs/core/06-make-it-optimal.ipynb?plain=1#L376-L404)
[^76]: Repo: [labs/core/06-make-it-optimal.ipynb#L412-L483](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/labs/core/06-make-it-optimal.ipynb?plain=1#L412-L483)
[^77]: Repo: [labs/core/06-make-it-optimal.ipynb#L459-L501](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/labs/core/06-make-it-optimal.ipynb?plain=1#L459-L501)
[^78]: Repo: [labs/bonus/wait-time-challenges.ipynb#L8-L19](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/labs/bonus/wait-time-challenges.ipynb?plain=1#L8-L19)
[^79]: Repo: [instructions/skillable/README.md#L85-L99](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/instructions/skillable/README.md?plain=1#L85-L99)
[^80]: Repo: [instructions/skillable/README.md#L135](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/instructions/skillable/README.md?plain=1#L135)
[^81]: Repo: [instructions/skillable/03-kickoff-02.md#L5-L68](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/instructions/skillable/03-kickoff-02.md?plain=1#L5-L68)
[^82]: Repo: [AGENTS.md#L6-L19](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/AGENTS.md?plain=1#L6-L19)
[^83]: Repo (LTG1185, week 1): [README.md#L35](https://github.com/microsoft/ignite26-LTG1185-build-an-ai-customer-support-agent-with-microsoft-foundry/blob/3826cb26fe02ce57a711d32b3aa74d32a9596736/README.md?plain=1#L35) and [#L111](https://github.com/microsoft/ignite26-LTG1185-build-an-ai-customer-support-agent-with-microsoft-foundry/blob/3826cb26fe02ce57a711d32b3aa74d32a9596736/README.md?plain=1#L111)
[^84]: Repo (LTG1185, week 1): [README.md#L139-L140](https://github.com/microsoft/ignite26-LTG1185-build-an-ai-customer-support-agent-with-microsoft-foundry/blob/3826cb26fe02ce57a711d32b3aa74d32a9596736/README.md?plain=1#L139-L140)
[^124]: Repo: [src/lab.py#L149-L174](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/src/lab.py#L149-L174)
[^125]: Repo: [src/lab.py#L395-L429](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/src/lab.py#L395-L429)
[^126]: Repo: [src/agent/01_build_agent.py#L37-L55](https://github.com/microsoft/ignite26-LAB663/blob/f5b60e97fe37af255c82d6bb057747f48a6a76b3/src/agent/01_build_agent.py#L37-L55)
[^127]: Repo (LTG1185, week 1): [evals/run_evals.py#L102-L126](https://github.com/microsoft/ignite26-LTG1185-build-an-ai-customer-support-agent-with-microsoft-foundry/blob/3826cb26fe02ce57a711d32b3aa74d32a9596736/evals/run_evals.py#L102-L126)
[^85]: Learn: [What is model router?](https://learn.microsoft.com/azure/foundry/openai/concepts/model-router)
[^86]: Learn: [Rubric evaluators](https://learn.microsoft.com/azure/foundry/concepts/evaluation-evaluators/rubric-evaluators)
[^87]: Learn: [What is the agent optimizer?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
[^88]: Learn: [Find recurring issues with insights](https://learn.microsoft.com/azure/foundry/observability/how-to/agent-insights)
[^89]: Learn: [Evaluate model router for your workload](https://learn.microsoft.com/azure/foundry/openai/how-to/evaluate-model-router)
[^90]: Learn: [Use model router with agents, agent frameworks, and coding tools](https://learn.microsoft.com/azure/foundry/openai/how-to/model-router-agents)
[^91]: Learn: [Set up tracing in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
[^92]: Learn: [Agent evaluators](https://learn.microsoft.com/azure/foundry/concepts/evaluation-evaluators/agent-evaluators)
[^93]: Session: [BRK249](https://ignite.microsoft.com/en-US/sessions/BRK249) at [08:48], "Insights finds the problems for you, Optimizer recommends the solution, and Evaluation proves the fixes that you want to do."
[^94]: Session: [BRK249](https://ignite.microsoft.com/en-US/sessions/BRK249) at [13:14], "Agent Insights is now available in GA."
[^95]: Session: [BRK249](https://ignite.microsoft.com/en-US/sessions/BRK249) at [17:37], "rubric evaluators score quality and safety against your own criteria."
[^96]: Session: [BRK249](https://ignite.microsoft.com/en-US/sessions/BRK249) at [18:47], "when cost is the issue, we now have cost optimization, model router, and training"
[^97]: Session: [BRK249](https://ignite.microsoft.com/en-US/sessions/BRK249) at [10:56], "a new capability called learn from past activity, which looks at your traces, including the annotated traces"
[^98]: Session: [BRK251](https://ignite.microsoft.com/en-US/sessions/BRK251) at [04:28], "please make sure you connect your App Insights resource."
[^99]: Session: [BRK251](https://ignite.microsoft.com/en-US/sessions/BRK251) at [10:59], "get your agent context and create all the dimensions that are applicable for your agent"
[^100]: Session: [BRK251](https://ignite.microsoft.com/en-US/sessions/BRK251) at [17:59], "three new optimization strategies plus human annotation capability are all in public preview now."
[^101]: Session: [BRK251](https://ignite.microsoft.com/en-US/sessions/BRK251) at [22:31], "It will stay linked to this trace permanently."
[^102]: Session: [BRK251](https://ignite.microsoft.com/en-US/sessions/BRK251) at [25:51], "optimize for cost. It will help you to find the lowest cost version of your agent, but still maintain a high quality bar."
[^103]: Session: [BRK251](https://ignite.microsoft.com/en-US/sessions/BRK251) at [31:16], "eventually it's up to you to decide."
[^104]: Session: [BRK251](https://ignite.microsoft.com/en-US/sessions/BRK251) at [15:36], "it gave me a score of only 40%."
[^105]: Session: [BRK247](https://ignite.microsoft.com/en-US/sessions/BRK247) at [13:53], "You want to find the right model for the use case."
[^106]: Session: [BRK247](https://ignite.microsoft.com/en-US/sessions/BRK247) at [15:00], "model router cost, what happens is actually reducing the spend by about 90%"
[^107]: Session: [BRK247](https://ignite.microsoft.com/en-US/sessions/BRK247) at [28:57], "it might not just be the model, it's probably the model plus prompt."
[^108]: Session: [BRK238](https://ignite.microsoft.com/en-US/sessions/BRK238) at [04:30], "first we harden the rubrics, these eval criteria, to make sure that there's no reward hacking."
[^109]: Session: [BRK238](https://ignite.microsoft.com/en-US/sessions/BRK238) at [06:38], "the key thing to go after is the rubrics, the evaluation criteria, what is good, what is bad."
[^110]: Session: [BRK425](https://ignite.microsoft.com/en-US/sessions/BRK425) at [18:36], "currently we support in preview auto model selection in the gateway."
[^111]: Session: [BRK425](https://ignite.microsoft.com/en-US/sessions/BRK425) at [19:39], "This capability is powered by Microsoft Foundry router behind the scenes."
[^112]: Session: [BRK425](https://ignite.microsoft.com/en-US/sessions/BRK425) at [36:09], "You can choose from balance, quality, or cost, depending on what your objective is."
[^113]: Session: [BRK425](https://ignite.microsoft.com/en-US/sessions/BRK425) at [20:43], "Maybe you want to hide some non-European model deployments."
[^114]: Session: [LIVE77](https://ignite.microsoft.com/en-US/sessions/LIVE77) at [03:33], "scan automatically all your traces in production and give you insight in terms of reliability, latency, and most importantly, cost."
[^115]: News: [Generally Available: Model router now supports the Responses API protocol in Microsoft Foundry](https://azure.microsoft.com/updates?id=581393)
[^116]: News: [Public Preview: Use the Messages API with model router in Microsoft Foundry](https://azure.microsoft.com/updates?id=581383)
[^117]: News: [Public Preview: Call model router without a deployment in Microsoft Foundry](https://azure.microsoft.com/updates?id=581378)
[^118]: News: [Public Preview: Use your model deployments with model router in Microsoft Foundry](https://azure.microsoft.com/updates?id=581388)
[^119]: News: [Public Preview: Use model router with AI Gateway](https://azure.microsoft.com/updates?id=581398)
[^120]: News: [Generally Available: Agent insights in Microsoft Foundry](https://azure.microsoft.com/updates?id=581363)
[^121]: News: [Public Preview: Human annotation for agent evaluations in Microsoft Foundry](https://azure.microsoft.com/updates?id=581358)
[^122]: News: [Public Preview: Optimize agents from insights in Foundry Agent Service](https://azure.microsoft.com/updates?id=581483)
[^123]: News: [Turn Agent Insights into Improvements](https://techcommunity.microsoft.com/t5/microsoft-foundry-blog/turn-agent-insights-into-improvements/ba-p/4575204)




