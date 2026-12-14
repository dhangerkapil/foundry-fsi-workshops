---
title: "9. KYB entity verification (coming soon)"
sidebar_label: "9. KYB entity verification (coming soon)"
sidebar_position: 9
---

# 9. KYB entity verification (coming soon)

:::info[Needs]
**Azure only**: the same resources as [module 8](./08-web-iq-at-scale.md), plus a Web IQ scope you define.
:::

:::caution[Not in the repo yet]
This lab is planned for the Ignite 2026 update. The pattern, pipeline and commands it builds on exist today in [module 8](./08-web-iq-at-scale.md); the KYB workload class, its fictional dataset and labels do not.
:::

## What it will teach

How to turn the search-then-batch pipeline into a know-your-business (KYB) refresh for commercial clients, on a fictional dataset:

- **Facts per client:** registered legal name, headquarters country and ultimate parent company, each returned as `verified`, `contradicted` or `insufficient_evidence` with a one-sentence finding and citations.
- **Shared searches:** one search per parent company per job, shared by every subsidiary that names it.
- **Trusted sources only:** a Web IQ **scope** that includes official registries and regulators' sites, so evidence comes only from approved domains.
- **People stay out:** queries built only from public entity fields; no individuals, account numbers or amounts.
- **Human review:** contradicted and unsettled records go to an analyst queue, never auto-corrected.

## Why it matters

Bulk verification of public entity facts is a common, costly back-office task in banking. The sample in module 8 shows the mechanics on consumer brands; a fictional KYB dataset makes the same mechanics recognisable to a bank's operations, compliance and data teams without naming real companies.

## How it will work

The repo's pipeline is generic: everything specific to a workload lives in one class (search templates, rules, the JSON schema and how to read statuses), passed to any option's script with `--workload`.[^1] A KYB class will follow the repo's own example of a supplier check, which already verifies a registered name and a parent company:[^1]

```mermaid
flowchart LR
    R["Fictional client records<br/>name, country, claimed parent"] --> P["Plan<br/>registry search per client,<br/>parent search per parent"]
    P --> S["Web IQ with a scope<br/>registries and regulators only"]
    S --> B["No-tools batch<br/>KYB rules, strict schema"]
    B --> Q{"Status"}
    Q -->|"verified"| OK["Record refreshed"]
    Q -->|"contradicted or<br/>insufficient evidence"| A["Analyst queue"]
```

- **Scopes** are named include and exclude lists of URLs, sites, domains and paths for Web Search, News Search and Auto, selected per request with `scopeName`; exclusions take precedence over inclusions.[^2][^3]
- **Auto and Auto Advanced** let Web IQ choose sources and refine a query when the first result isn't enough; the lab will compare them with the hand-built plan on cost and accuracy.[^4]
- **The rules** will be written the way the repo recommends: define every status for every fact, say how to compare legal names and suffixes, say what doesn't count (a minority stake isn't control), and keep facts independent.[^1]

## Planned steps

1. Plan the fictional KYB records with `two_stage.py plan --workload workloads.<module>:<Class> --show-searches` and check that parent searches are shared.
2. Create a Web IQ scope for the approved registry and regulator domains.
3. Run the job with a cost cap, then `evaluate` against the labelled answers.
4. Compare with an Auto or Auto Advanced run, and read every miss.

## FSI angle

Woodgrove Bank's operations team refreshes KYB facts for its fictional commercial portfolio every quarter. Thousands of subsidiaries share a few hundred parents, so most parent searches are shared. Evidence comes only from approved registries; the bank keeps the decision and the citation links, not the page content, and an analyst signs off every contradiction.

## Check your understanding

1. Why does a scope help a KYB job more than a general web search?
2. What should the pipeline do with a record whose parent company comes back `insufficient_evidence`?

<details><summary>Answer</summary>

1. It limits evidence to sources the bank already trusts (official registries and regulators), which reduces wrong matches from unofficial pages and makes the citations defensible in a review.
2. Hold it for an analyst or a second, targeted pass. The repo's guidance is to decide this before going to scale: a second pass, a human queue, or accepted as unknown.

</details>

[^1]: docs/10-adapt-to-your-workload.md: https://github.com/dhangerkapil/batch-web-iq-search-optimization/blob/71bd2027a2921901bdca7019645012212a32b2ca/docs/10-adapt-to-your-workload.md
[^2]: Microsoft Learn, Filter results with Scopes: https://learn.microsoft.com/web-iq/guides/create-scopes
[^3]: Microsoft Learn, Microsoft Web IQ FAQ, "Named search scopes": https://learn.microsoft.com/web-iq/resources/faq
[^4]: Microsoft Learn, Query best practices for Microsoft Web IQ: https://learn.microsoft.com/web-iq/guides/best-practices ; Book of News, "Web IQ now generally available to Azure customers": https://news.microsoft.com/events/ignite/2026/book-of-news/#microsoft-iq-web-iq-now-generally-available-to-azure-customers
