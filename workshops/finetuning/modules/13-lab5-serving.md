---
title: "Lab 5: Serving choices and the cost break-even"
sidebar_label: "Lab 5 Serving"
sidebar_position: 13
---

# Lab 5: Serving choices and the cost break-even

**Format:** hands-on and demo · **Duration:** 60 minutes (Day 2) · **Track:** both tracks[^lab05]

## Learning objectives

- Call a deployment with no fine-tuning from code, and know that the same code calls serverless, Managed Compute and adapter deployments.
- Explain when a **Developer deployment** is the cheapest way to score a tuned model, and when it is the wrong choice.
- Compare per-token **serverless** billing with per-GPU-hour **Managed Compute** billing and find the **break-even** volume.
- Check Managed Compute quota and the LoRA adapter route before you deploy anything.
- Finish with no deployment you created still running.

## What you build

A serving decision for one workload: the cheapest route at your volume, the break-even and its assumptions, and a quota check, all from saved receipts and a local calculator. Training a model is only half the decision; serving runs every day after training ends, so it usually sets the running cost.[^lab05]

**Files used (workshop repository):** notebook `labs/lab05/lab05_serving_choices.ipynb`; calculator `labs/lab05/serving_costs.py` (`serverless_cost()`, `developer_cost()`, `managed_compute_cost()`, `break_even_items()`, `required_instances()`); code call `labs/lab05/call_base.py`; read-only checks `labs/lab05/check_v4.py` and `labs/lab05/check_adapter_source.py`; portal captures in `docs/images/lab05/`.

## How it works

**Two ways to serve a tuned model.** Serverless: Foundry runs the model and you pay per input and output token; a tuned model on Standard, Data Zone Standard or Global Standard also pays an hourly hosting fee while it is deployed. Managed Compute: dedicated GPUs run an open-weight base model, plus optional LoRA adapters (preview); you pay per GPU per hour whether or not traffic arrives.[^ft-overview][^mc] Managed Compute is now generally available for serving open models; adapter serving remains preview.[^mcga][^adapter]

```mermaid
flowchart LR
  M[Base or tuned model] --> Q{Serving route}
  Q -->|per token| S[Serverless: Global Standard or Developer]
  Q -->|per GPU-hour| MC[Managed Compute: dedicated GPUs]
  S --> SC[Items x token cost, plus hosting hours for a tuned model]
  MC --> MCC[GPUs x instances x hours x rate]
  MC --> L[Optional LoRA target: adapters share its GPUs]
  SC --> BE[Break-even volume]
  MCC --> BE
```

**Design choices.**[^lab05]

- **Serverless at workshop volumes,** because one dedicated A100 costs USD 2,883.50 for a 730-hour month.
- **Developer deployment for a one-off evaluation, where supported.** It has no hourly hosting fee but lasts 24 hours with no SLA, so it is wrong for an MVP. Tuned `gpt-oss-20b` is Global Standard only.[^ft-overview]
- **Read-only quota and adapter checks first,** because Managed Compute bills from the moment it is deployed.

**What the saved evidence shows.** All prices are dated East US 2 retail estimates from 10 December 2026, not an invoice.[^lab05]

- **A base call.** Three messages to an untuned `gpt-oss-120b` serverless deployment used 355 input and 328 output tokens, about USD 0.00025; output tokens include reasoning.
- **One evaluation day.** Scoring 500 items of 1,500 input and 150 output tokens costs USD 0.075 in tokens. A Developer deployment adds nothing; a Global Standard tuned deployment adds USD 7.20 of hosting for 24 hours.
- **The break-even.** With tuned `gpt-oss-20b` at USD 0.07 and USD 0.30 per million input and output tokens plus USD 0.30 an hour hosting, and an A100 at USD 3.95 per GPU-hour:

| Items per month | Tuned gpt-oss-20b, Global Standard | One A100, Global Managed Compute | Cheaper |
|---:|---:|---:|---|
| 1,000,000 | USD 369.00 | USD 2,883.50 | Serverless |
| 10,000,000 | USD 1,719.00 | USD 2,883.50 | Serverless |
| 20,000,000 | USD 3,219.00 | USD 2,883.50 | Managed Compute |

The full-month break-even is about 17.8 million items. If the A100 runs only 176 hours a month (8 hours on 22 working days), it costs USD 695.20, and the break-even falls to about 4.3 million items if the serverless deployment is also deleted each evening, or about 3.2 million if it stays deployed all month. The calculator does not know one instance's throughput; measure that on your own traffic.[^lab05]

- **Quota.** The project had Global Managed Compute quota of 8 GPUs each for A100, H100, H200 and MI300X, with one A100 in use, and US Data Zone quota of 0 for every type. Quota is counted in GPUs, separate from VM and token quota.[^lab05][^mc]
- **The adapter route, once.** A 10-step partial checkpoint from a cancelled RFT job was served as an adapter on a LoRA-enabled `gpt-oss-120b` target on 2 x H100, called once with no quality claim, and deleted; it cost about USD 7.32 of GPU time. Adapter deployments have no separate price; the target's GPUs are billed. Multi-LoRA serving was not tested and is UNVERIFIED.[^lab05][^adapter][^lora]

## Steps

The notebook starts with `RUN_CLOUD = False` and reads saved receipts.

1. **Check the calculator offline:**

   ```powershell
   .\.venv\Scripts\python.exe -m pytest labs/lab05/tests -q
   ```

2. **Find a deployment with no fine-tuning** in the portal under **Build**, **Models**, **Deployments**, on the **Serverless** and **Managed-compute** tabs.
3. **Call it from code** (optional; uses your own deployment and costs a fraction of a cent):

   ```powershell
   .\.venv\Scripts\python.exe labs/lab05/call_base.py --deployment <untuned-deployment-name>
   ```

4. **Price one evaluation day** with notebook step 2 (Developer versus Global Standard).
5. **Find your break-even** with your own token counts:

   ```powershell
   .\.venv\Scripts\python.exe labs/lab05/serving_costs.py --items 100000 --input-tokens 1500 --output-tokens 150
   ```

6. **Check quota and the adapter route** (read-only, no cost):

   ```powershell
   .\.venv\Scripts\python.exe labs/lab05/check_v4.py --out outputs/lab05/v4.json
   .\.venv\Scripts\python.exe labs/lab05/check_adapter_source.py --out outputs/lab05/adapter-source.json
   ```

7. **Clean up and self-check.** Delete any deployment you created, adapters before their target. An idle GPU deployment keeps billing.

## FSI angle

**Contoso Payments** plans to serve its tuned dispute extractor at about 10,000 cases a month. At that volume, per-token serving costs a few hundred dollars a month while one dedicated A100 costs nearly USD 2,900, so Contoso chooses serverless and deletes evaluation deployments the day scoring ends. Contoso's EU card business needs data to stay in the EU, so its platform team requests Data Zone Managed Compute quota, which was 0 in the build project, before planning any EU serving.

:::note[Coming in the Ignite 2026 update]
The update will extend this lab with **model router using your own deployments** (preview).[^router] Learn describes how, after model router picks a model, it serves the request from your own deployment of that exact model in the same resource, and lists the requirement that the deployment's model name and version match an entry in the router's supported-models table.[^router-cfg] Whether a fine-tuned deployment can serve routed traffic, for example a tuned extractor with a larger model as fallback, is **unverified**; the update will test it before teaching it.
:::

## Check your understanding

1. Your tuned model will score a 500-item test set once. Which deployment costs least, and what do you check first?

<details><summary>Answer</summary>

A Developer deployment, with no hourly hosting fee, if the model supports it. Check the supported-models table first; tuned `gpt-oss-20b` is Global Standard only, so delete that deployment as soon as scoring ends.

</details>

2. Your team sends 2 million requests a month at 1,500 input and 150 output tokens. Which option is cheaper, and what could change the answer?

<details><summary>Answer</summary>

Serverless, at the default rates and a full month of A100 time. Running the GPU only during working hours, needing a model that only Managed Compute serves, or measured throughput could change it.

</details>

3. Your MVP's data must stay in the EU. Which Managed Compute scope do you request, and what does the saved quota check say?

<details><summary>Answer</summary>

Data Zone Managed Compute in the EU data zone, which follows the Foundry account's region. The build project had 0 Data Zone quota, so request it first.

</details>

[^lab05]: Workshop repository, [`docs/labs/lab05.md`](https://github.com/dhangerkapil/foundry-compute-finetuning/blob/8f1e51dc1040f1b9138317bfd23341af7e8b332f/docs/labs/lab05.md).
[^ft-overview]: Microsoft Learn, Training in Microsoft Foundry (deployment options, supported models): https://learn.microsoft.com/azure/foundry/fine-tuning/overview
[^mc]: Microsoft Learn, Managed compute in Microsoft Foundry: https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview
[^mcga]: Microsoft Foundry Blog, Serve open models in production with Foundry Managed Compute (20 Nov 2026): https://devblogs.microsoft.com/foundry/managed-compute-ga/
[^adapter]: Microsoft Learn, Adapter deployments for managed compute: https://learn.microsoft.com/azure/foundry/concepts/adapter-deployment-overview
[^lora]: Microsoft Learn, Deploy fine-tuned LoRA adapters to managed compute (preview): https://learn.microsoft.com/azure/foundry/how-to/deploy-lora-managed-compute
[^router]: Azure Updates, Public Preview: Use your model deployments with model router in Microsoft Foundry: https://azure.microsoft.com/updates?id=581388
[^router-cfg]: Microsoft Learn, Deploy and configure model router (use your own deployments for routed requests): https://learn.microsoft.com/azure/foundry/openai/how-to/model-router-configure#use-your-own-deployments-for-routed-requests
