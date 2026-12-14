---
title: "Module 3: Run it as a hosted agent"
sidebar_label: "3. Hosted agent"
sidebar_position: 3
---

# Module 3: Run it as a hosted agent

## Learning objectives

- Describe how `azd` deploys Agent Framework code as a hosted agent in Foundry Agent Service.
- Explain the Responses protocol, the agent's own Microsoft Entra identity, and why this agent needs an extra role.
- Invoke the agent remotely and locally, and find its traces and logs.
- Explain how decisions and policy steps appear as tool calls in the agent's response.

## What you build

You inspect the deployed agent, invoke it from the command line, run it locally on port 8088, and follow one case from the response to its traces in Application Insights.

## Files used

- [`azure.yaml`](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/azure.yaml): the hosted agent service, the console service and the post-deploy hook.
- [`src/payments-trust-fabric/main.py`](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/src/payments-trust-fabric/main.py): the entry point.
- [`scripts/grant_agent_access.py`](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/scripts/grant_agent_access.py): the post-deploy role grant.
- [`trust_fabric/tooltrace.py`](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/src/payments-trust-fabric/trust_fabric/tooltrace.py): decisions and policy steps as tool calls.

## How it works

**Hosted agents run your code on managed infrastructure.** Foundry Agent Service hosts containerized agent applications and handles scaling, session state, security and lifecycle; hosted agents are generally available and support Agent Framework and other frameworks.[^learn-af-hosting]

**Code deploy with remote build.** The `decision-payments-agent` service in `azure.yaml` is a hosted agent (`host: azure.ai.agent`, `kind: hosted`) deployed as code: runtime `python_3_13`, entry point `main.py`, `dependencyResolution: remote_build`, 1 vCPU and 2 GiB. It declares the `responses` protocol, version 2.0.0, and passes the decision endpoint and deployment names as environment variables.[^azureyaml] Each deploy creates a new immutable agent version.[^deploy-update]

**The Responses protocol.** `main.py` turns on Agent Framework instrumentation and serves the workflow with `ResponsesHostServer(build_agent)`; the README notes it listens on port 8088.[^main][^readme-layout] Learn describes the Responses protocol as an OpenAI-compatible endpoint with streaming, response history and conversation threading.[^learn-af-responses]

**The agent has its own identity.** Each hosted agent gets its own Microsoft Entra identity when it is deployed. Model calls through the project endpoint are allowed by default, but this solution calls Microsoft-Decision-1 on the resource endpoint, so the post-deploy hook grants the agent identity the Foundry User role on the Foundry resource. Until the role takes effect, cases fail safe to human triage.[^grant][^learn-perms]

**The evidence travels with the answer.** The workflow calls Microsoft-Decision-1 and the policy from code, so `tooltrace.py` emits each decision call (`microsoft_decision_1`) and policy step (`apply_trust_policy`) as an executed function call with its result. Auditors, the Foundry playground and evaluators can then see why an outcome was chosen.[^tooltrace] Traces go to the Application Insights resource connected to the Foundry project, with one OpenTelemetry span per decision call.[^arch-obs]

```mermaid
flowchart LR
    U["Caller: console, azd or payment system"] -->|"Responses protocol"| HA["Hosted agent decision-payments-agent"]
    HA -->|"Entra agent identity, Foundry User"| D1["Microsoft-Decision-1 on the resource endpoint"]
    HA -->|"project endpoint"| LLM["GPT writer deployments"]
    HA --> AI["Application Insights traces and spans"]
    HA -->|"outcome, reasons, draft, decision tool calls"| U
```

## Steps

1. Show the deployed agent and its version:[^deploy-steps]

   ```bash
   azd ai agent show decision-payments-agent
   azd env get-value AGENT_DECISION_PAYMENTS_AGENT_VERSION
   ```

2. Invoke it with an event ID and with free text:[^readme-try]

   ```bash
   azd ai agent invoke decision-payments-agent "AP-02"
   azd ai agent invoke decision-payments-agent "A caller from my bank says to move $3,000 to a safe account today. Should I?"
   ```

3. In the response, find the `microsoft_decision_1` and `apply_trust_policy` tool calls and match them to the console's decision list for the same case.
4. Open the Foundry portal, go to the project's traces, and find the spans named `decision-1 <stage>` with their `decision.answer.*` attributes.
5. Stream the agent's logs:[^deploy-trouble]

   ```bash
   azd ai agent monitor decision-payments-agent
   ```

6. Optional: run the agent locally (see [Prerequisites and setup](../prerequisites.md#run-locally-optional)) and invoke it with `--local`:[^readme-local]

   ```bash
   azd ai agent run --no-client
   azd ai agent invoke --local decision-payments-agent "AP-02"
   ```

7. Optional: change a writer prompt in `.agent_configs/baseline/`, run `azd deploy decision-payments-agent`, and confirm a new version appears.[^deploy-update]

## FSI angle

**Fabrikam Wealth** (fictional) runs scam interdiction for wire requests. Its operations platform calls the hosted agent over the Responses protocol and gets back the outcome, the reasons, the draft call-back script and the decision trace in one response. Because the agent has its own identity, Fabrikam's access reviews can show exactly which resources the agent can reach, separately from the people who deployed it.

:::note[Coming in the Ignite 2026 update]
- The minimum `azd` and agents-extension versions and the hosting package will be refreshed and re-tested end to end.
- Learn now documents more protocols for hosted agents, including A2A passthrough (preview); the update will mention it as an option for agent-to-agent callers.[^learn-hosted]
- Learn documents passing an end-user identity with `azd ai agent invoke --user-identity`; the update will show it for case-handler attribution.[^learn-invoke]
:::

## Check your understanding

1. Why does the post-deploy hook grant the agent identity a role, when hosted agents can already call models?

<details><summary>Answer</summary>

Default access covers model inference through the project endpoint. This solution calls Microsoft-Decision-1 on the Foundry resource endpoint, so the agent identity needs Foundry User on the resource.

</details>

2. What does a caller see if the role assignment hasn't taken effect yet?

<details><summary>Answer</summary>

Cases come back as human triage, because the decision call fails and the workflow fails safe instead of guessing.

</details>

3. Why return decisions as tool calls in the response?

<details><summary>Answer</summary>

So auditors, the playground and evaluators can see the evidence (questions, answers and policy steps) behind each outcome, not just a narrative.

</details>

[^learn-af-hosting]: Microsoft Learn, [Foundry Hosted Agents (Agent Framework)](https://learn.microsoft.com/agent-framework/hosting/foundry-hosted-agent)
[^learn-af-responses]: Microsoft Learn, [Host Microsoft Agent Framework agents as Foundry hosted agents](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents)
[^learn-perms]: Microsoft Learn, [Hosted agent permissions reference](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions)
[^learn-hosted]: Microsoft Learn, [What are hosted agents?](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
[^learn-invoke]: Microsoft Learn, [Invoke a hosted agent with the Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/invoke-hosted-agent)
[^azureyaml]: Repo azd project: [azure.yaml](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/azure.yaml#L16-L53)
[^main]: Repo entry point: [main.py](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/src/payments-trust-fabric/main.py#L1-L20)
[^grant]: Repo post-deploy hook: [scripts/grant_agent_access.py](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/scripts/grant_agent_access.py#L1-L17)
[^tooltrace]: Repo tool-call trace: [trust_fabric/tooltrace.py](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/src/payments-trust-fabric/trust_fabric/tooltrace.py#L1-L20)
[^arch-obs]: Repo architecture guide, Observability and audit: [docs/ARCHITECTURE.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/docs/ARCHITECTURE.md#observability-and-audit)
[^readme-layout]: Repo README, Repository layout: [README.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/README.md#repository-layout)
[^readme-try]: Repo README, Try it: [README.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/README.md#try-it)
[^readme-local]: Repo README, Run locally: [README.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/README.md#run-locally)
[^deploy-steps]: Repo deployment guide, Deploy step by step: [docs/DEPLOYMENT.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/docs/DEPLOYMENT.md#deploy-step-by-step)
[^deploy-update]: Repo deployment guide, Update the agent or the console: [docs/DEPLOYMENT.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/docs/DEPLOYMENT.md#update-the-agent-or-the-console)
[^deploy-trouble]: Repo deployment guide, Troubleshooting: [docs/DEPLOYMENT.md](https://github.com/dhangerkapil/decision-model-multi-agent-payments/blob/b8c1dda6dac7ea3b06a0df4b693531282555a88b/docs/DEPLOYMENT.md#troubleshooting)
