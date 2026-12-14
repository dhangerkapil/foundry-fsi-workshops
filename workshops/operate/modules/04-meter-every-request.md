---
title: "4. Lab B: Meter every request"
sidebar_label: "4. Lab B: Meter every request"
sidebar_position: 4
---

# 4. Lab B: Meter every request

**Track:** FinOps for AI · **Format:** hands-on · **Time:** 60 minutes

## Learning objectives

- Explain why inline metering must be provider-aware, and name the traps for Anthropic, xAI, streaming and token-limit parameters.
- Avoid the two token mistakes that produce a plausible but wrong cost.
- Set up request-level metering behind your own gateway: record `apim-request-id`, and join your gateway's records to Foundry's diagnostic logs.
- Reconcile the two sources, and attribute usage to end users, projects and agents.

## What you build

Request-level metering for one Foundry resource: the diagnostic setting and dedicated workspace from [Prerequisites and setup](../prerequisites.md), a set of gateway records (the demo script plays the gateway), and the reconciliation queries that match each record to Foundry's logs.

**Files used**

- [`docs/request-level-metering.md`](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/request-level-metering.md): the step-by-step guide, with tested commands and KQL
- [`docs/Invoke-RequestMeteringDemo.ps1`](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/Invoke-RequestMeteringDemo.ps1): the guide's Steps 4 to 6 as a live demo
- [`Invoke-ProviderMeteringDemo.ps1`](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/Invoke-ProviderMeteringDemo.ps1): re-runs the README's provider findings and marks each one PASS or DIFFERS
- [`docs/demo-walkthrough.md`](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/demo-walkthrough.md): where model and agent calls show up, step by step

## How it works

**Inline metering is provider-shaped.** An OpenAI-shaped parser doesn't degrade gracefully on other publishers: it hard-fails on Anthropic and under-reports xAI[^provider]. The main differences the repository verified:

- **Anthropic is a different API.** Claude uses `/anthropic/v1/messages` with a required `anthropic-version` header; sending it to the Chat Completions path returns `api_not_supported`. Its usage fields are `input_tokens` and `output_tokens`, with no `total_tokens`.
- **xAI reports reasoning outside `completion_tokens`**, while OpenAI includes it, so the two can't share a code path.
- **Streaming differs.** OpenAI returns usage only with `stream_options.include_usage`; Anthropic always streams usage, twice, and rejects `stream_options` with HTTP 400. Take the **last** usage object on a stream.
- **Token limits differ.** OpenAI reasoning models reject `max_tokens`; the Anthropic path requires it; Mistral rejects `max_completion_tokens`.

**Two mistakes that cost the most.** Don't bill `TotalTokens − InputTokens`: on one xAI model that rule would have charged 19 times the billed output, because Azure didn't bill the reasoning tokens it counts in the total. And cache tokens move in opposite directions: on the OpenAI path, input includes cache reads; on the Anthropic path, input excludes them, and the cache volume sits in separate metrics[^mistakes]. Learn's metrics reference lists the Anthropic cache metrics alongside the standard token metrics[^metrics].

**Your gateway is the meter of record; Foundry's logs are the check.** Every Foundry response carries an `apim-request-id` header, including errors. Your gateway records it with the end user, deployment, status, latency, served model, service tier and tokens. A diagnostic setting sends two log categories to a workspace, and you join them on `apim-request-id` = `CorrelationId`[^rlm-short][^rlm-how]. Foundry's logs never contain the end user or the prompt, and they miss some calls (for example 401 and 404 rejections before a model runs, and model router calls, which are logged under a different ID), so bill from the gateway records[^rlm-short]. Learn documents the log categories and the up-to-two-hour delay for a new setting[^diag].

```mermaid
flowchart LR
  APP["App or user"] --> GW["Your gateway<br/>knows the end user"]
  GW -- "Entra identity" --> F["Microsoft Foundry"]
  F -- "response + apim-request-id + usage" --> GW
  GW --> REC["Gateway records<br/>one per call"]
  F -- "diagnostic setting" --> LA["Log Analytics<br/>RequestResponse, AzureOpenAIRequestUsage"]
  REC -- "join on apim-request-id = CorrelationId" --> LA
```

**Log traps.** The usage log's token fields are JSON arrays, not numbers; `RequestResponse` writes two rows per request and much of it isn't inference; and a Claude call through the Responses API writes a second token row under a Microsoft-internal caller, so summing every row overcounts. Keep only your gateway's caller ID, as the guide's "one row per request" query does[^perreq][^claude-dup].

**Agents.** A prompt agent's model calls are logged under whoever called the agent, with your call's `apim-request-id`; a hosted agent's calls are logged under the agent's own identity. Neither row names the agent: per-agent numbers come from the project's Azure Monitor metrics (preview) and from traces[^agents].

## Steps

1. **Confirm logs are arriving** (the guide's Step 4), using the diagnostic setting from the prerequisites[^rlm].
2. **See the provider differences live.** Run the provider findings demo; it makes small calls, creates nothing, and takes about 10 minutes[^providerdemo]:

   ```powershell
   ./Invoke-ProviderMeteringDemo.ps1 -SubscriptionId <subscription-id> `
       -ResourceGroup rg-foundry -AccountName my-foundry
   ```

3. **Review the gateway record** (the guide's Step 5): the fields to record for every call, and where each token count is per API[^rlm-step5].
4. **Run the end-to-end test** (the guide's Step 6). The demo script plays the gateway, calls one model per publisher plus a streamed call, a Responses API call and a call to a missing deployment, then shows Foundry's record of each call and reconciles them[^rlmdemo]:

   ```powershell
   ./docs/Invoke-RequestMeteringDemo.ps1 -SubscriptionId <subscription-id> `
       -ResourceGroup rg-foundry -AccountName my-foundry -WorkspaceId <workspace-guid>
   ```

   Logs take a few minutes to arrive. In a short slot, run it beforehand and rerun it with `-SkipCalls` to show the logs only.
5. **Investigate** any call marked *Tokens differ*, and note the calls that are in the gateway but not in the logs.
6. **Aggregate** usage by end user, project, calling identity or agent with the guide's aggregation queries[^rlm].

## FSI angle

Contoso Bank's internal AI gateway serves Retail Banking, Cards and Wealth from one Foundry resource. The gateway stamps each record with a line-of-business ID and the `apim-request-id`. Each morning the metering team runs the reconciliation query: matched calls confirm the gateway's counts, calls missing from the logs are explained (rejected or routed), and any *Tokens differ* row opens a ticket. Internal audit gets a dedicated workspace with **Log Analytics Reader** only for the metering team, because the logs show who called what[^rlm-step7].

:::note[Coming in the Ignite 2026 update]
The update will show token metrics emitted by an AI gateway policy (`llm-emit-token-metric`, with your own dimensions such as line of business) as a second attribution source next to the inline parser[^emit], and will teach the Unified Model API in API Management as the gateway-side alternative to hand-written provider profiles[^uma]. The default demo model will also change, because the current one is deprecated[^retire].
:::

## Check your understanding

1. Why does billing `TotalTokens − InputTokens` overcharge some reasoning models?

<details><summary>Answer</summary>

Some publishers count reasoning tokens inside `TotalTokens` but outside `OutputTokens`, and Azure billed the `OutputTokens` figure. The residual is a signal of hidden work, not billable output. Price `InputTokens` and `OutputTokens`.

</details>

2. Why should you bill from the gateway's records rather than Foundry's logs?

<details><summary>Answer</summary>

The logs miss some calls (rejections before a model runs, model router calls under a different ID, occasional missing rows) and never show the end user. The gateway sees every call and the user; the logs are an independent check, joined on `apim-request-id`.

</details>

3. A hosted agent's calls disappear from your per-gateway report. Why?

<details><summary>Answer</summary>

Hosted agents call models under their own identity, so a query that keeps only your gateway's caller ID drops them. Add the agent's identity to the filter, or use project metrics and traces for per-agent numbers.

</details>

[^provider]: Repo: [README.md, "Inline metering is provider-shaped"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/README.md#L176-L299)
[^mistakes]: Repo: [README.md, "The three mistakes that cost the most"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/README.md#L94-L156)
[^perreq]: Repo: [README.md, "Per-request records"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/README.md#L512-L725)
[^claude-dup]: Repo: [README.md, "The request log counts Claude's Responses-API calls twice"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/README.md#L386-L420)
[^rlm]: Repo: [docs/request-level-metering.md](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/request-level-metering.md)
[^rlm-short]: Repo: [docs/request-level-metering.md, "The short answer"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/request-level-metering.md#L19-L76)
[^rlm-how]: Repo: [docs/request-level-metering.md, "How it works"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/request-level-metering.md#L78-L111)
[^rlm-step5]: Repo: [docs/request-level-metering.md, Step 5](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/request-level-metering.md#L415-L545)
[^rlm-step7]: Repo: [docs/request-level-metering.md, Step 7](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/request-level-metering.md#L1262-L1376)
[^rlmdemo]: Repo: [docs/Invoke-RequestMeteringDemo.ps1](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/Invoke-RequestMeteringDemo.ps1#L1-L72)
[^providerdemo]: Repo: [Invoke-ProviderMeteringDemo.ps1](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/Invoke-ProviderMeteringDemo.ps1#L1-L92)
[^agents]: Repo: [docs/demo-walkthrough.md, "How agent requests are logged"](https://github.com/dhangerkapil/foundry-usage-metering/blob/658a48dd32fa72f29b4b5cd5c2818fceb667c4bd/docs/demo-walkthrough.md#L596-L618)
[^metrics]: Learn: [Supported metrics for Microsoft.CognitiveServices/accounts](https://learn.microsoft.com/azure/azure-monitor/reference/supported-metrics/microsoft-cognitiveservices-accounts-metrics)
[^diag]: Learn: [Enable diagnostic logging for Microsoft Foundry](https://learn.microsoft.com/azure/foundry/how-to/diagnostic-logging)
[^emit]: Learn: [Emit metrics for consumption of large language model tokens (llm-emit-token-metric)](https://learn.microsoft.com/azure/api-management/llm-emit-token-metric-policy)
[^uma]: Azure Updates: [Generally Available: Unified Model API in Azure API Management](https://azure.microsoft.com/updates?id=580036)
[^retire]: Learn: [Model retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
