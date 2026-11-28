import rss from '@astrojs/rss';
import type { APIContext } from 'astro';
import { getPosts, postPath, siteTitle, siteDescription } from '../lib/posts';

export async function GET({ site }: APIContext) {
  const posts = await getPosts();
  return rss({
    title: siteTitle,
    description: siteDescription,
    site: site!,
    items: posts.map(post => ({
      title: post.data.title,
      description: post.data.summary,
      pubDate: new Date(post.data.timestamp),
      link: postPath(post),
    })),
  });
}
