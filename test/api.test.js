import test from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { mkdtemp, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createServer } from 'node:http';
import vercelHandler from '../api/index.js';
import { CANONICAL_SHOWCASE, createApp, showcaseUrl } from '../src/server.js';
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
  const preview = await get('/preview');
  assert.match(preview.headers.get('content-type'), /text\/html/);
  assert.match(await preview.text(), /href="https:\/\/songhaifan\.github\.io\/frankie-owspace-api\/"/);
  // One human-facing API page: /docs is only a compatibility redirect to the Pages showcase.
  const index = await (await get('/')).json();
  assert.equal(index.docs, CANONICAL_SHOWCASE);
  for (const path of ['/docs', '/docs/']) {
    for (const method of ['GET', 'HEAD']) {
      const docs = await get(path, { method, redirect: 'manual' });
      assert.equal(docs.status, 302, `${method} ${path}`);
      assert.equal(docs.headers.get('location'), CANONICAL_SHOWCASE);
      assert.equal(await docs.text(), '');
    }
  }
  assert.equal((await get('/docs/index.html')).status, 404);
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

test('showcase redirect target is configurable but never loops back to /docs', () => {
  assert.equal(CANONICAL_SHOWCASE, 'https://songhaifan.github.io/frankie-owspace-api/');
  assert.equal(showcaseUrl(undefined), CANONICAL_SHOWCASE);
  assert.equal(showcaseUrl('http://localhost:4314/'), 'http://localhost:4314/');
  for (const bad of ['http://localhost:4313/docs', 'http://localhost:4313/docs/', '/docs', 'javascript:alert(1)', 'nonsense']) {
    assert.equal(showcaseUrl(bad), CANONICAL_SHOWCASE, bad);
  }
});

test('Pages showcase is the single API page: Frankie API | Calendar lockup, in-page navigation, runnable examples', async (t) => {
  const { readFile, access } = await import('node:fs/promises');
  try { execFileSync('python3', ['--version']); } catch { return t.skip('python3 unavailable'); }
  await assert.rejects(access(new URL('../docs/index.html', import.meta.url)), 'the duplicate /docs page is gone');
  const out = await mkdtemp(join(tmpdir(), 'owspace-pages-'));
  t.after(() => rm(out, { recursive: true, force: true }));
  const footer = join(out, 'footer.html');
  await writeFile(footer, '<!-- series-footer:start --><p>Frankie</p><!-- series-footer:end -->');
  execFileSync('python3', [fileURLToPath(new URL('../site/build.py', import.meta.url)), '--out', join(out, 'site'), '--footer', footer]);
  const signature = await readFile(new URL('../site/frankie-signature.svg', import.meta.url), 'utf8');
  const path = (html) => html.match(/<path d="([^"]+)"/)[1];
  const preview = await readFile(new URL('../index.html', import.meta.url), 'utf8');
  for (const page of ['index.html', 'zh/index.html']) {
    const html = await readFile(join(out, 'site', page), 'utf8');
    const header = html.match(/<header class="masthead">[\s\S]*?<\/header>/)[0];
    const lockup = header.match(/<a class="lockup"[\s\S]*?<\/a>/)[0];
    assert.match(lockup, /aria-label="Frankie API · Calendar"/, 'one accessible name for the whole lockup');
    assert.equal((header.match(/aria-label="Frankie API/g) || []).length, 1, page);
    assert.equal((header.match(/Calendar/g) || []).length, 2, 'Calendar named once visually and once in the label, both in the lockup');
    // One line: signature, API, one divider, then the product; no divider between the signature and API.
    const order = ['<svg class="sig"', 'class="lockup-api"', 'class="lockup-rule"', 'class="lockup-product"'].map((m) => lockup.indexOf(m));
    assert.ok(order.every((i, n) => i > (order[n - 1] ?? -1)), 'signature, API, divider, product in that order');
    assert.equal((lockup.match(/lockup-rule/g) || []).length, 1, 'exactly one divider');
    assert.match(lockup, /<span class="lockup-product" aria-hidden="true">Calendar<\/span><\/a>$/);
    assert.doesNotMatch(header, /product-tab|aria-current/, 'no separate product tab row');
    assert.doesNotMatch(header, /Tarot|Stock|OWSPACE Archive|role="tablist"/, 'no other products and no second product name in the header');
    assert.match(html, /<p class="brand" translate="no">OWSPACE Archive<\/p><h1 id="title">/, 'product identity kept above the title');
    assert.equal(path(header), path(signature), 'inline signature drifted from site/frankie-signature.svg');
    assert.doesNotMatch(html, /\/docs\b/, `${page} links no second docs page`);
    assert.match(header, /href="#integrate"/);
    for (const id of ['console', 'integrate']) assert.match(html, new RegExp(`id="${id}"`));
    assert.match(html, /class="leaves"/, 'collage kept');
    assert.match(html, /fetch\('https:\/\/owspace-api\.songhai\.site\/api\/v1\/calendar\/today\?timezone=Asia\/Shanghai'\)/);
    assert.match(html, /&lt;img src="https:\/\/owspace-api\.songhai\.site\/api\/v1\/calendar\/today\/image\?timezone=Asia%2FShanghai"/);
  }
  assert.doesNotMatch(preview, /Frankie API/, 'the /preview reader keeps its own product masthead');
  assert.match(preview, /Made by Songhai Fan/);
});
