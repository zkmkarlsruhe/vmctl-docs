import { defineCollection } from 'astro:content';
import { docsSchema } from '@astrojs/starlight/schema';
import { glob } from 'astro/loaders';

// The documentation markdown lives in place at the repo root (getting-started/,
// guides/, operations/, contributing/, reference/) so that cross-repo path
// references (docs/<section>/<page>.md) and repo-browse links keep working —
// instead of the conventional src/content/docs/ layout. A custom glob loader
// with base '.' points Starlight at those directories. Entry IDs are the path
// minus extension, so guides/the-autopsy.md -> route /guides/the-autopsy.
// impressum.md / datenschutz.md sit at the root too, so their routes match the
// sibling sites (/impressum/, /datenschutz/) — German Impressumspflicht wants the
// legal notice conventionally named and reachable, not buried under a section.
export const collections = {
  docs: defineCollection({
    loader: glob({
      base: '.',
      pattern: [
        'index.{md,mdx}',
        '{impressum,datenschutz}.{md,mdx}',
        '{getting-started,guides,operations,contributing,reference}/**/[^_]*.{md,mdx}',
      ],
    }),
    schema: docsSchema(),
  }),
};
