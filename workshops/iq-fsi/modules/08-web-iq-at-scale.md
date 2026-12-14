---
title: "8. Lab: Web IQ at scale"
sidebar_label: "8. Lab: Web IQ at scale"
sidebar_position: 8
---

# 8. Lab: Web IQ at scale (search then batch)

:::info[Needs]
**Azure only.** Steps 1–3 run offline and cost nothing. The live run needs a paid Azure subscription, a Web IQ resource, a Foundry project with a Web IQ connection, and a Global Batch deployment.
:::

## Learning objectives

- Measure how much of a web-grounded batch job's cost is search.
- Plan searches in code, run each unique search once with Web IQ, and submit a batch with no tools.
- Explain the data-protection position of Web IQ before you send it any record fields.

## What you build

A two-stage pipeline from the [batch-web-iq-search-optimization](https://github.com/dhangerkapil/batch-web-iq-search-optimization) repo: stage 1 runs a de-duplicated search plan against Web IQ through a Foundry toolbox; stage 2 submits an Azure OpenAI Global Batch job whose lines carry their own evidence, decision rules and a strict JSON schema, and no tools. The repo's sample checks public facts about consumer brands; [module 9](./09-kyb-entity-verification.md) describes the KYB version for banks.[^1]

## Files it uses

- [option-2-two-stage-web-iq/two_stage.py](https://github.com/dhangerkapil/batch-web-iq-search-optimization/blob/71bd2027a2921901bdca7019645012212a32b2ca/option-2-two-stage-web-iq/two_stage.py), [search_plan.py](https://github.com/dhangerkapil/batch-web-iq-search-optimization/blob/71bd2027a2921901bdca7019645012212a32b2ca/option-2-two-stage-web-iq/search_plan.py), [webiq.py](https://github.com/dhangerkapil/batch-web-iq-search-optimization/blob/71bd2027a2921901bdca7019645012212a32b2ca/option-2-two-stage-web-iq/webiq.py), [toolbox.py](https://github.com/dhangerkapil/batch-web-iq-search-optimization/blob/71bd2027a2921901bdca7019645012212a32b2ca/option-2-two-stage-web-iq/toolbox.py)
- [option-1-bounded-web-search/](https://github.com/dhangerkapil/batch-web-iq-search-optimization/tree/71bd2027a2921901bdca7019645012212a32b2ca/option-1-bounded-web-search): the built-in web search tool with a call cap, for comparison
- [shared/analyze.py](https://github.com/dhangerkapil/batch-web-iq-search-optimization/blob/71bd2027a2921901bdca7019645012212a32b2ca/shared/analyze.py), [shared/settings.toml](https://github.com/dhangerkapil/batch-web-iq-search-optimization/blob/71bd2027a2921901bdca7019645012212a32b2ca/shared/settings.toml), [shared/workloads/brand_owner.py](https://github.com/dhangerkapil/batch-web-iq-search-optimization/blob/71bd2027a2921901bdca7019645012212a32b2ca/shared/workloads/brand_owner.py)
- [evaluation/evaluate.py](https://github.com/dhangerkapil/batch-web-iq-search-optimization/blob/71bd2027a2921901bdca7019645012212a32b2ca/evaluation/evaluate.py) and [evaluation/report.py](https://github.com/dhangerkapil/batch-web-iq-search-optimization/blob/71bd2027a2921901bdca7019645012212a32b2ca/evaluation/report.py)

## How it works

**Separate research from judgment.** A batch line that says "use web search to check this record" asks one model call to research and to judge. When every search can be built from the record's own fields, code can do the research once per unique search, and the model only judges.[^2]

```mermaid
flowchart LR
    R["Records"] --> P["0. Plan<br/>searches from fields,<br/>de-duplicated, forecast"]
    P --> S["1. Search<br/>Web IQ via toolbox,<br/>once per unique search"]
    S --> E["Evidence<br/>job-scoped"]
    E --> B["2. Batch<br/>no tools, rules,<br/>strict JSON schema"]
    B --> O["Decisions<br/>with citations"]
```

**Why it costs less.** On the repo's 23-record sample (31 October 2026 list prices), the lean plan cut cost per 1,000 records from $43.12 to $9.78 on gpt-5.4-mini, about 77% less than model-driven web search, with no loss of accuracy on that set. Three things move: fewer searches (shared facts searched once per job), a lower price per search, and less than half the input tokens.[^1] Treat the numbers as the repo's measurement, not a quote; prices are read live from the Azure Retail Prices API each run.

**Guardrails for unattended runs.** `run` stops before spending if a forecast exceeds `--max-cost`, resumes after an interruption, retries throttled searches and batch lines in up to three rounds, holds records whose searches still fail, and ends with an exit code a scheduler can act on.[^3]

**The data boundary.** Web IQ has no SLA, is excluded from the Data Protection Addendum, and makes no EU Data Boundary or data-residency commitment; its terms restrict storing content. The sample keeps evidence only for one job and deletes it at the end. Web IQ doesn't mask personal data in queries, so build queries only from non-personal fields.[^4][^5]

**Untrusted evidence.** Evidence sits between markers the system prompt calls untrusted data, the batch lines have no tools, and statuses are an enum in a strict schema, so a manipulated page can't make the model call anything.[^4]

## Steps

1. Install and run the offline tests (see [Prerequisites and setup](../prerequisites.md#set-up-the-web-iq-lab)).
2. **Forecast the sample** (calls no model or search service):[^6]

   ```bash
   python option-2-two-stage-web-iq/two_stage.py plan samples/brand-owner/records.jsonl --plan lean --show-searches
   ```

   Try `--plan full`, `--price-model gpt-5.4` or `--max-results` and see how the forecast moves.
3. **Measure your own job** (files stay local): `python shared/analyze.py my-batch-output.jsonl --price-model gpt-5.4-mini`.
4. **Create and test the toolbox** (one billable Web IQ call):[^6]

   ```bash
   az login
   python option-2-two-stage-web-iq/toolbox.py create \
     --project-endpoint https://<foundry-resource>.services.ai.azure.com/api/projects/<project> \
     --name webiq-search --connection <web-iq-connection-name>
   python option-2-two-stage-web-iq/toolbox.py test \
     --project-endpoint https://<foundry-resource>.services.ai.azure.com/api/projects/<project> \
     --name webiq-search
   ```

5. **Run option 2** with a cost cap:[^6]

   ```bash
   python option-2-two-stage-web-iq/two_stage.py run samples/brand-owner/records.jsonl \
     --workdir runs/lean-mini --plan lean \
     --toolbox-url "https://<foundry-resource>.services.ai.azure.com/api/projects/<project>/toolboxes/webiq-search/mcp?api-version=v1" \
     --base-url https://<foundry-resource>.openai.azure.com/openai/v1/ \
     --deployment gpt-5.4-mini-batch --price-model gpt-5.4-mini --max-cost 1
   ```

   Global Batch sets the job time: every run on the sample took 7.1–9.4 minutes. Use the wait to read [06 - Security, privacy and terms](https://github.com/dhangerkapil/batch-web-iq-search-optimization/blob/71bd2027a2921901bdca7019645012212a32b2ca/docs/06-security-privacy-and-terms.md).[^1]
6. **Check quality:** `python evaluation/evaluate.py runs/lean-mini --labels samples/brand-owner/labels.jsonl`.
7. Clean up (see [Prerequisites and setup](../prerequisites.md#clean-up)).

## FSI angle

Woodgrove Bank refreshes KYB data for its commercial clients every quarter: registered name, headquarters country and ultimate parent. Many clients share a parent, so a shared "parent headquarters" search runs once per parent, not once per client. Only public entity fields are searched, never account data or individuals' details, and mismatches go to analysts rather than being corrected automatically. [Module 9](./09-kyb-entity-verification.md) turns this into a lab.

:::note[Coming in the Ignite 2026 update]
- Web IQ is now generally available.[^7] The update will add **Auto and Auto Advanced** as options to compare with the hand-built search plan, and **Scopes** to limit evidence to trusted domains such as official registries.[^8][^9]
- The cost table will be re-measured at current prices, and the docs will list model retirement dates.
- A KYB workload on fictional data becomes the default sample on this site ([module 9](./09-kyb-entity-verification.md)).
:::

## Check your understanding

1. When does search-then-batch **not** fit a workload?
2. Why can stage 2's input-token forecast be exact, but option 1's search cost can't be forecast?
3. What should never go into a Web IQ query in a bank's workload?

<details><summary>Answer</summary>

1. When the right second search depends on what the first one found (multi-hop research), when facts change by the minute, when search isn't most of the cost, or when the fields you search on can't leave your compliance boundary.
2. Stage 2 lines carry their evidence and no tools, so the prompt text is fixed before submission; in option 1 the model decides how many searches to run inside each line.
3. Personal data and anything confidential: customer names of individuals, account numbers, amounts. Web IQ is outside the DPA and doesn't mask personal data, so build queries only from public entity fields.

</details>

[^1]: Search then batch README, introduction and "Results on the sample": https://github.com/dhangerkapil/batch-web-iq-search-optimization/blob/71bd2027a2921901bdca7019645012212a32b2ca/README.md#L1-L40
[^2]: docs/02-the-search-then-batch-pattern.md: https://github.com/dhangerkapil/batch-web-iq-search-optimization/blob/71bd2027a2921901bdca7019645012212a32b2ca/docs/02-the-search-then-batch-pattern.md#L1-L113
[^3]: docs/07-deploy-and-run.md, "5. Run the sample": https://github.com/dhangerkapil/batch-web-iq-search-optimization/blob/71bd2027a2921901bdca7019645012212a32b2ca/docs/07-deploy-and-run.md#L82-L114
[^4]: docs/06-security-privacy-and-terms.md: https://github.com/dhangerkapil/batch-web-iq-search-optimization/blob/71bd2027a2921901bdca7019645012212a32b2ca/docs/06-security-privacy-and-terms.md#L54-L93
[^5]: Microsoft Learn, Microsoft Web IQ FAQ: https://learn.microsoft.com/web-iq/resources/faq
[^6]: docs/07-deploy-and-run.md, steps 2–5: https://github.com/dhangerkapil/batch-web-iq-search-optimization/blob/71bd2027a2921901bdca7019645012212a32b2ca/docs/07-deploy-and-run.md#L31-L114
[^7]: Book of News, "Web IQ now generally available to Azure customers": https://news.microsoft.com/events/ignite/2026/book-of-news/#microsoft-iq-web-iq-now-generally-available-to-azure-customers
[^8]: Microsoft Learn, Query best practices for Microsoft Web IQ (Auto and Auto Advanced): https://learn.microsoft.com/web-iq/guides/best-practices
[^9]: Microsoft Learn, Filter results with Scopes: https://learn.microsoft.com/web-iq/guides/create-scopes
