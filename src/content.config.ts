import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';

// Keep the published fields aligned with the checks in pipeline/cli.py.
const posts = defineCollection({
  loader: glob({
    pattern: '**/*.md',
    base: import.meta.env.MODE === 'sample' ? './samples' : './src/content/posts',
  }),
  schema: z.strictObject({
    title: z.string().min(10).max(110),
    summary: z.string().min(60).max(320),
    topics: z.array(z.string().min(1)).min(1).max(4),
    requested_focus: z.string().optional(),
    sources: z.array(z.strictObject({
      title: z.string().min(1),
      url: z.url({ protocol: /^https?$/ }),
      publisher: z.string().min(1).optional(),
    })).min(3),
    id: z.string().regex(/^\d{4}-\d{2}-\d{2}-\d{4}$/),
    slug: z.string().regex(/^[a-z0-9]+(?:-[a-z0-9]+)*$/),
    date: z.iso.date(),
    timestamp: z.iso.datetime({ offset: true }),
    model: z.string().min(1),
    word_count: z.number().int().positive(),
  }),
});

export const collections = { posts };
