import clsx from 'clsx';
import Link from '@docusaurus/Link';
import useBaseUrl from '@docusaurus/useBaseUrl';
import Layout from '@theme/Layout';
import Heading from '@theme/Heading';
import workshops from '@site/workshops.config.js';
import styles from './index.module.css';

function Hero() {
  return (
    <header className={styles.hero}>
      <div className={clsx('container', styles.heroInner)}>
        <div className={styles.heroText}>
          <p className={styles.eyebrow}>Microsoft Foundry · Financial services</p>
          <Heading as="h1" className={styles.heroTitle}>
            Foundry workshops built for banks, insurers and payments
          </Heading>
          <p className={styles.heroSubtitle}>
            Hands-on workshops and labs for building, grounding, evaluating and governing AI agents on Microsoft
            Foundry, with financial-services scenarios, human approval and audit built in.
          </p>
          <div className={styles.heroButtons}>
            <Link className="button button--primary button--lg" to="/docs/intro">
              Start here
            </Link>
            <a className={clsx('button button--lg', styles.ghostButton)} href="#workshops">
              Browse workshops
            </a>
          </div>
          <ul className={styles.heroStats}>
            <li><strong>{workshops.length}</strong> workshops</li>
            <li><strong>16</strong> hands-on labs</li>
            <li><strong>100%</strong> fictional data</li>
          </ul>
        </div>
        <img className={styles.heroImage} src={useBaseUrl('/img/hero-foundry.svg')} alt="Agents, models and knowledge connected through Microsoft Foundry" />
      </div>
    </header>
  );
}

function WorkshopCard({w}) {
  return (
    <Link to={`/${w.route}`} className={styles.card}>
      <img src={useBaseUrl(`/${w.img}`)} alt="" className={styles.cardImage} />
      <div className={styles.cardBody}>
        <div className={styles.cardMeta}>
          <span>{w.duration}</span>
          <span>Level {w.level}</span>
        </div>
        <Heading as="h3" className={styles.cardTitle}>{w.title}</Heading>
        <p className={styles.cardBlurb}>{w.blurb}</p>
        <ul className={styles.tags}>
          {w.highlights.map((h) => (
            <li key={h}>{h}</li>
          ))}
        </ul>
        <span className={styles.status}>{w.status}</span>
      </div>
    </Link>
  );
}

const pillars = [
  {title: 'Human approval by design', text: 'Agents propose; people approve adverse or irreversible actions. Every lab shows where the approval step lives in code.'},
  {title: 'Evidence and audit', text: 'Citations back to source documents, traces for every run, and evaluation results you can hand to model risk.'},
  {title: 'Governed by default', text: 'Entra ID instead of keys, gateways and budgets, guardrails and agent identity, so the platform team stays in control.'},
  {title: 'Cost you can explain', text: 'Token metering, model routing and chargeback patterns that make AI spend predictable per business unit.'},
];

function Pillars() {
  return (
    <section className={styles.pillars}>
      <div className="container">
        <Heading as="h2" className={styles.sectionTitle}>Built for regulated industries</Heading>
        <div className={styles.pillarGrid}>
          {pillars.map((p) => (
            <div key={p.title} className={styles.pillar}>
              <Heading as="h3">{p.title}</Heading>
              <p>{p.text}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}

function LabsBanner() {
  return (
    <section className={styles.labs}>
      <div className={clsx('container', styles.labsInner)}>
        <img src={useBaseUrl('/img/ws-labs.svg')} alt="" className={styles.labsImage} />
        <div>
          <Heading as="h2">Hands-on labs from Microsoft Ignite 2026</Heading>
          <p>
            Sixteen self-paced lab guides that run in your own Azure subscription: hosted agents, Foundry IQ,
            Content Understanding, model router and optimizer, governance, multi-agent systems and voice agents.
            Each guide covers concepts, architecture, step-by-step instructions, troubleshooting and clean-up.
          </p>
          <Link className="button button--primary" to="/labs">Explore the labs</Link>
        </div>
      </div>
    </section>
  );
}

function HowItWorks() {
  const steps = [
    {n: '1', t: 'Pick a workshop', d: 'Start with Agentic AI Immersion, or go straight to the topic your team needs.'},
    {n: '2', t: 'Set up once', d: 'One Azure subscription, a Foundry project and a few model deployments cover most labs.'},
    {n: '3', t: 'Build and keep it', d: 'Every module ends with working code you can adapt to your own use case.'},
  ];
  return (
    <section className={styles.how}>
      <div className="container">
        <Heading as="h2" className={styles.sectionTitle}>How it works</Heading>
        <div className={styles.howGrid}>
          {steps.map((s) => (
            <div key={s.n} className={styles.howStep}>
              <span className={styles.howNum}>{s.n}</span>
              <Heading as="h3">{s.t}</Heading>
              <p>{s.d}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}

export default function Home() {
  return (
    <Layout title="Foundry workshops for financial services" description="Hands-on Microsoft Foundry workshops and labs for financial services">
      <Hero />
      <main>
        <section id="workshops" className={styles.workshops}>
          <div className="container">
            <Heading as="h2" className={styles.sectionTitle}>Workshops</Heading>
            <p className={styles.sectionLead}>Each workshop has its own agenda, modules and step-by-step guides.</p>
            <div className={styles.cardGrid}>
              {workshops.map((w) => (
                <WorkshopCard key={w.id} w={w} />
              ))}
              <WorkshopCard
                w={{
                  route: 'labs',
                  img: 'img/ws-labs.svg',
                  duration: '16 self-paced guides',
                  level: '200–400',
                  title: 'Hands-on Labs from Ignite 2026',
                  blurb:
                    'Run the Ignite 2026 labs and session demos in your own subscription: hosted agents, Foundry IQ, model router and optimizer, governance and voice agents.',
                  highlights: ['Step by step', 'Architecture', 'Troubleshooting', 'Clean-up'],
                  status: 'Available now',
                }}
              />
            </div>
          </div>
        </section>
        <Pillars />
        <LabsBanner />
        <HowItWorks />
      </main>
    </Layout>
  );
}
