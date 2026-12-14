---
title: "BRK244: Voice agents in Microsoft Foundry: Prototype to production in 45 mins"
sidebar_label: "Guide"
sidebar_position: 1
---

:::info[At a glance]
**Week 6** in the learning path  
**Time:** 4–4.5 h core (plus quota/RBAC wait); +2–3 h for Go further  
**Needs:** Azure subscription with realtime model quota, a Foundry project in a voice-agent region, Windows PC with headset (mic + speakers); no M365 tenant or lab VM  
**Repo:** [microsoft/ignite26-BRK244](https://github.com/microsoft/ignite26-BRK244) at commit `33172f4`

[One-page cheatsheet](./cheatsheet.md)
:::


You build a working voice agent twice in your own subscription: first as a raw client on the GA Azure OpenAI realtime WebSocket API (the repo's three notebooks), then as a managed **voice agent** in Foundry Agent Service from the portal and from `azd`, the path the session actually demos. You finish by tracing, monitoring and evaluating it, and (as a stretch) putting a voice front door on the week 1 support agent.

The session repo is deliberately small: it covers only the realtime WebSocket layer, not templates, telephony or tracing[^2][^4]. Parts 4–6 of this guide fill that gap with the official Microsoft Learn quickstarts and are marked as such.

## At a glance

| | |
|---|---|
| **What you build** | (1) A local Python client that talks to a `gpt-realtime`-family deployment over `wss://…/openai/v1/realtime`, with server VAD, barge-in and truncation[^15][^21]. (2) A managed voice-based prompt agent created in the Foundry portal and again with `azd ai agent init --kind prompt-voice`[^40]. (3) Traces, a monitoring view and a transcript evaluation for it[^46]. |
| **Time** | 4–4.5 hours hands-on. The repo's own estimate for its notebooks is about 33 minutes once access is ready[^4]; the managed agent, `azd` path and operate loop add the rest. Model deployment and role assignment can take time, so do Part 0 a day ahead[^7]. |
| **Difficulty** | Intermediate (L200). Easy code; the hard parts are audio devices, quota and RBAC. |
| **Cost estimate** | No prices here; check the [Foundry pricing](https://azure.microsoft.com/pricing/details/ai-foundry/) and [Azure OpenAI pricing](https://azure.microsoft.com/pricing/details/cognitive-services/openai-service/) pages[^48][^9]. Drivers: audio tokens (roughly 10 tokens per second of caller audio and 20 per second of agent audio for Azure OpenAI models[^54]), connected session time, the model's Voice Live tier (Pro, Standard or Lite)[^54], tool calls, `store` and avatars[^48], plus Application Insights ingestion[^41]. The repo itself provisions nothing; `azd provision` in Part 5 creates a new project[^40]. |
| **Needs** | Azure subscription, permission to deploy a realtime model and assign roles, a Foundry project in a region that supports voice-based agents (for example East US 2 or Sweden Central)[^44], Python 3.11+ (you have 3.12)[^5], `azd` 1.37.0+ with `azure.ai.agents`[^43], a headset. |
| **Can run self-paced?** | **Yes.** Everything runs on your PC plus your subscription. The repo's audio must run on a local kernel: hosted notebooks, remote kernels and Codespaces are not supported audio paths[^5]. Telephony (Go further 6) needs a Teams Phone number or Twilio account and is a reading exercise here. |

## Why this matters

Banks and insurers still take a large share of service traffic on the phone, and voice is where AI has been hardest to get right: callers interrupt, pause, switch languages and call from noisy places[^1][^82]. The session's own production stories are contact-center stories, including a regional bank where an AI agent now handles 30% of calls end to end[^91]. For a regulated customer the questions are less "can it talk" and more:

- **Data residency.** Voice Live offers `-datazone` and `-regional` variants of the realtime models, which keep prompts and responses inside the data zone or region of the resource[^54]. Agent Service endpoints are regional and store data in the endpoint's region; standard setup puts conversation state in the customer's own Cosmos DB[^44].
- **Auditability.** A voice session produces one trace with spans per turn for VAD, speech recognition, the model, tools and synthesis[^46]. Conversation storage (`store`) is a separate, explicit switch that keeps the transcript, event timeline and raw audio, with a merged stereo recording available afterwards[^46][^42].
- **Human approval and handoff.** Telephony bindings support named transfer targets so an application can route a live call to a person[^45], and the best-practice guidance says to design which intents always need a human and never to claim a transfer succeeded until it is confirmed[^47].
- **Model risk.** Every save is an immutable agent version you can test, evaluate and roll back[^42][^47]. Transcript evaluators cover intent resolution, task adherence, tool-call accuracy and safety, but not pronunciation, prosody or interruption timing, so human review stays in the loop[^46].
- **Cost control.** Audio tokens dominate; shorter instructions, capped output, static interim responses and deliberate call endings are the main levers[^48].

## Concepts you need

**Realtime API (GA, `/openai/v1`).** Azure OpenAI's speech-in, speech-out API for `gpt-realtime` models, reached at `/openai/v1/realtime?model=<deployment>` with no `api-version`. Transports are WebSocket (server-to-server), WebRTC (browser and mobile) and SIP (telephony); it isn't meant to connect directly to end-user devices, so something must terminate the audio[^52][^53]. A session holds one conversation: the client sends `session.update`, appends audio, and either commits and requests a response itself or lets server-side voice activity detection (VAD) do it. Interruption cancels the response and sends `conversation.item.truncate` so the server's transcript matches what the caller heard. Sessions last at most 60 minutes[^52][^53]. The repo is a WebSocket client of exactly this API[^22].

**Voice Live.** The managed speech-to-speech service behind Foundry voice agents: speech recognition, the generative model and text to speech in one low-latency interface, with noise suppression, echo cancellation and end-of-turn detection. Its events mostly match the Realtime API; models are fully managed and billed in Pro, Standard or Lite tiers by model[^54].

**Voice agent (voice-based prompt agent).** An agent whose `kind` is `voice`. Its definition holds the model, instructions, greeting, input audio (turn detection, noise reduction, transcription), voice, tools, interim responses and `store`. Each create or update is a new immutable version behind the same endpoint[^42]. Foundry runs the voice orchestration and you connect over a realtime WebSocket[^41]. Voice agents became GA at Ignite[^74][^64].

**Native speech-to-speech vs cascaded.** A realtime model handles audio in and out directly (lowest latency). A cascaded agent chains speech recognition, a text model and speech synthesis for wider model and voice choice at the cost of more latency[^41]. The service derives the architecture from the model you pick[^42].

**Managed vs self-deployed model.** `managed` means Foundry hosts the model and bills it with the voice agent; `self_deployed` reuses your own deployment (including PTUs) and bills there, while speech charges still apply. `azure-realtime` and `microsoft-realtime-flash-1` (preview) are managed only[^42][^48]. GPT-Live-1, the full-duplex model the session called its flagship[^76], runs as a separate `live` sub-protocol that is still preview[^42][^41]. Microsoft AI also announced seven new models, including voice, on 18 Nov[^62].

**Turn detection, noise and interim responses.** Turn detection types are `server_vad` (silence based), `semantic_vad`, and Azure semantic types (`azure_semantic_vad`, `_en`, `_multilingual`), tuned with `threshold`, `silence_duration_ms` (default 500 ms) and `interrupt_response`. Noise reduction has general, headset/telephony and single-speaker modes; echo cancellation is separate. `interim_response` fills silence during slow turns or tools, either from fixed phrases or generated[^42]. The repo uses `server_vad` only[^23].

**Subagents and handoff.** *Delegate* subagents (GA) are separate prompt or hosted agents in the same project: the voice agent forwards a bounded task, keeps talking, and speaks the result. *Inline* subagents (preview) are stages inside one voice agent joined by handoffs, each with its own instructions and tools[^49]. These are the session's "frontline" and "one session" handoff patterns[^79]. A hosted agent can also be the conversation engine behind a voice wrapper[^51][^80].

**Telephony channels.** Teams Phone extensibility (the number stays in Teams; Azure Communication Services and Event Grid carry the call) and Twilio are supported; direct SIP is preview. None of them work in network-isolated projects today[^45][^41].

**Voice observability.** The same Application Insights and OpenTelemetry stack as other agents, plus voice metrics such as time to first audio (TTFA), STT/TTS latency and new connections per minute against a shared quota. Evaluation is GA; voice monitoring is preview; transcripts and audio aren't captured in traces by default[^46].

**Azure Speech pillars.** Speech to text (real-time, fast/LLM and batch, with two-channel real-time transcription)[^55], text to speech (standard, HD and custom voices)[^56], and speech translation, including Live Interpreter, which detects the spoken language and translates speech to speech in the speaker's style[^57]. At Ignite: real-time transcription GA with native multilingual support[^71], HD v3 voices for customer service[^72] (style and instruction control in preview[^63]), and an LLM-based Live Interpreter at about three seconds of latency[^73].

**Foundry IQ.** Azure AI Search's agent-facing knowledge layer under its new name: a knowledge base over knowledge sources, queried with agentic retrieval that plans subqueries, enforces permissions and returns citations[^60]. Voice agents use it through a toolbox or the portal's **Knowledge bases** setting[^42][^40].

## Architecture

```mermaid
flowchart LR
  subgraph PC["Your Windows 11 PC"]
    HS["Headset mic + speakers"] <--> SD["sounddevice<br/>24 kHz mono PCM16"]
    SD <--> NB["Notebooks 01-03<br/>kernel: Python (BRK244)"]
    NB --> RT["src/shared/realtime.py<br/>Settings, connect, exchange, converse"]
    ENV[".env<br/>AZURE_OPENAI_ENDPOINT<br/>AZURE_OPENAI_DEPLOYMENT_NAME"] --> RT
    CRED["az login<br/>DefaultAzureCredential"] --> RT
    AZD["azd ai agent init / provision / deploy"]
    BR["Browser: Foundry playground"]
  end
  subgraph SUB["Your sandbox subscription"]
    subgraph RES["Foundry resource (Azure OpenAI endpoint)"]
      DEP["Realtime deployment<br/>gpt-realtime or gpt-realtime-mini"]
      subgraph PRJ["Foundry project"]
        VA["Voice agent, kind: voice<br/>managed Voice Live model"]
        KB["Optional: Foundry IQ knowledge base<br/>or toolbox"]
        SUBA["Optional: delegate subagent<br/>prompt or hosted agent"]
      end
    end
    AI["Application Insights<br/>traces, monitor, evals"]
  end
  TEL["Phone channel: Teams Phone ext + ACS,<br/>Twilio, or SIP (preview)"]
  RT -- "wss /openai/v1/realtime?model=deployment<br/>Bearer token or api-key" --> DEP
  BR -- "live voice session" --> VA
  AZD -- "creates project + agent version" --> PRJ
  VA --> KB
  VA --> SUBA
  VA -- "voice traces" --> AI
  TEL -. not built in this lab .-> VA
```

**Left half (Parts 1–3, the repo).** The notebook kernel is the client. `Settings.from_env()` reads the endpoint and deployment from `.env`, refuses anything that isn't a bare `https://<name>.openai.azure.com` root, and builds `wss://<host>/openai/v1/realtime?model=<deployment>`[^15]. `connect()` authenticates with the API key if one is set, otherwise with a Microsoft Entra token from `DefaultAzureCredential`, opens the socket and waits for `session.created` before sending `session.update` and waiting for `session.updated`[^18][^17]. `session_config()` sends the GA nested schema: audio output only, 512 max output tokens, PCM 24 kHz in and out, voice `alloy`, and either no turn detection (notebooks 01 and 03) or `server_vad` with `interrupt_response` on (notebook 02)[^16]. Nothing else is deployed: no Speech resource, search index, web app or agent[^6].

```mermaid
sequenceDiagram
  participant K as Notebook kernel
  participant S as Realtime deployment
  K->>S: WebSocket connect (Bearer token)
  S-->>K: session.created
  K->>S: session.update (instructions, PCM 24 kHz, VAD or none)
  S-->>K: session.updated
  K->>S: input_audio_buffer.append x N (base64 PCM)
  K->>S: input_audio_buffer.commit + response.create
  S-->>K: response.output_audio.delta (many)
  S-->>K: response.done (completed)
  Note over K,S: Notebook 02: server VAD sends speech_started,<br/>client clears playback and sends conversation.item.truncate
```

**Right half (Parts 4–6, Learn).** A voice agent lives in a Foundry project. With a managed model you don't deploy an audio model at all; the agent's definition carries the model, voice, VAD and tools, and Foundry runs the speech pipeline through Voice Live[^41][^42]. Traces go to the Application Insights resource connected to the project[^46]. Phone numbers attach later as telephony bindings[^45].

### Where this sits in a contact center

The repo stops at one realtime session. A production contact center wraps it in five concerns; use this frame with a bank:

1. **Platform.** Microsoft **Contact Center Intelligence (CCI)** went GA on 18 Nov 2026[^61][^100]. It adds self-service agents, biometric authentication and quality management to Dynamics 365 Contact Center *or* an existing non-Microsoft CCaaS, so the customer modernizes without replacing the platform[^59][^95]. It reuses Copilot Studio agents and extends them with Foundry[^59]; BRK379 adds a Foundry agent to a CCI agent team[^103][^106]. It plugs into existing platforms through a universal connector[^99], down to pasting a voice endpoint into Avaya[^101].
2. **Telephony.** **Teams Phone extensibility**: the number stays in Teams, a resource account routes the call to Azure Communication Services, Event Grid delivers `IncomingCall`, and Foundry answers and streams audio to the agent[^45]. Landis uses exactly this path[^83]. **Twilio**: a project connection; the binding replaces the number's inbound voice routing[^45]. **Direct SIP**: preview, behind the `Foundry-Features: VoiceAgents=V1Preview` opt-in[^41][^45]. **Third-party CCaaS** such as Genesys, directly or via CCI[^64][^59]. For architecture reviews: after the ACS telephony retirement, ACS Call Automation, Call Recording and Audio Streaming support only Teams interop scenarios (meeting interop, click-to-call, Teams Phone extensibility)[^58].
3. **Human handoff.** On a phone binding, configure named transfer targets and call the transfer API on a live call, or give the agent the `transfer` system tool[^45]. Landis keeps the call in Teams so escalation goes to an expert "with context on the same call"[^84]; BRK379 escalates through a Teams queue when there is no contact center[^105]. Decide which intents always go to a person, what context passes, and what happens when nobody is free[^47].
4. **Recording and consent.** `store` defaults to false; when true it keeps transcript, event timeline and raw audio (no separate audio switch); stored conversations and Microsoft-managed audio are kept 60 days[^42][^44]. Trace content capture is a separate privacy decision, off by default[^46]. Give AI, recording and monitoring notices and get consent where required[^47]. CCI's voice biometrics leave consent, thresholds and fallback to the organization[^59], detect playback and synthetic speech[^107], and flag voice-print mismatches[^102].
5. **Latency.** Callers feel time to first audio, not total response time[^47]. Levers: speech-to-speech over cascaded, semantic turn detection, short prompts, few tools, static interim responses, and nearby or data-zone deployments for self-deployed models, measured rather than assumed[^47][^42]. The session claims under 0.7 s end to end for Azure Real-time[^75]; ASUS relies on built-in TTFA, ASR and TTS tracing[^117]. In browsers, Learn recommends WebRTC over WebSocket[^53][^23].

Downstream, transcripts become an analytics asset: AT&T ingests call and chat transcripts and grounds questions over them with Foundry IQ (THR870)[^111][^112].

## Before you start

**Tools (exact versions from the sources):**

| Tool | Requirement | Source |
|---|---|---|
| Python | 3.11+ for the repo (it uses `asyncio.timeout` and `TaskGroup`); 3.10+ for the Foundry SDK path | [^5][^19][^21][^40] |
| Repo packages | `websockets>=15,<16`, `azure-identity>=1.25,<2`, `python-dotenv`, `sounddevice>=0.5,<0.6`, `ipykernel`, `notebook>=7.4,<8` | [^14] |
| Azure CLI | for `az login` (Entra auth for both the repo and the SDK path) | [^10][^40] |
| Azure Developer CLI | 1.37.0 or later, `azure.ai.agents` extension 1.0.0+ (1.2.0+ enables voice commands by default) | [^43] |
| Audio | headset; 24 kHz mono 16-bit input and output on the default device; no resampling fallback | [^11] |

**Windows notes.** The repo runs natively on Windows; no WSL or dev container is needed, and Codespaces cannot reach your microphone[^5]. The repo shows `python3 -m venv .venv`; on Windows, Learn's realtime quickstart uses `py -3 -m venv .venv`, and you activate with `.venv\Scripts\Activate.ps1`[^10][^53]. The microphone belongs to the machine running the kernel, so run Jupyter locally, not in a remote kernel[^5].

**Azure resources, models and quota.**

- One Foundry resource with an Azure OpenAI endpoint and one conversation-capable realtime deployment (`gpt-realtime` or `gpt-realtime-mini`), shared by all three notebooks. Do not pick a transcription-only or translation-only model (`gpt-realtime-whisper`, `gpt-live-transcribe`, `gpt-realtime-translate`)[^6][^52].
- Realtime models are offered as Global deployments; check quota for the model and deployment type before you deploy[^52][^7].
- A Foundry project in a region marked "Yes" for voice-based agents. East US 2 and Sweden Central both are; Poland Central and Spain Central are not[^44]. Pick East US 2 for a US FSI-flavoured sandbox and keep the realtime deployment in the same resource.
- Managed voice agents need no separate model deployment[^41].

**RBAC.**

| Path | Role | Scope | Source |
|---|---|---|---|
| Repo notebooks (keyless) | Cognitive Services OpenAI User | Foundry/Azure OpenAI resource | [^6][^53] |
| Voice agents (portal, SDK) | Foundry User (formerly Azure AI User) | Project | [^40] |
| `azd provision` creating resources and role assignments | e.g. Contributor + Role Based Access Control Administrator | Target scope | [^43] |
| Viewing traces | Log Analytics Reader (+ Privileged Monitoring Data Reader for protected tables) | App Insights / workspace | [^46] |

If keyless auth fails, Learn's troubleshooting says make sure `AZURE_OPENAI_API_KEY` isn't set in your environment and that the role is assigned[^52]. The repo uses the key whenever it is non-empty, so leave it blank in `.env`[^10][^13].

**Keep cost down.** Use `gpt-realtime-mini` for the notebooks (it is in the repo's list)[^6]. The notebooks bound each run (5-second recordings, a 25-second duplex window), but that does not cap subscription spend; set a budget alert, knowing alerts are not a hard cap[^9]. Leave `store` off except in Part 6, cap `max_output_tokens`, and attach `end_conversation`[^48]. Run Part 5's `azd down` the same day.

:::warning[Privacy in your own lab]
Use neutral synthetic speech only. Notebook audio widgets embed audio in the `.ipynb` if you save outputs, so clear outputs before saving or sharing[^12][^4].
:::

## Lab steps

The repo's self-paced path is: setup, then notebooks 01, 02, 03 in order[^2][^4]. Parts 0–3 follow it exactly. Parts 4–6 are **beyond the repo** and follow the official Learn quickstarts for the GA voice-agent path the session demos[^3][^74].

### Part 0: Prepare the sandbox (45–60 min, do it a day early)

1. **Choose a region and project.** In the [Foundry portal](https://ai.azure.com/), open or create a project in East US 2 (or another region marked "Yes" for voice-based agents)[^44]. If you need a new resource, follow the official resource setup guidance the repo links to[^7].
2. **Deploy a realtime model.** Open **Models + endpoints** (or **Deployments**), choose **Deploy model**, select `gpt-realtime-mini` (or `gpt-realtime`), review version, deployment type, region, quota and pricing, and confirm. Write down the **deployment name**; it can differ from the model name[^7]. Learn's equivalent route is **Build > Catalog > Model Catalog > Deploy**[^52].
3. **Assign roles to yourself.** Cognitive Services OpenAI User on the resource (notebooks) and Foundry User on the project (voice agents)[^7][^40].
4. **Copy the endpoint.** From **Keys and Endpoint**, copy the Azure OpenAI endpoint ending in `.openai.azure.com`. Not the project endpoint, no `/openai/v1`, no API version[^7].
5. **Check networking.** The kernel must reach the resource over TLS WebSocket on port 443; if the resource is behind a private network, use your approved route rather than opening it up[^7][^6].
6. **Make a working copy of the repo.** Your reference clone under the reference clone is read-only; clone a fresh copy somewhere else and pin the commit this guide was written against:

   ```powershell
   git clone https://github.com/microsoft/ignite26-BRK244.git
   cd ignite26-BRK244
   git checkout 33172f4f3a840b9406b48596699c9f57750d6528
   ```

**Checkpoint:** the deployment shows *Succeeded*, you hold both roles, and you have the endpoint and deployment name written down.

### Part 1: Local realtime client, notebook 01 (30–40 min)

1. **Create and activate a virtual environment** from the repo root. The repo's command is `python3 -m venv .venv`; on Windows use Learn's form[^10][^53]:

   ```powershell
   py -3 -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

2. **Install dependencies and register the kernel**, exactly as the repo says[^10]:

   ```powershell
   python -m pip install -r requirements.txt
   python -m ipykernel install --user --name brk244 --display-name "Python (BRK244)"
   ```

3. **Run the offline tests** (no Azure, no microphone)[^25]:

   ```powershell
   python -m unittest discover -s tests -v
   ```

   *What you should see:* all tests pass, including checks that the endpoint validator rejects `http://`, foreign hosts and `/openai/v1` paths, that interruption truncates at *played* audio, and that VAD settings use the GA schema[^32].

   > [!note] Under the hood
   > The tests drive `Session` and `Playback` with fake sockets and never authenticate. They prove the protocol ordering and buffer logic, not that your deployment or headset works[^25][^24].

4. **Configure `.env`.** Copy `.env.example` to `.env` at the repo root and set `AZURE_OPENAI_ENDPOINT` and `AZURE_OPENAI_DEPLOYMENT_NAME`. Leave `AZURE_OPENAI_API_KEY` empty for Entra ID[^8][^13]. Then sign in for `DefaultAzureCredential`[^10]:

   ```powershell
   az login
   ```

5. **Check the audio devices** in a Python cell or REPL inside the venv[^11]:

   ```python
   import sounddevice as sd
   print(sd.query_devices())
   sd.check_input_settings(samplerate=24000, channels=1, dtype="int16")
   sd.check_output_settings(samplerate=24000, channels=1, dtype="int16")
   ```

   *What you should see:* your devices listed and no exception. If 24 kHz mono fails, change the Windows default device; there is no resampling fallback[^11].

6. **Start Jupyter and run notebook 01**[^10][^26]:

   ```powershell
   python -m notebook
   ```

   Open `src/notebooks/01_quickstart_voice_session.ipynb`, select **Python (BRK244)**, run the setup cell (it validates config locally and prints that no connection was attempted), then the voice cell. When it says "Speak now", say *"Explain how a rainbow forms in two short sentences."* Press Play on the audio widget[^29][^26].

   *What you should see:* a spoken two-sentence answer and an event list containing `session.created`, `session.updated`, many `response.output_audio.delta` and `response.done`, each with an `elapsed_s` offset[^29]. Those offsets are client arrival times, not a latency benchmark[^22].

   > [!note] Under the hood
   > - `Settings.url` builds `wss://<host>/openai/v1/realtime?model=<deployment>` and raises `ValueError` for anything but a bare `.openai.azure.com` HTTPS root, including the placeholder values[^15]. That matches Learn's GA URI rule: `/openai/v1/realtime` with `model=` and no `api-version`[^53].
   > - `connect()` sends an `api-key` header if a key is set, otherwise gets an Entra token for `https://ai.azure.com/.default` and sends it as a Bearer header, with 20-second open timeout[^18]. Learn recommends Entra with a Bearer token[^53].
   > - `record()` captures 5 seconds of 16-bit PCM at 24 kHz from the kernel machine's default mic[^19]. `exchange()` base64-encodes 4,800-byte chunks (100 ms each) into `input_audio_buffer.append`, then sends `input_audio_buffer.commit` and `response.create`, and collects `response.output_audio.delta` until `response.done`[^19]. Learn recommends about 100 ms chunks[^52].
   > - Errors are deliberately terse: `receive()` raises on an `error` event with only the error type, so service payloads (which can echo input) never land in notebook output. A response that ends neither `completed` nor `cancelled` also raises[^17].

7. **Clean up the notebook:** clear all outputs before saving; restart the kernel to drop audio from memory[^29][^12].

**Checkpoint:** you heard a reply and can point to `session.updated` and `response.done` in the event list. A connection alone does not count as success[^26].

### Part 2: Turn-taking and barge-in, notebook 02 (20 min)

1. Open `02_turn_taking_and_barge_in.ipynb` and run setup, then the conversation cell with `silence_ms = 500`. It streams mic and speaker both ways for 25 seconds[^30][^27].
2. Ask *"Explain the water cycle in detail."* While it answers, say *"Stop. Give me a one-sentence summary instead."*[^27]
3. Re-run with `silence_ms = 1000` in a fresh session and pause mid-sentence on purpose[^27].

*What you should see:* `input_audio_buffer.speech_started` and `speech_stopped`, `response.done`, and `conversation.item.truncated`; audibly, the old answer stops (perhaps with a short tail) and the summary follows. With 1000 ms the agent tolerates your pause better but answers later[^30][^27]. The cell raises if no response audio arrived[^30].

:::note[Under the hood]
- With `silence_ms` set, `session_config()` adds `server_vad` with threshold 0.5, 300 ms prefix padding, your silence window (200–2000 ms allowed), `create_response` and `interrupt_response` true[^16]. Those are the same knobs Learn documents for voice agents[^42].
- `converse()` runs three tasks in a `TaskGroup`: mic chunks of 480 frames up, a speaker loop pulling from `Playback`, and an event loop[^21]. On `input_audio_buffer.speech_started` it calls `Playback.interrupt()`, which drops queued audio and returns `audio_end_ms` computed from bytes *already submitted to the device*, then sends `conversation.item.truncate`[^20][^21].
- Why truncate: the server can generate audio faster than real time, so without truncation its transcript would contain words the caller never heard. Learn describes the same mechanism and the server's `conversation.item.truncated` reply[^52]. Device buffers make the boundary approximate[^22].
- The repo does not do semantic VAD, echo cancellation or noise suppression; a speaker instead of a headset can make the agent interrupt itself[^23][^30].
:::

**Checkpoint:** you can explain why `audio_end_ms` comes from played bytes rather than received bytes, and what changed between 500 and 1000 ms.

### Part 3: Multilingual and code-switching, notebook 03 (15 min)

1. Open `03_multilingual_code_switching.ipynb`, run setup (it loads three synthetic prompts), then run the last cell three times with `case_index` 0, 1 and 2, reading the displayed utterance aloud[^31][^28].
2. For each case, note requested vs observed language, intelligibility and any missed switch[^28].

*What you should see:* an English answer, a Spanish answer, and (case 2) an answer that ends in Spanish if the model follows the code-switch. No automatic scoring exists; judge by listening[^28][^31].

:::note[Under the hood]
The instructions ask the model to follow the speaker's language; no input transcription is configured, so there is no language identification step at all[^31][^23]. Production agents add explicit language lists or the multilingual Azure semantic VAD and phrase lists[^42][^47], and ASUS fine-tunes recognition per country[^86].
:::

**Checkpoint:** you have three rows of observations. That completes the repo's path.

### Part 4: A managed voice agent in the Foundry portal (40 min, beyond the repo)

Source: Learn quickstart, portal and template tabs[^40]. This is the "build" step of the session's build, deploy, operate loop[^78].

1. In the Foundry portal open your project, go to **Agents**, select **Build an agent**, enter a name (for example `bank-faq-voice`), and under **Interaction mode** choose **Voice**. You cannot switch a text agent to voice later. Pick a use case, then **Create agent and open playground**[^40].
2. Review the build page: **Instructions**, **AI model**, **Voice**, **Tools**, **Knowledge bases**, **Advanced settings** (input audio, transcription, turn detection)[^40]. Treat the defaults the portal shows as authoritative; they can include a managed realtime model, 24 kHz PCM, automatic turn detection and an Azure standard voice[^40].
3. Replace the instructions with a short, testable version. Use Learn's checklist: who it is, what it can do, speaking style, what it must confirm, what it must never say or do, when it hands to a person, and what it says when a tool fails[^40]. Write for the ear: one or two sentences per turn, one question at a time, no markdown[^47].
4. **Save**, **Start session**, allow the microphone, and run the same tests as Parts 2–3: interrupt mid-answer, pause mid-sentence, switch to Spanish. **End** the session before changing settings (controls are locked during a session)[^40].
5. Try a template. In **Build > Agents** choose **New agent > With agent template** and filter by the **Voice** tag. For a bank lens open **Collections and payment recovery** (verifies the account holder before discussing a balance) or **Customer support**, and talk to the **Template preview**, which uses shared mock tools with sample data[^40]. Use fictional data only with mock tools[^40].

*What you should see:* a transcript of your words, audible replies, interruption that stops the agent, and a template that splits the call into stages and reads details back before any tool "submits"[^40].

:::note[Under the hood]
You never deployed an audio model: with a managed Voice Live model the agent definition is the deployment, and Foundry runs recognition, turn-taking, model and synthesis for you[^41]. Each **Save** creates a new immutable version behind a stable endpoint[^42]. Most templates are built from inline subagents, which are in preview[^40][^49]. Learn's template table lists 32 voice templates; the session and repo say "40+"[^3][^90], so treat the portal's **Agent templates** page as the current list[^40].
:::

**Checkpoint:** you can say, in one sentence each, what the managed agent gave you that the notebooks did not (turn detection choices, noise suppression, transcription, tools, knowledge, versions).

### Part 5: The same agent as code with azd (45 min, beyond the repo)

Source: Learn quickstart, `azd` tab, and the extension install page[^40][^43]. This creates a **new** Foundry project in a new resource group.

1. Install or update the agent extension and confirm voice support[^43]:

   ```powershell
   azd extension install azure.ai.agents
   azd extension update azure.ai.agents
   azd ai agent version
   azd ai agent init --help
   ```

   *What you should see:* version 1.0.0 or later, and `prompt-voice` listed under `--kind` with a `--voice` option. Only if the version is 1.0.0 or 1.1.0, set the feature switch in this shell first[^43]:

   ```powershell
   $env:AZD_ALPHA_ENABLE_AGENTS_VOICE = "true"
   ```

2. Sign in for azd[^43]:

   ```powershell
   azd auth login
   ```

3. Initialize a prompt-based voice agent in an empty folder, non-interactively[^40]:

   ```powershell
   mkdir voice-agent-quickstart
   cd voice-agent-quickstart
   azd ai agent init --kind prompt-voice `
       --agent-name voice-guide-managed `
       --model gpt-realtime `
       --voice en-US-AvaNeural
   ```

   Choose **Create a new Foundry project**, your subscription, and a region where prompt-based voice agents are available[^40]. Then `cd voice-guide-managed` and open `azure.yaml`: it should contain `kind: prompt-voice`, `model: id: gpt-realtime`, `modelType: managed` and `name: voice-guide-managed`[^40].

4. Provision and deploy[^40]:

   ```powershell
   azd provision
   azd deploy voice-guide-managed
   ```

5. Read it back[^40]:

   ```powershell
   azd ai agent show voice-guide-managed --output json
   azd ai agent endpoint show voice-guide-managed --output json
   ```

   *What you should see:* the agent name and version, and an `endpoints.voice` value containing `/endpoint/protocols/voice?api-version=v1`[^40].

6. Test in the playground: **Build > Agents > voice-guide-managed > Open in playground**, start a session, say *"Hello. Please reply with one short sentence."* `azd ai agent invoke` is not a voice client and returns guidance to use the portal instead[^40].

:::note[Under the hood]
`modelType: managed` tells Foundry to supply the realtime model, so there is no separate deployment in `azure.yaml`. The CLI writes `kind: prompt-voice` for compatibility; `kind: voice` is also accepted[^40]. This is the "AZD CLI" route the session announced alongside GitHub Copilot support[^90][^64].
:::

**Checkpoint:** `azd ai agent endpoint show` returns a voice endpoint and the playground session completes a turn.

### Part 6: Operate it: store, trace, monitor, evaluate (45 min, beyond the repo)

This is the session's "operate" loop: dashboard to spot problems, traces for root cause, evaluations to measure the fix[^78].

1. **Create a version with `store` on, from code.** In a new venv (Python 3.10+), follow the Learn Python tab[^40]:

   ```powershell
   python -m pip install "azure-ai-projects[voice]>=2.11.0"
   $env:FOUNDRY_PROJECT_ENDPOINT = "https://<account>.services.ai.azure.com/api/projects/<project>"
   $env:FOUNDRY_VOICE_AGENT_NAME = "my-voice-agent"
   $env:FOUNDRY_VOICE_AGENT_MODEL = "gpt-realtime"
   ```

   Copy the **Create from an explicit definition** script from the quickstart into `create_voice_agent.py` (it sets `store=True` and an Azure standard voice), and the **Talk to the agent** script into `talk_to_voice_agent.py`, then run[^40]:

   ```powershell
   python create_voice_agent.py
   python talk_to_voice_agent.py
   ```

   *What you should see:* the agent's transcript printed, `reply.wav` saved, and a conversation ID[^40].

2. **Read the stored conversation back** with the quickstart's `read_conversation.py`[^40]:

   ```powershell
   python read_conversation.py <conversation-id>
   ```

   > [!note] Under the hood
   > The talk script never sends `session.update`: the agent owns model, instructions, voice, turn detection and noise suppression server-side, which is the opposite of the repo's client-configured session[^40][^16]. The conversation ID arrives on `session.created`[^40]. With `store` true, the service keeps transcript, event timeline and raw audio, and you can download a merged stereo recording, caller left and agent right[^42][^46].

3. **Trace.** In the portal open the agent's **Traces** tab. Each trace is one conversation; **Trajectories** shows VAD, speech-to-text, model and text-to-speech spans per turn, and **User view** pairs transcripts with audio when captured[^46]. If no traces appear, connect Application Insights to the project (Learn links "Set up tracing for agents" from the observability page) and wait several minutes for ingestion[^46].
4. **Monitor.** Open the agent's **Monitor** tab (preview) and find average time to first audio, session counts, LLM/STT/TTS latency charts and new connections per minute against the shared resource quota[^46].
5. **Evaluate.** Run a full-conversation evaluation from traces (trace-based) and add a rubric such as "asked one question at a time" and "confirmed details before acting". Single-turn evaluation isn't supported for voice agents[^46][^41].

**Checkpoint:** you can find one turn's TTFA and say which stage (STT, model, TTS) dominated it.

## Go further

Exercises 1, 3, 5 and 6 go **beyond what the repo supports**; the repo explicitly lists tools, routing, escalation, semantic VAD and evaluation as not implemented[^23][^4].

**1. Put a voice front door on your week 1 support agent (beyond the repo).** In week 1 you deployed the LTG1185 support team: a hosted `case-manager` workflow that always stops at an approval gate, five specialist prompt agents, a `ticket-system` MCP connection, the `support-kb` Foundry IQ knowledge base and `support-toolbox`[^33][^34][^35][^36] (see [the week 1 lab](/labs/w1-ltg1185-support-agent)). Goal: callers ask how-to questions and check a ticket by voice, and the voice agent can never send anything to a customer.

- *Check first:* the W1 project's region must support voice-based agents[^44], and delegates must be in the same project as the voice agent[^50].
- *Knowledge (portal):* in the W1 project create a voice agent `support-voice-frontdoor` (Part 4) and attach `support-kb` under **Knowledge bases**[^40]. Ask *"How do I collect OrderSync diagnostic logs?"* and *"What does an HTTP 429 mean?"*; answers should come from KB-109 and KB-105[^36]. Don't attach `support-toolbox`: it bundles the whole ticket-system MCP server, more than a caller-facing agent needs[^35].
- *Least-privilege status agent:* create a prompt agent `ticket-status-agent` whose `ticket-system` MCP tool allows only `get_ticket`, copying the `allowed_tools` and `project_connection_id` pattern from the W1 triage agent[^37][^34] (portal labels for this were not verified).
- *Delegate:* install Learn's packages, then run its delegate-subagent sample with your names (`agent_name="ticket-status-agent"`, capabilities "looks up a support ticket by ID and summarizes its status in one sentence", voice agent `support-voice-status`)[^50]:

  ```powershell
  python -m pip install "azure-ai-projects[voice]>=2.11.0" azure-identity pyaudio
  ```

  Say *"What's the status of ticket TCK-1042?"*: you should hear an acknowledgment, then the delegated answer[^50].
- *Stretch (unverified compatibility):* delegate "please open a case" to the hosted `case-manager`. Delegates can be hosted agents[^49], and the Case Manager always stops at `ApprovalGate`, so an engineer still approves anything customer-facing[^33]. The documented way to voice-enable a hosted agent itself is Learn's Voice Live Bridge walkthrough[^51][^80].
- *Handoff:* in the browser there's no one to transfer to, so have the agent offer a human callback and never claim a transfer[^47]; on a phone binding you'd add a transfer target[^45].

**2. Change the model and measure.** In the repo, deploy both `gpt-realtime-mini` and `gpt-realtime`, switch `AZURE_OPENAI_DEPLOYMENT_NAME`, and compare answers by ear (the event offsets are not a benchmark)[^6][^22]. In the voice agent, try `azure-realtime` and `microsoft-realtime-flash-1` (preview, needs an Azure voice type) and compare average TTFA on the Monitor tab[^42][^46]. Note the Voice Live tier each one bills at[^54].

**3. Tune turn-taking the production way (beyond the repo).** In the voice agent's advanced settings switch from `server_vad` to `azure_semantic_vad_multilingual`, then add `azure_deep_noise_suppression_headset`, one change at a time, and rerun the Part 2 interruption and Part 3 code-switch tests against it[^42][^47]. Compare with the session's claim that semantic VAD "waits when you pause to think"[^89].

**4. Break it on purpose (repo).**

| Change | Expected result | Why |
|---|---|---|
| Put the *project* endpoint in `AZURE_OPENAI_ENDPOINT` | `ValueError` before any connection | `Settings.url` accepts only a bare `.openai.azure.com` root[^15] |
| `silence_ms = 2500` in notebook 02 | `ValueError` | allowed range is 200–2000 ms[^16] |
| Misspell the deployment name | the connection is rejected or you get a terse "Realtime service error (…)"; either way no payload detail | the helper withholds service payloads; check name, model and region[^17][^12] |
| Use laptop speakers, no headset | the agent interrupts itself | no echo cancellation in the repo[^23][^30] |

**5. Evaluate like production (beyond the repo).** Run a simulation-based voice evaluation: configure a simulated caller voice, background audio effects and interruption behavior, then score transcripts with a custom rubric ("asked one question at a time", "never fabricated a ticket status")[^46]. ESA runs rubric evaluations continuously on its HERA voice agent[^110].

**6. Design the phone path on paper (reading only, beyond the repo).** Write down what Teams Phone extensibility needs: a Teams Phone service number on a resource account, an ACS resource associated with it, an Event Grid subscription for `IncomingCall`, the project and ACS in the same Entra tenant, and admin help for secure webhooks[^45]. Note the blockers for a bank: telephony channels aren't supported in network-isolated projects, and SIP is still preview[^45][^41].

## Troubleshooting

| Symptom | Likely cause | Fix | Source |
|---|---|---|---|
| `ValueError: Use an HTTPS Azure OpenAI resource endpoint…` | Project endpoint, `/openai/v1` suffix or placeholder in `.env` | Use the resource root from **Keys and Endpoint** | [^15][^7] |
| `Set AZURE_OPENAI_DEPLOYMENT_NAME…` | Placeholder deployment name | Use the exact deployment name, not the model name | [^15][^8] |
| Auth error with keyless auth | Missing role, stale `az login`, or a key set in the environment | Assign Cognitive Services OpenAI User, re-run `az login`, clear `AZURE_OPENAI_API_KEY` | [^12][^52] |
| "Realtime service error" right after connect | Wrong deployment or a transcription-only model | Check deployment and model/region support | [^12][^6] |
| WebSocket connection fails | Port 443 or proxy blocked, private network | Use the approved network path | [^7][^52] |
| `sounddevice` check fails / mic overflow | Device not 24 kHz mono, busy device, mic permission | Change default device, close other apps, restart kernel | [^11][^12] |
| Agent interrupts itself | Speaker echo | Headset; in voice agents enable echo cancellation | [^30][^42] |
| Notebook file contains audio | Outputs saved | Clear all outputs before saving or sharing | [^12] |
| **Voice** not offered as interaction mode / empty model list | Region, subscription or permissions | Use a voice-capable region; check access, refresh | [^40][^44] |
| `azd ai agent init --help` has no `prompt-voice` | Old extension | `azd extension update azure.ai.agents`; on 1.0/1.1 set the voice feature switch | [^43] |
| `azd ai agent invoke` errors on a voice agent | Not a voice client | Test in the playground | [^40] |
| "No trace data found" | Ingestion delay, time range, filters or reader permissions | Wait several minutes, widen the range, then check roles | [^46] |
| 429 / rate limit | Realtime quota or shared NCPM quota | Back off; check quotas; request increase | [^52][^46] (general) |
| Model or tool not available in region | Regional matrix | Pick a supported region | [^44] (general) |

## Clean up

1. **Repo path.** Close notebook sessions and stop Jupyter. If you created a deployment or resource only for this lab, delete it in the portal; don't delete shared resources[^9]. The repo has no teardown command because it provisions nothing[^24].
2. **azd path** (from the `voice-guide-managed` folder)[^40]:

   ```powershell
   azd ai agent delete voice-guide-managed
   azd down
   ```

   `azd down` deletes the whole resource group that `azd provision` created[^40].
3. **SDK path.** Run the quickstart's `clean_up.py`, which deletes the stored conversation and the agent[^40]:

   ```powershell
   python clean_up.py <conversation-id>
   ```

4. **Go further 1.** Delete `support-voice-frontdoor`, `support-voice-status` and `ticket-status-agent` from the W1 project's **Agents** page. Leave the W1 resources to the week 1 clean-up. Disconnect any phone bindings before deleting an agent[^40].
5. **Portal check.** In the Azure portal confirm the azd resource group is gone, the realtime deployment is deleted, and Cost Management shows no new spend after a day. In Foundry, check **Agents** for leftover `-preview` template agents (Foundry keeps reusing and never deletes them)[^40].

## Self-check

1. Why does the repo build `wss://…/openai/v1/realtime?model=<deployment>` without an `api-version`?
   <details><summary>Answer</summary>Because the GA Realtime API uses the <code>/openai/v1</code> path with <code>model=</code> and Learn says not to add date-based API versions; the helper hard-codes that form and rejects other endpoints.[^53][^15]</details>
2. What is the difference between notebook 01's turn handling and notebook 02's?
   <details><summary>Answer</summary>Notebook 01 sends no turn detection and commits the buffer and calls <code>response.create</code> itself; notebook 02 enables <code>server_vad</code> with <code>create_response</code> and <code>interrupt_response</code>, so the server ends turns and cancels responses.[^16][^19][^21]</details>
3. Why is `audio_end_ms` in the truncate event computed from bytes played rather than bytes received?
   <details><summary>Answer</summary>The server can produce audio faster than real time; truncating at what the caller actually heard keeps the server's transcript consistent with the caller's experience. <code>Playback.interrupt()</code> uses submitted-to-device bytes.[^20][^52]</details>
4. Which role does the notebook identity need, and which does a voice-agent builder need?
   <details><summary>Answer</summary>Cognitive Services OpenAI User on the resource for the notebooks; Foundry User (formerly Azure AI User) on the project for voice agents.[^6][^40]</details>
5. Native speech-to-speech or cascaded: which do you choose for lowest latency, and when would you choose the other?
   <details><summary>Answer</summary>Native speech-to-speech for natural low-latency conversation; cascaded when you need broader text-model or voice choice, custom voices or explicit transcription control and can accept extra stages.[^41][^47]</details>
6. What does setting `store` to true persist, and what is the default?
   <details><summary>Answer</summary>Default is false. True persists the transcript, event timeline and raw audio; there is no separate audio switch.[^42]</details>
7. Delegate vs inline subagents: which is GA, and which suits "go look up this ticket"?
   <details><summary>Answer</summary>Delegate subagents are GA and suit a bounded lookup by a separate prompt or hosted agent while the voice agent keeps talking; inline subagents and handoffs are preview and suit staged calls.[^49]</details>
8. Name the phone channels for a Foundry voice agent and the one that's preview.
   <details><summary>Answer</summary>Teams Phone extensibility and Twilio; direct SIP is preview and needs the voice preview opt-in.[^45][^41]</details>
9. What is the most customer-visible voice latency metric and where do you see it?
   <details><summary>Answer</summary>Time to first audio, on the voice agent's Monitor tab, with STT, LLM and TTS latency charts beside it.[^46][^47]</details>
10. What do transcript evaluators not measure?
    <details><summary>Answer</summary>Pronunciation, prosody, echo, background noise, audio quality or interruption timing; use audio evaluators, simulation and human review for those.[^46]</details>

## Explaining it to a customer

**Talk track (5 bullets):**

- Voice agents in Foundry are GA: one place to build a speech-to-speech agent, connect it to knowledge and tools, ship it to web and phone, and operate it with voice-aware tracing and evaluation[^74][^64].
- You choose the model for the job: realtime models for natural low latency, cheaper tiers for scale, or your own deployment (including PTUs) when you need control; data-zone and regional variants keep processing in-geo[^42][^54].
- It fits the contact center you already run: Teams Phone, Twilio or SIP into Foundry, or Contact Center Intelligence over Dynamics 365 Contact Center or an existing CCaaS[^45][^59][^61].
- Humans stay in the loop: design which intents always transfer, pass context, and never claim a transfer before it's confirmed; Landis does this on the same Teams call[^47][^84].
- Every change is a versioned release with traces, TTFA metrics and evaluations, so quality is evidence, not anecdote[^42][^46][^78].

**Likely objections from a bank:**

- *"Where is the audio processed and stored?"* Agent Service stores data in the endpoint's region; standard setup keeps conversation state in your own Cosmos DB; Voice Live has data-zone and regional model variants; `store` and trace content capture are both off by default[^44][^54][^42][^46]. Validate the specific model's processing scope before committing.
- *"We record everything for compliance; can we, and must we tell callers?"* Yes: `store` keeps transcript and audio (and a stereo merge), retained 60 days in Microsoft-managed storage, or in your own storage with bring-your-own-storage. Give AI and recording notices and get consent where required[^42][^44][^47][^46].
- *"Our Foundry is private-endpoint only."* Telephony channels via Teams Phone extensibility and Twilio aren't currently supported for network-isolated projects; plan the phone leg accordingly, and note that a private-endpoint-only bring-your-own storage account currently doesn't receive recordings[^45][^47].
- *"How do you stop it inventing a balance or a confirmation number?"* Instruct it to state only tool results, read back and get a yes before any action, gate account tools behind verification, and evaluate tool-call accuracy and task adherence on every version[^47][^46]. Synchronous content filtering is available if delayed moderation is unacceptable, at a latency cost[^42].
- *"How do you authenticate callers?"* Verify before disclosing is a design rule for Foundry voice agents[^47]; CCI adds voice biometrics with anti-spoofing (playback and synthetic speech detection) under customer-defined consent and thresholds[^59][^107][^102].

## Sessions to pair with this lab

- [BRK244](https://ignite.microsoft.com/en-US/sessions/BRK244) *Voice agents in Microsoft Foundry: Prototype to production in 45 mins* (the main session)
  - [06:34] voice agents GA and the three upgrade areas[^74]; [08:45] GPT-Live-1, Realtime Flash 1, 40+ templates, azd[^76][^90]
  - [13:05] lifecycle demo and the two handoff patterns[^78][^79]; [14:23] hosted-agent voice, native SIP, Teams Phone and Twilio[^80][^81]
  - [18:52]–[22:19] Landis: Teams Phone extensibility + ACS, same-call escalation, recording and scoring[^83][^84][^85]
  - [30:02] ASUS multi-agent call center with human handover[^87][^88]; [38:02] Leapmotor semantic VAD[^89]
- [BRK381](https://ignite.microsoft.com/en-US/sessions/BRK381) *Microsoft Contact Center Intelligence: modernize without rip and replace*
  - [03:16] what CCI is[^95]; [05:34] test as a real voice call before go-live[^96]
  - [10:59] MAI realtime speech-to-speech model coming to CCI[^98]; [15:33] GA announcement[^100]
  - [20:56] connect to Avaya by pasting a voice endpoint[^101]; [26:37] voice-print mismatch blocks an impostor[^102]
- [BRK379](https://ignite.microsoft.com/en-US/sessions/BRK379) *Build Customer-Facing Agents in Copilot Studio, Teams, and CCI*
  - [03:32] Foundry agents join a CCI agent team[^103]; [04:38] voice as first-class, Teams phone numbers[^104]
  - [09:14] escalate through a Teams queue[^105]; [28:07] playback and synthetic speech detection[^107]
- [LIVE95](https://ignite.microsoft.com/en-US/sessions/LIVE95) *From Space to Conversation: How ESA Built the HERA Voice Agent*
  - [04:41] the "show me the spacecraft" prompt[^108]; [05:48] voice for retrieval[^109]; [06:53] rubric evaluations in production[^110]
- [THR870](https://ignite.microsoft.com/en-US/sessions/THR870) *AT&T's enterprise-scale transcript intelligence with Foundry IQ*
  - [02:26] transcripts as an underused asset[^111]; [04:43] ingest, enrich, analyze, surface[^112]; [13:30] knowledge base as business semantics[^113]

## References

[^1]: Repo: [README.md#L13](https://github.com/microsoft/ignite26-BRK244/blob/33172f4f3a840b9406b48596699c9f57750d6528/README.md#L13)
[^2]: Repo: [README.md#L17-L40](https://github.com/microsoft/ignite26-BRK244/blob/33172f4f3a840b9406b48596699c9f57750d6528/README.md#L17-L40)
[^3]: Repo: [README.md#L46-L52](https://github.com/microsoft/ignite26-BRK244/blob/33172f4f3a840b9406b48596699c9f57750d6528/README.md#L46-L52)
[^4]: Repo: [instructions/README.md#L5-L36](https://github.com/microsoft/ignite26-BRK244/blob/33172f4f3a840b9406b48596699c9f57750d6528/instructions/README.md#L5-L36)
[^5]: Repo: [instructions/00_setup.md#L1-L5](https://github.com/microsoft/ignite26-BRK244/blob/33172f4f3a840b9406b48596699c9f57750d6528/instructions/00_setup.md#L1-L5)
[^6]: Repo: [instructions/00_setup.md#L25-L42](https://github.com/microsoft/ignite26-BRK244/blob/33172f4f3a840b9406b48596699c9f57750d6528/instructions/00_setup.md#L25-L42)
[^7]: Repo: [instructions/00_setup.md#L44-L78](https://github.com/microsoft/ignite26-BRK244/blob/33172f4f3a840b9406b48596699c9f57750d6528/instructions/00_setup.md#L44-L78)
[^8]: Repo: [instructions/00_setup.md#L80-L91](https://github.com/microsoft/ignite26-BRK244/blob/33172f4f3a840b9406b48596699c9f57750d6528/instructions/00_setup.md#L80-L91)
[^9]: Repo: [instructions/00_setup.md#L93-L107](https://github.com/microsoft/ignite26-BRK244/blob/33172f4f3a840b9406b48596699c9f57750d6528/instructions/00_setup.md#L93-L107)
[^10]: Repo: [instructions/00_setup.md#L109-L132](https://github.com/microsoft/ignite26-BRK244/blob/33172f4f3a840b9406b48596699c9f57750d6528/instructions/00_setup.md#L109-L132)
[^11]: Repo: [instructions/00_setup.md#L134-L149](https://github.com/microsoft/ignite26-BRK244/blob/33172f4f3a840b9406b48596699c9f57750d6528/instructions/00_setup.md#L134-L149)
[^12]: Repo: [instructions/00_setup.md#L151-L170](https://github.com/microsoft/ignite26-BRK244/blob/33172f4f3a840b9406b48596699c9f57750d6528/instructions/00_setup.md#L151-L170)
[^13]: Repo: [.env.example#L1-L5](https://github.com/microsoft/ignite26-BRK244/blob/33172f4f3a840b9406b48596699c9f57750d6528/.env.example#L1-L5)
[^14]: Repo: [requirements.txt#L1-L6](https://github.com/microsoft/ignite26-BRK244/blob/33172f4f3a840b9406b48596699c9f57750d6528/requirements.txt#L1-L6)
[^15]: Repo: [src/shared/realtime.py#L20-L53](https://github.com/microsoft/ignite26-BRK244/blob/33172f4f3a840b9406b48596699c9f57750d6528/src/shared/realtime.py#L20-L53)
[^16]: Repo: [src/shared/realtime.py#L56-L82](https://github.com/microsoft/ignite26-BRK244/blob/33172f4f3a840b9406b48596699c9f57750d6528/src/shared/realtime.py#L56-L82)
[^17]: Repo: [src/shared/realtime.py#L85-L122](https://github.com/microsoft/ignite26-BRK244/blob/33172f4f3a840b9406b48596699c9f57750d6528/src/shared/realtime.py#L85-L122)
[^18]: Repo: [src/shared/realtime.py#L125-L143](https://github.com/microsoft/ignite26-BRK244/blob/33172f4f3a840b9406b48596699c9f57750d6528/src/shared/realtime.py#L125-L143)
[^19]: Repo: [src/shared/realtime.py#L164-L201](https://github.com/microsoft/ignite26-BRK244/blob/33172f4f3a840b9406b48596699c9f57750d6528/src/shared/realtime.py#L164-L201)
[^20]: Repo: [src/shared/realtime.py#L204-L243](https://github.com/microsoft/ignite26-BRK244/blob/33172f4f3a840b9406b48596699c9f57750d6528/src/shared/realtime.py#L204-L243)
[^21]: Repo: [src/shared/realtime.py#L246-L291](https://github.com/microsoft/ignite26-BRK244/blob/33172f4f3a840b9406b48596699c9f57750d6528/src/shared/realtime.py#L246-L291)
[^22]: Repo: [docs/capabilities.md#L3-L23](https://github.com/microsoft/ignite26-BRK244/blob/33172f4f3a840b9406b48596699c9f57750d6528/docs/capabilities.md#L3-L23)
[^23]: Repo: [docs/capabilities.md#L25-L44](https://github.com/microsoft/ignite26-BRK244/blob/33172f4f3a840b9406b48596699c9f57750d6528/docs/capabilities.md#L25-L44)
[^24]: Repo: [docs/capabilities.md#L46-L53](https://github.com/microsoft/ignite26-BRK244/blob/33172f4f3a840b9406b48596699c9f57750d6528/docs/capabilities.md#L46-L53)
[^25]: Repo: [src/README.md#L7-L14](https://github.com/microsoft/ignite26-BRK244/blob/33172f4f3a840b9406b48596699c9f57750d6528/src/README.md#L7-L14)
[^26]: Repo: [instructions/01_quickstart.md#L3-L19](https://github.com/microsoft/ignite26-BRK244/blob/33172f4f3a840b9406b48596699c9f57750d6528/instructions/01_quickstart.md#L3-L19)
[^27]: Repo: [instructions/02_turn_taking.md#L3-L21](https://github.com/microsoft/ignite26-BRK244/blob/33172f4f3a840b9406b48596699c9f57750d6528/instructions/02_turn_taking.md#L3-L21)
[^28]: Repo: [instructions/03_multilingual.md#L3-L26](https://github.com/microsoft/ignite26-BRK244/blob/33172f4f3a840b9406b48596699c9f57750d6528/instructions/03_multilingual.md#L3-L26)
[^29]: Repo: [src/notebooks/01_quickstart_voice_session.ipynb](https://github.com/microsoft/ignite26-BRK244/blob/33172f4f3a840b9406b48596699c9f57750d6528/src/notebooks/01_quickstart_voice_session.ipynb) (cells 0–3)
[^30]: Repo: [src/notebooks/02_turn_taking_and_barge_in.ipynb](https://github.com/microsoft/ignite26-BRK244/blob/33172f4f3a840b9406b48596699c9f57750d6528/src/notebooks/02_turn_taking_and_barge_in.ipynb) (cells 0–3)
[^31]: Repo: [src/notebooks/03_multilingual_code_switching.ipynb](https://github.com/microsoft/ignite26-BRK244/blob/33172f4f3a840b9406b48596699c9f57750d6528/src/notebooks/03_multilingual_code_switching.ipynb) (cells 0–3) and [data/prompts/multilingual.json#L1-L14](https://github.com/microsoft/ignite26-BRK244/blob/33172f4f3a840b9406b48596699c9f57750d6528/data/prompts/multilingual.json#L1-L14)
[^32]: Repo: [tests/test_realtime.py#L151-L184](https://github.com/microsoft/ignite26-BRK244/blob/33172f4f3a840b9406b48596699c9f57750d6528/tests/test_realtime.py#L151-L184)
[^33]: Repo (week 1, LTG1185): [docs/architecture.md#L58-L72](https://github.com/microsoft/ignite26-LTG1185/blob/3826cb26fe02ce57a711d32b3aa74d32a9596736/docs/architecture.md#L58-L72)
[^34]: Repo (week 1, LTG1185): [docs/architecture.md#L81-L97](https://github.com/microsoft/ignite26-LTG1185/blob/3826cb26fe02ce57a711d32b3aa74d32a9596736/docs/architecture.md#L81-L97)
[^35]: Repo (week 1, LTG1185): [docs/architecture.md#L99-L117](https://github.com/microsoft/ignite26-LTG1185/blob/3826cb26fe02ce57a711d32b3aa74d32a9596736/docs/architecture.md#L99-L117)
[^36]: Repo (week 1, LTG1185): [docs/architecture.md#L119-L129](https://github.com/microsoft/ignite26-LTG1185/blob/3826cb26fe02ce57a711d32b3aa74d32a9596736/docs/architecture.md#L119-L129)
[^37]: Repo (week 1, LTG1185): [agents/triage-agent/agent.json#L1-L38](https://github.com/microsoft/ignite26-LTG1185/blob/3826cb26fe02ce57a711d32b3aa74d32a9596736/agents/triage-agent/agent.json#L1-L38)
[^40]: Learn: [Quickstart: Create a voice-based prompt agent](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent) (portal, templates, Python and azd tabs)
[^41]: Learn: [Agents in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/overview) (voice-based prompt agents, GA and preview features, support boundaries)
[^42]: Learn: [Configure a voice agent](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
[^43]: Learn: [Install the Azure Developer CLI Foundry extensions](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions)
[^44]: Learn: [Foundry Agent Service limits, quotas, and regional support](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
[^45]: Learn: [Integrate telephony channels with a voice agent](https://learn.microsoft.com/azure/foundry/agents/how-to/voice-agent-telephony-channels)
[^46]: Learn: [Voice agent tracing, monitoring, and evaluation](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-observability)
[^47]: Learn: [Best practices for voice-based agents](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-best-practice)
[^48]: Learn: [Pricing for voice-based agents](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
[^49]: Learn: [Subagents in voice-based agents](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-subagents)
[^50]: Learn: [Use a delegate subagent in a voice-based agent](https://learn.microsoft.com/azure/foundry/agents/how-to/use-delegate-subagent-voice-agent)
[^51]: Learn: [Deploy a hosted voice agent with the Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
[^52]: Learn: [Use the GPT Realtime API for speech and audio](https://learn.microsoft.com/azure/foundry/openai/how-to/realtime-audio)
[^53]: Learn: [Use the GPT Realtime API via WebSockets](https://learn.microsoft.com/azure/foundry/openai/how-to/realtime-audio-websockets)
[^54]: Learn: [Voice Live API for real-time voice agents](https://learn.microsoft.com/azure/ai-services/speech-service/voice-live)
[^55]: Learn: [What is speech to text?](https://learn.microsoft.com/azure/ai-services/speech-service/speech-to-text) (target of aka.ms/azureSTT)
[^56]: Learn: [What is text to speech?](https://learn.microsoft.com/azure/ai-services/speech-service/text-to-speech) (target of aka.ms/azureTTS)
[^57]: Learn: [What is speech translation?](https://learn.microsoft.com/azure/ai-services/speech-service/speech-translation#live-interpreter) (target of aka.ms/live-interpreter)
[^58]: Learn: [Call Automation Overview](https://learn.microsoft.com/azure/communication-services/concepts/call-automation/call-automation) (Azure Communication Services)
[^59]: Learn: [Overview of Contact Center Intelligence](https://learn.microsoft.com/contact-center-intelligence/implement/overview-contact-center-intelligence)
[^60]: Learn: [What is Foundry IQ?](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-foundry-iq)
[^61]: News: [Microsoft Contact Center Intelligence now generally available: Transform customer interactions](https://www.microsoft.com/en-us/dynamics-365/blog/it-professional/2026/11/18/microsoft-contact-center-intelligence-now-generally-available-transform-customer-interactions/) (Dynamics 365 blog, 18 Nov 2026)
[^62]: News: [Microsoft unveils 7 AI models for coding, image editing, voice and more](https://microsoft.ai/news/microsoft-ignite-2026/) (18 Nov 2026)
[^63]: News: [Public Preview: Style and instruction control for HD V3 voices in Azure Speech in Foundry Tools](https://azure.microsoft.com/updates?id=581353) (Azure Updates, 23 Nov 2026)
[^64]: Blog: [Voice agents in Microsoft Foundry Agent Service, now generally available](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/voice-agents-in-microsoft-foundry-agent-service-now-generally-available/4573013) (target of aka.ms/azure-speech-ignite-26-blog; aka.ms/voice-agent opens the Foundry portal with the voice-agent flight)
[^71]: Session: [BRK244](https://ignite.microsoft.com/en-US/sessions/BRK244) at [02:11], "our real-time transcription API is now generally available with native multilingual support across 50 languages"
[^72]: Session: [BRK244](https://ignite.microsoft.com/en-US/sessions/BRK244) at [03:17], "They are more expressed in general and with new styles specifically for customer service."
[^73]: Session: [BRK244](https://ignite.microsoft.com/en-US/sessions/BRK244) at [04:22], "The latency end-to-end translation is down to three seconds level."
[^74]: Session: [BRK244](https://ignite.microsoft.com/en-US/sessions/BRK244) at [06:34], "Today we're announcing voice agents in Foundry for GA."
[^75]: Session: [BRK244](https://ignite.microsoft.com/en-US/sessions/BRK244) at [07:42], "our Azure Real-time end-to-end voice latency is under 0.7 seconds."
[^76]: Session: [BRK244](https://ignite.microsoft.com/en-US/sessions/BRK244) at [08:45], "New today, GPT Live One, our flagship full-duplex model, better understands customer intent and handles interruptions."
[^78]: Session: [BRK244](https://ignite.microsoft.com/en-US/sessions/BRK244) at [13:05], "Watch the monitor dashboard to spot problems, use traces to find the root cause, and run evaluations to measure the quality of your fix."
[^79]: Session: [BRK244](https://ignite.microsoft.com/en-US/sessions/BRK244) at [13:05], "A real-time agent handles voice that pass text requests to either a prompt agent or a hosted agent"
[^80]: Session: [BRK244](https://ignite.microsoft.com/en-US/sessions/BRK244) at [14:23], "if you already have a hosted agent and you want to add voice experience on your hosted text agent, our service supports that today."
[^81]: Session: [BRK244](https://ignite.microsoft.com/en-US/sessions/BRK244) at [14:23], "Today we're announcing the native SAP [SIP] support for Foundry Voice Agent" (caption reads SAP; slide 19 says SIP, public preview)
[^82]: Session: [BRK244](https://ignite.microsoft.com/en-US/sessions/BRK244) at [18:52], "Interruption, silence detection, and slow response from the AI agent"
[^83]: Session: [BRK244](https://ignite.microsoft.com/en-US/sessions/BRK244) at [18:52], "using Teams phone extensibility and Azure communication services."
[^84]: Session: [BRK244](https://ignite.microsoft.com/en-US/sessions/BRK244) at [20:03], "escalation is a handoff to a human subject matter expert with context on the same call."
[^85]: Session: [BRK244](https://ignite.microsoft.com/en-US/sessions/BRK244) at [21:12], "how interaction recording can happen for both AI and human agents so you can score."
[^86]: Session: [BRK244](https://ignite.microsoft.com/en-US/sessions/BRK244) at [27:55], "for each country, we need to fine-tune the voice model to make sure we have a high recognition."
[^87]: Session: [BRK244](https://ignite.microsoft.com/en-US/sessions/BRK244) at [30:02], "So we have a master agent."
[^88]: Session: [BRK244](https://ignite.microsoft.com/en-US/sessions/BRK244) at [31:10], "he will hand over to human agent."
[^89]: Session: [BRK244](https://ignite.microsoft.com/en-US/sessions/BRK244) at [38:02], "Semantic VAD understands what you mean. So it waits when you pause to think instead of cutting in."
[^90]: Session: [BRK244](https://ignite.microsoft.com/en-US/sessions/BRK244) at [08:45], "For prompt agent, we provided 40 plus different pre-built templates for some of the common use cases"
[^91]: Session: [BRK244](https://ignite.microsoft.com/en-US/sessions/BRK244) at [17:47], "And today it handles 30% of their calls end to end, faster and around the clock."
[^95]: Session: [BRK381](https://ignite.microsoft.com/en-US/sessions/BRK381) at [03:16], "Microsoft Contact Center Intelligence brings AI into the contact center you already run."
[^96]: Session: [BRK381](https://ignite.microsoft.com/en-US/sessions/BRK381) at [05:34], "Before going live, I test it as a real voice call with no phone number required or in web chat."
[^98]: Session: [BRK381](https://ignite.microsoft.com/en-US/sessions/BRK381) at [10:59], "CCI will soon also offer the Microsoft AI Real Time One model, a new speech-to-speech model"
[^99]: Session: [BRK381](https://ignite.microsoft.com/en-US/sessions/BRK381) at [14:31], "you can already connect to any contact center through our universal connector"
[^100]: Session: [BRK381](https://ignite.microsoft.com/en-US/sessions/BRK381) at [15:33], "So Microsoft CCI is GA today."
[^101]: Session: [BRK381](https://ignite.microsoft.com/en-US/sessions/BRK381) at [20:56], "I'm just going to copy this voice endpoint, go to Avaya desktop, and it's simple as that."
[^102]: Session: [BRK381](https://ignite.microsoft.com/en-US/sessions/BRK381) at [26:37], "it's also warning me that an authentication attempt failed and the voice print did not match."
[^103]: Session: [BRK379](https://ignite.microsoft.com/en-US/sessions/BRK379) at [03:32], "You can even add existing agents you have, such as Microsoft Foundry agents to the team."
[^104]: Session: [BRK379](https://ignite.microsoft.com/en-US/sessions/BRK379) at [04:38], "even acquire Teams phone telephone numbers and deploy to them right within the harness."
[^105]: Session: [BRK379](https://ignite.microsoft.com/en-US/sessions/BRK379) at [09:14], "the harness can even escalate incoming calls through a Teams queue."
[^106]: Session: [BRK379](https://ignite.microsoft.com/en-US/sessions/BRK379) at [15:41], "We can also build on top of this agent and connect it to other systems as well, such as Microsoft Azure Foundry."
[^107]: Session: [BRK379](https://ignite.microsoft.com/en-US/sessions/BRK379) at [28:07], "able to actually protect against other things such as playback detection and synthetic speech detection as well."
[^108]: Session: [LIVE95](https://ignite.microsoft.com/en-US/sessions/LIVE95) at [04:41], "Show me what the spacecraft looks like and explain to me your solar panels and you will see what happens."
[^109]: Session: [LIVE95](https://ignite.microsoft.com/en-US/sessions/LIVE95) at [05:48], "You can use voice for retrieval, which is incredible."
[^110]: Session: [LIVE95](https://ignite.microsoft.com/en-US/sessions/LIVE95) at [06:53], "We also have Rubric Evals running to always look at the quantities of the whole application"
[^111]: Session: [THR870](https://ignite.microsoft.com/en-US/sessions/THR870) at [02:26], "We have code transcripts, we have chat transcripts, and then in my opinion, they are the huge underused asset"
[^112]: Session: [THR870](https://ignite.microsoft.com/en-US/sessions/THR870) at [04:43], "We use four-step process, ingest, enrich, analyze, and surface to surface our data for consumption."
[^113]: Session: [THR870](https://ignite.microsoft.com/en-US/sessions/THR870) at [13:30], "that's where we turn business logic into semantics, into autology, and then all the business will start to work together."
[^117]: Session: [BRK244 slides](https://ignite.microsoft.com/en-US/sessions/BRK244), slide 32 (ASUS), "Built-in TTFA / ASR / TTS tracing shows where every second goes."

