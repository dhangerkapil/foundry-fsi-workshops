---
title: Agenda
sidebar_position: 2
---

# Agenda

The core workshop runs in a half day and needs no Azure resources for the first two modules: the repo's local mode uses SQLite and deterministic fallbacks when the Foundry and Azure AI Search endpoints are empty.[^quickstart] Modules 3 and 4 need a Microsoft Foundry project with chat and embedding deployments and an Azure AI Search service; a shared instructor environment works well. The 1-day variant adds the full Azure deployment, which the repo documents as a manual sequence of about eight steps.[^quickstart]

## Half-day delivery (about 4 hours)

| Day | Time block | Module | Format | Duration |
|---|---|---|---|---|
| 1 | 0:00–0:15 | Welcome and [prerequisites check](./prerequisites.md) | Talk | 15 min |
| 1 | 0:15–0:30 | [1. Commitments, citations and human decisions](./modules/01-commitments-and-citations.md) | Talk | 15 min |
| 1 | 0:30–1:00 | [2. Run the review locally](./modules/02-run-locally.md) | Lab | 30 min |
| 1 | 1:00–2:00 | [3. Ground retrieval with Foundry IQ](./modules/03-foundry-iq-retrieval.md) | Talk and lab | 60 min |
| 1 | 2:00–2:15 | Break | — | 15 min |
| 1 | 2:15–3:00 | [4. Verify with citations](./modules/04-verify-with-citations.md) | Talk and lab | 45 min |
| 1 | 3:00–3:30 | [5. Redlines and the reviewer workspace](./modules/05-redlines-and-review.md) | Lab | 30 min |
| 1 | 3:30–3:50 | [6. Evaluate detection, language and retrieval](./modules/06-evaluate.md) | Lab | 20 min |
| 1 | 3:50–4:00 | [9. Clean-up and production decisions](./modules/09-production-decisions.md) | Discussion | 10 min |

If attendees cannot get Azure access, run modules 3 and 4 as an instructor demo against a shared environment, and let attendees use the repo's `POST /query` diagnostics endpoint in local (lexical) mode to see the same passage shape.[^retrievalapi]

## 1-day delivery (about 7 hours)

| Day | Time block | Module | Format | Duration |
|---|---|---|---|---|
| 1 | 0:00–0:20 | Welcome and [prerequisites check](./prerequisites.md) | Talk | 20 min |
| 1 | 0:20–0:40 | [1. Commitments, citations and human decisions](./modules/01-commitments-and-citations.md) | Talk | 20 min |
| 1 | 0:40–1:15 | [2. Run the review locally](./modules/02-run-locally.md) | Lab | 35 min |
| 1 | 1:15–2:15 | [3. Ground retrieval with Foundry IQ](./modules/03-foundry-iq-retrieval.md) | Talk and lab | 60 min |
| 1 | 2:15–2:30 | Break | — | 15 min |
| 1 | 2:30–3:15 | [4. Verify with citations](./modules/04-verify-with-citations.md) | Talk and lab | 45 min |
| 1 | 3:15–3:45 | [5. Redlines and the reviewer workspace](./modules/05-redlines-and-review.md) | Lab | 30 min |
| 1 | 3:45–4:30 | Lunch | — | 45 min |
| 1 | 4:30–5:00 | [6. Evaluate detection, language and retrieval](./modules/06-evaluate.md) | Lab | 30 min |
| 1 | 5:00–6:30 | [7. Deploy to Azure](./modules/07-deploy-to-azure.md) | Lab | 90 min |
| 1 | 6:30–6:45 | [8. Content Understanding extraction (coming soon)](./modules/08-content-understanding-extraction.md) | Discussion | 15 min |
| 1 | 6:45–7:00 | [9. Clean-up and production decisions](./modules/09-production-decisions.md) | Discussion | 15 min |

## Delivery notes

- Run the local setup script before the session; the first install downloads Python and Node dependencies and can take several minutes.[^quickstart]
- Module 7 needs permissions to create Container Apps, Azure SQL, Storage, Functions, managed identities, role assignments and Microsoft Entra app registrations. Many attendees will not have them; plan it as an instructor-led walkthrough or for a team that owns a sandbox subscription.[^quickstart]
- Module 8 is a preview of planned content. Until it ships, use it as a design discussion and point attendees to the [LAB664 lab guide](/labs/w3-lab664-content-understanding).
- See the site's [delivery guide](/docs/delivery-guide) for room set-up and environment tips.

[^quickstart]: Repo quickstart: [QUICKSTART.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/QUICKSTART.md)
[^retrievalapi]: Repo retrieval router: [scaffold/backend/app/routers/retrieval.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/routers/retrieval.py)
