export function calendar(date) {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(date) || Number(date.slice(0, 4)) === 0) {
    throw new Error('Use a valid date in YYYY-MM-DD format.');
  }
  const parsed = new Date(`${date}T00:00:00Z`);
  if (Number.isNaN(parsed.getTime()) || parsed.toISOString().slice(0, 10) !== date) {
    throw new Error('Use a valid date in YYYY-MM-DD format.');
  }
  const [year, month, day] = date.split('-');
  const sourceUrl = `http://img.owspace.com/Public/uploads/Download/${year}/${month}${day}.jpg`;
  const proxy = new URL('https://wsrv.nl/');
  proxy.search = new URLSearchParams({ url: sourceUrl, output: 'webp', q: '85' });
  return {
    date, year: Number(year), month: Number(month), day: Number(day),
    sourceUrl, imageUrl: proxy.href,
    attribution: 'Calendar content and images belong to OWSPACE (单向空间).',
    availability: 'unverified',
  };
}

export function today(timeZone = 'Asia/Shanghai', now = new Date()) {
  const parts = new Intl.DateTimeFormat('en-US', {
    timeZone, year: 'numeric', month: '2-digit', day: '2-digit',
  }).formatToParts(now);
  const value = (type) => parts.find((part) => part.type === type).value;
  return `${value('year')}-${value('month')}-${value('day')}`;
}
