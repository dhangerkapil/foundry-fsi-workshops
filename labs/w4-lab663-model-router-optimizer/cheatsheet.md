---
title: "LAB663 cheatsheet"
sidebar_label: "Cheatsheet"
sidebar_position: 2
---


Full guide: [README](./index.md). Repo: https://github.com/microsoft/ignite26-LAB663 (commit `f5b60e9`).

## Commands, in order

```bash
# 0. Open the repo in the dev container (VS Code: Dev Containers: Reopen in Container)
#    If setup says "az bicep is not available": Dev Containers: Rebuild Container

# 1. Deploy (creates a NEW rg-lab663-NNNN every run; ends with "TrailMate v0 is ready.")
bash infra/deploy.sh
#    optional pre-sets: AZURE_SUBSCRIPTION_ID, AZURE_LOCATION, LAB663_CHAT_MODELS, LAB663_CAPACITY
#    flags: --yes (accept defaults), --skip-agent (infra only)

# 1b. Only the agent step failed? Do NOT rerun deploy.sh:
.venv/bin/python src/agent/01_build_agent.py
```

Native Windows alternative (PowerShell 7):

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe .\src\check_environment.py --register-kernel
pwsh -NoProfile -File .\infra\pwsh\deploy.ps1
.\.venv\Scripts\python.exe .\src\agent\01_build_agent.py   # repair only
```

Then run `labs/core/` notebooks in order with the `.venv` kernel, one cell at a time:
`00-set-the-stage` → `01-setup-and-validate` → `02-model-selection` → `03-multi-model-vs-multimodal` → `04-make-it-work` → `05-make-it-better` → `06-make-it-optimal`. During waits: `labs/bonus/wait-time-challenges.ipynb` (separate kernel, no Azure calls).

## Cells you must edit or decide

| Where | What | Default |
|---|---|---|
| 04 §4.8 | `START_NEW_INSIGHT_RUN` (only if a run saw 0 traces) | `False` |
| 04 §4.9 | `our_gaps` = your real observed gaps | placeholders (cell fails) |
| 05 §5.12 | `REVIEW_APPROVED` after reading evidence | `False` |
| 06 §6.1 | `RUN_ALL_EDITIONS` (decide before any router score) | `False` |
| 06 §6.1 | `TOLERANCE` (frozen once set) | `0.05` |
| 06 §6.7 | `REVIEW_APPROVED` for the router | `False` |

## Key resource names

| Thing | Name |
|---|---|
| Resource group | `rg-lab663-NNNN` |
| Foundry resource / project | `aif-lab663-<token>` / `trailmate` |
| Chat deployments | `gpt-5.4`, `gpt-5.4-mini` (Global Standard, 250K TPM each) |
| Router deployments | `mr-default`, `mr-cost`, `mr-quality`, `mr-subset` (`model-router` 2025-11-18) |
| Monitoring | `appi-lab663-<token>`, `log-lab663-<token>`, project connection `appinsights` |
| Agent / candidates | `trailmate`, `trailmate-optimizer-candidate`, `trailmate-<edition>-candidate` |
| Vector store | `trailmate-manuals` (10 manuals) |
| Rubric / datasets | `trailmate-rubric-xxxxxx`, `trailmate-dev`, `trailmate-test` |
| Local state | `.env`, `.lab-state.json`, `.lab-results/` |

## Concepts in one line

- **Insights (GA):** a monitor + run that clusters an agent's traces into findings with severity, evidence and a proposed fix (GPT-5+ judge).
- **Rubric evaluator:** an LLM judge scoring weighted dimensions you own; quality rubrics normalize 1–5 to 0–1.
- **Agent optimizer (preview):** scores a baseline on a dataset, generates and scores candidates (instructions, tool descriptions, model), ranks by 0–1 composite.
- **Model router:** one deployment that picks a model per request; Balanced / Cost / Quality modes, optional model subset; `reply.model` shows who answered.
- **Held-out test:** the optimizer trains on `dev`, never sees `test`; trust the test gain.
- **Valid batch:** every repeat scores all 12 questions, or there is no score and no cost.
- **Promotion gate:** no overall, category or guard regression + gain > spread + human approval.
- **Unknown cost ≠ zero:** prices must match `AZURE_LOCATION` and cover every serving model.

## Teardown

```bash
bash infra/cleanup.sh --purge     # type the RG name to confirm; purges the soft-deleted Foundry resource
```

PowerShell: `./infra/pwsh/cleanup.ps1 -Purge`. Then check `az cognitiveservices account list-deleted` and the portal for leftover `rg-lab663-*` groups. Local files (`.env`, `.lab-state.json`, `.lab-results/`) are not deleted.
