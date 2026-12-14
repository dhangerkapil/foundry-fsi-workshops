---
title: FAQs
sidebar_position: 5
---

## About the site

### Is this official Microsoft content?

No. This is community workshop content, not official Microsoft documentation, and it isn't supported by Microsoft. It uses public Microsoft products and cites Microsoft Learn and other public sources for product facts. If anything here conflicts with [Microsoft Learn](https://learn.microsoft.com/azure/foundry/), Learn is the authority. All companies and data in the workshops are fictional.

### How often is the site updated?

There's no fixed schedule. Each workshop page documents its GitHub repository as it is today and marks what the planned Ignite 2026 update will change; those pages are rewritten when the updated code is published. The [lab guides](/labs) note the date they were written and the repository commit they follow. Because many Foundry features are in preview, always check the linked Learn page if a step behaves differently.

### What is the license?

The published workshop repositories each include an MIT license file. For example, see the [Agentic AI Immersion](https://github.com/dhangerkapil/agentic-ai-immersion), [Claude on Microsoft Foundry](https://github.com/dhangerkapil/foundry-claude-workshop) and [Operate and Govern Foundry](https://github.com/dhangerkapil/foundry-usage-metering) repositories. The Ignite lab repositories that the lab guides follow are owned by their publishers under their own licenses. The license for this site's own text will be stated in the site repository when it's published.

### How can I contribute or report a problem?

Open an issue on the GitHub repository of the workshop you used, with the step, the command and the error message. Don't include tenant names, subscription IDs, keys or any customer information. When the site repository is published, corrections to these pages will be welcome as issues or pull requests there. For problems with Azure itself, such as sustained throttling below your approved quota, open an Azure support request.[^quota]

## Cost, quota and regions

### How much does a workshop cost to run?

It depends on the models, deployment types, how many people take part and how long you leave resources running, so this site doesn't quote prices. The main drivers are model tokens (pay per token on Standard deployment types), plus any search, storage, container or gateway resources the workshop creates.[^deploy-types] To stay in control:

- Estimate with the Azure pricing calculator and Foundry's billing concepts.[^finops]
- Set an Azure Cost Management budget; it alerts but doesn't block requests.[^cost-analysis]
- Add a Foundry cost control (preview) to block usage at a hard limit.[^cost-controls]
- Clean up the same day with `azd down --purge` or by deleting the resource group. See [Environment setup](/docs/environment-setup#cost-control-and-clean-up).

Costs show up 8–24 hours after usage, so check the next day too.[^cost-analysis]

### Can I use a free or trial subscription?

For some exercises, perhaps, but expect limits. Free-tier subscriptions aren't eligible for quota increase requests,[^quota] and Claude models aren't supported on free trial, student or credit-based accounts.[^claude-desktop] A paid sandbox subscription where you are Owner (or Contributor plus User Access Administrator) is the smoothest path.

### What if I don't have enough quota?

Check quota before you start, in the Foundry portal under **Manage** > **Quota**, and request more there if needed. Approval isn't guaranteed.[^quota] On the day, you can free quota by reducing other deployments' allocations, use another region, or share one pre-provisioned project between participants. Before requesting more quota for a 429 error, check whether it's a rate limit or temporary capacity pressure.[^quota] [Delivering a workshop](/docs/delivery-guide#when-quota-or-regions-fail) has a full playbook.

### Which region should I use?

Use the region named on the workshop's prerequisites page, because the repository was written and tested against it. If you need a different region, check that every model and feature is available there and that you have quota; Learn describes the checks.[^regions] Keep a second region ready as a fallback for instructor-led deliveries.

## Models and data

### Can I use Claude models?

Yes. The [Claude on Microsoft Foundry](/workshops/claude-on-foundry) workshop is built around them, and other workshops can use them where the code supports it. Things to know:[^claude]

- Claude models need an Azure Marketplace subscription and bill through Claude Consumption Units.
- They come in two versions, **Hosted on Azure** and **Hosted on Anthropic infrastructure** (which runs outside Azure), and not every model is in both.
- Foundry doesn't provide built-in content filtering for Claude models at deployment time, so configure AI content safety during inference.

You also need a paid subscription with a billing account in a country or region where Anthropic sells the models; some subscription types, such as Cloud Solution Provider subscriptions, aren't supported.[^claude-deploy]

### Can I keep data processing in the United States or the EU?

Yes, by choosing the deployment type. Global deployments may process prompts and responses in any Azure region; **Data Zone** deployments keep processing within the US, EU or APAC data zone; **Standard** deployments keep it within the chosen Azure geography. Data at rest stays in the resource's geography for all types.[^deploy-types] Not every model supports every type. For Claude, Data Zone Standard (US) is available for some Hosted on Azure versions.[^claude] See [Environment setup](/docs/environment-setup#model-deployments-and-quota) and [Responsible AI in financial services](/docs/responsible-ai-fsi#data-minimization-and-residency).

### Are my prompts used to train models?

For Foundry Models sold by Azure, Learn states that prompts and completions aren't used to train, retrain or improve the base models.[^privacy] Data handling for Claude depends on the hosting option you choose.[^claude-privacy] Even so, use only synthetic data in workshops.

### Can I use real customer data in a workshop?

No. Every workshop is designed for fictional companies and synthetic data. If your team wants to try a pattern on real data, run a separate, governed proof of concept with your security, privacy and risk teams involved.

## Setup and environment

### Do I need a Microsoft 365 tenant?

Not for most workshops: they need only an Azure subscription. The exceptions are exercises that connect agents to Microsoft 365 data. For example, connecting an agent to Microsoft 365 with Work IQ (preview) needs either billing with Copilot Credits or, for connector-backed tools, licensing that can include a Microsoft 365 Copilot license per calling user.[^workiq] The [Microsoft IQ for Financial Services](/workshops/microsoft-iq-fsi) workshop and some [labs](/labs) say which parts need a tenant on their prerequisites pages.

### Do the workshops support private networking?

Not by default. The templates use public endpoints so setup stays short. If your organization requires network isolation even in sandboxes, plan it before you create the Foundry resource: network injection for Foundry Agent Service must be configured when the account is created and can't be added later.[^networking] See [Environment setup](/docs/environment-setup#private-networking).

### Is it OK that some features are in preview?

For learning, yes. Previews are provided without a service-level agreement, Microsoft doesn't recommend them for production workloads, and the Supplemental Terms of Use for Microsoft Azure Previews apply.[^install-ext] Expect previews to change between the time a page was written and the time you run it. Each workshop marks preview dependencies, and you should confirm their status before using them in production designs.

### Can I sign in with API keys instead of Microsoft Entra ID?

Some repositories still read a key from a `.env` file for convenience, but the workshops recommend keyless sign-in. Foundry role assignments only apply with Microsoft Entra authentication; a key grants full access without role restrictions.[^rbac] See [Environment setup](/docs/environment-setup#sign-in-with-microsoft-entra-id-instead-of-keys).

### Can I use macOS or Linux?

Usually, yes. The Foundry developer tools install on Windows, macOS and Linux,[^devenv] and Learn's Azure CLI setup steps use Bash syntax.[^quickstart] Some workshop scripts are written for PowerShell 7, so check the workshop's prerequisites page. Dev containers, where a repository provides one, give the same environment on every operating system.[^devcontainers]

[^quota]: Microsoft Learn, [Manage Azure OpenAI in Microsoft Foundry Models quota](https://learn.microsoft.com/azure/foundry/openai/how-to/quota).
[^deploy-types]: Microsoft Learn, [Deployment types for Microsoft Foundry Models](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/deployment-types).
[^finops]: Microsoft Learn, [Cost and FinOps in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/concepts/manage-costs).
[^cost-analysis]: Microsoft Learn, [Analyze Microsoft Foundry costs in Azure Cost Management](https://learn.microsoft.com/azure/foundry/how-to/analyze-costs-cost-management).
[^cost-controls]: Microsoft Learn, [Create and manage cost controls (preview)](https://learn.microsoft.com/azure/foundry/how-to/create-cost-controls).
[^claude-desktop]: Microsoft Learn, [Configure Claude Desktop for Microsoft Foundry](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/configure-claude-desktop) (prerequisites).
[^regions]: Microsoft Learn, [Microsoft Foundry feature availability across cloud regions](https://learn.microsoft.com/azure/foundry/reference/region-support).
[^claude]: Microsoft Learn, [Claude models in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/claude-models).
[^claude-deploy]: Microsoft Learn, [Deploy and use Claude models in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-claude).
[^privacy]: Microsoft Learn, [Data, privacy, and security for Models sold by Azure in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/responsible-ai/openai/data-privacy).
[^claude-privacy]: Microsoft Learn, [Data, privacy, and security for Claude models in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/responsible-ai/claude-models/data-privacy).
[^workiq]: Microsoft Learn, [Connect agents to Microsoft 365 with Work IQ (preview)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/work-iq).
[^networking]: Microsoft Learn, [Networking options for Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/networking-options).
[^install-ext]: Microsoft Learn, [Install the Azure Developer CLI Foundry extensions](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions) (preview notice).
[^rbac]: Microsoft Learn, [Role-based access control for Microsoft Foundry](https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry).
[^devenv]: Microsoft Learn, [Prepare your development environment](https://learn.microsoft.com/azure/foundry/how-to/develop/install-cli-sdk).
[^quickstart]: Microsoft Learn, [Quickstart: Set up Microsoft Foundry resources](https://learn.microsoft.com/azure/foundry/tutorials/quickstart-create-foundry-resources).
[^devcontainers]: Visual Studio Code documentation, [Developing inside a Container](https://code.visualstudio.com/docs/devcontainers/containers).
