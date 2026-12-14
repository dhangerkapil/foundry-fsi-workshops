---
title: "04 Documents and citations"
sidebar_label: "04 Documents and citations"
sidebar_position: 4
---

# 04 Documents and citations

**Duration:** 85 minutes · **Notebooks:** 14–17 · **SDK:** `anthropic` · **Runs:** your machine, against the Foundry inference endpoint[^1]

## Learning objectives

1. Send a base64 image to Claude on Foundry and record the stop reason and cost.
2. Attempt a PDF document block and treat the endpoint's answer, success or error, as compatibility evidence.
3. Enable native citations on a document block and read the structured citation fields.
4. Probe search-result content blocks where the documentation was unresolved, and record what the endpoint does.[^2]

## What you build

Evidence for which document features work on your Azure-hosted deployment, and a cited summary of a filing excerpt whose every sentence traces to source text.

## Notebooks and files

| Notebook | What it covers | Time |
| --- | --- | --- |
| [14-vision-and-images.ipynb](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/04-documents-and-citations/14-vision-and-images.ipynb) | Base64 image input | 20 min |
| [15-pdf-documents.ipynb](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/04-documents-and-citations/15-pdf-documents.ipynb) | PDF document blocks, probed | 20 min |
| [16-citations.ipynb](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/04-documents-and-citations/16-citations.ipynb) | Native citations over a filing excerpt | 25 min |
| [17-search-result-blocks.ipynb](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/04-documents-and-citations/17-search-result-blocks.ipynb) | Search-result blocks compatibility probe | 20 min |

Concept background: [docs/05-documents-and-citations.md](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/docs/05-documents-and-citations.md). Capability status lives in [config/compatibility.yaml](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/config/compatibility.yaml).

## How it works

**Check the matrix, then probe.** Each notebook starts by reading the capability's row in the repo's compatibility matrix, then runs a live call. Document features are exactly the class of feature that differs by hosting version, so the repo refuses to claim support from memory.[^3]

**Images and PDFs.** Azure-hosted deployments accept only base64-encoded or URL-based images, and PDFs are provided as base64 or URL. The Files API, which lets you reference an uploaded `file_id`, is available only on Anthropic-hosted deployments.[^4] The image in notebook 14 and the PDF in notebook 15 are generated locally, so nothing binary ships in the repo.[^5]

**Native citations.** With `citations` enabled on a document block, Claude returns citation structures with cited text and source location as structured fields. The repo prefers them to manual quote checks for source anchoring, while keeping a manual quote audit in evaluation, because citations don't prove a summary is complete or balanced.[^6]

**Citations and strict structure don't mix.** The repo's matrix marks structured outputs combined with citations as unavailable, because the formats conflict. Use a two-pass pattern: cite first, then structure.[^6]

```mermaid
flowchart LR
    D["Filing excerpt<br/>document block, citations on"] --> P1["Pass 1: cited summary"]
    P1 --> P2["Pass 2: structure into JSON"]
    P2 --> A["Audit: quotes exist in source"]
```

**Search-result blocks.** When the repo was validated, sources disagreed on whether `search_result` content blocks work on Azure-hosted Claude, so notebook 17 probes the endpoint with a string `source`, a required `title` and `content` as an array of text blocks, and records the outcome.[^7]

## Steps

1. Run `14-vision-and-images.ipynb`: generate a synthetic PNG, send it base64, and record `stop_reason` and cost.
2. Run `15-pdf-documents.ipynb`: generate a tiny PDF and attempt a document block. If the endpoint rejects it, record the error; the workaround is to pre-extract text or send pages as images.
3. Run `16-citations.ipynb`: enable citations on a synthetic 10-K excerpt and print the citation structures your downstream code will consume.
4. Run `17-search-result-blocks.ipynb`: send search-result blocks and record the observed behaviour as evidence.[^2]

## FSI angle

Fabrikam Insurance receives claim packets with a policy PDF, scanned forms and photos of damage. Before designing an intake workflow, the team proves which inputs the Azure-hosted deployment accepts. For underwriting notes, every sentence of the summary must cite the policy wording it relies on, and the cited summary is turned into the claim system's JSON in a second pass.

:::note[Coming in the Ignite 2026 update]
- Microsoft Learn now lists search-result content blocks under Citations for Claude in Foundry.[^4] The update will re-run notebook 17 and record search-result blocks as supported if the live probe agrees.
- PDF and image notebooks will be re-run against the 5.5 models, which support high-resolution image input.[^4]
- A second scenario will check earnings-call citations for Contoso Capital.
:::

## Check your understanding

1. Your design references uploaded files by `file_id`. What happens on an Azure-hosted deployment?

   <details><summary>Answer</summary>

   The Files API is available only on Anthropic-hosted deployments. On Azure-hosted deployments, send images and PDFs as base64 or URL.

   </details>

2. You need both native citations and a strict JSON schema. What pattern does the module recommend?

   <details><summary>Answer</summary>

   Two passes: generate the cited answer first, then convert it to structured output in a second call, and audit that the cited quotes exist in the source.

   </details>

3. Why does the module treat a `400` from the PDF probe as a useful result?

   <details><summary>Answer</summary>

   Because the goal is evidence of what the endpoint supports today. A recorded rejection tells the design team to pre-extract text or convert pages to images before they build on an assumption.

   </details>

[^1]: Repo [04-documents-and-citations/README.md](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/04-documents-and-citations/README.md).
[^2]: Repo notebook sources in [notebooks_src/04-documents-and-citations/](https://github.com/dhangerkapil/foundry-claude-workshop/tree/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/04-documents-and-citations).
[^3]: Repo [notebooks_src/04-documents-and-citations/15-pdf-documents.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/04-documents-and-citations/15-pdf-documents.py) (Matrix check).
[^4]: Microsoft Learn, [Claude models in Microsoft Foundry: Capabilities and advanced features](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/claude-models#capabilities-and-advanced-features).
[^5]: Repo [notebooks_src/04-documents-and-citations/14-vision-and-images.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/04-documents-and-citations/14-vision-and-images.py).
[^6]: Repo [notebooks_src/04-documents-and-citations/16-citations.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/04-documents-and-citations/16-citations.py).
[^7]: Repo [notebooks_src/04-documents-and-citations/17-search-result-blocks.py](https://github.com/dhangerkapil/foundry-claude-workshop/blob/738cc96ff0cab097268df1c28cc4c6bea5ddf85a/notebooks_src/04-documents-and-citations/17-search-result-blocks.py).
