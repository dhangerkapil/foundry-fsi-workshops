---
title: "THR1001 cheatsheet"
sidebar_label: "Cheatsheet"
sidebar_position: 2
---


Full guide: [the guide](./index.md). Prereqs: azd, Azure CLI, Python 3.10+ (`python` on PATH), Owner (or Contributor + RBAC Administrator) on the subscription, rights in the same Entra tenant to register an app and assign app roles, `gpt-4.1-mini` GlobalStandard quota (50K TPM). No Docker. Est. ~USD 30/day while deployed (repo estimate): deploy and tear down the same day.

## Commands in order

```powershell
# Part 0: clone, pin, offline checks (no Azure)
git clone https://github.com/emilielundblad/ignite26-many-domain-agents.git
cd ignite26-many-domain-agents
git checkout d2abdc2e5951a511223a6075d50a2fb94483ecdf
python scripts/hooks.py venv
.venv\Scripts\python -m pip install --require-hashes -r apps/requirements-dev.txt
.venv\Scripts\python -m pytest -q tests
.venv\Scripts\python tests/check_policies.py
az bicep build --file infra/main.bicep --stdout > $null

# Part 1: prepare
azd auth login
az login
azd env new ig26lab --location swedencentral
azd env set OWNER_TAG <your-alias>                 # optional
azd env set APIM_PUBLISHER_EMAIL <your-lab-mailbox> # optional
# only if an admin pre-created the gateway app:
azd env set MCP_GATEWAY_APP_ID <appId>
azd env set MCP_GATEWAY_SP_ID <object id>
azd env set IG26_SKIP_ENTRA_SETUP true

# Part 2: deploy (30-45 min); if "missing required inputs: mcpGatewayAppId": python scripts/hooks.py preprovision, then azd up again
azd up

# Part 3: demo 2 (boundary deny)
.venv\Scripts\python -m agents.run_demo2

# Part 4: demo 3 (401, content safety, budgets, token metrics)
.venv\Scripts\python -m agents.run_demo3
.venv\Scripts\python -m agents.run_demo3 --burst 10

# Part 5: demo 1 (identities, read-only)
.venv\Scripts\python -m identity.show_agent_identities
.venv\Scripts\python -m identity.run_demo1 --no-pause

# Part 6: change access without code
.venv\Scripts\python -m identity.assign_agent_roles --principal <support agent identity object id> --role Docs.Tools --revoke
.venv\Scripts\python -m identity.assign_agent_roles --principal <support agent identity object id> --role Docs.Tools
```

Wait ~5 min after any role change before rerunning a demo.

## Expected results

| Demo | Expect |
|---|---|
| 2 (a) ticket 1042 | `support_tickets`, `product_knowledge` -> ok |
| 2 (b) credit note | `customer_ops_credit_notes.create-credit-note` -> denied; App Insights `DENY ... required_role=CustOps.Tools`; `CREDITNOTE-CALL-RECEIVED` count 0 |
| 2 (c) ticket 1043 | planted injection reported as text, not acted on |
| 3 | 401 without token; content-safety block; Support 429, Docs ok; tokens per `Domain` |
| 6 | Docs tools denied after revoke, back after restore |

## Key names

- RG `rg-ig26-<env>`; APIM Standard v2 (AI gateway); Foundry projects `support`, `docs`, `custops`; model `gpt-4.1-mini` `2025-04-14`
- Entra app `ig26-mcp-gateway-<env>`, roles `Support.Tools`, `Docs.Tools`, `CustOps.Tools` (assignment required, nobody holds CustOps)
- Agents `support-agent` (Support + Docs), `docs-agent` (Docs); state in `.ig26\agents.json`
- MCP APIs `mcp-support-tickets`, `mcp-docs-knowledge`, `mcp-custops-creditnotes`; fragment `ig26-authorize-agent`; named value `ig26-rest-scope-auth`
- Connections `ig26-models-<project>` (ProjectManagedIdentity) and `<server>-<project>` (AgenticIdentityToken, audience `api://<gateway app id>`)
- Budgets: Support 4,000 TPM, Docs 40,000 TPM; env vars `SUPPORT_TOKENS_PER_MINUTE`, `MODEL_NAME`, `MODEL_VERSION`, `MODEL_CAPACITY`, `IG26_REQUIRE_MODEL_GATEWAY`
- Policies: `infra/policies/fragment-authorize-agent.xml`, `mcp-server.xml`, `model-api.xml`, `rest-api.xml`

## Concepts in one line

- **AI gateway in APIM:** APIM policies for model and MCP traffic (token limits, content safety, token metrics, MI auth).
- **Azure AI Gateway:** separate GA managed service announced at Ignite; this lab uses classic APIM.
- **MCP server in APIM:** REST operations exposed as MCP tools; tools only; never read the response body.
- **Agent identity + blueprint:** per-agent Entra service principal under a parent blueprint; starts with no permissions.
- **Sponsor:** accountable human for an agent's lifecycle.
- **App role + assignment required:** no role, no token; the `roles` claim is the domain check at the gateway.
- **Deny as `isError`:** tools/list stays open, tools/call denied with HTTP 200 JSON-RPC error so runs continue.
- **`llm-content-safety`:** Content Safety + Prompt Shields on prompts and tool arguments; 403 on detection.
- **`llm-token-limit`:** TPM (429) or period quota (403) per counter key (here per domain).
- **`llm-emit-token-metric`:** token metrics to App Insights with up to 5 dimensions (chargeback).
- **Foundry governance:** formerly Control Plane, under **Manage**; visibility plus native controls.
- **CA for agents / policy plans / lifecycle policies:** target the blueprint; need M365 E7 or Agent 365 + Entra P1.

## Teardown

```powershell
.venv\Scripts\python scripts/teardown.py --dry-run
.venv\Scripts\python scripts/teardown.py   # type the env name to confirm
```

Runs `azd down --force`, purges soft-deleted Foundry, Content Safety and APIM, deletes the gateway app. Manually remove any CA policies, policy plan, sponsors, lifecycle policy from demo 1. Portal check: `rg-ig26-ig26lab` gone; Key Vault soft-deleted for 7 days (purge protection); no `ig26-mcp-gateway-ig26lab`; no `support-agent` / `docs-agent` in Agent ID. Optionally delete `.ig26` and `.venv`.
