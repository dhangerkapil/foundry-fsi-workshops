---
title: "5. Redlines and the reviewer workspace"
sidebar_label: "5. Redlines and review"
sidebar_position: 5
---

# 5. Redlines and the reviewer workspace

## Learning objectives

- Describe how the redline suggester produces drafting variants for each affected contract location.
- Use the review workspace to accept, edit, reject or escalate each location independently.
- Read the audit trail and the export bundle, and explain what a downstream process may and may not do with it.

## What you build

Reviewer decisions on several flagged checks, including one multi-location finding, and an exported JSON bundle that carries the approved wording and the audit evidence.[^readme]

**Files used**

- [scaffold/backend/app/agents/redline_prompt.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/agents/redline_prompt.md): drafting rules.
- [scaffold/backend/app/agents/redline_suggester.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/agents/redline_suggester.py): model call and offline templates.
- [scaffold/backend/app/routers/checks.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/routers/checks.py#L522-L620): decision endpoints.
- [scaffold/backend/app/routers/export.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/routers/export.py): the export bundle.
- [scaffold/frontend/components/RedlinePicker.tsx](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/frontend/components/RedlinePicker.tsx) and [ContractViewer.tsx](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/frontend/components/ContractViewer.tsx): the review UI.

## How it works

**Three variants per location.** For a `fail` or `needs_review` check, the suggester proposes exactly three distinct variants, ordered from the most conservative (minimal edit) to the most protective (adds a warranty or remedy). Each must be drop-in contract prose anchored to the actual commitment, with a one-line rationale. The prompt states that the model only suggests, the reviewer finalizes, and no tracked-changes markup is generated.[^redlineprompt] The variant count is fixed at three in the settings.[^config] Offline, the suggester returns templated variants so the screens still work.[^redline]

**Multi-location findings.** One commitment can touch a definition and an operative clause. With `MULTI_LOCATION_REVIEW=true` (the default), each affected location gets its own variants and its own decision.[^envexample][^readme]

**The workspace.** It has three areas: the review queue with metrics and filters (verdict, worksheet, response type, confidence); the requirement and AI analysis with reasoning, evidence and variants; and the contract viewer that jumps to and highlights the cited `p-N` or `tbl-N` block.[^readme]

**Four decisions.** Accept a suggestion, edit and save reviewer-authored wording, reject all wording, or escalate. Accept and edit put approved language in the export; reject and escalate export `accepted_redline: null`. No action edits the Word document or changes the original AI verdict.[^readme] The API exposes a check-level decision and a per-location decision (`PATCH /checks/{check_id}/targets/{paragraph_id}/decision`).[^checks]

**Who decided, and when.** In Azure the reviewer identity comes from the validated Microsoft Entra token; locally an explicit `DEV_USER` bypass is used and must never be set in Azure.[^arch] The database keeps immutable audit transitions, readable through `GET /audit`.[^arch][^audit]

**The export is a handoff, not a document.** `GET /export/{run_id}` returns the run summary, one result per completed commitment, primary and related citation IDs, all retrieved paragraph IDs, table discrepancies, independent target decisions, and accepted or edited language. Final tracked-changes generation is deliberately left to a separately controlled process.[^readme]

```mermaid
stateDiagram-v2
  [*] --> Flagged: fail or needs_review
  Flagged --> Accepted: accept variant
  Flagged --> Edited: edit and save
  Flagged --> Rejected: reject all
  Flagged --> Escalated: escalate
  Accepted --> Export: approved language
  Edited --> Export: reviewer wording
  Rejected --> Export: accepted_redline = null
  Escalated --> Export: accepted_redline = null
```

## Steps

1. With the backend and front end running (local or live), open a run in the workspace at `http://localhost:3000`.[^quickstart]
2. Filter the queue to `fail`. Open a check, click the citation, and read the highlighted block before you look at the variants. The README says a reviewer should not accept a flagged result without checking the cited source language.[^readme]
3. Accept the most conservative variant for one location. For a second check, edit a variant and save your own wording.
4. Find a check with more than one affected location. Decide each location differently, for example accept one and escalate the other.
5. Reject one location and escalate another on a different check.
6. Open `http://localhost:8000/docs`, call `GET /audit`, and find your decisions.[^audit]
7. Download the export (or call `GET /export/{run_id}`) and confirm that the rejected and escalated locations show `accepted_redline: null` and that edited wording appears as you typed it.[^readme]

## FSI angle

**Fabrikam Capital** (fictional) requires every outsourcing agreement to give it audit and access rights. In a draft, the right appears in the definitions ("Audit Rights") but the operative clause limits audits to once a year with 60 days' notice, which conflicts with the control matrix. The finding affects two locations. The vendor-risk analyst accepts the conservative variant for the definition, escalates the operative clause to legal, and the export records both decisions, who made them and when, ready for the third-party risk file.

:::note[Coming in the Ignite 2026 update]
The update will capture reviewer decisions as human annotations on traces in Microsoft Foundry (preview), so expert judgments can feed golden datasets and evaluations.[^upd-annotation] It will also add guardrails for prompt-injection text hidden in uploaded agreements, using the updated Guardrails experience (preview).[^upd-guardrails]
:::

## Check your understanding

1. Which decisions put language into the export, and which do not?

   <details><summary>Answer</summary>Accept and edit put approved language in the export. Reject and escalate export <code>accepted_redline: null</code>.</details>

2. Why does the system not produce a tracked-changes Word document?

   <details><summary>Answer</summary>The design keeps final document generation and approval in a separately governed process. The export is an audited handoff; nothing edits the source DOCX automatically.</details>

3. Where does the reviewer's identity come from in an Azure deployment?

   <details><summary>Answer</summary>From the validated Microsoft Entra token. The local <code>DEV_USER</code> bypass must not be configured in Azure.</details>

[^readme]: Repo README: [README.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/README.md)
[^quickstart]: Repo quickstart: [QUICKSTART.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/QUICKSTART.md)
[^redlineprompt]: Repo redline prompt: [scaffold/backend/app/agents/redline_prompt.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/agents/redline_prompt.md)
[^redline]: Repo redline suggester: [scaffold/backend/app/agents/redline_suggester.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/agents/redline_suggester.py#L1-L7)
[^config]: Repo settings: [scaffold/backend/app/config.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/config.py)
[^envexample]: Repo backend settings template: [scaffold/backend/.env.example](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/.env.example)
[^checks]: Repo checks router: [scaffold/backend/app/routers/checks.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/routers/checks.py#L522-L620)
[^arch]: Repo architecture, "Security model" and "Data stores": [docs/architecture.md](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/docs/architecture.md)
[^audit]: Repo audit router: [scaffold/backend/app/routers/audit.py](https://github.com/dhangerkapil/ai-agents-contract-review-evidence-grounded/blob/0addc8a09e153955e4d1c783fac20cd96ec7d6ac/scaffold/backend/app/routers/audit.py)
[^upd-annotation]: Azure Updates, [Public Preview: Human annotation for agent evaluations in Microsoft Foundry](https://azure.microsoft.com/updates?id=581358)
[^upd-guardrails]: Azure Updates, [Public Preview: Updated Guardrails experience in Microsoft Foundry](https://azure.microsoft.com/updates?id=581338)
