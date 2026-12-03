import { createReadStream } from 'node:fs';
import { mkdir, rename, unlink, writeFile } from 'node:fs/promises';
import { dirname } from 'node:path';
import { createInterface } from 'node:readline';
import { fileURLToPath } from 'node:url';
import { calendar } from '../src/calendar.js';
import { dateStatuses, fieldStatuses, heldDateStatuses, textFields } from '../src/text.js';

const [, , input, output = fileURLToPath(new URL('../data/calendar-text.json', import.meta.url))] = process.argv;
if (!input) {
  console.error('Usage: node scripts/prepare-calendar-text.js <reading.jsonl> [output.json]');
  process.exit(1);
}

const entries = Object.create(null);
const lines = createInterface({ input: createReadStream(input), crlfDelay: Infinity });
let held = 0;
let available = 0;
for await (const line of lines) {
  if (!line.trim()) continue;
  const row = JSON.parse(line);
  const { date } = calendar(row.date);
  const dateStatus = row.date_check?.status;
  if (Object.hasOwn(entries, date) || !dateStatuses.includes(dateStatus) || !row.fields) {
    throw new Error(`Duplicate or invalid OCR record for ${date}.`);
  }
  const entry = { dateStatus };
  entries[date] = entry;
  if (heldDateStatuses.includes(dateStatus)) {
    held++;
    continue;
  }
  for (const name of textFields) {
    const field = row.fields[name];
    const status = field?.status;
    if (!fieldStatuses.includes(status)) throw new Error(`Unknown ${name} status for ${date}.`);
    let text = null;
    if (status === 'visually_transcribed') text = field.value;
    if (['ocr_agreement', 'ocr_candidate', 'needs_review'].includes(status)) text = field.candidate;
    entry[name] = { text: typeof text === 'string' ? text.trim() || null : null, status };
  }
  if (textFields.some(field => entry[field].text !== null)) available++;
}
const total = Object.keys(entries).length;
if (total === 0) throw new Error('The OCR input contains no records.');

await mkdir(dirname(output), { recursive: true });
const temporary = `${output}.${process.pid}.tmp`;
try {
  await writeFile(temporary, JSON.stringify({ schema: 'owspace-calendar-text-v1', entries }) + '\n', { mode: 0o600, flag: 'wx' });
  await rename(temporary, output);
} finally {
  await unlink(temporary).catch(error => { if (error.code !== 'ENOENT') throw error; });
}
console.log(JSON.stringify({ total, available, held, noText: total - available - held }));
