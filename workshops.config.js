// Single source of truth for the workshop catalogue: used by docusaurus.config.js (docs instances, navbar)
// and by the landing page cards. Keep descriptions factual and customer-neutral (fictional companies only).

const GH = 'https://github.com/dhangerkapil';

/** @type {Array<{id:string, route:string, title:string, short:string, img:string, duration:string, level:string, audience:string, blurb:string, highlights:string[], repo:string|null, status:string}>} */
const workshops = [
  {
    id: 'immersion',
    route: 'workshops/agentic-ai-immersion',
    title: 'Agentic AI Immersion',
    short: 'Agentic AI Immersion',
    img: 'img/ws-immersion.svg',
    duration: '2 days + optional labs',
    level: '200–300',
    audience: 'Developers, AI engineers, solution architects',
    blurb:
      'The flagship hands-on workshop: build agents on Microsoft Foundry with Foundry Agent Service and Microsoft Agent Framework, ground them, deploy hosted agents, and run evaluation, observability and AgentOps.',
    highlights: ['Prompt and hosted agents', 'Microsoft Agent Framework', 'Foundry IQ', 'Evaluations and AgentOps'],
    repo: `${GH}/agentic-ai-immersion`,
    status: 'Updating for Ignite 2026',
  },
  {
    id: 'claude',
    route: 'workshops/claude-on-foundry',
    title: 'Claude on Microsoft Foundry',
    short: 'Claude on Foundry',
    img: 'img/ws-claude.svg',
    duration: '2 days',
    level: '200–300',
    audience: 'Application and platform engineers',
    blurb:
      'Build with Anthropic Claude models in Microsoft Foundry: the Messages API, structured outputs, documents and citations, tool use, the Claude Agent SDK and Claude agents in Foundry Agent Service, all on synthetic FSI data.',
    highlights: ['Messages API', 'Tool use and citations', 'Claude Agent SDK', 'Foundry Agent Service'],
    repo: `${GH}/foundry-claude-workshop`,
    status: 'Updating for Ignite 2026',
  },
  {
    id: 'iq-fsi',
    route: 'workshops/microsoft-iq-fsi',
    title: 'Microsoft IQ for Financial Services',
    short: 'Microsoft IQ for FSI',
    img: 'img/ws-iq-fsi.svg',
    duration: '1 day',
    level: '300',
    audience: 'Architects and AI engineers',
    blurb:
      'An investment-advisor team of agents grounded in Work IQ, Fabric IQ, Foundry IQ and Web IQ, with durable maker-checker workflows that produce client briefs and review packs.',
    highlights: ['The four Microsoft IQs', 'Durable workflows', 'Maker-checker review', 'Hosted multi-agent'],
    repo: `${GH}/microsoft-iq-durable-harness-foundry`,
    status: 'Updating for Ignite 2026',
  },
  {
    id: 'payments',
    route: 'workshops/agentic-payments',
    title: 'Agentic Payments and Decisioning',
    short: 'Agentic Payments',
    img: 'img/ws-payments.svg',
    duration: '1 day',
    level: '300',
    audience: 'Payments architects and AI engineers',
    blurb:
      'A hosted multi-agent workflow where a decision model screens, routes and decides, policy code turns probabilities into outcomes, language models only write, and people sign off on adverse actions.',
    highlights: ['Microsoft-Decision models', 'Agent Framework workflows', 'Human sign-off', 'Evaluations'],
    repo: `${GH}/decision-model-multi-agent-payments`,
    status: 'Updating for Ignite 2026',
  },
  {
    id: 'finetuning',
    route: 'workshops/fine-tuning',
    title: 'Fine-tuning and Model Customization',
    short: 'Fine-tuning',
    img: 'img/ws-finetuning.svg',
    duration: '2 days + optional day 3',
    level: '300–400',
    audience: 'ML engineers and model risk teams',
    blurb:
      'When to fine-tune and how: evaluate first, supervised and preference tuning on Foundry, base-versus-tuned comparisons with confidence intervals, and a governance clinic for model risk management.',
    highlights: ['Evaluate before tuning', 'SFT, DPO and RFT', 'Paired comparisons', 'Model risk governance'],
    repo: `${GH}/foundry-compute-finetuning`,
    status: 'Updating for Ignite 2026',
  },
  {
    id: 'doc-agents',
    route: 'workshops/document-agents',
    title: 'Grounded Document Agents',
    short: 'Document Agents',
    img: 'img/ws-doc-agents.svg',
    duration: 'Half day',
    level: '200–300',
    audience: 'Developers and reviewers of document workflows',
    blurb:
      'Check commitments against agreements with exact paragraph citations, propose redlines, and route every consequential decision to a human reviewer with an audit trail.',
    highlights: ['Evidence-grounded verification', 'Foundry IQ retrieval', 'Citations and redlines', 'Human review'],
    repo: `${GH}/ai-agents-contract-review-evidence-grounded`,
    status: 'Updating for Ignite 2026',
  },
  {
    id: 'operate',
    route: 'workshops/operate-govern',
    title: 'Operate and Govern Foundry',
    short: 'Operate and Govern',
    img: 'img/ws-operate.svg',
    duration: 'Half day to 1 day',
    level: '200–300',
    audience: 'Platform, FinOps and governance teams',
    blurb:
      'Measure token usage and cost across every model publisher, reconcile it with billing, track the model lifecycle, and govern agents through gateways, identity and policy.',
    highlights: ['FinOps for AI', 'Usage metering and chargeback', 'Model lifecycle watch', 'Agent governance'],
    repo: `${GH}/foundry-usage-metering`,
    status: 'Updating for Ignite 2026',
  },
];

export default workshops;
