// @ts-check
import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';
import starlightThemeRapide from 'starlight-theme-rapide';
import { existsSync } from 'node:fs';

// The ZKM house font is licensed and not in the public repository: load it only when present.
const houseFont = existsSync(new URL('./src/fonts/ZKMSerendipity-Regular.woff', import.meta.url));

// docs.vmctl.org — a static Starlight site. No runtime, no external CDNs/web fonts —
// all assets bundled locally, honoring the family self-hosted rule.
export default defineConfig({
  site: 'https://docs.vmctl.org',
  outDir: './dist',
  integrations: [
    starlight({
      plugins: [starlightThemeRapide()],
      title: 'vmctl',
      favicon: '/favicon.svg',
      description:
        'Keeping born-digital artworks alive: tear a work apart to find out what it is, ' +
        'rebuild the machine it needs, and run it again. A ZKM open-source project.',
      social: [
        {
          icon: 'github',
          label: 'GitHub',
          href: 'https://github.com/zkmkarlsruhe',
        },
      ],
      components: { Banner: './src/components/Banner.astro' },
      customCss: [...(houseFont ? ['./src/styles/fonts.css'] : []), './src/styles/theme.css'],
      sidebar: [
        {
          label: 'The vmctl family',
          items: [
            { label: 'vmctl.org — the hub', link: 'https://vmctl.org', attrs: { target: '_blank' } },
            { label: 'autopsy.vmctl.org', link: 'https://autopsy.vmctl.org', attrs: { target: '_blank' } },
            { label: 'research.vmctl.org — the workbench', link: 'https://research.vmctl.org', attrs: { target: '_blank' } },
            { label: 'exhibition.vmctl.org', link: 'https://exhibition.vmctl.org', attrs: { target: '_blank' } },
          ],
        },
        {
          label: 'Read this first',
          items: [
            { label: 'For artists & historians', slug: 'getting-started/for-artists-and-historians' },
            { label: 'For conservators', slug: 'getting-started/for-conservators' },
            { label: 'How it fits together', slug: 'getting-started/how-it-fits-together' },
            { label: 'Archive, workbench, exhibition', slug: 'getting-started/archive-workbench-exhibition' },
            { label: 'Self-host quickstart', slug: 'getting-started/quickstart-self-host' },
          ],
        },
        {
          label: 'Guides',
          items: [
            { label: 'Bring your artwork', slug: 'guides/bring-your-artwork' },
            { label: 'The autopsy', slug: 'guides/the-autopsy' },
            { label: 'The workbench', slug: 'guides/the-workbench' },
            { label: 'Network & egress', slug: 'guides/network-and-egress' },
            { label: 'The exhibition', slug: 'guides/the-exhibition' },
            { label: 'Bring your own AI', slug: 'guides/bring-your-own-ai' },
            { label: 'Working in the VM', slug: 'guides/working-in-the-vm' },
            { label: 'Build a golden', slug: 'guides/build-a-golden' },
          ],
        },
        {
          label: 'Operations',
          items: [
            { label: 'Install & deploy', slug: 'operations/install-and-deploy' },
            { label: 'Multi-tenant server', slug: 'operations/multi-tenant' },
            { label: 'Auth modes', slug: 'operations/auth-modes' },
            { label: 'AI configuration', slug: 'operations/ai-configuration' },
            { label: 'Group AI-key runbook', slug: 'operations/setup-group-ai-keys' },
            { label: 'Dependencies', slug: 'operations/dependencies' },
          ],
        },
        {
          label: 'Contributing',
          items: [
            { label: 'Engineering rules', slug: 'contributing/engineering' },
            { label: 'Architecture', slug: 'contributing/architecture' },
            { label: 'Runtime modules', slug: 'contributing/runtime-modules' },
            { label: 'MCP tools', slug: 'contributing/mcp-tools' },
          ],
        },
        {
          label: 'Reference',
          items: [
            { label: 'Configuration', slug: 'reference/configuration' },
            { label: 'rvmc command line', slug: 'reference/rvmc-cli' },
            { label: 'rvmc HTTP API', slug: 'reference/rvmc-api' },
            { label: 'Workbench features', slug: 'reference/rvmc-features' },
            { label: 'Autopsy modules', slug: 'reference/autopsy-modules' },
            { label: 'Autopsy model tiers', slug: 'reference/autopsy-models' },
            { label: 'Autopsy reports & export', slug: 'reference/autopsy-reports' },
            { label: 'Goldens & guest agents', slug: 'reference/goldens-and-guest-agents' },
            { label: 'evmctl (exhibition controller)', slug: 'reference/evmctl' },
            { label: 'Glossary', slug: 'reference/glossary' },
            { label: 'Longevity & exit', slug: 'reference/longevity-and-exit' },
            { label: 'Licensing & sharing', slug: 'reference/licensing' },
          ],
        },
        {
          label: 'Rechtliches',
          items: [
            { label: 'Impressum', slug: 'impressum' },
            { label: 'Datenschutzerklärung', slug: 'datenschutz' },
          ],
        },
        {
          label: 'Whitepaper',
          items: [
            { label: 'Read the whitepaper (PDF)', link: 'https://research.vmctl.org/whitepaper.pdf', attrs: { target: '_blank' } },
          ],
        },
      ],
    }),
  ],
});
