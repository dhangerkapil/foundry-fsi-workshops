---
title: "LTG1185 cheatsheet"
sidebar_label: "Cheatsheet"
sidebar_position: 2
---


Full guide: [README](./index.md) · Repo: https://github.com/microsoft/ignite26-LTG1185/tree/3826cb26fe02ce57a711d32b3aa74d32a9596736

## Commands, in order (PowerShell 7)

```powershell
# 0. Working copy (from the folder where you saved `setup-workspace.ps1`) + offline tests
.\setup-workspace.ps1 -Lab W1
cd $HOME\IgniteLabs\W1-LTG1185-support-agent
python -m venv .venv-tests; .\.venv-tests\Scripts\Activate.ps1
pip install -r src/case-manager/requirements.txt -r src/ticket-system/requirements.txt -r scripts/requirements.txt -r tests/requirements.txt
pytest tests -q
deactivate

# 1. Deploy (env name ltg1185, region East US 2)
azd auth login
azd up
azd env set FUNCTION_ALWAYS_READY 0      # drop the always-ready Functions instance
azd provision
azd env get-values                       # endpoints and names

# If Search Basic has no capacity in your region
azd env set AZURE_SEARCH_LOCATION centralus
azd provision

# 2-4. Try it: open the console URL from the setup box, send TCK-1042, approve
.venv\Scripts\python scripts\reset_demo.py          # reset tickets + memory
.venv\Scripts\python scripts\reset_demo.py --run    # reset, then run every New ticket

# 5. Evaluations
.venv\Scripts\python evals\run_evals.py drafting    # Would you send this? + groundedness + indirect attack
.venv\Scripts\python evals\run_evals.py triage      # severity accuracy
.venv\Scripts\python evals\run_evals.py drafting --repeat 3

# Re-run setup after a fix (idempotent)
.venv\Scripts\python scripts\setup.py

# Pin a prompt-agent version in the Case Manager
azd env set DRAFTING_AGENT_VERSION 4
azd deploy case-manager

# Hosted agent logs (needs a session ID from azd ai agent invoke)
azd ai agent monitor --follow

# Teardown
azd down --purge
```

## Names to note (weeks 4 and 6 reuse them)

| Thing | Name |
|---|---|
| Resource group | `rg-ltg1185` (`rg-<env>`) |
| Foundry account / project | `aif-<token>` / `support-agents` |
| Hosted agent | `case-manager` (Agent Framework workflow, 0.5 vCPU / 1 GiB, Responses 2.0.0) |
| Prompt agents | `triage-agent` (gpt-5.4-mini), `diagnostics-agent`, `drafting-agent`, `knowledge-agent`, `followup-agent` (gpt-5-mini) |
| Toolbox | `support-toolbox` (tool search on; Case Manager uses `call_tool`) |
| Foundry IQ | knowledge base `support-kb`, source `ks-kb-articles`, container `kb-articles` |
| Memory store | `customer-memory`, one scope per customer (e.g. `CUST-CONTOSO`) |
| Routines | `case-intake` (dispatched), `followup-check` (09:00 ET daily) |
| Guardrail | `support-agents-guardrail` |
| Connections | `ticket-system` (MCP, function key), `support-kb` (MCP, project MI), `support-search`, `app-insights` |
| Ticket system | `func-tickets-<token>`: `/api/console`, `/runtime/webhooks/mcp` |
| Custom evaluator | `send-ready` ("Would you send this?") |
| Env values | `FOUNDRY_PROJECT_ENDPOINT`, `TOOLBOX_ENDPOINT`, `KNOWLEDGE_BASE_MCP_URL`, `FUNCTION_APP_NAME` |

## Key concepts, one line each

- **Prompt agent**: model + instructions + tools, immutable versions, Foundry runs it; pay for tokens.
- **Hosted agent**: your code in a per-session VM sandbox with its own Entra agent identity; here built remotely from source.
- **Agent Framework workflow**: executors + conditional edges; the approval gate is a node, not a prompt.
- **MCP tool + connection**: agents call remote tools; secrets live in the project connection; `allowed_tools` limits each agent.
- **Toolbox**: one versioned MCP endpoint for many tools; tool search exposes `tool_search` and `call_tool`.
- **Foundry IQ**: knowledge source → knowledge base → agentic retrieval with extractive, cited passages.
- **Memory**: long-term store with scopes (max 100 per store); here only the ticket system writes it.
- **Routine**: one trigger + one agent invocation, run history linked to traces, agent identity by default.
- **Guardrail**: controls at user input, tool call, tool response, output; tool-level checks only for supported tools (not custom MCP).
- **Tracing**: server-side, automatic once App Insights is connected; needs Log Analytics Reader to view.
- **Evals**: string check + built-in judges + custom prompt judge; rubric evaluators are the next step (week 4).

## Remember

- Run azd only in `%USERPROFILE%\IgniteLabs\...`, never in `your reference clone`.
- Console URL contains a function key: treat it like a password.
- Fixed cost while it exists: Azure AI Search Basic (+ always-ready Functions instance unless turned off).
- Same env name + subscription + region on a rebuild gives the same resource names.
