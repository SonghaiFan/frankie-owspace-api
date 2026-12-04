import { readFile } from 'node:fs/promises';

const defaultIndex = new URL('../data/calendar-images.json', import.meta.url);
let index;

export async function archivedImage(date) {
  if (!process.env.OWSPACE_IMAGE_BASE) return;
  const base = new URL(process.env.OWSPACE_IMAGE_BASE);
  base.pathname = base.pathname.replace(/\/?$/, '/');
  index ??= readFile(process.env.OWSPACE_IMAGE_INDEX || defaultIndex, 'utf8')
    .then(JSON.parse)
    .catch(error => {
      index = undefined;
      throw error;
    });
  const entry = (await index)[date];
  if (entry) return { ...entry, url: new URL(entry.path, base).href };
}
