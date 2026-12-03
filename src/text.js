import { readFile } from 'node:fs/promises';

const defaultFile = new URL('../data/calendar-text.json', import.meta.url);
export const textFields = ['motto', 'quote', 'author', 'source'];
export const fieldStatuses = ['visually_transcribed', 'visually_absent', 'ocr_agreement', 'ocr_candidate', 'needs_review', 'missing', 'layout_review_required'];
export const dateStatuses = ['visual_match', 'visual_conflict', 'ocr_date_match', 'ocr_date_partial', 'ocr_date_conflict', 'ocr_date_ambiguous', 'no_printed_date_evidence'];
export const heldDateStatuses = ['visual_conflict', 'ocr_date_conflict', 'ocr_date_ambiguous'];

let archive;
function loadArchive() {
  // One read per process. Restart after replacing the prepared file.
  archive ??= readFile(process.env.OWSPACE_TEXT_FILE || defaultFile, 'utf8')
    .then(text => {
      const data = JSON.parse(text);
      if (data?.schema !== 'owspace-calendar-text-v1' || !data.entries || typeof data.entries !== 'object' || Array.isArray(data.entries)) {
        throw new Error('Invalid calendar text archive.');
      }
      return data.entries;
    })
    .catch(error => {
      archive = undefined;
      throw error;
    });
  return archive;
}

export async function calendarText({ date, imageUrl, attribution }) {
  let entries;
  try {
    entries = await loadArchive();
  } catch {
    return { status: 503, body: { error: { code: 'TEXT_UNAVAILABLE', message: 'The calendar text archive is unavailable.' } } };
  }

  const entry = entries[date];
  if (heldDateStatuses.includes(entry?.dateStatus)) {
    return { status: 409, body: { date, error: { code: 'TEXT_DATE_UNCERTAIN', message: 'The printed date conflicts with the archive date or is ambiguous.' } } };
  }
  if (!entry || !dateStatuses.includes(entry.dateStatus) || !textFields.some(field => typeof entry[field]?.text === 'string' && entry[field].text.trim())) {
    return { status: 404, body: { date, error: { code: 'TEXT_NOT_FOUND', message: 'No calendar text is available for this date.' } } };
  }

  const fields = Object.fromEntries(textFields.map(field => [
    field, typeof entry[field]?.text === 'string' ? entry[field].text : null,
  ]));
  const statuses = Object.fromEntries(textFields.map(field => {
    const status = entry[field]?.status;
    return [field, fieldStatuses.includes(status) ? status : 'missing'];
  }));
  return {
    status: 200,
    body: { date, ...fields, imageUrl, attribution, review: { dateStatus: entry.dateStatus, fields: statuses } },
  };
}
