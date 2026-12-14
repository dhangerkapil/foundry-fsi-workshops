---
title: "LAB667 cheatsheet"
sidebar_label: "Cheatsheet"
sidebar_position: 2
---


Repo: https://github.com/microsoft/ignite26-LAB667 at `56c0a42cabdb53b16c52947ea515cc48ff4dfaf9`. Full guide: [the guide](./index.md).

## Commands in order

```powershell
# 0. Writable clone (Windows), then VS Code > Dev Containers: Reopen in Container
git clone https://github.com/microsoft/ignite26-LAB667.git
cd ignite26-LAB667
git checkout 56c0a42cabdb53b16c52947ea515cc48ff4dfaf9
```

```bash
# 1. Offline validation (container, repo root, no Azure)
docker info
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade -r src/services/game-server/requirements-test.txt
python -m pip check
PYTHON_DOTENV_DISABLED=1 python -m unittest discover -s src/services/game-server/tests -p 'test_mcp_transport.py' -v
PYTHON_DOTENV_DISABLED=1 python -m unittest discover -s src/agents/player/tests -p 'test_*.py' -v

# 2A. Local services (one terminal each; in every new terminal: cd src/services/<svc> && source .venv/bin/activate)
cd src/services/game-server && python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt && cp .env.example .env
python server.py        # :8000  /san-francisco/mcp
python dashboard.py     # :8090  /san-francisco/dashboard and /san-francisco/player
python admin.py         # :8080  admin/admin (dev mode only)
cd src/services/agent42 && python -m venv .venv && source .venv/bin/activate && pip install --upgrade --upgrade-strategy eager -r requirements.txt && cp .env.example .env
python server.py        # :8042  /.well-known/agent-card.json

# 2B. OR deploy shared services
azd auth login --use-device-code
azd env new lab667-dev
azd env set AGENT42_MODEL_CAPACITY 10
azd up
azd env get-value GAME_MCP_URL      # also DASHBOARD_URL, ADMIN_URL, AGENT42_URL, AGENT42_CARD_URL
```

```powershell
# 3. Player on Windows, mirrors the event VM
cd C:\workshop
python -m venv .venv
.\.venv\Scripts\Activate.ps1          # PowerShell equivalent, not in repo
python -m pip install --upgrade --upgrade-strategy eager -r requirements.txt
python -m pip check
python agent.py                       # lessons 02, 03, 05, 06b, 08a, 08c
python agent_agent42.py               # lesson 06a smoke test
python agent_city_guide.py            # lesson 07b smoke test
python agent_note_reader.py           # lesson 08b smoke test
```

## Environment values

| File | Keys |
| --- | --- |
| game-server `.env` | `AZURE_TABLES_CONNECTION_STRING`, `AZURE_MAPS_KEY`, `MOVE_BLOB_CONTAINER=agent42-routes`, `ADMIN_COOKIE_SECURE=false`, `ADMIN_DEVELOPMENT_MODE=true` |
| agent42 `.env` | `AZURE_MAPS_KEY`, `AZURE_OPENAI_ENDPOINT`/`_API_KEY`/`_DEPLOYMENT_NAME`, `AGENT42_BLOB_CONNECTION_STRING`, optional `AGENT42_GEOCODE_BIAS=-122.4194,37.7749`, `GAME_SERVER_URL` (default localhost:8000) |
| player `.env` | `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_DEPLOYMENT_NAME=gpt-5.6-luna`, `GAME_MCP_URL=http://localhost:8000/san-francisco/mcp`, `GAME_API_KEY`, `AGENT42_URL=http://localhost:8042/`, `AZURE_SEARCH_ENDPOINT` (connection Target), `AZURE_SEARCH_KEY` (admin key), `AZURE_SEARCH_KNOWLEDGE_BASE_NAME=san-francisco-cityguide` |

## Key resource names

- Models: `gpt-5.6-luna` (agent, Note Reader, KB planning), `gpt-4.1-mini` (extraction), `text-embedding-3-small` (embeddings).
- Blob containers: `city-guide` (20 chapters from `data/city-guide/`), `agent42-routes` (route PNG/JSON).
- Knowledge base: `san-francisco-cityguide`, reasoning effort Low, Blob source, extraction Minimal.
- KB MCP URL: `https://<search>.search.windows.net/knowledgebases/san-francisco-cityguide/mcp?api-version=2026-08-01-preview`.
- azd: `rg-<env>`, apps `mcp-*`, `dashboard-*`, `admin-*`, `agent42-*`, model deployment `agent42`.
- Tables: `games`, `quests`, `players`.

## Concepts in one line

- **Agent Framework `Agent`**: chat client + instructions + tools + session; `run()` loops tool calls.
- **MCP**: discover tools and server-owned prompts; `MCPStreamableHTTPTool` + `static_headers` bearer key.
- **A2A**: delegate to a remote agent via its Agent Card; `A2AAgent(...).as_tool("ask_agent42")`.
- **Foundry IQ KB**: knowledge sources + retrieval settings; agentic retrieval plans subqueries; each KB is an MCP server with `knowledge_base_retrieve`.
- **Structured output**: `response_format=SecretNote`, read `response.value`; shape, not correctness.
- **Middleware**: agent, chat, function hooks with `call_next`; the session log.
- **Schedule**: per game, `start <= now < end`, enforced on registration and gameplay; seeded game has none.
- **route_ref**: 15-char code from Agent42; move answers fail without it.

## Teardown

```bash
azd down          # option B only
```

Then delete your manually created resource group(s) (Foundry project, Search, Storage, Maps) in the portal and remove `C:\workshop\logs`.
