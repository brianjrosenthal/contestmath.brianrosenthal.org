import { getCollection, type CollectionEntry } from 'astro:content';

export type Post = CollectionEntry<'posts'>;
export const siteTitle = 'Contest Math';
export const siteDescription = 'Practice problems for the AMC 8 and AMC 10.';

export async function getPosts() {
  return (await getCollection('posts')).sort(
    (a, b) => Date.parse(b.data.timestamp) - Date.parse(a.data.timestamp),
  );
}

export function postPath(post: Post) {
  return '/' + post.data.date.replaceAll('-', '/') + '/' + post.data.slug + '/';
}

export function formatDate(date: string, monthOnly = false) {
  const options: Intl.DateTimeFormatOptions = { month: 'long', year: 'numeric', timeZone: 'UTC' };
  if (!monthOnly) options.day = 'numeric';
  return new Intl.DateTimeFormat('en-US', options).format(new Date(date + 'T00:00:00Z'));
}

export function groupPosts(posts: Post[], length: number) {
  const groups = new Map<string, Post[]>();
  for (const post of posts) {
    const date = post.data.date.slice(0, length);
    if (!groups.has(date)) groups.set(date, []);
    groups.get(date)!.push(post);
  }
  return groups;
}
