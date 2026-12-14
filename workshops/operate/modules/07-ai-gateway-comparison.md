---
title: "7. Foundry AI Gateway compared with your own gateway"
sidebar_label: "7. AI Gateway comparison"
sidebar_position: 7
---

# 7. Foundry AI Gateway compared with your own gateway

**Track:** FinOps and governance · **Format:** talk with a short demo · **Time:** 20 minutes

## Learning objectives

- Describe what Foundry's AI Gateway sets up when you enable it from the Foundry portal.
- Compare attribution through the AI Gateway (per project key) with attribution through your own gateway (per end user).
- Decide when to use each, and how to combine them.
- Place the generally available Azure AI Gateway service and the AI gateway capabilities of API Management in that picture.

## What you build

Nothing new, unless you repeat the repository's tests. The instructor shows a project-level token limit tripping at the gateway, and one gateway log row per request joined to its tokens.

**Files used**

- [`docs/ai-gateway-comparison.md`](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/ai-gateway-comparison.md): the staged tests, the comparison table and the demo script

## How it works

**What the Foundry AI Gateway is (as tested).** Enabling **Manage > AI Gateway** in the Foundry portal creates, or links, an Azure API Management v2 instance for a Foundry resource. In the repository's test, each project got its own API Management product and subscription key, clients authenticated only with that key, the gateway called Foundry with its own managed identity, and an `llm-token-limit` policy counted tokens per project and model deployment. Nothing was logged per request until a diagnostic setting was added[^gw-setup]. Learn describes how to configure it from the Foundry portal[^configure].

**Who a call is attributed to.** The AI Gateway knows which project's key made a call; your own gateway knows which end user made it. As tested, the AI Gateway never sees an end user unless the client sends one, and then it's only what the client claims. The two combine: the AI Gateway passes Foundry's `apim-request-id` back to the caller, so a gateway of your own in front of it can still join its records to Foundry's logs[^gw-short].

| Level | Foundry AI Gateway (as tested) | Your own gateway |
|---|---|---|
| End user | Not known; clients use a project key | Known; your gateway authenticates users |
| Project | Yes, from the key's product | Use the `project` cost tag and project metrics, or record it |
| Tokens per request | Gateway LLM log, once LLM logging is on; agent calls logged 0 tokens | Foundry's logs plus the usage your gateway reads |
| Throttled requests | Logged at the gateway; Foundry never sees them | In your own records |

The full table, with region, subscription and cost rows, is in the repository[^gw-compare].

**AI gateway capabilities in API Management.** Learn describes the AI gateway in API Management as a set of capabilities, available in all tiers, for securing, scaling, monitoring and governing model APIs, agents and tools, including token limits, token metrics, content safety and MCP servers[^apim-ai]. `llm-token-limit` returns 429 when a tokens-per-minute limit is exceeded and 403 when a token quota is exhausted[^token-limit]; `llm-emit-token-metric` emits token metrics with custom dimensions[^emit].

**Azure AI Gateway (generally available).** Since Ignite 2026, Azure AI Gateway is also a fully managed Azure service, previously the AI Gateway tier of API Management[^aigw-ga]. On Learn it is a resource of type `Microsoft.ApiManagement/aigateways` with model providers, registered models and aliases, and runtime endpoints for model inference and MCP tool access that are separate from the management interface[^aigw-concepts]. It integrates with Microsoft Agent 365 for MCP server inventory, blocking and tool-level access control[^aigw-a365].

```mermaid
flowchart LR
  U["End user"] --> OWN["Your gateway<br/>authenticates the user,<br/>records apim-request-id"]
  OWN -- "project key" --> AIG["AI Gateway<br/>per-project token limits"]
  AIG -- "managed identity" --> F["Foundry resource"]
  F -- "apim-request-id passed back" --> OWN
```

## Steps

The repository's demo, run against its own test resources[^gw-demo]:

1. In the Foundry portal, open a project, then **Manage > AI Gateway**. Check **Projects** (enabled or not) and **Token management** (a low limit on one project's deployment).
2. Get that project's key (an API Management subscription key) with `az apim show` and `az rest`, as the document shows.
3. Call the model through the gateway six times with that key. The first calls return 200 with an `apim-request-id`; the later ones return `429 Token limit is exceeded`. Repeat with the other project's key: no limit, all succeed.
4. In the API Management instance, open **Monitoring > Metrics**, select **Requests**, and split by **Gateway Response Code**: the 429s appear here and nowhere in Foundry.
5. In the gateway's Log Analytics workspace, run the document's query that joins `ApiManagementGatewayLogs` with `ApiManagementGatewayLlmLog` on `CorrelationId` for one row per request with project and tokens.

Set up logging well ahead of a live demo: in the test, nothing was backfilled and the first rows arrived about half an hour after the settings were created[^gw-surprises].

## FSI angle

Woodgrove Bank's central AI platform team uses the AI Gateway for chargeback by team: each internal team calls with its own project's key, and token limits stop one team from starving another. For the wealth-advice assistant, compliance needs per-adviser attribution, so the bank keeps its own authenticating gateway in front, records the adviser and `apim-request-id`, and joins to Foundry's logs as in module 4. The AI Gateway's 429s are recorded in the bank's gateway too, because Foundry never sees them.

:::note[Coming in the Ignite 2026 update]
The update will rewrite this comparison for **Azure AI Gateway** as a generally available, fully managed service, add the **Unified Model API** in API Management and the **Agent 365** integration, and re-run the staged tests, including cost and token limit policies and federated MCP servers[^aigw-ga][^uma][^a365-apim].
:::

## Check your understanding

1. Can the Foundry AI Gateway, as tested, give you chargeback per end user?

<details><summary>Answer</summary>

Not on its own. Clients authenticate with a project key, so it attributes calls to projects. For end users, put an authenticating gateway in front, record the user and `apim-request-id`, and join to Foundry's logs.

</details>

2. A team reports 429 errors that don't appear in Foundry's logs. Where do you look?

<details><summary>Answer</summary>

At the gateway. Requests throttled by the gateway's token limit never reach Foundry, so they appear only in the gateway's metrics and logs.

</details>

3. What's the difference between the 429 from `llm-token-limit` and the 429 from a Foundry cost control?

<details><summary>Answer</summary>

The gateway returns 429 for a tokens-per-minute limit (and 403 for a token quota) without the `x-ms-budget-cause` header. A Foundry cost control block returns 429 with `x-ms-budget-cause: budget_exceeded`.

</details>

[^gw-short]: Repo: [docs/ai-gateway-comparison.md, "The short answer"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/ai-gateway-comparison.md#L12-L35)
[^gw-setup]: Repo: [docs/ai-gateway-comparison.md, "What the Foundry AI Gateway sets up"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/ai-gateway-comparison.md#L49-L85)
[^gw-compare]: Repo: [docs/ai-gateway-comparison.md, "How the two approaches compare"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/ai-gateway-comparison.md#L302-L339)
[^gw-surprises]: Repo: [docs/ai-gateway-comparison.md, "Surprises, and where the docs differ"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/ai-gateway-comparison.md#L340-L362)
[^gw-demo]: Repo: [docs/ai-gateway-comparison.md, "Demo it"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/ai-gateway-comparison.md#L363-L427)
[^configure]: Learn: [Configure AI Gateway](https://learn.microsoft.com/azure/foundry/configuration/enable-ai-api-management-gateway-portal)
[^apim-ai]: Learn: [AI gateway in Azure API Management](https://learn.microsoft.com/azure/api-management/genai-gateway-capabilities)
[^token-limit]: Learn: [Limit large language model API token usage (llm-token-limit)](https://learn.microsoft.com/azure/api-management/llm-token-limit-policy)
[^emit]: Learn: [Emit metrics for consumption of large language model tokens (llm-emit-token-metric)](https://learn.microsoft.com/azure/api-management/llm-emit-token-metric-policy)
[^aigw-concepts]: Learn: [AI Gateway concepts](https://learn.microsoft.com/azure/ai-gateway/concepts)
[^aigw-a365]: Learn: [Govern tools with Microsoft Agent 365 and AI Gateway](https://learn.microsoft.com/azure/ai-gateway/agent-365)
[^aigw-ga]: Azure Updates: [Generally Available: Azure AI Gateway](https://azure.microsoft.com/updates?id=580080)
[^uma]: Azure Updates: [Generally Available: Unified Model API in Azure API Management](https://azure.microsoft.com/updates?id=580036)
[^a365-apim]: Azure Updates: [Generally Available: Microsoft Agent 365 integration with Azure API Management](https://azure.microsoft.com/updates?id=580055)
