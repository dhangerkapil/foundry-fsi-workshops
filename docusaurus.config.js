// @ts-check
import {themes as prismThemes} from 'prism-react-renderer';
import workshops from './workshops.config.js';

const docsInstance = (id, path, routeBasePath) => [
  '@docusaurus/plugin-content-docs',
  {
    id,
    path,
    routeBasePath,
    sidebarPath: './sidebars.autogen.js',
    showLastUpdateTime: false,
  },
];

/** @type {import('@docusaurus/types').Config} */
const config = {
  title: 'Foundry FSI Workshops',
  tagline: 'Hands-on Microsoft Foundry workshops and labs for financial services',
  favicon: 'img/favicon.ico',
  future: {v4: true},

  // Future GitHub Pages location (nothing is published yet).
  url: 'https://dhangerkapil.github.io',
  baseUrl: '/foundry-fsi-workshops/',
  organizationName: 'dhangerkapil',
  projectName: 'foundry-fsi-workshops',
  trailingSlash: false,

  onBrokenLinks: 'throw',
  markdown: {
    // .md files are parsed as CommonMark (lab guides use raw HTML and braces); .mdx stays MDX.
    format: 'detect',
    mermaid: true,
    hooks: {onBrokenMarkdownLinks: 'throw'},
  },
  themes: ['@docusaurus/theme-mermaid'],

  i18n: {defaultLocale: 'en', locales: ['en']},

  presets: [
    [
      'classic',
      /** @type {import('@docusaurus/preset-classic').Options} */
      ({
        docs: {
          path: 'docs',
          routeBasePath: 'docs',
          sidebarPath: './sidebars.autogen.js',
        },
        blog: false,
        theme: {customCss: './src/css/custom.css'},
      }),
    ],
  ],

  plugins: [
    ...workshops.map((w) => docsInstance(w.id, `workshops/${w.id}`, w.route)),
    docsInstance('labs', 'labs', 'labs'),
  ],

  themeConfig:
    /** @type {import('@docusaurus/preset-classic').ThemeConfig} */
    ({
      image: 'img/hero-foundry.svg',
      colorMode: {respectPrefersColorScheme: true},
      mermaid: {theme: {light: 'neutral', dark: 'dark'}},
      navbar: {
        title: 'Foundry FSI Workshops',
        logo: {alt: 'Foundry FSI Workshops', src: 'img/logo.svg'},
        items: [
          {to: '/docs/intro', label: 'Start here', position: 'left'},
          {
            type: 'dropdown',
            label: 'Workshops',
            position: 'left',
            items: workshops.map((w) => ({to: `/${w.route}`, label: w.title})),
          },
          {to: '/labs', label: 'Labs', position: 'left'},
          {
            type: 'dropdown',
            label: 'Resources',
            position: 'left',
            items: [
              {to: '/docs/environment-setup', label: 'Environment setup'},
              {to: '/docs/delivery-guide', label: 'Delivering a workshop'},
              {to: '/docs/responsible-ai-fsi', label: 'Responsible AI in financial services'},
              {href: 'https://dhangerkapil.github.io/ignite-2026/', label: 'Ignite 2026 Field Guide'},
            ],
          },
          {to: '/docs/faq', label: 'FAQs', position: 'left'},
          {href: 'https://github.com/dhangerkapil', label: 'GitHub', position: 'right'},
        ],
      },
      footer: {
        style: 'dark',
        links: [
          {
            title: 'Workshops',
            items: workshops.slice(0, 4).map((w) => ({label: w.short, to: `/${w.route}`})),
          },
          {
            title: 'More workshops',
            items: workshops.slice(4).map((w) => ({label: w.short, to: `/${w.route}`})),
          },
          {
            title: 'Learn',
            items: [
              {label: 'Hands-on labs', to: '/labs'},
              {label: 'Microsoft Foundry documentation', href: 'https://learn.microsoft.com/azure/foundry/'},
              {label: 'Ignite 2026 Field Guide', href: 'https://dhangerkapil.github.io/ignite-2026/'},
            ],
          },
        ],
        copyright:
          'Community workshop content by Kapil Dhanger. Not official Microsoft documentation; product names are trademarks of their owners. All companies and data in the labs are fictional.',
      },
      prism: {
        theme: prismThemes.github,
        darkTheme: prismThemes.dracula,
        additionalLanguages: ['powershell', 'bash', 'json', 'yaml', 'bicep'],
      },
    }),
};

export default config;
