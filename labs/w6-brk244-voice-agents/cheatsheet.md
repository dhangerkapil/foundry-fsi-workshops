---
title: "BRK244 cheatsheet"
sidebar_label: "Cheatsheet"
sidebar_position: 2
---


Full guide: [README](/labs/w6-brk244-voice-agents). Sources: repo `instructions/00_setup.md`, Learn voice-agent quickstart (portal, azd, Python tabs).

## Part 0 (portal, a day early)
- Project in a voice-agent region (East US 2 or Sweden Central).
- Deploy `gpt-realtime-mini` (or `gpt-realtime`); note the **deployment name**.
- Roles: **Cognitive Services OpenAI User** (resource) + **Foundry User** (project).
- Copy the endpoint `https://<name>.openai.azure.com` (not the project endpoint, no `/openai/v1`).

## Parts 1–3: repo notebooks (Windows PowerShell 7)
```powershell
git clone https://github.com/microsoft/ignite26-BRK244.git
cd ignite26-BRK244
git checkout 33172f4f3a840b9406b48596699c9f57750d6528
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m ipykernel install --user --name brk244 --display-name "Python (BRK244)"
python -m unittest discover -s tests -v
az login
python -m notebook
```
`.env` (copied from `.env.example`): `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_DEPLOYMENT_NAME`, `AZURE_OPENAI_API_KEY` left empty.

Device check: `sd.check_input_settings(samplerate=24000, channels=1, dtype="int16")` and the same for output.

| Notebook | Do | Look for |
|---|---|---|
| 01 | speak 5 s: "Explain how a rainbow forms in two short sentences." | `session.updated`, `response.output_audio.delta`, `response.done` |
| 02 | `silence_ms = 500`, then `1000`; interrupt "Stop. Give me a one-sentence summary instead." | `speech_started`, `conversation.item.truncated` |
| 03 | `case_index` 0, 1, 2 | requested vs observed language |

Clear notebook outputs before saving.

## Part 4: portal voice agent
Agents > **Build an agent** > Interaction mode **Voice** > **Create agent and open playground** > Save > **Start session**. Templates: **New agent > With agent template**, filter **Voice** (try *Collections and payment recovery*, *Customer support*; mock tools only).

## Part 5: azd
```powershell
azd extension install azure.ai.agents
azd extension update azure.ai.agents
azd ai agent version
azd ai agent init --help
# only on extension 1.0.0 / 1.1.0:
$env:AZD_ALPHA_ENABLE_AGENTS_VOICE = "true"
azd auth login
mkdir voice-agent-quickstart
cd voice-agent-quickstart
azd ai agent init --kind prompt-voice `
    --agent-name voice-guide-managed `
    --model gpt-realtime `
    --voice en-US-AvaNeural
cd voice-guide-managed
azd provision
azd deploy voice-guide-managed
azd ai agent show voice-guide-managed --output json
azd ai agent endpoint show voice-guide-managed --output json
```
Test in the playground (`azd ai agent invoke` is not a voice client). Expect `endpoints.voice` with `/endpoint/protocols/voice?api-version=v1`.

## Part 6: SDK, store, operate
```powershell
python -m pip install "azure-ai-projects[voice]>=2.11.0"
$env:FOUNDRY_PROJECT_ENDPOINT = "https://<account>.services.ai.azure.com/api/projects/<project>"
$env:FOUNDRY_VOICE_AGENT_NAME = "my-voice-agent"
$env:FOUNDRY_VOICE_AGENT_MODEL = "gpt-realtime"
python create_voice_agent.py
python talk_to_voice_agent.py
python read_conversation.py <conversation-id>
```
Scripts copied from the Learn quickstart. Then portal: **Traces** (Trajectories, User view), **Monitor** (TTFA, STT/LLM/TTS latency, NCPM), trace-based evaluation.

## Key names
`voice-guide-managed` (azd) · `my-voice-agent` (SDK) · `bank-faq-voice` (portal) · Go further: `support-voice-frontdoor`, `support-voice-status`, `ticket-status-agent` in the W1 project (`support-kb`, `ticket-system`).

## Concepts in one line
- **Realtime API**: GA `/openai/v1/realtime?model=<deployment>`, no `api-version`; WebSocket, WebRTC or SIP.
- **Voice Live**: managed STT + model + TTS with noise suppression and end-of-turn detection; Pro/Standard/Lite tiers.
- **Voice agent**: `kind: voice`; every save is an immutable version behind one endpoint.
- **Speech-to-speech vs cascaded**: lowest latency vs widest model/voice choice.
- **managed vs self_deployed**: Foundry-hosted model vs your deployment (PTUs reusable).
- **Turn detection**: `server_vad`, `semantic_vad`, `azure_semantic_vad(_en/_multilingual)`; `silence_duration_ms` default 500.
- **Truncate**: cut the server transcript to what the caller actually heard.
- **Delegate subagent** (GA) vs **inline subagent/handoff** (preview).
- **Telephony**: Teams Phone extensibility + ACS, Twilio; SIP preview; not in network-isolated projects.
- **store**: default false; true keeps transcript, events and audio (60 days managed).
- **TTFA**: time to first audio, the latency callers feel.
- **CCI**: GA 18 Nov 2026; AI layer over D365 Contact Center or existing CCaaS.

## Teardown
```powershell
azd ai agent delete voice-guide-managed
azd down
python clean_up.py <conversation-id>
```
Then delete the realtime deployment (portal), the Go further agents in the W1 project, and any `-preview` template agents. Check Cost Management next day.
