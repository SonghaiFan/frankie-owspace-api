import test from 'node:test';
import assert from 'node:assert/strict';
import { createApp } from '../src/server.js';
import { today } from '../src/calendar.js';

test('today uses the requested timezone at a day boundary', () => {
  const now = new Date('2026-11-04T14:00:00Z');
  assert.equal(today('Australia/Melbourne', now), '2026-11-05');
  assert.equal(today('America/New_York', now), '2026-11-04');
});

test('HTTP API contract', async (t) => {
  const server = createApp();
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  t.after(() => new Promise(resolve => server.close(resolve)));
  const get = (path, options) => fetch(`http://127.0.0.1:${server.address().port}${path}`, options);
  const response = await get('/api/v1/calendar/2024-02-29');
  assert.equal(response.status, 200);
  const data = await response.json();
  assert.equal(data.sourceUrl, 'http://img.owspace.com/Public/uploads/Download/2024/0229.jpg');
  assert.equal(new URL(data.imageUrl).searchParams.get('url'), data.sourceUrl);
  assert.equal(data.availability, 'unverified');
  for (const date of ['2026-02-29', '2026-04-31', '2026-13-01', '0000-01-01', '2026-1-1']) {
    assert.equal((await get(`/api/v1/calendar/${date}`)).status, 400);
  }
  assert.equal((await get('/api/v1/calendar/today?timezone=Invalid')).status, 400);
  assert.equal((await get('/api/v1/calendar/today?timezone=Australia/Melbourne')).status, 200);
  const redirect = await get('/api/v1/calendar/2024-02-29/image', { redirect: 'manual' });
  assert.equal(redirect.status, 302);
  assert.equal(redirect.headers.get('location'), data.imageUrl);
  assert.equal((await get('/missing')).status, 404);
  assert.equal((await get('/health', { method: 'POST' })).status, 405);
  assert.equal((await get('/health', { method: 'HEAD' })).status, 200);
  assert.equal((await get('/health', { method: 'OPTIONS' })).status, 204);
  assert.equal((await get('/preview')).status, 200);
  const index = await (await get('/')).json();
  assert.equal(index.docs, '/docs');
  const docs = await get(index.docs);
  assert.equal(docs.status, 200);
  assert.match(docs.headers.get('content-type'), /text\/html/);
  assert.match(await docs.text(), /把单向历/);
  assert.equal((await get('/docs/')).status, 200);
  assert.equal(await (await get('/docs', { method: 'HEAD' })).text(), '');
  const spec = await (await get('/openapi.json')).json();
  assert.ok(spec.paths['/api/v1/calendar/{date}']);
});
