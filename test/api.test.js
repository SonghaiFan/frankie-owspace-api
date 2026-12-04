import test from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { mkdtemp, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createServer } from 'node:http';
import vercelHandler from '../api/index.js';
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

test('text API reads prepared OCR and reports missing or uncertain text', async (t) => {
  const dir = await mkdtemp(join(tmpdir(), 'owspace-text-'));
  const originalFile = process.env.OWSPACE_TEXT_FILE;
  const output = join(dir, 'text.json');
  process.env.OWSPACE_TEXT_FILE = output;
  // The deployed handler also delegates to handleRequest.
  const server = createServer(vercelHandler);
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  t.after(async () => {
    await new Promise(resolve => server.close(resolve));
    if (originalFile === undefined) delete process.env.OWSPACE_TEXT_FILE;
    else process.env.OWSPACE_TEXT_FILE = originalFile;
    await rm(dir, { recursive: true, force: true });
  });
  const base = `http://127.0.0.1:${server.address().port}/api/v1/calendar/`;
  const get = (date, options) => fetch(`${base}${date}/text`, options);
  const assertError = async (date, status, code) => {
    const response = await get(date);
    assert.equal(response.status, status);
    assert.equal(response.headers.get('access-control-allow-origin'), '*');
    const body = await response.json();
    assert.equal(body.error.code, code);
    assert.ok(!JSON.stringify(body).includes(dir));
  };

  await assertError('2026-02-29', 400, 'INVALID_INPUT');
  await assertError('today', 400, 'INVALID_INPUT');
  await assertError('2024-02-29', 503, 'TEXT_UNAVAILABLE');
  await writeFile(output, 'invalid JSON');
  await assertError('2024-02-29', 503, 'TEXT_UNAVAILABLE');
  const missing = { status: 'missing', value: null, candidate: null };
  const fields = {
    motto: { status: 'visually_transcribed', value: '样例宜忌记录' },
    quote: { status: 'ocr_agreement', candidate: 'A test transcription.' },
    author: { status: 'layout_review_required', prior_candidate: 'discard this text' },
    source: missing,
  };
  const input = join(dir, 'reading.jsonl');
  const rows = [
    { date: '2024-02-29', date_check: { status: 'visual_match' }, fields, image: { local_path: dir }, reading_blocks: ['internal'] },
    { date: '2024-03-01', date_check: { status: 'visual_conflict' }, fields },
    { date: '2024-03-02', date_check: { status: 'ocr_date_ambiguous' }, fields },
    { date: '2024-03-03', date_check: { status: 'ocr_date_match' }, fields: Object.fromEntries(Object.keys(fields).map(key => [key, missing])) },
  ];
  await writeFile(input, rows.map(row => JSON.stringify(row)).join('\n'));
  execFileSync(process.execPath, [fileURLToPath(new URL('../scripts/prepare-calendar-text.js', import.meta.url)), input, output]);

  const response = await get('2024-02-29');
  assert.equal(response.status, 200);
  assert.equal(response.headers.get('access-control-allow-origin'), '*');
  assert.equal(response.headers.get('cache-control'), 'no-store');
  const { imageUrl, attribution } = await (await fetch(`${base}2024-02-29`)).json();
  assert.match(attribution, /OWSPACE/);
  assert.deepEqual(await response.json(), {
    date: '2024-02-29', motto: '样例宜忌记录', quote: 'A test transcription.',
    author: null, source: null, imageUrl,
  });
  const head = await get('2024-02-29', { method: 'HEAD' });
  assert.equal(head.status, 200);
  assert.equal(await head.text(), '');
  await assertError('2024-03-01', 409, 'TEXT_DATE_UNCERTAIN');
  await assertError('2024-03-02', 409, 'TEXT_DATE_UNCERTAIN');
  await assertError('2024-03-03', 404, 'TEXT_NOT_FOUND');
  await assertError('2024-03-04', 404, 'TEXT_NOT_FOUND');
});

test('hosted images use archive URLs and retain image provenance', async (t) => {
  const dir = await mkdtemp(join(tmpdir(), 'owspace-images-'));
  const index = join(dir, 'images.json');
  await writeFile(index, JSON.stringify({
    '2024-03-14': {
      path: 'calendar/2024-03-14.png',
      kind: 'recreated',
      sourceUrl: 'https://example.com/quote',
      text: { quote: 'Sample quote.', motto: null, author: null, source: null },
    },
  }));
  process.env.OWSPACE_IMAGE_BASE = 'https://images.example.com/archive';
  process.env.OWSPACE_IMAGE_INDEX = index;
  const server = createApp();
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  t.after(async () => {
    await new Promise(resolve => server.close(resolve));
    delete process.env.OWSPACE_IMAGE_BASE;
    delete process.env.OWSPACE_IMAGE_INDEX;
    await rm(dir, { recursive: true, force: true });
  });
  const base = `http://127.0.0.1:${server.address().port}/api/v1/calendar/`;
  const metadata = await (await fetch(base + '2024-03-14')).json();
  assert.equal(metadata.availability, 'archived');
  assert.equal(metadata.imageKind, 'recreated');
  assert.equal(metadata.imageSourceUrl, 'https://example.com/quote');
  assert.equal(metadata.imageUrl, 'https://images.example.com/archive/calendar/2024-03-14.png');
  assert.equal(metadata.text, undefined);
  const image = await fetch(base + '2024-03-14/image', { method: 'HEAD', redirect: 'manual' });
  assert.equal(image.status, 302);
  assert.equal(image.headers.get('location'), metadata.imageUrl);
  const text = await (await fetch(base + '2024-03-14/text')).json();
  assert.equal(text.imageUrl, metadata.imageUrl);
  assert.equal(text.quote, 'Sample quote.');
  const other = await (await fetch(base + '2099-12-30')).json();
  assert.equal(other.availability, 'unverified');
  assert.match(other.imageUrl, /^https:\/\/wsrv\.nl/);
});
