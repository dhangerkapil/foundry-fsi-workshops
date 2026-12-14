---
title: Responsible AI in financial services
sidebar_position: 4
---

Every workshop on this site reuses a small set of design patterns for building AI systems that a bank, insurer or asset manager could defend to its risk, compliance and audit teams. This page explains those patterns, why they matter in financial services, and which Microsoft Foundry capabilities support them.

:::warning[Not legal or regulatory advice]
This page is practical engineering guidance from a community workshop. It is not legal, regulatory or compliance advice, and it doesn't describe how any regulator will assess a particular system. Regulations and supervisory guidance change and differ by jurisdiction and institution type. Work with your legal, compliance and model risk functions before you put any AI system into production.
:::

## The patterns at a glance

| Pattern | In one sentence | Where the workshops use it |
| --- | --- | --- |
| [Human approval for adverse actions](#human-approval-for-adverse-actions) | Models recommend; a person decides anything that hurts a customer. | Agentic Payments and Decisioning; Microsoft IQ for Financial Services; Grounded Document Agents |
| [Evidence and citations](#evidence-and-citations) | Every answer points to the record and the sentence it came from. | Grounded Document Agents; Microsoft IQ for Financial Services; Claude on Microsoft Foundry |
| [Evaluation before and after changes](#evaluation-before-and-after-changes) | No prompt, model or tool change ships without a measured comparison. | Agentic AI Immersion; Fine-tuning and Model Customization; Agentic Payments and Decisioning |
| [Model risk management](#model-risk-management) | Treat the AI system as something to inventory, validate and monitor. | Fine-tuning and Model Customization; Operate and Govern Foundry |
| [Data minimization and residency](#data-minimization-and-residency) | Send only what the task needs, and know where it is processed. | All workshops |
| [Guardrails and Prompt Shields](#guardrails-and-prompt-shields) | Filter inputs, tool traffic and outputs, and defend against injected instructions. | Agentic AI Immersion; Grounded Document Agents; Operate and Govern Foundry |
| [Agent identity and least privilege](#agent-identity-and-least-privilege) | Each agent has its own identity with only the access it needs. | Agentic AI Immersion; Operate and Govern Foundry |
| [Audit trails](#audit-trails) | You can reconstruct who or what did what, with which data, and why. | All workshops |

## Human approval for adverse actions

In US consumer and business credit, Regulation B requires a creditor to notify an applicant of action taken, including adverse action such as denying an application or taking adverse action on an existing account. When adverse action is taken, the applicant is entitled to a statement of specific reasons, given in the notice or on request.[^regb] A model that can't explain its outcome in those terms is a poor fit for making that decision on its own.

The pattern the workshops use:

1. **A decision model or rules engine scores**, and **policy code turns scores into outcomes** using thresholds that the business owns and documents.
2. **Language models explain and draft** (case summaries, reason text, customer letters). They don't decide.
3. **A person approves** every adverse or irreversible action before it takes effect, and the approval is recorded with the reasons.

Foundry and Microsoft Agent Framework provide the building blocks for step 3:

- **Tool approval.** In Microsoft Agent Framework you can mark a tool as requiring approval; the agent pauses before running it and your application passes the person's decision back.[^af-approval]
- **Workflows with human-in-the-loop.** Agent Framework workflows support request-and-response steps that wait for human input, including approval of tool calls in agent orchestrations.[^af-hitl]
- **MCP tools.** In a Foundry toolbox you can set `require_approval` on an MCP tool, for example to `always`.[^toolbox]

Apply the same idea beyond credit: blocking a payment, freezing an account, filing a suspicious-activity referral or changing a client's investment profile all deserve a named human decision.

## Evidence and citations

Retrieval-augmented generation grounds a model's answer in your data and can include citations back to the source content.[^rag] In financial services, a citation is only useful if a reviewer can follow it to the exact record and passage, and if the answer contains nothing that the cited sources don't support.

Practices the workshops use:

- **Return the evidence, not only the answer.** Show the document, page or paragraph, and the record ID behind each claim.
- **Prefer extractive answers for high-stakes questions.** Quote the source and let a person or a separately governed step write the conclusion.
- **Refuse when the evidence is missing.** "I can't find support for that in the agreement" is a correct answer.
- **Measure grounding.** Foundry's built-in RAG evaluators include **Groundedness**, which checks that a response stays within the retrieved context, and **Response Completeness**, which checks that it doesn't miss critical information compared with the expected answer.[^rag-evals]

## Evaluation before and after changes

Changing a prompt, model version, tool or retrieval setting can change behavior in ways nobody predicted. Treat every change as something to measure.

- **Set a baseline before release.** Learn recommends running evaluations during development to establish a baseline and set acceptance thresholds before releasing an agent to users.[^eval-agent]
- **Compare like with like.** Run the same test set against the current and candidate versions, and compare quality, safety and task metrics side by side. Foundry provides built-in evaluators for RAG, agents (for example task adherence and task completion) and safety, and supports custom evaluators (preview) for business-specific rules.[^builtin-evals][^agent-evals]
- **Gate deployments.** Use evaluation as a quality gate in CI/CD, for example with GitHub Actions.[^eval-agent]
- **Keep evaluating in production.** Scheduled and continuous evaluation score recent traffic or a fixed query set over time.[^continuous-eval]
- **Include adversarial and fairness cases** that matter to your business, such as prompts that try to extract other customers' data, or cases that test consistent treatment across customer groups.

## Model risk management

US banking supervisors have long expected banks to manage the risk of models through sound development, validation, governance and ongoing monitoring. The Federal Reserve's **SR 11-7, Guidance on Model Risk Management** (April 4, 2011) set out that framework.[^sr11-7]

:::note[SR 11-7 has been replaced]
On April 17, 2026, the Federal Reserve, OCC and FDIC issued **Revised Guidance on Model Risk Management (SR 26-2)**, which supersedes and replaces SR 11-7 and SR 21-8. The revised guidance emphasizes a risk-based approach tailored to an institution's model risk profile and the size and complexity of its operations, and the Federal Reserve says it is most relevant to banking organizations with over $30 billion in total assets.[^sr26-2] Read SR 26-2 directly and confirm with your model risk function how it applies to AI systems.
:::

How the workshops help you prepare evidence for a model risk review, whatever framework your institution uses:

- **Inventory.** Record each AI system: its purpose, the models and versions it uses, its prompts, tools, data sources and owners. Agent identities give administrators a consistent way to inventory agents and audit their activity.[^agent-identity]
- **Conceptual soundness.** Write down why a language model is used for this task and what it must not do (for example, "drafts reason text; never sets the outcome").
- **Validation.** Keep the evaluation datasets, metrics, thresholds and results from the [evaluation](#evaluation-before-and-after-changes) step, including base-versus-tuned comparisons if you fine-tune.
- **Ongoing monitoring.** Use continuous evaluation, traces and alerts, and plan for model version changes and retirements.
- **Change control.** Version prompts, tools and configuration with the code, and re-run evaluations on every change.

The NIST AI Risk Management Framework is a voluntary framework that many institutions use alongside model risk guidance to organize AI risk work.[^nist]

## Data minimization and residency

**Send only what the task needs.** Before a prompt reaches a model, remove or mask fields the task doesn't use (full account numbers, tax IDs, dates of birth). Use stable surrogate IDs so results can be joined back inside your systems. Decide how long conversation state, uploaded files and traces are kept, and delete them on schedule.

**Know how the platform handles data.** For Foundry Models sold by Azure, Learn states that the models are stateless, and prompts and completions aren't used to train, retrain or improve the base models.[^privacy] Some features, such as files, vector stores and the Responses API, store data at rest in the Foundry resource within the resource's geography.[^privacy]

**Know where inference happens.** Global deployments may process prompts and responses in any Azure region; Data Zone deployments keep processing within the US, EU or APAC data zone; Standard deployments keep it within the chosen Azure geography.[^deploy-types] See [Environment setup](/docs/environment-setup#model-deployments-and-quota) for how to choose.

**Third-party models differ.** Claude models in Foundry come in two hosting options, **Hosted on Azure** and **Hosted on Anthropic infrastructure**, and data handling depends on the option you choose.[^claude-privacy] Anthropic-hosted versions run outside Azure.[^claude] Read the Claude data privacy page and the hosting comparison before you send regulated data to any model.

## Guardrails and Prompt Shields

Foundry **guardrails** apply risk detection at intervention points. For models these are user input and output; for agents (preview) they also include tool calls and tool responses. An agent's guardrail overrides the guardrail of its underlying model for prompt agents that don't use the Microsoft Copilot harness.[^guardrails]

**Prompt Shields** detect attempts to manipulate a model through adversarial inputs: **user prompt attacks** in what the user types, and **document attacks** in content such as retrieved documents, emails or web pages.[^prompt-shields] Document attacks are the bigger risk for financial-services agents that read customer correspondence, statements or third-party filings. **Spotlighting** (preview) adds protection by tagging input documents as lower trust.[^prompt-shields]

Practical rules from the workshops:

- Turn on Prompt Shields for any agent that reads content it didn't generate.
- Treat tool output as untrusted input, especially from web search and email.
- Keep instructions that grant authority (approvals, limits) in code and configuration, not in text that a document could override.
- For Claude models, Learn notes that Foundry doesn't provide built-in content filtering at deployment time, so configure AI content safety during inference yourself.[^claude]

## Agent identity and least privilege

An **agent identity** is a Microsoft Entra ID identity type designed for AI agents. Foundry provisions and manages agent identities, and uses them both for governance (inventory, policy and audit) and so agents can authenticate to downstream systems without secrets in prompts, code or connection strings.[^agent-identity]

Least-privilege practices:

- **Start with nothing.** New agent IDs start without resource permissions. Assign the least-privileged Azure role at the narrowest practical scope.[^agent-id-entra]
- **Choose the access model on purpose.** With application-only access an agent acts under its own authority; with delegated access it acts on behalf of a signed-in user.[^agent-identity] Use delegated access when the user's entitlements should limit what the agent can see, such as a relationship manager's client book.
- **Separate building from calling.** People and services that only call agents can use the **Foundry Agent Consumer** role instead of Foundry User.[^rbac]
- **Use keyless authentication.** Foundry role assignments apply only with Microsoft Entra authentication; an API key grants full access without role restrictions.[^rbac]

## Audit trails

You should be able to answer: which agent did what, for which user, using which data, with which model version, and who approved it.

- **Trace every run.** Foundry stores agent traces in Application Insights using OpenTelemetry semantic conventions for generative AI.[^tracing-setup]
- **Decide what content to capture.** Traces can include prompt and completion content when content capture is enabled.[^tracing-fw] That helps investigations but creates a store of sensitive data, so apply the minimization and retention rules above.
- **Record human decisions as data.** Store approvals and rejections with the approver, time, reasons and the evidence shown to them, alongside the trace ID.
- **Keep records long enough.** Financial rules can require you to keep records of credit decisions; for example, Regulation B has record-retention requirements that apply even to some withdrawn applications.[^regb]

## Design review checklist

Use this list in a design review before any workshop pattern moves toward production.

- [ ] Every adverse or irreversible action has a named human approver, and the approval is recorded.
- [ ] Decisions come from documented policy or decision models; language models only explain and draft.
- [ ] Answers cite specific sources, and the system refuses when evidence is missing.
- [ ] An evaluation set, metrics and thresholds exist, and evaluation gates every change.
- [ ] The system is in the model or AI inventory, with an owner and a validation plan.
- [ ] Prompts carry only the data the task needs, and the deployment type matches the residency requirement.
- [ ] Guardrails and Prompt Shields are on, including for documents and tool responses.
- [ ] Each agent has its own identity with least-privilege access, and keys are disabled.
- [ ] Traces, approvals and evidence are retained and can be reconstructed for an audit.
- [ ] Legal, compliance and model risk have reviewed the design.

[^regb]: Consumer Financial Protection Bureau, [Regulation B, 12 CFR 1002.9: Notifications](https://www.consumerfinance.gov/rules-policy/regulations/1002/9/).
[^af-approval]: Microsoft Learn, [Using function tools with human in the loop approvals](https://learn.microsoft.com/agent-framework/agents/tools/tool-approval).
[^af-hitl]: Microsoft Learn, [Microsoft Agent Framework Workflows: Human-in-the-loop](https://learn.microsoft.com/agent-framework/workflows/human-in-the-loop).
[^toolbox]: Microsoft Learn, [Create and manage a toolbox in Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox).
[^rag]: Microsoft Learn, [Retrieval augmented generation (RAG) and indexes](https://learn.microsoft.com/azure/foundry/concepts/retrieval-augmented-generation).
[^rag-evals]: Microsoft Learn, [Retrieval-Augmented Generation (RAG) evaluators](https://learn.microsoft.com/azure/foundry/concepts/evaluation-evaluators/rag-evaluators).
[^eval-agent]: Microsoft Learn, [Evaluate your AI agents](https://learn.microsoft.com/azure/foundry/observability/how-to/evaluate-agent).
[^builtin-evals]: Microsoft Learn, [Built-in evaluators reference](https://learn.microsoft.com/azure/foundry/concepts/built-in-evaluators).
[^agent-evals]: Microsoft Learn, [Agent evaluators](https://learn.microsoft.com/azure/foundry/concepts/evaluation-evaluators/agent-evaluators).
[^continuous-eval]: Microsoft Learn, [Set up continuous and scheduled evaluation](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation).
[^sr11-7]: Board of Governors of the Federal Reserve System, [SR 11-7: Guidance on Model Risk Management](https://www.federalreserve.gov/boarddocs/srletters/2011/sr1107.htm) (April 4, 2011).
[^sr26-2]: Board of Governors of the Federal Reserve System, [SR 26-2: Revised Guidance on Model Risk Management](https://www.federalreserve.gov/supervisionreg/srletters/SR2602.htm) (April 17, 2026).
[^agent-identity]: Microsoft Learn, [Agent identity concepts in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-identity).
[^nist]: National Institute of Standards and Technology, [AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework).
[^privacy]: Microsoft Learn, [Data, privacy, and security for Models sold by Azure in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/responsible-ai/openai/data-privacy).
[^deploy-types]: Microsoft Learn, [Deployment types for Microsoft Foundry Models](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/deployment-types).
[^claude-privacy]: Microsoft Learn, [Data, privacy, and security for Claude models in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/responsible-ai/claude-models/data-privacy).
[^claude]: Microsoft Learn, [Claude models in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/claude-models).
[^guardrails]: Microsoft Learn, [Guardrails and controls overview in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview).
[^prompt-shields]: Microsoft Learn, [Prompt Shields in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/openai/concepts/content-filter-prompt-shields).
[^agent-id-entra]: Microsoft Learn, [Use Microsoft Entra Agent ID with Microsoft Foundry](https://learn.microsoft.com/entra/agent-id/integrate-microsoft-foundry-agent).
[^rbac]: Microsoft Learn, [Role-based access control for Microsoft Foundry](https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry).
[^tracing-setup]: Microsoft Learn, [Set up tracing in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup).
[^tracing-fw]: Microsoft Learn, [Configure tracing for AI agent frameworks (preview)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-framework).
