import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { pathToFileURL } from 'node:url';
import { calendar, today } from './calendar.js';
import { calendarText } from './text.js';
import { archivedImage } from './image-archive.js';

const specUrl = new URL('../openapi.json', import.meta.url);
const previewUrl = new URL('../index.html', import.meta.url);
// The one human-facing API page is the GitHub Pages showcase. /docs stays only as a compatibility redirect
// to it; SHOWCASE_URL may point a self-hosted or local instance elsewhere (never back at /docs, which would loop).
export const CANONICAL_SHOWCASE = 'https://songhaifan.github.io/frankie-owspace-api/';
export function showcaseUrl(value = process.env.SHOWCASE_URL) {
  try {
    const url = new URL(value);
    if (/^https?:$/.test(url.protocol) && !/^\/docs(\/|$)/.test(url.pathname)) return url.href;
  } catch {}
  return CANONICAL_SHOWCASE;
}

export async function handleRequest(req, res) {
    res.setHeader('Access-Control-Allow-Origin', '*');
    res.setHeader('Access-Control-Allow-Methods', 'GET, HEAD, OPTIONS');
    const send = (status, data, type = 'application/json; charset=utf-8') => {
      res.writeHead(status, { 'Content-Type': type });
      res.end(req.method === 'HEAD' ? undefined : typeof data === 'string' ? data : JSON.stringify(data));
    };
    try {
      if (req.method === 'OPTIONS') { res.writeHead(204); res.end(); return; }
      if (!['GET', 'HEAD'].includes(req.method)) {
        res.setHeader('Allow', 'GET, HEAD, OPTIONS');
        return send(405, { error: { code: 'METHOD_NOT_ALLOWED', message: 'Use GET or HEAD.' } });
      }
      const url = new URL(req.url, 'http://localhost');
      if (url.pathname === '/health') return send(200, { status: 'ok' });
      if (url.pathname === '/') return send(200, {
        name: 'OWSPACE Archive', version: '1.0.0',
        description: 'Integrate OWSPACE (单向历) calendar images into your own app.',
        maintenance: 'A non-profit, unofficial project maintained by community enthusiasts.',
        officialCalendar: 'https://www.owspace.com/calendar.html',
        attribution: 'Calendar content and images belong to OWSPACE (单向空间).',
        archive: 'Uses hosted calendar files where indexed, with upstream links for other dates.',
        endpoints: ['/api/v1/calendar/today', '/api/v1/calendar/YYYY-MM-DD', '/api/v1/calendar/YYYY-MM-DD/image'],
        docs: showcaseUrl(), openapi: '/openapi.json', preview: '/preview',
      });
      if (url.pathname === '/docs' || url.pathname === '/docs/') {
        // 302, not 301: the target is configurable per deployment and must not stick in browser caches.
        res.writeHead(302, { Location: showcaseUrl() });
        return res.end();
      }
      if (url.pathname === '/openapi.json') return send(200, await readFile(specUrl, 'utf8'));
      if (url.pathname === '/preview') return send(200, await readFile(previewUrl, 'utf8'), 'text/html; charset=utf-8');
      const match = /^\/api\/v1\/calendar\/([^/]+)(\/image|\/text)?$/.exec(url.pathname);
      if (!match) return send(404, { error: { code: 'NOT_FOUND', message: 'Endpoint not found.' } });
      let result;
      try {
        const date = match[1] === 'today' && match[2] !== '/text'
          ? today(url.searchParams.get('timezone') ?? 'Asia/Shanghai')
          : match[1];
        result = calendar(date);
      } catch {
        return send(400, { error: { code: 'INVALID_INPUT', message: 'Use a valid YYYY-MM-DD date and an IANA timezone (for today).' } });
      }
      const image = await archivedImage(result.date);
      if (image) {
        result.imageUrl = image.url;
        result.availability = 'archived';
        result.imageKind = image.kind;
        result.imageSourceUrl = image.sourceUrl ?? result.sourceUrl;
        if (image.referenceDate) result.imageReferenceDate = image.referenceDate;
      }
      if (match[2] === '/text') {
        res.setHeader('Cache-Control', 'no-store');
        const { status, body } = image?.text
          ? { status: 200, body: { date: result.date, ...image.text, imageUrl: result.imageUrl } }
          : await calendarText(result);
        return send(status, body);
      }
      res.setHeader('Cache-Control', match[1] === 'today' || !image ? 'no-cache' : 'public, max-age=86400');
      if (match[2]) {
        res.writeHead(302, { Location: result.imageUrl });
        return res.end();
      }
      return send(200, result);
    } catch {
      return send(500, { error: { code: 'INTERNAL_ERROR', message: 'Unable to complete request.' } });
    }
}

export function createApp() {
  return createServer(handleRequest);
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const port = Number(process.env.PORT ?? 3000);
  const host = process.env.HOST ?? '127.0.0.1';
  createApp().listen(port, host, () => console.log(`OWSPACE Archive listening on http://${host}:${port}`));
}
