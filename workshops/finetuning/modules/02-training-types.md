---
title: "M2: Training types and where they run"
sidebar_label: "M2 Training types"
sidebar_position: 2
---

# M2: Training types and where they run

**Format:** talk and diagrams · **Duration:** 60 minutes (Day 1) · **Level:** 100–200[^m2]

## Learning objectives

- Walk the decision tree from "should we train?" to "where do we host it?"
- Explain SFT, DPO, RFT, distillation and Programmed Training, each with an FSI example.
- Choose a training type and a deployment option, knowing what each means for cost and data location.
- Pick a model lane: open-weight, preview open-weight, MAI, Programmed Training or legacy OpenAI.

## What you build

No cloud resources. You run the Lab 5 serving-cost calculator once offline, and match a saved training-job record to the model-lanes table.

**Files used:** `docs/concepts/02-training-types-and-where-they-run.md`, `labs/lab05/serving_costs.py`, and a saved Lab 4 job status record in the workshop repository.

## How it works

**Two training approaches.** Microsoft Foundry offers **Managed Training**, where you "submit data and settings; Foundry runs the training job", and **Programmed Training (preview)**, where you "write a Python loop; Foundry executes training and sampling operations." Both use Foundry-managed infrastructure, so you don't provision training GPUs.[^ft-overview]

**Three Managed Training methods.**[^ft-overview]

| Method | Training signal | When it fits | FSI example in the workshop |
|---|---|---|---|
| SFT (supervised fine-tuning) | Prompts and desired responses, one JSONL conversation per line[^sft] | You can demonstrate the behavior | Labs 0–3: extract dispute fields to JSON; code a complaint |
| DPO (direct preference optimization) | Preferred and rejected responses to the same input[^dpo] | Quality depends on preferences such as tone | Complaint-reply tone (discussion only; replies stay with people) |
| RFT (reinforcement fine-tuning) | Prompts plus a grader that scores generated responses[^rft] | Many answers are possible and you can score them reliably | Lab 4 unit-test grader; Lab 2 exact-code grader |

A **grader** is the reward function: string comparison, text similarity, model grader, Python grader or multi-grader.[^rft] **Distillation** uses a larger "teacher" model's outputs as SFT data; the workshop discusses it but generates its own labels in code.[^m2]

**Training types** decide where training runs and what you pay:[^ft-overview]

| Training type | What Learn says | What it means for an FSI team |
|---|---|---|
| Standard | Training stays in the resource's region with data-residency guarantees | Strongest residency; not offered for the open-weight or MAI models used here |
| Data zone | "Only the US data zone is currently supported" | US teams can keep training in the US zone |
| Global | "Data and weights are copied to the region where training occurs" | Cheaper; needs a residency decision for real data |
| Developer | Idle capacity, may be preempted; no data-residency guarantee | Cheapest; for experiments |

SFT and DPO are billed by tokens times epochs; RFT is billed by training time, plus any model-grader tokens.[^cost]

**Deployment options.** A tuned model is served either **serverless** (Foundry hosts it; per-token billing, plus an hourly hosting fee for Standard and Global Standard tuned models) or on **Managed Compute** (dedicated GPUs billed hourly per accelerator, with LoRA adapters in preview).[^ft-overview][^mc][^cost] The serverless **Developer** deployment has "no hourly hosting fee or data-residency guarantee. For evaluation only; lasts 24 hours and has no availability SLA."[^ft-overview]

```mermaid
flowchart TD
  S([Measured gap remains]) --> Q1{Training from scratch?}
  Q1 -- Yes --> INF[Azure AI infrastructure: out of scope]
  Q1 -- No --> Q2{Managed Training supports the model and method?}
  Q2 -- Yes --> Q3{Training location and data handling acceptable?}
  Q3 -- Yes --> MT[Managed Training: SFT, DPO or RFT]
  Q3 -- No --> INF
  Q2 -- No --> Q4{"Programmed Training (preview) fits?"}
  Q4 -- Yes --> PT[Programmed Training]
  Q4 -- No --> INF
  MT --> H{Hosting}
  PT --> H
  H --> H1[Serverless: Global Standard, Data Zone, Standard, Developer]
  H --> H2["Managed Compute + LoRA adapters (preview)"]
```

**Model lanes.** Learn's supported-models table is the source of truth; the workshop groups it into lanes:[^ft-overview][^m2]

- **Open-weight, GA for fine-tuning:** gpt-oss-20b (workshop default), Qwen3-32B, Llama-3.3-70B-Instruct. SFT; Data zone and Global training; tuned model serves on Global Standard only.
- **Open-weight, preview:** gpt-oss-120b, Qwen3.8-27B, Qwen3.6-35B-A3B, Muse-Glimmer-30B. SFT and RFT; Global and Developer training; served on Managed Compute only, also supported by Programmed Training.
- **MAI:** MAI-Code-1.1-Flash (preview), RFT only, Global or Developer training, Global Standard serving.
- **Legacy OpenAI:** gpt-4.1 family, gpt-4o, gpt-4o-mini, o4-mini, on retirement schedules; taught as an optional appendix with dates.[^retire]

## Steps

1. Walk the decision tree and the tables in M2.
2. **Try it 1:** run the serving-cost calculator offline:

   ```powershell
   .\.venv\Scripts\python.exe labs/lab05/serving_costs.py --items 100000 --input-tokens 1500 --output-tokens 150
   ```

   With the repository's dated list-price rate card, a tuned gpt-oss-20b on Global Standard totals about USD 234 a month at 100,000 requests (mostly hourly hosting), against about USD 2,883.50 for one dedicated A100 on Managed Compute; the break-even is around 17.8 million requests. These are illustrative list prices from the file, not quotes.[^m2]
3. **Try it 2:** open a saved Lab 4 training-status record and find `base_model`, `trainingType` and `status` (MAI-Code-1.1-Flash, `developerTier`, `succeeded`).
4. Answer the self-check questions.

## FSI angle

**Fabrikam Insurance** (UK branch) wants to tune gpt-oss-20b on claims notes. The model trains only on the US Data zone or Global, and its tuned deployment is Global Standard, where "custom model weights might temporarily be stored outside the resource's geography."[^ft-overview] Neither guarantees that data stays in the UK. Fabrikam therefore uses synthetic data in the workshop and takes the residency question to its data-protection team before any real data.

:::note[Coming in the Ignite 2026 update]
Managed Compute is now generally available for serving open models, with Global and US or EU Data Zone deployments; adapter serving on Managed Compute remains a preview capability.[^mcga][^ft-overview] The update will refresh the dated model-lane table, re-check preview naming for Programmed Training (Ignite sessions also use the name "Interactive training"[^ltg1183]), and re-check the adapter API version before publication.
:::

## Check your understanding

1. A UK bank wants fine-tuning with no data leaving the UK. Which training types rule themselves out for gpt-oss-20b?

<details><summary>Answer</summary>

gpt-oss-20b trains only on Data zone (US only today) or Global, which copies data and weights to where training runs. Neither guarantees UK residency, so use synthetic data in the workshop and agree a residency approach before real data.

</details>

2. Your RFT adapter on gpt-oss-120b is ready. Can you deploy it on serverless Global Standard?

<details><summary>Answer</summary>

No. Preview open-weight models serve only on Managed Compute, as LoRA adapters on a compatible target deployment.

</details>

3. Why is a Developer deployment good for evaluating a tuned model but poor for an MVP?

<details><summary>Answer</summary>

It has no hourly hosting fee, but it lasts only 24 hours and has no availability SLA or data-residency guarantee.

</details>

[^m2]: Workshop repository, [`docs/concepts/02-training-types-and-where-they-run.md`](https://github.com/dhangerkapil/foundry-compute-finetuning/blob/8f1e51dc1040f1b9138317bfd23341af7e8b332f/docs/concepts/02-training-types-and-where-they-run.md).
[^ft-overview]: Microsoft Learn, Training in Microsoft Foundry (approaches, methods, training types, deployment options, supported models): https://learn.microsoft.com/azure/foundry/fine-tuning/overview
[^sft]: Microsoft Learn, Fine-tune a model with supervised fine-tuning: https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning
[^dpo]: Microsoft Learn, Fine-tune a model with direct preference optimization: https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning-direct-preference-optimization
[^rft]: Microsoft Learn, Fine-tune a model with reinforcement fine-tuning: https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning
[^cost]: Microsoft Learn, Manage fine-tuning costs in Microsoft Foundry: https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management
[^mc]: Microsoft Learn, Managed compute in Microsoft Foundry: https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview
[^retire]: Microsoft Learn, Model retirement schedule: https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule
[^mcga]: Microsoft Foundry Blog, Serve open models in production with Foundry Managed Compute: https://devblogs.microsoft.com/foundry/managed-compute-ga/
[^ltg1183]: Ignite 2026 session LTG1183, "Interactive training: Own the loop, not the GPUs": https://ignite.microsoft.com/en-US/sessions/LTG1183
