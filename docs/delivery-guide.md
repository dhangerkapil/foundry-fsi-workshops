---
title: Delivering a workshop
sidebar_position: 3
---

This guide is for the person who runs one of these workshops for a customer team: a solution engineer, partner or internal enablement lead. It covers formats, pre-work, roles, timing, what to do when quota or regions fail, data rules, feedback, and a checklist for the week before.

Each workshop has its own **Agenda** and **Prerequisites and setup** pages. Use this guide together with them.

## Pick a format

| Format | Good for | Workshops that fit |
| --- | --- | --- |
| **Half day** (3–4 hours) | A focused topic for one team, or an executive-plus-architect session with one hands-on module | Grounded Document Agents; Operate and Govern Foundry (half-day variant) |
| **1 day** | One scenario built end to end, with time for questions and a short design discussion | Microsoft IQ for Financial Services; Agentic Payments and Decisioning; Operate and Govern Foundry (full day) |
| **2 days** | Platform onboarding for an engineering team, with evaluation and operations on day 2 | Agentic AI Immersion; Claude on Microsoft Foundry; Fine-tuning and Model Customization (optional day 3) |
| **Series** (one module or lab per week) | Teams that can't release people for full days | Any workshop split by module, or the six-week [labs](/labs) path |

You can also combine two half-day workshops into one day. A common pairing for financial-services platform teams is Grounded Document Agents in the morning and Operate and Govern Foundry in the afternoon. Each workshop's agenda page has its own half-day or 1-day variants where they make sense.

**Match the audience to the level.** Most workshops are level 200–300 and assume people can read Python and use a terminal. If the room includes business stakeholders, plan a separate 60–90 minute overview for them instead of mixing them into the hands-on blocks.

## Decide how participants get an environment

Choose this early, because it drives quota and permissions.

| Model | How it works | Pros | Watch out for |
| --- | --- | --- | --- |
| **Own subscription** | Each participant deploys the workshop into a subscription they control | Closest to real life; no shared quota | Participants need Owner, or Contributor plus User Access Administrator, and their own model quota |
| **Shared subscription, one resource group each** | You create one resource group per participant in a sandbox subscription | One place to budget and clean up | Quota is per subscription, per region, per model and per deployment type,[^quota] so all participants draw from the same pool. Divide the tokens-per-minute you have by the number of participants. |
| **Shared, pre-provisioned project** | You deploy once and give each participant the **Foundry User** role on the project | Fastest start; least privilege for participants[^rbac] | Participants can't practice provisioning; agents and indexes need per-person names to avoid collisions |

For most customer deliveries, the pre-provisioned project is the safest choice for day 1, with provisioning shown as a facilitator demo. Use per-participant environments when deployment is itself a learning objective.

## Pre-work

### Three weeks before

- Agree the workshop, format, dates, audience and success criteria with the customer sponsor.
- Agree the environment model above and who owns the subscription.
- Confirm the subscription type is supported for every model you need. For example, Claude models need a paid subscription with a billing account in a supported country or region, and some subscription types aren't supported.[^claude]
- Check quota for every model in the workshop's region and request increases now. Requests aren't guaranteed and are prioritized for customers who already use their quota.[^quota]
- If the customer's policies require a particular deployment type (for example, Data Zone Standard for US-only processing), check that every model in the workshop is offered with that type in the chosen region.[^deploy-types]

### One week before

- Do a full **dry run** in the target subscription and region, from a clean machine or a fresh dev container, following the participant instructions exactly.
- Prepare a **fallback region** with the same model deployments, in case the primary region runs short of capacity on the day.
- Send participants the prerequisites: tools to install, how to sign in, and the repo link. Point them to [Environment setup](/docs/environment-setup).
- Ask participants to confirm they can sign in to the Azure portal and the [Foundry portal](https://ai.azure.com) with the account they will use.

### Two days before

- Run an **environment check** with each participant or a sample of them: `az version`, `azd version`, `python --version`, `git --version`, then `az login` and `azd auth login`.
- Confirm role assignments on the shared project or resource groups. Learn's quickstart shows how to list assignments on a project with `az role assignment list --scope <project-id>`.[^quickstart]
- Set a budget on the resource group or subscription, and consider a Foundry cost control (preview) that blocks usage at a hard limit.[^cost-controls]

## Roles on the day

| Role | Responsibilities |
| --- | --- |
| **Facilitator** | Presents concepts, runs demos, keeps time, decides when to switch to a fallback, and leads the wrap-up. |
| **Proctor** | Helps participants who are stuck, watches the chat, and logs every issue with its fix. Plan roughly one proctor per 8–10 hands-on participants, and at least one besides the facilitator. |
| **Environment owner** | A person from the customer or delivery team with rights to assign roles, adjust quota allocations and create resources during the session. |
| **Customer sponsor** | Opens the session with the business goal, and joins the wrap-up to agree next steps. |
| **Risk or compliance observer** (optional) | Useful in financial services. Invite them to the responsible AI, evaluation and governance modules so design questions surface early. |

## Timing tips

- **Start long-running provisioning before a talk.** `azd up`, index creation and container builds can take tens of minutes. Kick them off, then present the concepts while they run.
- **Front-load setup.** Put environment checks and the first deployment in the first hour, when energy is highest and proctors are free.
- **Expect propagation delays.** Quota edits can take up to 15 minutes to show,[^quota] and cost-control changes take effect within 15 minutes.[^cost-controls-overview] Role assignments can also take a short while to apply.
- **FinOps modules need yesterday's data.** Cost appears in Cost Management and the Foundry portal 8–24 hours after usage.[^cost-analysis] For cost exercises, generate traffic the day before or use a prepared subscription.
- **Timebox debugging.** If a participant is stuck for more than 10 minutes, pair them with a neighbor or move them to the shared environment, and let the proctor fix the issue in parallel.
- **Leave a buffer.** Plan 10–15% of each block as slack. Previews change and some step will behave differently on the day.
- **End every day with a recap** of what was built, what changed in the environment, and what to clean up.

## When quota or regions fail

Most hands-on failures fall into a few patterns. Decide in advance who makes the call to switch.

| Symptom | What it usually means | What to do |
| --- | --- | --- |
| Deployment fails with quota exceeded | Not enough tokens per minute for that model, region and deployment type | Reduce other deployments' allocation, use the fallback region, or switch participants to the shared project.[^quota][^deploy-types] |
| HTTP 429 during exercises | Rate limit reached, temporary capacity pressure, or a temporary rate-limit adjustment | Read the error message and `x-ratelimit-*` headers; retry with back-off; spread participants across deployments. Don't request quota mid-session for a transient 429.[^quota] |
| `DeploymentModelNotSupported` | The model, version or SKU isn't offered in that region | Use the fallback region or a supported model version.[^quickstart] |
| Model not offered with the required deployment type | Not every model supports every deployment type | Fall back to Global Standard for the workshop if policy allows, and note it as a production finding.[^deploy-types] |
| Requests blocked with `budget_exceeded` | A Foundry cost control reached its block threshold | Raise the budget or remove the control.[^cost-controls] |
| Can't reuse a resource name | A deleted Foundry resource is soft-deleted for 48 hours | Use a new name, or purge the deleted resource.[^purge] |
| A preview feature is unavailable | The subscription isn't enrolled, or the feature isn't in that region | Switch to the facilitator demo and mark it as a follow-up. |

Keep a **facilitator demo environment** that works end to end. If many participants are blocked, switch to "watch, then try" so the group keeps learning while proctors fix environments.

## Synthetic data only

These workshops use fictional companies and generated data. Keep it that way.

- Don't load customer, employee or production data into a workshop environment, even if the customer offers it. Plan a separate, governed proof of concept instead.
- Tell participants not to paste real account numbers, names or documents into prompts, chats or screenshots.
- Remember that traces can store prompt and completion content when content capture is turned on,[^tracing] so anything typed into an agent may end up in Application Insights.
- Don't record sessions that show real tenant names, subscription IDs or keys. Use a clean browser profile for demos.
- Delete the environments, including traces and storage, at the end. See [clean-up](/docs/environment-setup#cost-control-and-clean-up).

The patterns behind this rule are in [Responsible AI in financial services](/docs/responsible-ai-fsi).

## Capture feedback

- Run a five-minute anonymous survey at the end of each day. Useful questions: how relevant the scenario was to the team's work (1–5), which module was most and least useful, what blocked them, and what they want to build next.
- Keep a shared issue log during the session (symptom, step, fix). After the session, turn reproducible problems into GitHub issues on the workshop's repository, without customer names or environment details.
- Hold a 15-minute retrospective with the proctors the same day, while details are fresh.
- Agree the next step with the sponsor: a follow-up lab, an architecture review, or a scoped proof of concept.

## Pre-delivery checklist

- [ ] Workshop, format, dates, audience and success criteria agreed with the sponsor
- [ ] Environment model chosen (own subscription, resource group each, or shared project)
- [ ] Subscription type supports every model in the workshop
- [ ] Region chosen, and every model available with the required deployment type
- [ ] Quota confirmed for the expected number of participants, in the primary and fallback regions
- [ ] Full dry run completed in the target subscription and region
- [ ] Fallback region and facilitator demo environment ready
- [ ] Role assignments in place (Foundry User for participants and the project's managed identity)
- [ ] Application Insights connected for tracing modules
- [ ] Budget and, if wanted, a Foundry cost control configured
- [ ] Prerequisites sent; environment checks done
- [ ] Synthetic data confirmed; no customer data in scope
- [ ] Proctors briefed, with the issue log and the fallback plan
- [ ] Feedback survey ready
- [ ] Clean-up owner and date agreed

[^quota]: Microsoft Learn, [Manage Azure OpenAI in Microsoft Foundry Models quota](https://learn.microsoft.com/azure/foundry/openai/how-to/quota).
[^rbac]: Microsoft Learn, [Role-based access control for Microsoft Foundry](https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry).
[^claude]: Microsoft Learn, [Deploy and use Claude models in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-claude).
[^deploy-types]: Microsoft Learn, [Deployment types for Microsoft Foundry Models](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/deployment-types).
[^quickstart]: Microsoft Learn, [Quickstart: Set up Microsoft Foundry resources](https://learn.microsoft.com/azure/foundry/tutorials/quickstart-create-foundry-resources).
[^cost-controls]: Microsoft Learn, [Create and manage cost controls (preview)](https://learn.microsoft.com/azure/foundry/how-to/create-cost-controls).
[^cost-controls-overview]: Microsoft Learn, [Cost controls overview (preview)](https://learn.microsoft.com/azure/foundry/concepts/cost-controls).
[^cost-analysis]: Microsoft Learn, [Analyze Microsoft Foundry costs in Azure Cost Management](https://learn.microsoft.com/azure/foundry/how-to/analyze-costs-cost-management).
[^purge]: Microsoft Learn, [Recover or purge deleted Microsoft Foundry resources](https://learn.microsoft.com/azure/ai-services/recover-purge-resources).
[^tracing]: Microsoft Learn, [Configure tracing for AI agent frameworks (preview)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-framework).
