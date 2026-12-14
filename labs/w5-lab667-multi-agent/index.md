---
title: "LAB667: Building multi-agent systems. Lost in San Francisco"
sidebar_label: "Guide"
sidebar_position: 1
---

:::info[At a glance]
**Week 5** in the learning path  
**Time:** 6-8 hours over 2-3 sittings (about 1.5 h Azure setup, 1.5 h local services and offline tests, 2.5 h lessons, 1-2 h extensions)  
**Needs:** Azure subscription (Foundry models, Azure AI Search / Foundry IQ, Storage, Azure Maps); Docker Desktop for the dev container; optional azd deployment to Container Apps  
**Repo:** [microsoft/ignite26-LAB667](https://github.com/microsoft/ignite26-LAB667) at commit `56c0a42`

[One-page cheatsheet](./cheatsheet.md)
:::


You build one Python "player" agent with Microsoft Agent Framework that plays a stateful city quest: it drives a game server over MCP, delegates route choices to a separate transport agent (Agent42) over A2A, answers trivia from a Foundry IQ knowledge base that it reaches as another MCP server, and reads a secret note with a vision model that returns structured output.[^1][^5] Middleware writes a per-session log of every model call and tool call, which is the thread that ties the whole lab to auditability.[^43] Stretch lab for week 5 (enterprise trust): it is the clearest hands-on view of how MCP, A2A and retrieval compose across several agents, which is exactly the shape of the "MCP platform" conversations FSI customers are having.

## At a glance

| Item | Detail |
| --- | --- |
| What you build | A player agent (Agent Framework, Python) with four kinds of tools: the game MCP server, Agent42 as an A2A agent-as-tool, the Foundry IQ knowledge base over MCP, and a vision Note Reader function tool; plus session logging middleware.[^37][^38] You also run (or deploy) the game server, dashboard, admin UI and Agent42 yourself.[^7][^9] |
| Time | 6-8 hours self-paced. The live lab was 75 minutes on a prepared Skillable VM with pre-provisioned resources.[^119][^105] |
| Difficulty | Level 200 code, but level 300 setup: you rebuild the facilitator's side (four services and their Azure dependencies) before the lessons start. |
| Cost estimate | No prices given here. Drivers: model tokens (main agent, Note Reader, knowledge-base query planning, content extraction and embeddings at indexing time, and Agent42's own model, which calls weather once and routing three times per HELP);[^26][^59] Azure AI Search tier (Learn notes a free tier and a free agentic-retrieval token allocation for proof-of-concept work);[^86] Azure Maps G2 transactions;[^22] Storage (negligible). If you use `azd up`: four always-on Container Apps (min and max one replica each), a Basic container registry, Log Analytics and a second Azure OpenAI account with a `GlobalStandard` deployment; these charge even when nobody plays.[^20][^22][^24] |
| Needs | Azure subscription where you can create a Foundry project, model deployments, Azure AI Search, a Storage account and an Azure Maps account; Docker Desktop and VS Code Dev Containers (or Codespaces) for the service side; Python 3.11+ (you have 3.12).[^6][^3] |
| Can run self-paced? | **Yes, with effort.** Every service is in the repo and the README has an "On your own" path: run the game server, dashboard, admin and Agent42 locally, register on your own Player page, then follow the Guided lessons.[^1] What does not carry over: the Skillable VM and its Resources-tab credentials, the facilitator's Player URL/GAME_MCP_URL, the pre-built `.env`, and the pre-provisioned Foundry project, Search service and `city-guide` container; you create all of those.[^74][^26][^32] The secret-note images are hosted by the lab team on a Microsoft storage account outside your control (both URLs returned HTTP 200 on 12 Dec 2026).[^57][^42] The hosted-agent deployment shown in the companion breakout is not in the repo.[^106] The game schedule only restricts play if you set one; the seeded game has none.[^51] |

## Why this matters

For a bank, the interesting part of this lab is not the game; it is the shape of the system. One orchestrating agent calls an internal system of record (the game server, standing in for a core platform) over MCP, borrows a specialist owned by another team (Agent42) over A2A, and grounds answers in a governed knowledge source (Foundry IQ). That is the reference pattern most "MCP platform" programmes in financial services are trying to standardise.

- **Auditability.** Every model request, tool call and tool result lands in a session log through three middleware hooks, and the same hooks are where you would add policy checks, redaction or approval.[^43][^70] Agent Framework also emits OpenTelemetry spans for agent runs, chat calls and tool executions, and propagates trace context to MCP servers it calls directly.[^84]
- **Human approval.** The server-owned prompt tells the agent not to choose a transport for the player and to wait; the player confirms before an answer is submitted.[^46] Agent Framework's MCP tool and workflow orchestrations both support approval-required tools for real human-in-the-loop gates.[^82][^85]
- **Model risk.** The game prompt forbids guessing, requires evidence from the retrieval tool, and tells the agent to explain failures instead of submitting unsupported answers.[^46] The lab is explicit that structured output gives you a predictable shape, not a correct reading.[^35]
- **Data boundaries and residency.** Foundry IQ enforces document permissions and Purview labels at query time for supported sources, and its inbound and outbound network boundaries are configured separately; a private connection from the agent does not by itself protect the Search-to-source or Search-to-model paths.[^86]
- **Identity and secrets.** The lab uses keys (player bearer key, Search admin key, Maps key) for simplicity.[^10][^62] Learn recommends Entra bearer tokens for the knowledge-base MCP endpoint, and Foundry hosted agents inject credentials at runtime so the agent never holds them.[^87][^116]
- **Cost control.** The knowledge base is called only when a guide question appears, so search tokens are not spent on every turn.[^69]

## Concepts you need

**Microsoft Agent Framework agent.** The successor to Semantic Kernel and AutoGen. An `Agent` wraps a chat client (here `OpenAIChatClient` pointed at your Azure OpenAI endpoint), instructions and a tool list; `agent.create_session()` keeps multi-turn state and `agent.run()` executes one turn, including any tool-calling loop.[^80][^38] Python does not auto-load `.env` files, which is why every lab file calls `load_dotenv()` with a path next to the script.[^80][^12]

**Agents vs workflows.** Learn's rule of thumb: use an agent for open-ended, tool-using conversations and a workflow when steps are well defined or multiple agents must coordinate explicitly.[^80] Agent Framework ships sequential, concurrent, handoff, group-chat and Magentic orchestrations, all able to pause for human approval.[^85] This lab deliberately uses the simplest multi-agent pattern instead: one model-driven orchestrator with specialists exposed as tools ("agents as tools"). The Connected Agents tool from the classic Foundry Agents API does not exist in the new Agent Service; A2A or workflows replace it.[^88] BRK301 contrasts this orchestrated style (Agent Framework and peers) with agents that discover and call each other without a central orchestrator.[^115] Agent Framework also ships a **Harness Agent** for long multi-step tasks (planning and todos, context compaction, tool approval); a harness keeps calling the model until the task is done.[^80][^111]

**MCP (Model Context Protocol) and `MCPStreamableHTTPTool`.** The game server publishes seven tools and one prompt; the agent discovers them at connect time and the model decides when to call them.[^56][^100] `MCPStreamableHTTPTool` is Agent Framework's remote MCP client; `static_headers` carries fixed credentials, and headers are stripped on cross-origin redirects.[^82] A key lab idea is the **server-owned prompt**: the agent loads `game_play_prompt` with `get_prompt()` and uses it as its instructions, so the server, not the client, owns the rules.[^28][^47]

**A2A (Agent-to-Agent) and the Agent Card.** A2A is an open protocol for agents built by different teams or frameworks to discover and call each other. The remote agent publishes an Agent Card at `/.well-known/agent-card.json`, receives a message over HTTP and returns a message or task result; the caller never sees its prompts, tools or model.[^68][^101] In code you use `A2AAgent` and turn it into a tool with `as_tool()`.[^39] Learn's guidance: trust the endpoint and publisher, and treat responses as untrusted input.[^89] The repo's summary is the best one-liner: MCP is "call this function", A2A is "handle this for me".[^68]

**Foundry IQ knowledge base, knowledge source, agentic retrieval.** Learn now describes Azure AI Search as Foundry IQ. A **knowledge source** connects to content (here, 20 Markdown chapters in Blob Storage); a **knowledge base** references one or more sources plus retrieval settings, including retrieval reasoning effort (minimal, low or medium); **agentic retrieval** uses an LLM to plan subqueries, runs them in parallel, reranks and returns grounded results with citations.[^86] **Retrieval instructions** are hints that steer source selection.[^113]

**Knowledge base as an MCP server.** Each knowledge base is a standalone MCP server exposing `knowledge_base_retrieve` at `https://<search>.search.windows.net/knowledgebases/<kb>/mcp?api-version=...`.[^87][^104] The lab connects to it directly from Python with an admin key in the `api-key` header; Learn recommends a bearer token whose identity has **Search Index Data Reader** at service scope (a role scoped to one knowledge base does not authorize MCP).[^41][^87]

**Structured output with vision.** The Note Reader sends an image URL plus text and asks for a Pydantic `SecretNote` (language, translation, password) via `response_format`; `response.value` is the parsed object.[^42]

**Middleware.** Agent middleware wraps a whole run, chat middleware wraps each model request, function middleware wraps each tool call; each receives a context and `call_next`, and can inspect, modify or terminate.[^83][^70]

**Hosted agents and toolboxes (context, not built in this lab).** The companion breakout ended by containerising the same player and deploying it as a Foundry hosted agent with versioning and traces.[^106][^107] Foundry toolboxes put many tools (MCP servers, A2A endpoints, skills) behind one governed MCP endpoint with tool search; runtime policy enforcement for toolboxes was in public preview at Ignite.[^108][^109][^91] The same pattern scales beyond this lab: BRK301 plugs all four IQ services into one agent as MCP servers through a toolbox.[^114] Native A2A passthrough for hosted agents is in public preview.[^90]

## Architecture

```mermaid
flowchart LR
  user([You, in a terminal])
  subgraph laptop["Your machine"]
    player["Player agent<br/>agent.py, Agent Framework"]
    reader["Note Reader agent<br/>read_secret_note tool"]
    logs[("logs/session-*.log")]
  end
  subgraph shared["Shared services: dev container, or azd on Container Apps"]
    mcp["Game MCP server<br/>/san-francisco/mcp :8000"]
    dash["Dashboard + Player page<br/>:8090"]
    admin["Admin UI<br/>:8080"]
    a42["Agent42 A2A server<br/>:8042 + agent card"]
  end
  subgraph azure["Your Azure subscription"]
    aoai["Foundry models<br/>gpt-5.6-luna, gpt-4.1-mini,<br/>text-embedding-3-small"]
    kb["Foundry IQ knowledge base<br/>san-francisco-cityguide, MCP"]
    st[("Storage: tables,<br/>city-guide, agent42-routes")]
    maps["Azure Maps"]
  end
  meteo["Open-Meteo weather"]
  notes[("Note images, lab667 blob<br/>Microsoft-hosted")]
  user --> player
  user -. "register, Your Quest" .-> dash
  player -- "chat + tool calling" --> aoai
  player -- "MCP, Bearer player key" --> mcp
  player -- "A2A JSON-RPC, Bearer player key" --> a42
  player -- "MCP, api-key header" --> kb
  player --> reader
  reader -- "image URL + response_format" --> aoai
  aoai -. "reads image URL" .-> notes
  player --> logs
  mcp --> st
  dash --> st
  admin --> st
  a42 -- "/player/auth, /player/events/agent42" --> mcp
  a42 --> maps
  a42 --> meteo
  a42 -- "route PNG + JSON" --> st
  a42 --> aoai
  kb --> st
  kb --> aoai
```

**How a request flows.** You type into the chat loop in `agent.py`. The `Agent` sends the conversation, the server-owned instructions and all tool schemas to the model; the model chooses a tool; Agent Framework invokes it and loops until the model produces text.[^38]

- **Game actions.** `MCPStreamableHTTPTool` posts to `/<slug>/mcp` with `Authorization: Bearer <player key>`. A dispatcher resolves the slug from Azure Tables, rejects missing or unknown keys with 401, stores the key in a context variable and forwards to a per-game MCP app built in stateless HTTP mode, so tools never take a `player_id`.[^49][^56] Every gameplay tool first calls `play_window_error()`, which is where the schedule is enforced.[^47]
- **Travel missions.** `ask_agent42` sends a natural-language question through `A2AAgent`. Agent42's middleware validates the same player key by calling the game server's `/player/auth`, then an Agent Framework agent calls weather once and Azure Maps routing three times, renders a map for the recommended mode, writes PNG and JSON blobs named by a 15-character recommendation code, and posts a summary back to `/player/events/agent42` so it appears in **Your Quest**.[^58][^59][^60][^64] A move answer is rejected unless `submit_mission_answer` also receives a code matching `^[a-z0-9]{15}$`, which is why you cannot skip Agent42.[^48]
- **Guide questions.** The agent calls `knowledge_base_retrieve` on the Foundry IQ MCP endpoint; the knowledge base plans the search with your chat model, retrieves from the indexed `city-guide` chunks and returns grounded content.[^41][^69]
- **The door.** The final mission returns an `image_url`; the agent calls `read_secret_note`, which runs a second `Agent` with the same deployment and `response_format=SecretNote`.[^57][^42]
- **State.** Progress lives in the `games`, `quests` and `players` tables; the player keeps no local memory, so each run starts a fresh chat session and resumes from server state.[^14][^12]

**What `azd up` deploys (option B).** A subscription-scoped deployment creates `rg-<env>`, then one Container Apps environment (Consumption profile) with four apps, a Basic ACR, Log Analytics, a Standard_LRS storage account with an `agent42-routes` container set to blob-level public access, an Azure Maps G2 account, and a dedicated Azure OpenAI account with an `agent42` deployment of `gpt-5.6-luna` (version `2026-07-09`, `GlobalStandard`, 100 capacity units by default).[^25][^22] Keys are passed as Container Apps secrets; outputs contain only URLs and names.[^17][^23] Attendee models, Search and guide indexing are not included.[^16]

## Before you start

**Tools.** The dev container provides Python 3.12, Azure CLI with Bicep, azd, Git LFS and Docker-in-Docker with Compose, and forwards ports 8000, 8090, 8080 and 8042.[^67][^3] It does not sign in, install app dependencies or start services.[^3] Locally, use **Dev Containers: Reopen in Container** with Docker Desktop running; keep forwarded ports **Private**.[^3][^15] The service instructions are bash (`source .venv/bin/activate`, `cp`), so run the services inside the container, not in Windows PowerShell.[^7] The player lessons were written for PowerShell on Windows, so you can build the player natively on Windows in `C:\workshop` exactly as at the event.[^27]

**Package versions.** Player requirements start at `agent-framework>=1.23.0,<2`, `agent-framework-a2a>=1.0.0b261022,<2` and `mcp>=2.2.0,<3`; the verified combination is Agent Framework 1.23.0, A2A integration 1.0.0b261022, A2A SDK 1.3.0 and MCP 2.3.0.[^11][^44] The repo is explicit: do not add a blanket `--pre` or `--no-deps`; run `python -m pip check`.[^11] Learn's A2A page shows `pip install agent-framework-a2a --pre` as the generic install; for this lab, follow the repo's pinned minimums.[^89]

**Azure resources you create (attendee side).**

| Resource | Purpose | Source |
| --- | --- | --- |
| Foundry project with deployments `gpt-5.6-luna`, `gpt-4.1-mini`, `text-embedding-3-small` | Main agent, Note Reader and knowledge-base planning; content extraction; embeddings | [^26] |
| Azure AI Search (Foundry IQ) service | Hosts the `san-francisco-cityguide` knowledge base | [^32][^86] |
| Storage account with a `city-guide` container holding `data/city-guide/*.md` | Knowledge source. Reuse the same account for game tables and `agent42-routes` | [^32][^65] |
| Azure Maps account (shared key) | Agent42 geocoding, routing and static maps; dashboard map | [^62] |

`gpt-5.6-luna` must accept image input and structured output for the Note Reader.[^6] For `azd`, the default Agent42 deployment needs 100,000 tokens per minute of quota; lower it with `AGENT42_MODEL_CAPACITY` (for example `10` for 10,000 TPM).[^18] An unavailable model, version, SKU or quota fails provisioning; nothing is substituted silently.[^18] Subscription policy must allow key-based access and anonymous route-blob reads for the azd template.[^17]

**RBAC.** For azd, Contributor on the subscription is enough; the template creates no role assignments.[^63] For the portal steps, you need rights to create the resources above and read their keys (general). If Search reads Blob through a managed identity, that identity needs **Storage Blob Data Reader**.[^66]

**Keeping cost down.** Prefer option A (local services) over `azd up`: you avoid four always-on Container Apps, ACR, Log Analytics and the second model account.[^20] Reuse your own `gpt-5.6-luna` deployment for Agent42 (its Azure OpenAI option takes endpoint, key and deployment name).[^62] Consider the Search free tier for this proof of concept.[^86] Delete everything the same day you finish.

## Lab steps

### Part 0: Get a writable copy and validate offline (no Azure needed)

1. The reference clone is read-only for you. Make a working clone pinned to the lab commit (standard git):

   ```powershell
   git clone https://github.com/microsoft/ignite26-LAB667.git
   cd ignite26-LAB667
   git checkout 56c0a42cabdb53b16c52947ea515cc48ff4dfaf9
   ```

2. Open the folder in VS Code and run **Dev Containers: Reopen in Container**. In the container terminal, check Docker:[^15]

   ```bash
   docker info
   ```

3. From the repository root, build one test environment and run the MCP transport suite and the player suite:[^13]

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   python -m pip install --upgrade -r src/services/game-server/requirements-test.txt
   python -m pip check
   PYTHON_DOTENV_DISABLED=1 python -m unittest discover -s src/services/game-server/tests -p 'test_mcp_transport.py' -v
   PYTHON_DOTENV_DISABLED=1 python -m unittest discover -s src/agents/player/tests -p 'test_*.py' -v
   ```

   **What you should see:** all tests pass with no Azure, model or browser calls.

:::note[Under the hood]
The transport suite starts the real game server over loopback HTTP with fake Azure Tables and drives it with the real MCP SDK 2 client through Agent Framework: tool and prompt discovery, bearer auth, rejected and accepted answers, quest completion.[^13] The player suite compiles every lesson snippet and compares Steps 5-8 against the canonical files using Python's AST, which is why the lesson code and `src/agents/player` stay in sync.[^13]
:::

**Checkpoint:** both suites green; you have not spent anything yet.

### Part 1: Create your attendee resources (portal)

This replaces what Skillable pre-provisioned.[^74][^26]

1. In the Foundry portal, create a project and deploy `gpt-5.6-luna`, `gpt-4.1-mini` and `text-embedding-3-small`; confirm all show **Succeeded**.[^26] From the project home, note the **Azure OpenAI endpoint** and **API key**.[^26]
2. Create a Storage account, a container named `city-guide`, and upload the 20 files from `data/city-guide/` into it.[^32] (Portal upload is fine. Learn now also lists a GA **Files** knowledge source that skips the storage account entirely; the lab does not use it.[^92])
3. Create an Azure AI Search service. In Foundry, **Build > Knowledge**, select it as the Foundry IQ resource, keep **API Key**, **Connect**.[^32]
4. Create an Azure Maps account and copy a shared key.[^62]

**Checkpoint:** three deployments Succeeded, `city-guide` holds 20 Markdown files, Search is connected to the project.

### Part 2: Run the shared services yourself

You now play facilitator. **Option A (recommended): local, in the dev container.** Use four container terminals.[^15]

1. **Game MCP server** (terminal 1):[^7]

   ```bash
   cd src/services/game-server
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   cp .env.example .env
   # edit .env and set AZURE_TABLES_CONNECTION_STRING
   python server.py
   ```

   In `.env` set `AZURE_TABLES_CONNECTION_STRING` to your storage account connection string (or `UseDevelopmentStorage=true` with Azurite, which the README installs with `npm install -g azurite`; the dev container has no Node feature, so the real account is simpler).[^54][^67] Set `AZURE_MAPS_KEY`. Keep `ADMIN_COOKIE_SECURE=false` and `ADMIN_DEVELOPMENT_MODE=true` (local only).[^53] Change `MOVE_BLOB_CONTAINER=move-routes` to `agent42-routes`, the container Agent42 writes to and the default the dashboard otherwise uses.[^53][^65]

   **What you should see:** the default game is mounted at `http://localhost:8000/san-francisco/mcp`.[^7]

2. **Dashboard** (terminal 2) and **admin UI** (terminal 3):[^7]

   ```bash
   cd src/services/game-server
   source .venv/bin/activate
   python dashboard.py
   ```

   ```bash
   cd src/services/game-server
   source .venv/bin/activate
   python admin.py
   ```

   Open `http://localhost:8090/san-francisco/dashboard`, and `http://localhost:8080` (sign in `admin` / `admin`, allowed only in development mode).[^7]

:::note[Under the hood]
On startup the server creates the three tables and seeds **Lost in San Francisco** (from `quests.json`) and **Lost in Philadelphia**, without overwriting existing games.[^14] The seed is created with `GameSchedule(player_mode=...)` and no start or end, so `game_availability()` reports "No play window is set. Gameplay is unrestricted."[^51][^50] Three quests, each with four missions: move, city-guide question, move, secret-note question.[^57]
:::

3. **Agent42** (terminal 4):[^61]

   ```bash
   cd src/services/agent42
   python -m venv .venv
   source .venv/bin/activate
   pip install --upgrade --upgrade-strategy eager -r requirements.txt
   cp .env.example .env
   # fill in AZURE_MAPS_KEY, your model creds, and AGENT42_BLOB_CONNECTION_STRING
   python server.py
   ```

   Use the Azure OpenAI option (`AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_DEPLOYMENT_NAME`) with your `gpt-5.6-luna` deployment, and the same storage connection string for `AGENT42_BLOB_CONNECTION_STRING`.[^62] Optionally set `AGENT42_GEOCODE_BIAS=-122.4194,37.7749`, the value the Bicep uses for San Francisco.[^23] `GAME_SERVER_URL` defaults to `http://localhost:8000`.[^62]

   **What you should see:** Agent42 on `http://localhost:8042`, Agent Card at `http://localhost:8042/.well-known/agent-card.json`.[^9] Its offline tests: `python -m unittest discover -s tests -p 'test_*.py' -v`.[^61]

:::note[Under the hood]
Agent42 is an Agent Framework `Agent` behind the A2A SDK: `AgentFrameworkExecutor` runs the agent once per message, `InMemoryTaskStore` holds tasks, JSON-RPC routes serve A2A 1.0 with v0.3 compatibility, and the card advertises one `transport-advice` skill.[^60] Only `/.well-known/` is public; everything else needs a player key that Agent42 validates against the game server.[^58] If anonymous blob access is blocked, it returns SAS URLs instead.[^62]
:::

4. **Register a player.** Open `http://localhost:8090/san-francisco/player`, register a nickname and copy the private API key.[^10] This page is the same Guided lesson UI attendees saw, rendered with your local URLs.[^8]

**Option B: deploy the shared services with azd.** Run inside the dev container (the `azure.yaml` hooks are POSIX-only).[^21]

```bash
azd auth login --use-device-code
azd env new lab667-dev
azd env set AGENT42_MODEL_CAPACITY 10
azd up
azd env get-value GAME_MCP_URL
azd env get-value DASHBOARD_URL
azd env get-value ADMIN_URL
azd env get-value AGENT42_URL
azd env get-value AGENT42_CARD_URL
```

Then open `ADMIN_URL`, sign in with `admin` / `admin` and **change the password immediately** (12-128 characters): the first person using the defaults can claim the account.[^16][^19] Confirm the card advertises the HTTPS Agent42 URL, not localhost.[^19] The Player page is `/<slug>/player` on the dashboard host.[^8]

**Checkpoint:** dashboard shows Lost in San Francisco, Agent42's card loads, and you hold a `GAME_API_KEY`.

### Part 3: Hello world, MCP and logging (Guided Chapter 1)

Build in `C:\workshop` on Windows so the lessons read exactly as written. Copy `requirements.txt` and `.env.example` from `src/agents/player/` into it, rename the latter to `.env`, then:

```powershell
cd C:\workshop
python -m venv .venv
.\.venv\Scripts\Activate.ps1   # PowerShell equivalent of the repo's `source .venv/bin/activate` (not in repo)
python -m pip install --upgrade --upgrade-strategy eager -r requirements.txt
python -m pip check
```

Fill `.env` with your Azure OpenAI endpoint, key and `AZURE_OPENAI_DEPLOYMENT_NAME=gpt-5.6-luna`.[^26] The code strips a trailing `/openai/v1`.[^26]

1. **Hello world.** Create `agent.py` from lesson 02 and run `python agent.py`. **You should see** a short greeting.[^27]
2. **Connect to the game MCP server.** Add to `.env`:[^10]

   ```env
   GAME_MCP_URL=http://localhost:8000/san-francisco/mcp
   GAME_API_KEY=<copy-from-the-player-page>
   ```

   Replace `agent.py` with the lesson 03 version; the essential lines are:[^28]

   ```python
   game_mcp = MCPStreamableHTTPTool(
       name="Gaming MCP Server",
       url=os.environ["GAME_MCP_URL"],
       static_headers={"Authorization": f"Bearer {os.environ['GAME_API_KEY']}"},
   )

   async with client.client, game_mcp:
       game_play_prompt = await game_mcp.get_prompt("game_play_prompt")
   ```

   Run `python agent.py`. **You should see** the welcome, then after the scripted "Yes" the banner and your first move mission; **Quest started** appears in **Your Quest** on the Player page.[^28]

:::note[Under the hood]
`begin_session()` is the documented entry point and returns `action`, `ask_user` and `next_action` fields that steer the model; the narrator instructions say never to expose the bearer key or raw tool JSON.[^47][^46] The prompt you load is generated per game by `_game_play_prompt_for()`.[^46]
:::

3. **Add session logging.** Create `log.py` and the lesson 05 `agent.py` (adds `middleware=[agent_mw, chat_mw, function_mw]`). Run it. **You should see** `Session log: ...\logs\session-<timestamp>-<id>.log` containing `USER ->`, `MODEL INPUT ->`, `TOOL CALL begin_session`, `TOOL RESULT ...`, `AGENT <-`.[^29]

:::note[Under the hood]
`log_agent` records user turns and final responses; `log_chat` records resolved instructions and the full message list sent to the model; `log_function` records arguments and results of every tool, truncated at 4,000 characters.[^43] The key never appears because it travels in the HTTP header, not the conversation.[^29] This matches Learn's three middleware types and the `call_next` chaining model.[^83]
:::

**Checkpoint:** quest started; a log file shows `begin_session` and `start_quest`.

### Part 4: Agent42 over A2A (Guided Chapter 2)

1. Add `AGENT42_URL=http://localhost:8042/` to `.env`.[^10] Create `agent_agent42.py` from lesson 06 and run `python agent_agent42.py`. **You should see** Weather, three Options, Reasoning, `map:`, `directions:`, `recommendation:` and `recommendation code:` lines, and a new **Agent42 route advice** entry in **Your Quest**.[^30]

:::note[Under the hood]
`build_agent42_agent()` gives `A2AAgent` a caller-owned `httpx.AsyncClient` carrying the bearer key and a 60-second timeout; `build_agent42_tool()` calls `as_tool(name="ask_agent42", arg_name="question")`, which is the "agent as tool" pattern.[^39] Learn documents the same `http_client=` approach (or an `AuthInterceptor`) and default timeouts.[^89]
:::

2. Replace `agent.py` with the lesson 06 "Add Agent42" version (three connections in `async with`, `tools=[game_mcp, agent42_tool]`, and a chat loop). Run it, type **HELP**, accept the recommendation.[^31]

   **What you should see:** Agent42's advice repeated in plain prose, your choice submitted, and the next stop's city question. Type `exit`; progress is saved server-side.[^31]

:::note[Under the hood]
The model silently passes the recommendation code as `route_ref`; the server rejects move answers without a valid 15-character code.[^48][^46] Open the newest log: you will see `TOOL CALL ask_agent42` with the question and `TOOL CALL submit_mission_answer` with `route_ref`.[^43]
:::

**Checkpoint:** first travel step completed in **Your Quest**.

### Part 5: The City Guide with Foundry IQ (Guided Chapter 3)

1. **Create the knowledge base** (portal, lesson 07 part 1): Name `san-francisco-cityguide`; chat completions model `gpt-5.6-luna`; retrieval reasoning effort **Low**; retrieval instructions "Search the San Francisco city guide. Prefer chapters about neighborhoods, landmarks, and local knowledge."; add an **Azure Blob Storage** source on your account, container `city-guide`, auth **API Key**, content extraction **Minimal**, embedding `text-embedding-3-small`, chat model `gpt-4.1-mini`; **Save knowledge base**.[^32] Test with **Use in an agent** and ask "What neighborhood is Dolores Park in?". **You should see** The Mission, with the knowledge base listed under **Knowledge**.[^32]
2. **Connect from Python** (lesson 07 part 2). From **Manage > Project details > Connections**, copy the CognitiveSearch row's **Target** and **Key** into:[^33]

   ```env
   AZURE_SEARCH_ENDPOINT=<Target>
   AZURE_SEARCH_KEY=<Key>
   AZURE_SEARCH_KNOWLEDGE_BASE_NAME=san-francisco-cityguide
   ```

   Create `agent_city_guide.py` and run `python agent_city_guide.py`. **You should see** "Dolores Park is in the Mission District." or similar.[^33]

:::note[Under the hood]
`build_city_guide_tool()` opens an `httpx2` client with the `api-key` header, builds an MCP SDK `Client` in legacy mode, wraps it in `MCPStreamableHTTPTool` with `allowed_tools=["knowledge_base_retrieve"]` and `load_prompts=False`, and fails loudly if the tool is missing.[^41] The URL uses `api-version=2026-08-01-preview`.[^41] `CityGuideClient` strips optional MCP Tasks metadata because Agent Framework 1.23 skipped such tools.[^40][^11] **Learn differs:** the current MCP-tools page says tools that declare Tasks as optional remain available and only required-Tasks tools are skipped, so on newer framework builds the shim is probably unnecessary (repo wins for the lab; keep it).[^82] Learn documents answer synthesis over MCP with `2026-11-01-preview` and extractive-only results with `2026-04-01`; the page does not describe `2026-08-01-preview`, so the exact output mode on the lab's version is unverified.[^87]
:::

3. **Add it to the game agent** (lesson 08 "Add the City Guide"): `build_city_guide_tool() as guide_tool` in `async with`, `tools=[game_mcp, agent42_tool, guide_tool]`. Run, ask "Can you look this up in the city guide?". **You should see** the grounded answer submitted and accepted, then a second travel mission (HELP again), ending at the door.[^34]

**Checkpoint:** the log shows `TOOL CALL knowledge_base_retrieve` and its result; you are at the door.

### Part 6: Note Reader and finish (Guided Chapter 4 and recap)

1. Create `agent_note_reader.py` (lesson 08 "Note Reader") and run `python agent_note_reader.py`. **You should see** Language, Translation and Password fields for the English sample poem.[^35]

:::note[Under the hood]
`read_note()` builds a `Message` with `Content.from_text()` and `Content.from_uri(image_url, media_type=...)`, then calls `run(..., options={"response_format": SecretNote})` and returns `response.value`; `build_note_reader_tool()` exposes it with the `@tool` decorator as `read_secret_note`.[^42] The sample and door images are on `lab667.blob.core.windows.net`, so the model service must be able to fetch them.[^42][^36]
:::

2. Replace `agent.py` with the final version (lesson 08 "Add the Note Reader": five connections, four tools). This equals `src/agents/player/agent.py`.[^36][^38] Run, type **HELP** at the door, confirm.

   **What you should see:** the host lets you in; every quest step completed and the **End** marker filled.[^36]

3. Read the recap and compare your newest log against the game timeline.[^37]

**Checkpoint:** quest complete; you can explain which protocol each specialist uses.

### Part 7 (optional): Operate the game like a facilitator

1. In the admin UI open **Manage > Schedule & player**: switch Guided/Challenge mode, enable Competitive Mode, set start, end and an IANA timezone.[^8] The same settings are exposed as `PUT /api/games/<slug>/schedule` with a `revision` for optimistic concurrency; send both timestamps as `null` to remove the restriction.[^55]
2. Try Challenge Mode: four outcome-only chapters with rules such as "Do not embed the expected answer in source code or agent instructions" and "Surface retrieval and grounding failures instead of returning a success-shaped guess".[^8][^72]

:::note[Under the hood]
The window is stored in UTC and enforced as `start <= now < end` on registration, session start and resume, quest start and answer submission; status, abandon and leaderboard stay available.[^50][^8] Outside the window the Player page sends no lesson HTML and shows **Player window is closed**, with an **Enter the city in** countdown during the last 24 hours.[^71] Registration returns HTTP 409 with the availability message.[^52]
:::

**Checkpoint:** you know exactly what the facilitator controlled at the event, and that none of it blocks you.

## Go further

1. **OpenTelemetry instead of (or beside) the text log** (beyond repo). Call `configure_otel_providers()` from `agent_framework.observability` at startup, run the Aspire Dashboard container from Learn, and set `ENABLE_INSTRUMENTATION=true` and `OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:4317` in `.env`. Compare `invoke_agent`, `chat` and `execute_tool` spans with your middleware log. Trace context propagates to the game and knowledge-base MCP servers because they are client-opened `MCPStreamableHTTPTool` connections. Keep `ENABLE_SENSITIVE_DATA` off unless you understand what it captures.[^84]
2. **Human approval on writes** (beyond repo). Configure `approval_mode` on the game MCP tool so `submit_mission_answer` always requires approval and the read tools never do, then extend the chat loop to handle approval requests as in Learn's approval samples (the loop changes are not in the repo and unverified here).[^82] This is the control a bank will ask for first.
3. **Entra instead of keys for retrieval** (beyond repo). Grant your user **Search Index Data Reader** at the Search service scope and send a bearer token in `Authorization` rather than `api-key`.[^87] Discuss why an index-scoped role is not enough for MCP.
4. **Tune retrieval.** Recreate the knowledge base with reasoning effort Minimal and then Medium, and with different retrieval instructions; compare answers and latency in the session log.[^86][^113]
5. **Break it on purpose.** (a) Remove `guide_tool` from the tools list and ask for a lookup: the server prompt tells the agent to explain that the City Guide tool must be added, not guess.[^46] (b) Set a play window that ended five minutes ago and run `agent.py`: `begin_session` returns the closed-window message.[^47][^50] (c) Stop the game server while Agent42 runs and ask for HELP: Agent42 answers 503 "Player authentication is temporarily unavailable" because it cannot validate the key.[^58]
6. **Make it a fleet** (beyond repo). Deploy with `azd up`, register Agent42's public A2A endpoint in a Foundry toolbox or as an `a2a` tool on a Foundry agent (GA for A2A 1.0), and compare with Agent Framework's client-side `A2AAgent`.[^88][^91] Or containerise the player as a Foundry hosted agent, as shown in BRK555.[^106]

## Troubleshooting

| Symptom | Likely cause | Fix | Source |
| --- | --- | --- | --- |
| 401 "A valid player API key is required." from the MCP endpoint | Missing or wrong `GAME_API_KEY`, or key from another game slug | Re-copy the key from your Player page; check `GAME_MCP_URL` slug | [^49][^12] |
| "This game has not started" / "has ended" from `begin_session` or registration 409 | A play window is set | Clear it in **Schedule & player** or send both timestamps as `null` | [^47][^55] |
| `.env` values ignored | `.env` is resolved next to `agent.py`, not the terminal directory | Put `.env` beside the script | [^12] |
| "Skipping MCP tool 'knowledge_base_retrieve'" (Tasks extension) | Older copy of `agent_city_guide.py` | Replace with the full lesson sample | [^33] |
| City Guide cannot connect or is unauthorized | Query key used (rejected) or Foundry project endpoint copied instead of the connection **Target** | Use the CognitiveSearch connection Target and admin Key | [^10][^33] |
| Portal test says it cannot find the answer | Indexing still running | Wait a minute or two and ask again | [^32] |
| Agent42 returns 503 "Player authentication is temporarily unavailable" | Agent42 cannot reach `GAME_SERVER_URL` | Start the game server; set `GAME_SERVER_URL` if deployed separately | [^58][^62] |
| Agent42 fails at start: "Configure either AZURE_AI_FOUNDRY_DEPLOYMENT..." | Model settings missing or still placeholders | Fill the Azure OpenAI trio | [^60] |
| Move answer rejected: "The route advice was incomplete" | No recommendation code passed | Ask for HELP again so Agent42 returns a code | [^48] |
| Dashboard route animation missing | `MOVE_BLOB_CONTAINER` still `move-routes`, or routes container not readable | Set `agent42-routes`; check the container exists and matches the base URL | [^53][^65][^20] |
| `azd provision` fails on the model | Region, version, SKU or quota | Lower `AGENT42_MODEL_CAPACITY` or set `AGENT42_MODEL_LOCATION` | [^18] |
| Container Apps show the .NET sample app | `azd provision` without `azd deploy` | Run `azd deploy` (or `azd up`) | [^17] |
| Admin cannot manage games after deployment | Initial password not changed | Change `admin` / `admin` first | [^19] |
| pip conflicts on `agent-framework-a2a` | Mixed versions or blanket `--pre` | Reinstall from requirements together; run `python -m pip check` | [^11] |
| Model deployment not offered in your region | Regional availability (general) | Pick another region or deployment type that offers the model | general |
| Policy blocks key auth or public blob access | Subscription policy (general; azd template does not bypass) | Use SAS-capable connection strings locally or adjust policy in your sandbox | [^17][^62] |

## Clean up

- **Option B:** from the repository root, `azd down`. It deletes the environment's resources, including player progress, quests, route blobs and the dedicated model account.[^20]
- **Option A:** stop the four service terminals (`Ctrl+C`) and the player (`exit`). Delete `C:\workshop\logs`; session logs and route blobs are ephemeral.[^14]
- **Portal check:** delete the resource group(s) you created by hand (Foundry project and deployments, Search, Storage, Maps). Confirm `rg-<env>` is gone if you used azd, and that no Foundry or Azure OpenAI account remains in a soft-deleted state (general, verify in the portal).

## Self-check

1. Why does the player load its instructions from the MCP server rather than hard-coding them?
   <details><summary>Answer</summary>The server owns the game rules; `get_prompt("game_play_prompt")` returns the current prompt so clients follow updates without code changes.[^28][^46]</details>
2. How does the game server know which player is calling when no tool takes a `player_id`?
   <details><summary>Answer</summary>The bearer key in the `Authorization` header is validated by the dispatcher and stored in a context variable used by every tool.[^49][^56]</details>
3. Why can the agent not complete a move mission without Agent42?
   <details><summary>Answer</summary>`submit_mission_answer` rejects move answers unless `route_ref` matches a 15-character code that only `render_route_map` produces.[^48][^64]</details>
4. MCP or A2A: which does the lab use for the knowledge base, and why is that not A2A?
   <details><summary>Answer</summary>MCP. Each Foundry IQ knowledge base is an MCP server exposing `knowledge_base_retrieve`; A2A is for delegating a task to another reasoning agent such as Agent42.[^87][^68][^103]</details>
5. Which Search credential does the lab use for the MCP endpoint, and what does Learn recommend?
   <details><summary>Answer</summary>An admin key in `api-key` (query keys are rejected). Learn recommends a bearer token with Search Index Data Reader at service scope.[^10][^87]</details>
6. What does each middleware in `log.py` capture?
   <details><summary>Answer</summary>Agent: user turns and final replies. Chat: resolved instructions and messages sent to the model. Function: tool arguments and results.[^43][^83]</details>
7. What does the seeded San Francisco game do about schedules, and where is a window enforced when set?
   <details><summary>Answer</summary>It has no window, so play is unrestricted. When set, registration and every gameplay tool check `start <= now < end`.[^51][^50][^8]</details>
8. Why is each Container App capped at one replica?
   <details><summary>Answer</summary>Agent42 keeps A2A tasks in memory; more replicas could lose them. It is not a capacity guarantee.[^20][^60]</details>
9. What does structured output guarantee in the Note Reader?
   <details><summary>Answer</summary>A predictable `SecretNote` shape, not that the model read the note correctly.[^35]</details>
10. Which three model deployments does the attendee side need, and what does each do?
    <details><summary>Answer</summary>`gpt-5.6-luna` (agent, Note Reader, KB planning), `gpt-4.1-mini` (content extraction), `text-embedding-3-small` (vectors).[^26]</details>

## Explaining it to a customer

- **One orchestrator, many specialists.** A single agent coordinates three specialists through standard interfaces; no specialist is hard-wired.[^37]
- **MCP for systems, A2A for agents.** MCP connects an agent to tools and data; A2A lets it hand a task to an agent owned by another team, without seeing that agent's prompts or tools.[^103][^68]
- **Rules live with the system of record.** The game server ships its own prompt over MCP, so policy changes propagate to every client.[^46]
- **Grounded or silent.** Retrieval answers come from a governed knowledge base, and the agent is instructed to say "insufficient evidence" rather than guess.[^46][^86]
- **Everything is observable.** Middleware gives a per-session audit trail today; OpenTelemetry spans and MCP trace propagation take it into your monitoring stack.[^43][^84]

**Likely objections**

- *"MCP servers are a new attack surface."* Agreed. Learn says to vet servers and publishers, review and log data shared with remote MCP servers, and use approval policies; `allowed_tools` limits what an agent can call (the lab restricts the knowledge base to one tool), which is the least-privilege habit THR1804 argues for.[^82][^41][^112] For scale, toolboxes put tools behind one governed endpoint with runtime policy (preview).[^109][^91]
- *"Can we prove what the agent did and why?"* The session log records instructions, model inputs, tool calls and results; OTel spans add durations and token usage, and sensitive-data capture is off by default.[^43][^84]
- *"Who approves an irreversible action?"* Agent Framework supports per-tool approval on MCP tools and human-in-the-loop in orchestrations; the lab's prompt already forbids the agent from choosing for the user.[^82][^85][^46]
- *"Will retrieval leak documents across entitlements or regions?"* Foundry IQ enforces ACLs and Purview labels at query time for supported sources, can run under the caller's Entra identity, and has separate inbound and outbound network controls to design for.[^86]
- *"Keys in .env files will fail our review."* Correct for production. Use Entra tokens for Foundry IQ MCP, and hosted agents where the platform injects credentials so the agent never holds them.[^87][^116]

## Sessions to pair with this lab

- [BRK555](https://ignite.microsoft.com/en-US/sessions/BRK555): Lost in San Francisco: Build AI agents that find their way (the recorded companion; LAB667 itself was not recorded).[^119]
  - [06:37] how MCP tool discovery works.
  - [09:59]-[11:01] A2A and how Agent42 validates the player key and uses Azure Maps.
  - [15:26]-[16:36] MCP vs A2A, then building the Foundry IQ knowledge base over 20 Markdown files.
  - [20:02]-[21:05] the same player deployed as a Foundry hosted agent, with traces.
- [THR859](https://ignite.microsoft.com/en-US/sessions/THR859): One endpoint, every tool: MCP, A2A, and skills in Microsoft Foundry.
  - [01:10] toolboxes as one MCP endpoint with tool search.
  - [06:55] runtime policy enforcement through the toolbox layer (preview).
  - [16:30]-[17:33] A2A endpoints in a toolbox; end-to-end OTel traces.
- [THR1804](https://ignite.microsoft.com/en-US/sessions/THR1804): Build an Agent Harness with Microsoft Agent Framework.
  - [03:19] what a harness adds over request-response.
  - [17:57] wiring several MCP servers into one agent.
  - [20:01] least privilege: only the tools it needs.
- [BRK301](https://ignite.microsoft.com/en-US/sessions/BRK301): Building context-aware agents with Microsoft IQ.
  - [04:34] all four IQs consumed as MCP servers through a toolbox.
  - [09:30] retrieval reasoning effort and retrieval instructions.
  - [34:59] orchestrated multi-agent (Agent Framework) vs non-orchestrated agents.
- [BRK240](https://ignite.microsoft.com/en-US/sessions/BRK240): Build and scale the next generation of AI agents in Microsoft Foundry.
  - [02:17] framework-agnostic Foundry with traces and evals.
  - [20:46] credentials injected by the platform, not held by the agent.
  - [32:30] Rubric evaluators and multi-turn evaluation.

## References

[^1]: Repo: [README.md#L41-L60](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/README.md#L41-L60)
[^3]: Repo: [README.md#L79-L93](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/README.md#L79-L93)
[^5]: Repo: [docs/workshop-overview.md#L27-L53](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/docs/workshop-overview.md#L27-L53)
[^6]: Repo: [docs/workshop-overview.md#L55-L63](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/docs/workshop-overview.md#L55-L63)
[^7]: Repo: [docs/workshop-overview.md#L69-L119](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/docs/workshop-overview.md#L69-L119)
[^8]: Repo: [docs/workshop-overview.md#L121-L147](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/docs/workshop-overview.md#L121-L147)
[^9]: Repo: [docs/workshop-overview.md#L149-L168](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/docs/workshop-overview.md#L149-L168)
[^10]: Repo: [docs/workshop-overview.md#L170-L203](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/docs/workshop-overview.md#L170-L203)
[^11]: Repo: [docs/workshop-overview.md#L214-L238](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/docs/workshop-overview.md#L214-L238)
[^12]: Repo: [docs/workshop-overview.md#L244-L271](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/docs/workshop-overview.md#L244-L271)
[^13]: Repo: [docs/workshop-overview.md#L273-L314](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/docs/workshop-overview.md#L273-L314)
[^14]: Repo: [docs/workshop-overview.md#L361-L378](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/docs/workshop-overview.md#L361-L378)
[^15]: Repo: [CONTRIBUTING.md#L38-L72](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/CONTRIBUTING.md#L38-L72)
[^16]: Repo: [infra/README.md#L3-L29](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/infra/README.md#L3-L29)
[^17]: Repo: [infra/README.md#L31-L74](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/infra/README.md#L31-L74)
[^18]: Repo: [infra/README.md#L146-L174](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/infra/README.md#L146-L174)
[^19]: Repo: [infra/README.md#L176-L204](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/infra/README.md#L176-L204)
[^20]: Repo: [infra/README.md#L206-L255](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/infra/README.md#L206-L255)
[^21]: Repo: [azure.yaml#L7-L29](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/azure.yaml#L7-L29)
[^22]: Repo: [infra/shared-services.bicep#L20-L137](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/infra/shared-services.bicep#L20-L137)
[^23]: Repo: [infra/shared-services.bicep#L287-L352](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/infra/shared-services.bicep#L287-L352)
[^24]: Repo: [infra/container-app.bicep#L54-L76](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/infra/container-app.bicep#L54-L76)
[^25]: Repo: [infra/main.bicep#L31-L68](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/infra/main.bicep#L31-L68)
[^26]: Repo: [player/guided/01_get_azure_openai_details_from_foundry.md#L21-L51](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/player/guided/01_get_azure_openai_details_from_foundry.md#L21-L51)
[^27]: Repo: [player/guided/02_create_hello_world_agent.md#L11-L73](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/player/guided/02_create_hello_world_agent.md#L11-L73)
[^28]: Repo: [player/guided/03_connect_to_the_gaming_mcp_server.md#L28-L208](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/player/guided/03_connect_to_the_gaming_mcp_server.md#L28-L208)
[^29]: Repo: [player/guided/05_add_session_logging.md#L159-L314](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/player/guided/05_add_session_logging.md#L159-L314)
[^30]: Repo: [player/guided/06_test_agent42_transport_specialist.md#L17-L147](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/player/guided/06_test_agent42_transport_specialist.md#L17-L147)
[^31]: Repo: [player/guided/06_use_agent42_in_the_game.md#L174-L237](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/player/guided/06_use_agent42_in_the_game.md#L174-L237)
[^32]: Repo: [player/guided/07_create_the_city_guide_knowledge_base.md#L15-L106](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/player/guided/07_create_the_city_guide_knowledge_base.md#L15-L106)
[^33]: Repo: [player/guided/07_test_the_city_guide_agent.md#L16-L233](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/player/guided/07_test_the_city_guide_agent.md#L16-L233)
[^34]: Repo: [player/guided/08_bring_specialists_into_main_agent.md#L10-L208](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/player/guided/08_bring_specialists_into_main_agent.md#L10-L208)
[^35]: Repo: [player/guided/08_read_the_secret_note.md#L19-L180](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/player/guided/08_read_the_secret_note.md#L19-L180)
[^36]: Repo: [player/guided/08_use_the_note_reader_in_the_game.md#L158-L195](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/player/guided/08_use_the_note_reader_in_the_game.md#L158-L195)
[^37]: Repo: [player/guided/09_lab_recap.md#L7-L58](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/player/guided/09_lab_recap.md#L7-L58)
[^38]: Repo: [src/agents/player/agent.py#L25-L81](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/src/agents/player/agent.py#L25-L81)
[^39]: Repo: [src/agents/player/agent_agent42.py#L13-L45](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/src/agents/player/agent_agent42.py#L13-L45)
[^40]: Repo: [src/agents/player/agent_city_guide.py#L20-L37](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/src/agents/player/agent_city_guide.py#L20-L37)
[^41]: Repo: [src/agents/player/agent_city_guide.py#L65-L97](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/src/agents/player/agent_city_guide.py#L65-L97)
[^42]: Repo: [src/agents/player/agent_note_reader.py#L17-L70](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/src/agents/player/agent_note_reader.py#L17-L70)
[^43]: Repo: [src/agents/player/log.py#L73-L118](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/src/agents/player/log.py#L73-L118)
[^44]: Repo: [src/agents/player/requirements.txt#L1-L6](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/src/agents/player/requirements.txt#L1-L6)
[^46]: Repo: [src/services/game-server/server.py#L73-L155](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/src/services/game-server/server.py#L73-L155)
[^47]: Repo: [src/services/game-server/server.py#L349-L427](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/src/services/game-server/server.py#L349-L427)
[^48]: Repo: [src/services/game-server/server.py#L493-L534](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/src/services/game-server/server.py#L493-L534) and [#L64](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/src/services/game-server/server.py#L64)
[^49]: Repo: [src/services/game-server/server.py#L813-L876](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/src/services/game-server/server.py#L813-L876)
[^50]: Repo: [src/services/game-server/game_schedule.py#L28-L103](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/src/services/game-server/game_schedule.py#L28-L103)
[^51]: Repo: [src/services/game-server/storage.py#L102-L124](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/src/services/game-server/storage.py#L102-L124)
[^52]: Repo: [src/services/game-server/dashboard.py#L421-L444](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/src/services/game-server/dashboard.py#L421-L444)
[^53]: Repo: [src/services/game-server/.env.example#L1-L34](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/src/services/game-server/.env.example#L1-L34)
[^54]: Repo: [src/services/game-server/README.md#L131-L150](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/src/services/game-server/README.md#L131-L150)
[^55]: Repo: [src/services/game-server/README.md#L366-L394](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/src/services/game-server/README.md#L366-L394)
[^56]: Repo: [src/services/game-server/README.md#L530-L553](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/src/services/game-server/README.md#L530-L553)
[^57]: Repo: [src/services/game-server/quests.json#L1-L58](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/src/services/game-server/quests.json#L1-L58)
[^58]: Repo: [src/services/agent42/server.py#L52-L119](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/src/services/agent42/server.py#L52-L119)
[^59]: Repo: [src/services/agent42/server.py#L129-L211](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/src/services/agent42/server.py#L129-L211)
[^60]: Repo: [src/services/agent42/server.py#L213-L345](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/src/services/agent42/server.py#L213-L345)
[^61]: Repo: [src/services/agent42/README.md#L68-L127](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/src/services/agent42/README.md#L68-L127)
[^62]: Repo: [src/services/agent42/README.md#L129-L149](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/src/services/agent42/README.md#L129-L149)
[^63]: Repo: [infra/README.md#L96-L99](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/infra/README.md#L96-L99)
[^64]: Repo: [src/services/agent42/tools.py#L419-L458](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/src/services/agent42/tools.py#L419-L458)
[^65]: Repo: [src/services/game-server/dashboard.py#L69-L89](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/src/services/game-server/dashboard.py#L69-L89)
[^66]: Repo: [docs/deployment-notes.md#L8-L12](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/docs/deployment-notes.md#L8-L12)
[^67]: Repo: [.devcontainer/devcontainer.json#L1-L57](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/.devcontainer/devcontainer.json#L1-L57)
[^68]: Repo: [player/more/a2a.md#L12-L37](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/player/more/a2a.md#L12-L37)
[^69]: Repo: [player/more/foundry-iq.md#L13-L36](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/player/more/foundry-iq.md#L13-L36)
[^70]: Repo: [player/more/middleware.md#L33-L61](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/player/more/middleware.md#L33-L61)
[^71]: Repo: [player/README.md#L94-L97](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/player/README.md#L94-L97)
[^72]: Repo: [player/challenge/02_mission_3_solve_the_quest_with_foundry_iq.md#L21-L28](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/player/challenge/02_mission_3_solve_the_quest_with_foundry_iq.md#L21-L28)
[^74]: Repo: [player/guided/00_step_into_your_workspace.md#L48-L71](https://github.com/microsoft/ignite26-LAB667/blob/56c0a42cabdb53b16c52947ea515cc48ff4dfaf9/player/guided/00_step_into_your_workspace.md#L48-L71)
[^80]: Learn: [Microsoft Agent Framework](https://learn.microsoft.com/agent-framework/overview/)
[^82]: Learn: [Using MCP tools with Agents](https://learn.microsoft.com/agent-framework/agents/tools/local-mcp-tools)
[^83]: Learn: [Agent Middleware](https://learn.microsoft.com/agent-framework/concepts/agents/middleware/)
[^84]: Learn: [Observability](https://learn.microsoft.com/agent-framework/agents/observability)
[^85]: Learn: [Workflow orchestrations](https://learn.microsoft.com/agent-framework/workflows/orchestrations/)
[^86]: Learn: [What is Foundry IQ?](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-foundry-iq) (Get started: free tier and free agentic-retrieval token allocation)
[^87]: Learn: [Query a knowledge base using the retrieve action or MCP endpoint](https://learn.microsoft.com/azure/search/agentic-retrieval-how-to-retrieve)
[^88]: Learn: [Connect to an A2A agent endpoint from Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/agent-to-agent)
[^89]: Learn: [A2A Agent](https://learn.microsoft.com/agent-framework/integrations/by-component/agent-services/a2a)
[^90]: News: [Public Preview: Native A2A passthrough for hosted agents in Foundry Agent Service](https://azure.microsoft.com/updates?id=581313)
[^91]: News: [Build once, reuse across your agent fleet: Tools and Toolboxes in Foundry](https://devblogs.microsoft.com/foundry/build-once-reuse-across-your-agent-fleet-tools-and-toolboxes-in-foundry/)
[^92]: News: [Generally Available: Files knowledge source for Foundry IQ](https://azure.microsoft.com/updates?id=581368)
[^100]: Session: [BRK555](https://ignite.microsoft.com/en-US/sessions/BRK555) at [06:37], "my agent will just start discovering. It will send a request, give me all the tools that you have."
[^101]: Session: [BRK555](https://ignite.microsoft.com/en-US/sessions/BRK555) at [09:59], "A2A give us an open standard to discover these agents and for these agents to communicate to each other."
[^103]: Session: [BRK555](https://ignite.microsoft.com/en-US/sessions/BRK555) at [15:26], "MCP connects an agent to tools and data, while A2A, agent to agent, connects agents to other agents."
[^104]: Session: [BRK555](https://ignite.microsoft.com/en-US/sessions/BRK555) at [15:26], "it exposes an MCP server for us where we can ask our question to and get the answer directly back"
[^105]: Session: [BRK555](https://ignite.microsoft.com/en-US/sessions/BRK555) at [22:12], "you'll have 75 minutes if you've signed up for the lab, Lab 667, to complete this challenge"
[^106]: Session: [BRK555](https://ignite.microsoft.com/en-US/sessions/BRK555) at [20:02], "hosted agents in Foundry solve the problem of having to build and run even your own infrastructure."
[^107]: Session: [BRK555](https://ignite.microsoft.com/en-US/sessions/BRK555) at [21:05], "We can go to traces and see everything that happens in the background for us."
[^108]: Session: [THR859](https://ignite.microsoft.com/en-US/sessions/THR859) at [01:10], "a single collection of tools that all of those tools are behind an MCP endpoint"
[^109]: Session: [THR859](https://ignite.microsoft.com/en-US/sessions/THR859) at [06:55], "we enforce those policy patterns at runtime when you call through the kind of toolbox layer"
[^111]: Session: [THR1804](https://ignite.microsoft.com/en-US/sessions/THR1804) at [03:19], "the harness just repeatedly calls the large language model until it decides that the task is finished."
[^112]: Session: [THR1804](https://ignite.microsoft.com/en-US/sessions/THR1804) at [20:01], "So that also helps the security, giving it only what it really needs."
[^113]: Session: [BRK301](https://ignite.microsoft.com/en-US/sessions/BRK301) at [09:30], "you can define retrieval instructions where you can give a couple of hints to your knowledge base"
[^114]: Session: [BRK301](https://ignite.microsoft.com/en-US/sessions/BRK301) at [04:34], "we can use all four IQs here as MCP servers"
[^115]: Session: [BRK301](https://ignite.microsoft.com/en-US/sessions/BRK301) at [34:59], "we have orchestrated these agents together with AutoGen, Microsoft Agent Framework, or LineGraph"
[^116]: Session: [BRK240](https://ignite.microsoft.com/en-US/sessions/BRK240) at [20:46], "So your agent never has access to credentials."
[^119]: Session: [LAB667](https://ignite.microsoft.com/en-US/sessions/LAB667) (session note metadata: in-person only, 75 minutes, `recorded: false`, no transcript)
